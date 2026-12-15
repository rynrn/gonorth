import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest


POLICY = Path(__file__).with_name("queue_policy.py")


def scope(kind, *resources):
    return {"kind": kind, "resources": list(resources)}


class PolicyTests(unittest.TestCase):
    def check(self, command, payload, expected_action):
        with tempfile.TemporaryDirectory() as temp:
            fixture = Path(temp) / "input.json"
            fixture.write_text(json.dumps(payload), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(POLICY), command, str(fixture)],
                capture_output=True,
                text=True,
                timeout=10,
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        response = json.loads(result.stdout)
        self.assertEqual(response["action"], expected_action)
        return response

    def test_scope_conflicts(self):
        a = scope("scoped", "wp-place-327")
        b = scope("scoped", "wp-place-329")
        both = scope("scoped", "wp-place-329", "wp-place-327")
        parallel = scope("parallel")
        global_scope = scope("exclusive")
        scenarios = [
            (a, b, "claim"),
            (a, a, "wait"),
            (a, both, "wait"),
            (b, both, "wait"),
            (a, parallel, "claim"),
            (a, global_scope, "wait"),
            (global_scope, parallel, "wait"),
            (global_scope, a, "wait"),
            (a, None, "wait"),
            (None, b, "skip"),
            (scope("parallel", "wp-place-327"), b, "skip"),
            (scope("scoped", "WP-place-327"), b, "skip"),
            (scope("scoped", "exclusive"), b, "skip"),
        ]
        for candidate, active, action in scenarios:
            with self.subTest(candidate=candidate, active=active):
                self.check("decide", {
                    "candidate": {"issue": 216, "scope": candidate},
                    "active": [{"issue": 198, "scope": active}],
                }, action)

    def test_global_issue_with_clear_queue(self):
        self.check("decide", {
            "candidate": {"issue": 216, "scope": scope("exclusive")},
            "active": [],
        }, "claim")

    def test_same_issue_blocks_even_if_claim_scope_differs(self):
        response = self.check("decide", {
            "candidate": {"issue": 216, "scope": scope("parallel")},
            "active": [{"issue": 216, "scope": scope("parallel")}],
        }, "wait")
        self.assertEqual(response["blocking_issues"], [216])

    def test_canonical_alias_preserved_across_record_creation(self):
        self.check("decide", {
            "candidate": {"issue": 216, "scope": scope("scoped", "wp-place-slug-example")},
            "active": [{"issue": 198, "scope": scope("scoped", "wp-place-327", "wp-place-slug-example")}],
        }, "wait")

    def test_unidentified_active_actor_blocks(self):
        response = self.check("decide", {
            "candidate": {"issue": 216, "scope": scope("parallel")},
            "active": [{"issue": None, "scope": None}],
        }, "wait")
        self.assertEqual(response["blocking_issues"], [None])

    def test_recovery_requires_affirmative_evidence(self):
        identity = {"issue": 198, "session": "owner", "run": "run-1", "claim_comment_id": 974}
        claim = dict(identity, scope=scope("scoped", "wp-place-327"), scope_comment_id=974)
        evidence = dict(
            identity,
            scope=claim["scope"],
            scope_comment_id=claim["scope_comment_id"],
            owner="terminal",
            overlap="idle",
            artifacts="reconciled",
            canonical_writes="none",
            write_audit="no-writes",
            claim_state="consistent",
        )
        cases = [
            ({}, False, "release", False),
            ({"owner": "active"}, False, "keep", False),
            ({"overlap": "active"}, False, "keep", False),
            ({"owner": "unknown"}, False, "review", True),
            ({"canonical_writes": "partial"}, True, "review", False),
            ({"write_audit": None}, False, "review", True),
            ({"artifacts": "pending-pr"}, False, "review", True),
            ({"claim_state": "inconsistent"}, False, "review", True),
            ({"claim_comment_id": 789}, False, "review", True),
            ({"claim_comment_id": 974.0}, False, "review", True),
            ({"issue": 197}, False, "review", True),
            ({"run": "run-2"}, False, "review", True),
            ({"scope": None}, False, "review", True),
            ({"scope": scope("scoped", "wp-place-329")}, False, "review", True),
            ({"scope_comment_id": 973}, False, "review", True),
            ({"scope_comment_id": 974.0}, False, "review", True),
        ]
        for changes, reported, action, report in cases:
            with self.subTest(changes=changes, reported=reported):
                response = self.check("recover", {
                    "claim": claim,
                    "evidence": evidence | changes,
                    "reported": reported,
                }, action)
                self.assertEqual(response["report"], report)
                self.assertEqual(response["notice_marker"], "<!-- gonorth-queue-recovery:v1:198:974 -->")

        expanded = dict(claim, scope=scope("scoped", "wp-place-327", "wp-place-slug-example"), scope_comment_id=997)
        self.check("recover", {"claim": expanded, "evidence": evidence, "reported": False}, "review")
        reordered = dict(evidence, scope=scope("scoped", "wp-place-slug-example", "wp-place-327"), scope_comment_id=997)
        self.check("recover", {"claim": expanded, "evidence": reordered, "reported": False}, "release")


class GuardTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.scratch = Path(scratch.name)
        self.repo = self.scratch / "root"
        self.linked = self.scratch / "linked"
        for git_args in (
            ["init", str(self.repo)],
            ["-C", str(self.repo), "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
             "-c", "commit.gpgsign=false", "-c", "core.hooksPath=", "commit", "--allow-empty", "-m", "fixture"],
            ["-C", str(self.repo), "worktree", "add", "--detach", str(self.linked)],
        ):
            subprocess.run(["git", *git_args], check=True, capture_output=True, timeout=10)
        self.marker = self.repo / ".git" / "gonorth-agent-ready.lock"

    def guard(self, repo, run, command, *args):
        return [sys.executable, str(POLICY), "guard", "--repo", str(repo), "--session", "fixture",
                "--run", run, "--", sys.executable, "-c", command, *map(str, args)]

    def test_two_worktrees_racing_same_fixture_issue(self):
        fixture = self.scratch / "issue-216.txt"
        start = self.scratch / "start"
        release = self.scratch / "release"
        launcher = (
            "import pathlib, subprocess, sys, time\n"
            "start = pathlib.Path(sys.argv[1])\n"
            "for _ in range(160):\n"
            "    if start.exists():\n"
            "        sys.exit(subprocess.run(sys.argv[2:]).returncode)\n"
            "    time.sleep(.05)\n"
            "sys.exit(1)\n"
        )
        script = (
            "import pathlib, sys, time\n"
            "fixture, release = map(pathlib.Path, sys.argv[1:])\n"
            "if fixture.exists():\n"
            "    sys.exit(0)\n"
            "fixture.write_text('claimed')\n"
            "for _ in range(160):\n"
            "    if release.exists():\n"
            "        sys.exit(0)\n"
            "    time.sleep(.05)\n"
            "sys.exit(1)\n"
        )
        process_args = [sys.executable, "-c", launcher, str(start)]
        first = process_args + self.guard(self.repo, "first", script, fixture, release)
        second = process_args + self.guard(self.linked, "second", script, fixture, release)
        with (
            subprocess.Popen(first, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as runner_a,
            subprocess.Popen(second, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as runner_b,
        ):
            try:
                start.touch()
                deadline = time.monotonic() + 5
                while time.monotonic() < deadline:
                    if fixture.exists() and (runner_a.poll() is not None or runner_b.poll() is not None):
                        break
                    time.sleep(.02)
                during_race = runner_a.poll(), runner_b.poll()
                claimed_during_race = fixture.exists()
                marker_during_race = self.marker.read_bytes() if self.marker.exists() else None
            finally:
                release.touch()
            _, stderr_a = runner_a.communicate(timeout=10)
            _, stderr_b = runner_b.communicate(timeout=10)
        diagnostics = f"during race {during_race}\nfirst: {stderr_a}\nsecond: {stderr_b}"
        self.assertIn(during_race, [(75, None), (None, 75)], diagnostics)
        self.assertTrue(claimed_during_race, diagnostics)
        self.assertIsNotNone(marker_during_race, diagnostics)
        winner_run = "second" if during_race[0] == 75 else "first"
        self.assertEqual(json.loads(marker_during_race)["run"], winner_run, diagnostics)
        self.assertEqual(sorted((runner_a.returncode, runner_b.returncode)), [0, 75], diagnostics)
        self.assertFalse(self.marker.exists())
        self.assertEqual(fixture.read_text(), "claimed")

    def test_child_failure_retains_marker_and_later_guard_wont_remove(self):
        failed = subprocess.run(self.guard(self.repo, "failed", "raise SystemExit(3)"),
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(failed.returncode, 1, failed.stderr)
        marker_before = self.marker.read_bytes()
        self.assertEqual(json.loads(marker_before)["run"], "failed")
        contender = subprocess.run(self.guard(self.linked, "second", "raise SystemExit(0)"),
                                   capture_output=True, text=True, timeout=10)
        self.assertEqual(contender.returncode, 75, contender.stderr)
        self.assertEqual(self.marker.read_bytes(), marker_before)

    def test_guard_cannot_remove_another_owners_marker(self):
        replacement = "foreign owner"
        simulate_replacement = "import pathlib, sys; pathlib.Path(sys.argv[1]).write_text(sys.argv[2])"
        attempt = subprocess.run(self.guard(self.repo, "original", simulate_replacement, self.marker, replacement),
                                 capture_output=True, text=True, timeout=10)
        self.assertEqual(attempt.returncode, 1, attempt.stderr)
        self.assertEqual(self.marker.read_text(), replacement)

    def test_git_environment_cannot_redirect_guard_or_child(self):
        foreign = self.scratch / "foreign"
        subprocess.run(["git", "init", str(foreign)], check=True, capture_output=True, timeout=10)
        foreign_git = foreign / ".git"
        foreign_marker = foreign_git / "gonorth-agent-ready.lock"
        inherited = os.environ | {
            "GIT_DIR": str(foreign_git),
            "GIT_COMMON_DIR": str(foreign_git),
            "GIT_WORK_TREE": str(foreign),
            "GIT_INDEX_FILE": str(foreign_git / "index"),
        }
        script = (
            "import os, pathlib, sys\n"
            "correct, foreign = map(pathlib.Path, sys.argv[1:])\n"
            "if not correct.is_file() or foreign.exists():\n"
            "    sys.exit('guard resolved wrong repository')\n"
            "for name in ('GIT_DIR', 'GIT_COMMON_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):\n"
            "    if name in os.environ:\n"
            "        sys.exit(f'child inherited {name}')\n"
        )
        attempt = subprocess.run(self.guard(self.linked, "fixture-env", script, self.marker, foreign_marker),
                                 env=inherited, capture_output=True, text=True, timeout=10)
        self.assertEqual(attempt.returncode, 0, attempt.stderr)
        self.assertFalse(self.marker.exists())
        self.assertFalse(foreign_marker.exists())


if __name__ == "__main__":
    unittest.main()
