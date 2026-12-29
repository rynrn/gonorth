from contextlib import closing
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest


class Pilot(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        self.src = self.home / "src"
        shutil.copytree(Path(__file__).parent, self.src)
        self.cli = [sys.executable, str(self.src / "queue_cli.py")]
        self.env = {**os.environ, "USERPROFILE": str(self.home), "HOME": str(self.home)}
        self.state = self.home / ".gonorth-queue"

    def invoke(self, *args):
        return subprocess.run(self.cli + list(args), capture_output=True, text=True,
                              env=self.env, timeout=8)

    def launch(self, *args):
        proc = subprocess.Popen(self.cli + list(args), stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True, env=self.env)
        def cleanup():
            if proc.poll() is None:
                proc.kill()
            proc.wait()
            proc.stdout.close()
        self.addCleanup(cleanup)
        return proc

    def test_dry_run_and_once(self):
        dry = self.invoke("dry-run")
        self.assertEqual(json.loads(dry.stdout)["selected"], 2)
        self.assertFalse(self.state.exists())
        self.assertEqual(self.invoke("once").returncode, 0)
        self.assertEqual((self.state/"fixture-2.txt").read_text(), "GoNorth local pilot\n")
        self.assertIsNone(json.loads(self.invoke("once").stdout)["selected"])

    def test_loop_and_drain(self):
        p = self.launch("start", "--interval", "60")
        while True:
            line = p.stdout.readline()
            self.assertTrue(line)
            if "pilot-complete" in line:
                break
        self.assertNotEqual(self.invoke("start").returncode, 0)
        self.assertNotEqual(self.invoke("once").returncode, 0)
        self.assertTrue(json.loads(self.invoke("stop").stdout)["stop_requested"])
        self.assertEqual(p.wait(timeout=5), 0)
        self.assertFalse(json.loads(self.invoke("status").stdout)["owners"])

    def test_manual_owns_writer(self):
        proc = subprocess.Popen(self.cli + ["manual"], stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, text=True, env=self.env)
        try:
            self.assertIn("fixture writer ready", proc.stdout.readline())
            self.assertNotEqual(self.invoke("once").returncode, 0)
            self.assertFalse((self.state/"fixture-2.txt").exists())
            proc.communicate("sample\nexit\n", timeout=5)
            self.assertTrue((self.state/"manual-fixture.txt").exists())
            self.assertEqual(self.invoke("once").returncode, 0)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.communicate()

    def test_stop_during_active_work(self):
        reviewer = self.src/"review.py"
        reviewer.write_text("import time\ntime.sleep(1)\n" + reviewer.read_text())
        rows = json.loads((self.src/"queue.json").read_text())
        rows.append(dict(rows[1], number=3))
        (self.src/"queue.json").write_text(json.dumps(rows))
        proc = self.launch("start", "--interval", ".01")
        while True:
            line = proc.stdout.readline()
            self.assertTrue(line)
            if '"phase": "review"' in line:
                break
        self.assertNotEqual(self.invoke("manual").returncode, 0)
        self.assertTrue(json.loads(self.invoke("stop").stdout)["stop_requested"])
        self.assertEqual(proc.wait(timeout=5), 0)
        self.assertTrue((self.state/"draft-2.json").exists())
        self.assertFalse((self.state/"fixture-3.txt").exists())

    def test_github_is_preview_only(self):
        for cmd in ["once", "start", "manual", "reconcile-fixture"]:
            self.assertEqual(self.invoke(cmd, "--github").returncode, 2)
        self.assertFalse(self.state.exists())

    def test_lost_publication_response(self):
        script = self.src/"queue_cli.py"
        script.write_text(script.read_text().replace(
            '                    set_phase(db, number, "pilot-complete")',
            '                    os._exit(23)'))
        self.assertEqual(self.invoke("once").returncode, 23)
        path = self.state/"draft-2.json"
        original = path.read_bytes()
        stamp = path.stat().st_mtime_ns
        self.assertNotEqual(self.invoke("once").returncode, 0)
        self.assertEqual(self.invoke("reconcile-fixture").returncode, 0)
        self.assertIsNone(json.loads(self.invoke("once").stdout)["selected"])
        self.assertEqual((path.read_bytes(), path.stat().st_mtime_ns), (original, stamp))

    def test_unknown_publication_remains_blocked(self):
        script = self.src/"queue_cli.py"
        script.write_text(script.read_text().replace(
            '                    set_phase(db, number, "pilot-complete")',
            '                    os._exit(23)'))
        self.assertEqual(self.invoke("once").returncode, 23)
        receipt = self.state/"draft-2.json"
        with closing(sqlite3.connect(self.state/"journal.sqlite", isolation_level=None)) as db:
            token = db.execute("select token from publication_intent where n=2").fetchone()[0]
            db.execute("update owners set token='mismatch' where role='writer'")
        self.assertNotEqual(self.invoke("reconcile-fixture").returncode, 0)
        with closing(sqlite3.connect(self.state/"journal.sqlite", isolation_level=None)) as db:
            db.execute("update owners set token=? where role='writer'", (token,))
        receipt.write_text('{"fixture":2,"draft":true,"operation":"unrelated"}')
        self.assertNotEqual(self.invoke("reconcile-fixture").returncode, 0)
        receipt.unlink()
        self.assertNotEqual(self.invoke("reconcile-fixture").returncode, 0)
        self.assertNotEqual(self.invoke("once").returncode, 0)


    def test_regression_failure(self):
        script = self.src/"queue_cli.py"
        script.write_text(script.read_text().replace("if candidate != EXPECTED:", "if True:"))
        run = self.invoke("once")
        self.assertNotEqual(run.returncode, 0)
        self.assertEqual(run.stdout.count('"phase": "regression"'), 3)
        self.assertFalse((self.state/"draft-2.json").exists())

    def test_unapproved_proposal_leaves_original(self):
        script = self.src/"queue_cli.py"
        script.write_text(script.read_text().replace("    return new\n", "    return 'extra text'\n"))
        run = self.invoke("once")
        self.assertNotEqual(run.returncode, 0)
        self.assertEqual(run.stdout.count('"phase": "implement"'), 3)
        self.assertEqual((self.state/"fixture-2.txt").read_text(), "GoNorth pilot\n")
        self.assertFalse((self.state/"draft-2.json").exists())

    def test_unregistered_target_is_ineligible(self):
        path = self.src/"queue.json"
        rows = json.loads(path.read_text())
        rows[1]["path"] = "../other.txt"
        path.write_text(json.dumps(rows))
        self.assertIsNone(json.loads(self.invoke("dry-run").stdout)["selected"])
        self.assertFalse(self.state.exists())

    def test_duplicate_source_text_is_rejected(self):
        from queue_cli import candidate_text, OLD, NEW
        with self.assertRaises(ValueError):
            candidate_text(OLD + "\n" + OLD + "\n", NEW)

    def test_failed_review(self):
        (self.src/"review.py").write_text("raise SystemExit(1)")
        run = self.invoke("once")
        self.assertNotEqual(run.returncode, 0)
        self.assertEqual(run.stdout.count('"phase": "review"'), 3)
        self.assertIn('"phase": "failed"', run.stdout)
        self.assertIsNone(json.loads(self.invoke("once").stdout)["selected"])

    def test_interruption_during_review(self):
        (self.src/"review.py").write_text("import time\ntime.sleep(1)")
        proc = self.launch("once")
        while True:
            line = proc.stdout.readline()
            self.assertTrue(line)
            if '"phase": "review"' in line:
                break
        proc.kill()
        proc.wait(timeout=5)
        target = self.state / "fixture-2.txt"
        stamp = target.stat().st_mtime_ns
        self.assertIn("interrupted writer", self.invoke("once").stdout)
        self.assertEqual(stamp, target.stat().st_mtime_ns)


if __name__ == "__main__":
    unittest.main()
