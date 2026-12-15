"""Evaluate GoNorth queue evidence and serialize a local queue transition."""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from uuid import uuid4


LOCK_NAME = "gonorth-agent-ready.lock"
RESOURCE_PATTERN = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
IDENTITY_PATTERN = re.compile(r"[a-zA-Z0-9_.-]+")
GIT_PATH_OVERRIDES = {"GIT_DIR", "GIT_COMMON_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"}


def positive_int(value):
    return type(value) is int and value > 0


def identity_token(value):
    return isinstance(value, str) and IDENTITY_PATTERN.fullmatch(value) is not None


def read_scope(value):
    if isinstance(value, dict):
        kind = value.get("kind")
        resources = value.get("resources", [])
        if isinstance(resources, list):
            if kind in ("exclusive", "parallel") and not resources:
                return kind, frozenset()
            if kind == "scoped" and resources and all(
                isinstance(resource, str)
                and RESOURCE_PATTERN.fullmatch(resource)
                and resource != "exclusive"
                for resource in resources
            ):
                return kind, frozenset(resources)
    return "unknown", frozenset()


def decide(payload):
    candidate = payload.get("candidate")
    active = payload.get("active")
    if not isinstance(candidate, dict) or not positive_int(candidate.get("issue")):
        raise ValueError("candidate.issue must be a positive integer")
    if not isinstance(active, list):
        raise ValueError("active must be the complete list of current holds")

    candidate_kind, candidate_resources = read_scope(candidate.get("scope"))
    if candidate_kind == "unknown":
        return {"action": "skip", "reason": "unresolved-candidate-scope", "blocking_issues": []}

    blockers = []
    for hold in active:
        if not isinstance(hold, dict):
            hold = {}
        issue = hold.get("issue")
        kind, resources = read_scope(hold.get("scope"))
        if not positive_int(issue):
            issue = None
        if (
            issue == candidate["issue"]
            or candidate_kind == "exclusive"
            or kind in ("unknown", "exclusive")
            or candidate_resources & resources
        ):
            if issue not in blockers:
                blockers.append(issue)
    if blockers:
        return {"action": "wait", "reason": "conflicting-active-hold", "blocking_issues": blockers}
    return {"action": "claim", "reason": "no-conflicting-hold", "blocking_issues": []}


def claim_identity(record):
    if (
        isinstance(record, dict)
        and positive_int(record.get("issue"))
        and positive_int(record.get("claim_comment_id"))
        and identity_token(record.get("session"))
        and identity_token(record.get("run"))
    ):
        return record["issue"], record["claim_comment_id"], record["session"], record["run"]
    return None


def recover(payload):
    claim = payload.get("claim")
    evidence = payload.get("evidence")
    reported = payload.get("reported")
    identity = claim_identity(claim)
    if identity is None:
        raise ValueError("claim must include a trusted issue, claim comment, session and run")
    if type(reported) is not bool:
        raise ValueError("reported must indicate whether the trusted notice already exists")

    marker = f"<!-- gonorth-queue-recovery:v1:{identity[0]}:{identity[1]} -->"
    current_scope = read_scope(claim.get("scope"))
    current_scope_comment = claim.get("scope_comment_id")
    action = "review"
    if claim_identity(evidence) != identity:
        reason = "evidence-identity-unconfirmed"
    elif evidence.get("owner") == "active" or evidence.get("overlap") == "active":
        action, reason = "keep", "activity-confirmed"
    elif (
        current_scope[0] == "unknown"
        or read_scope(evidence.get("scope")) != current_scope
        or not positive_int(current_scope_comment)
        or not positive_int(evidence.get("scope_comment_id"))
        or evidence["scope_comment_id"] != current_scope_comment
    ):
        reason = "evidence-scope-unconfirmed"
    elif (
        evidence.get("owner") == "terminal"
        and evidence.get("overlap") == "idle"
        and evidence.get("artifacts") == "reconciled"
        and evidence.get("canonical_writes") == "none"
        and evidence.get("write_audit") == "no-writes"
        and evidence.get("claim_state") == "consistent"
    ):
        action, reason = "release", "terminal-and-zero-writes-confirmed"
    else:
        reason = "incomplete-or-partial-work-evidence"
    return {
        "action": action,
        "reason": reason,
        "notice_marker": marker,
        "report": action == "review" and not reported,
    }


def guard(args):
    command = args.command
    if command and command[0] == "--":
        command = command[1:]
    if not command:
        raise ValueError("guard requires a trusted local command after --")
    if not args.repo.is_absolute():
        raise ValueError("guard requires an absolute --repo path")
    if not identity_token(args.session) or not identity_token(args.run):
        raise ValueError("session and run must be nonempty alphanumeric IDs with optional . _ -")

    queue_env = {key: value for key, value in os.environ.items() if key not in GIT_PATH_OVERRIDES}
    common_dir = subprocess.run(
        ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
        cwd=args.repo,
        env=queue_env,
        check=True,
        capture_output=True,
        encoding="utf-8",
    ).stdout.rstrip("\r\n")
    if not Path(common_dir).is_absolute():
        raise OSError("Git did not report an absolute common directory")
    path = Path(common_dir) / LOCK_NAME
    payload = json.dumps({
        "session": args.session,
        "run": args.run,
        "time": datetime.now(timezone.utc).isoformat(),
        "token": uuid4().hex,
    }).encode("utf-8")
    try:
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        print(f"Queue lock already exists: {path}", file=sys.stderr)
        return 75

    try:
        with os.fdopen(descriptor, "wb") as marker:
            marker.write(payload)
            marker.flush()
            os.fsync(marker.fileno())
        result = subprocess.run(command, cwd=args.repo, env=queue_env, shell=False)
        if result.returncode:
            print(f"Transition command exited {result.returncode}; queue lock retained: {path}", file=sys.stderr)
            return 1
        if path.read_bytes() != payload:
            print(f"Queue lock ownership could not be verified: {path}", file=sys.stderr)
            return 1
        path.unlink()
    except (OSError, KeyboardInterrupt) as error:
        print(f"Transition could not be verified; inspect queue lock {path}: {error}", file=sys.stderr)
        return 1
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for action in ("decide", "recover"):
        commands.add_parser(action).add_argument("input", type=Path)
    guard_parser = commands.add_parser("guard")
    guard_parser.add_argument("--repo", type=Path, required=True)
    guard_parser.add_argument("--session", required=True)
    guard_parser.add_argument("--run", required=True)
    guard_parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()

    try:
        if args.action == "guard":
            return guard(args)
        payload = json.loads(args.input.read_text(encoding="utf-8-sig"))
        if not isinstance(payload, dict):
            raise ValueError("input must be a JSON object")
        decision = decide(payload) if args.action == "decide" else recover(payload)
        print(json.dumps(decision))
    except (OSError, subprocess.CalledProcessError) as error:
        print(str(error), file=sys.stderr)
        return 1 if args.action == "guard" else 2
    except ValueError as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    sys.exit(main())
