"""Manually operated GoNorth fixture pilot. Python 3.11+."""
import argparse
import difflib
import json
import math
import os
import signal
import sqlite3
import subprocess
import sys
import time
import uuid
from contextlib import contextmanager
from pathlib import Path

ROOT = Path.home() / ".gonorth-queue"
SAMPLE = Path(__file__).with_name("queue.json")
EXPECTED = "GoNorth local pilot\n"


OLD = "GoNorth pilot"
NEW = "GoNorth local pilot"
PUBLIC_SAMPLE = OLD + "\n"


def fixture_proposal(old, new, public_text):
    """Simulated text-only model response; the caller owns all I/O."""
    if public_text.count(old) != 1:
        return None
    return new


def candidate_text(public_text, proposal):
    if public_text != PUBLIC_SAMPLE or public_text.count(OLD) != 1 or proposal != NEW:
        raise ValueError("text differs from locally registered replacement")
    return public_text.replace(OLD, NEW, 1)


def emit(**fields):
    print(json.dumps(fields, ensure_ascii=True), flush=True)


@contextmanager
def lock(name):
    # SQLite releases OS locks on process death. The journal below survives it.
    db = sqlite3.connect(ROOT / (name + ".lock"), timeout=0)
    try:
        db.execute("begin exclusive")
    except sqlite3.OperationalError:
        db.close()
        raise RuntimeError(name + " unavailable; inspect status") from None
    try:
        yield
    finally:
        db.close()


def select(path, seen):
    rows = json.loads(path.read_text(encoding="utf-8-sig"))
    ids = [r["number"] for r in rows]
    if any(type(n) is not int or n <= 0 for n in ids) or len(ids) != len(set(ids)):
        raise ValueError("invalid or duplicate fixture number")
    for r in sorted(rows, key=lambda item: item["number"]):
        if (set(r) == {"number", "state", "labels", "template", "acceptance", "dependencies", "open_pr", "assigned"}
            and r["number"] not in seen and r.get("state") == "open"
            and set(r.get("labels", [])) == {"agent-ready", "documentation"}
            and r.get("template") == "pilot-heading"
            and r.get("acceptance") == "exact-pilot-heading"
            and r.get("dependencies") == [] and r.get("open_pr") is False
            and r.get("assigned") is False):
            return r["number"]


def getdb():
    db = sqlite3.connect(ROOT / "journal.sqlite", isolation_level=None)
    db.execute("create table if not exists jobs(n integer primary key, phase text)")
    db.execute("create table if not exists owners(role text primary key, token text, pid integer, stopped integer)")
    db.execute("create table if not exists publication_intent(n integer primary key, token text not null unique)")
    return db


def set_phase(db, number, phase):
    db.execute("update jobs set phase=? where n=?", (phase, number))
    emit(issue=number, phase=phase)


def inspect(db):
    return dict(jobs=db.execute("select * from jobs order by n").fetchall(),
                owners=db.execute("select role,pid,stopped from owners").fetchall())


def run_job(db, path, manual=False):
    with lock("writer"):
        # An interrupted manual session might still have active external writers.
        if db.execute("select 1 from owners where role='writer'").fetchone():
            raise RuntimeError("interrupted writer; reconcile before further writes")
        if db.execute("select 1 from jobs where phase not in ('pilot-complete','failed')").fetchone():
            raise RuntimeError("unfinished work; reconcile before further writes")
        number = None if manual else select(path, dict(db.execute("select * from jobs")))
        if number is None and not manual:
            emit(selected=None)
            return
        token = uuid.uuid4().hex
        db.execute("insert into owners values('writer',?,?,0)", (token, os.getpid()))
        if manual:
            emit(manual="fixture writer ready; enter sample to write or exit to finish")
            for line in sys.stdin:
                action = line.strip()
                if action == "exit":
                    break
                if action == "sample":
                    (ROOT / "manual-fixture.txt").write_text(EXPECTED, encoding="utf8")
                    emit(manual="sample written")
                else:
                    emit(manual="unknown fixture action")
        else:
            db.execute("insert into jobs values(?, 'plan')", (number,))
            emit(mode="synthetic", plan="Replace one registered heading and review its diff")
            target = ROOT / f"fixture-{number}.txt"
            set_phase(db, number, "baseline")
            if target.exists():
                raise RuntimeError("unexpected existing fixture")
            # The wrapper creates and holds the synthetic document. Neither role
            # receives its path. Exclusive creation rejects pre-existing links.
            if target.resolve().parent != ROOT.resolve():
                raise RuntimeError("fixture target outside pilot directory")
            with target.open("x+", encoding="utf8", newline="") as document:
                document.write(PUBLIC_SAMPLE)
                document.flush()
                for attempt in range(1, 4):
                    document.seek(0)
                    original = document.read()
                    if original != PUBLIC_SAMPLE:
                        raise RuntimeError("fixture baseline changed")
                    set_phase(db, number, "implement")
                    proposal = fixture_proposal(OLD, NEW, original)
                    try:
                        candidate = candidate_text(original, proposal)
                    except ValueError:
                        continue
                    set_phase(db, number, "regression")
                    if candidate != EXPECTED:
                        continue
                    diff = "".join(difflib.unified_diff(
                        original.splitlines(True), candidate.splitlines(True),
                        fromfile="before", tofile="after"))
                    set_phase(db, number, "review")
                    review = subprocess.run(
                        [sys.executable, "-I", "-S", str(Path(__file__).with_name("review.py").resolve())],
                        input=diff, text=True, env={k:os.environ[k] for k in ("SystemRoot",) if k in os.environ},
                        cwd=ROOT, timeout=15, check=False)
                    if review.returncode:
                        continue
                    document.seek(0)
                    if document.read() != original:
                        raise RuntimeError("fixture changed during review")
                    document.seek(0)
                    document.write(candidate)
                    document.truncate()
                    document.flush()
                    os.fsync(document.fileno())
                    document.seek(0)
                    if document.read() != EXPECTED:
                        raise RuntimeError("written fixture differs from reviewed text")
                    db.execute("insert into publication_intent values(?,?)", (number,token))
                    set_phase(db, number, "record-fixture-pr")
                    with (ROOT / f"draft-{number}.json").open("x", encoding="utf8") as receipt:
                        json.dump({"fixture":number,"draft":True,"operation":token}, receipt)
                    set_phase(db, number, "pilot-complete")
                    break
                else:
                    set_phase(db, number, "failed")
                    db.execute("delete from owners where role='writer'")
                    raise RuntimeError("verification failed after three attempts")
        db.execute("delete from owners where role='writer'")


def reconcile_fixture(db):
    rows = db.execute("select n,phase from jobs where phase not in ('pilot-complete','failed')").fetchall()
    owner = db.execute("select token from owners where role='writer'").fetchone()
    if not owner or len(rows) != 1 or rows[0][1] != "record-fixture-pr":
        raise RuntimeError("no uniquely identifiable pending fixture publication")
    number = rows[0][0]
    intent = db.execute("select token from publication_intent where n=?", (number,)).fetchone()
    if intent != owner:
        raise RuntimeError("fixture owner does not match publication intent")
    receipt = ROOT / f"draft-{number}.json"
    target = ROOT / f"fixture-{number}.txt"
    if (json.loads(receipt.read_text(encoding="utf8")) !=
        {"fixture":number,"draft":True,"operation":owner[0]} or
        target.read_text(encoding="utf8") != EXPECTED):
        raise RuntimeError("fixture evidence mismatch; reconcile offline")
    db.execute("begin immediate")
    changed = db.execute("update jobs set phase='pilot-complete' where n=? and phase='record-fixture-pr'", (number,))
    released = db.execute("delete from owners where role='writer' and token=?", owner)
    if changed.rowcount != 1 or released.rowcount != 1:
        db.rollback()
        raise RuntimeError("fixture state changed; reconcile offline")
    db.commit()
    emit(reconciled=number)


def session_tasks():
    path = ROOT / "sessions.json"
    if not path.exists():
        return {}
    if path.stat().st_size > 65536:
        raise ValueError("sessions.json exceeds 64 KiB")
    rows = json.loads(path.read_text("utf-8-sig"))
    if not isinstance(rows, list) or len(rows) > 100:
        raise ValueError("invalid session registry")
    tasks = {}
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"issue", "kind", "public_brief"}:
            raise ValueError("invalid session fields")
        n = row["issue"]
        if (type(n) is not int or not 0 < n < 2**31 or n in tasks
                or row["kind"] not in ("research", "test-analysis")
                or not isinstance(row["public_brief"], str) or not 1 <= len(row["public_brief"].strip()) <= 4000):
            raise ValueError("invalid registered report task")
        tasks[n] = row
    return tasks


def session_decision(state, tasks):
    if any(role == "writer" for role, *_ in state["owners"]) or any(
        phase not in ("pilot-complete", "failed") for _, phase in state["jobs"]
    ):
        return {"selected": None, "state": "active or uncertain; reconcile before retry"}
    skipped = {}
    for number in sorted(tasks):
        if (ROOT / f"session-report-{number}.json").exists():
            skipped[number] = "existing report"
            continue
        metadata = subprocess.check_output(["gh", "issue", "view", str(number), "-R", "rynrn/gonorth",
                                            "--json", "number,state"], timeout=30)
        if json.loads(metadata) == {"number": number, "state": "OPEN"}:
            return {"selected": number, "state": "ready", "skipped": skipped}
        skipped[number] = "issue not open"
    return {"selected": None, "state": "waiting", "skipped": skipped}


def expected_session(state, tasks, number):
    if number not in tasks:
        return {"selected": None, "state": "expected issue not registered"}
    decision = session_decision(state, tasks)
    if decision["selected"] is None:
        return decision
    if decision["selected"] != number:
        return {"selected": None, "state": "expected issue differs from queue candidate"}
    raw = subprocess.check_output(["gh", "issue", "view", str(number), "-R", "rynrn/gonorth",
                                   "--json", "number,state,labels"], timeout=30)
    issue = json.loads(raw)
    if (issue["number"] != number or issue["state"] != "OPEN"
            or not any(label["name"] == "agent-ready" for label in issue["labels"])):
        return {"selected": None, "state": "expected issue no longer open and agent-ready"}
    return decision


def session_tick(db, session_timeout, expect_issue=None):
    from session_verification import run_reports
    with lock("writer"):
        tasks = session_tasks()
        state = inspect(db)
        decision = (session_decision(state, tasks) if expect_issue is None
                    else expected_session(state, tasks, expect_issue))
        db.execute("create table if not exists session_poll(id integer primary key, observed real, result text)")
        number = decision["selected"]
        if number is not None:
            token = uuid.uuid4().hex
            db.execute("begin immediate")
            db.execute("insert into owners values('writer',?,?,0)", (token, os.getpid()))
            pending = dict(selected=number, state="worker active or outcome uncertain")
            db.execute("insert or replace into session_poll values(1,?,?)", (time.time(), json.dumps(pending)))
            db.commit()
            task = tasks[number]
            records = run_reports(ROOT, {number: task["public_brief"]}, task["kind"], session_timeout)
            decision.update(state="reported", session=records[0]["session"], report=str(ROOT / f"session-report-{number}.json"))
            db.execute("begin immediate")
            db.execute("delete from owners where role='writer' and token=?", (token,))
        if decision["state"] != "active or uncertain; reconcile before retry":
            db.execute("insert or replace into session_poll values(1,?,?)", (time.time(), json.dumps(decision)))
            db.commit()
        emit(**decision)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices="dry-run once start start-text watch status stop manual reconcile-fixture approved-115 verify-readonly-sessions".split())
    parser.add_argument("--sessions", action="store_true", help="inspect or supervise the GitHub session queue")
    parser.add_argument("--expect-issue", type=int, metavar="N")
    parser.add_argument("--fixture", type=Path, default=SAMPLE)
    parser.add_argument("--github", action="store_true", help="read-only GitHub preview")
    parser.add_argument("--interval", type=float)
    parser.add_argument("--iterations", type=int, choices=range(1, 4))
    from session_verification import SESSION_TIMEOUT_SECONDS
    parser.add_argument("--session-timeout", type=int, default=SESSION_TIMEOUT_SECONDS,
                        help="Codex execution timeout in seconds (default: 14400)")
    args = parser.parse_args()
    if args.expect_issue is not None and (
        args.command != "once" or not args.sessions or not 0 < args.expect_issue < 2**31
    ):
        parser.error("--expect-issue requires once --sessions and a positive issue number below 2^31")
    if args.session_timeout <= 0:
        parser.error("--session-timeout must be positive")
    if args.interval is None:
        args.interval = 300 if args.command == "watch" else 3600
    if args.sessions and (args.github or args.command not in ("start", "once", "dry-run")):
        parser.error("--sessions requires start, once or dry-run")
    if args.github:
        if args.command != "dry-run":
            parser.error("--github only supports dry-run")
        sys.dont_write_bytecode = True
        from github_source import preview
        emit(**preview())
        return
    if not math.isfinite(args.interval) or args.interval <= 0:
        parser.error("interval must be finite and positive")
    if args.command in ("dry-run", "status"):
        journal = ROOT / "journal.sqlite"
        state = {"jobs": [], "owners": []}
        if journal.exists():
            with sqlite3.connect(journal.as_uri()+"?mode=ro", uri=True) as db:
                state = inspect(db)
                if db.execute("select 1 from sqlite_master where name='session_poll'").fetchone():
                    row = db.execute("select observed,result from session_poll where id=1").fetchone()
                    if row:
                        state["last_session_poll"] = {"time": row[0], **json.loads(row[1])}
        if args.sessions:
            emit(**session_decision(state, session_tasks()))
        elif args.command == "status":
            emit(**state)
        else:
            emit(selected=select(args.fixture, dict(state["jobs"])), rule="lowest eligible fixture number")
        return
    ROOT.mkdir(mode=0o700, exist_ok=True)
    db = getdb()
    if args.command == "verify-readonly-sessions":
        from session_verification import verify
        with lock("loop"), lock("writer"):
            state = inspect(db)
            if state["owners"] or any(phase not in ("failed", "pilot-complete") for _, phase in state["jobs"]):
                raise RuntimeError("active or unresolved work")
            verify(ROOT)
        return
    if args.command == "approved-115":
        from approved_readme import run
        with lock("loop"), lock("writer"):
            if db.execute("select 1 from owners where role='writer'").fetchone() or db.execute(
                "select 1 from jobs where phase not in ('pilot-complete','failed')"
            ).fetchone():
                raise RuntimeError("unfinished work; reconcile before publication")
            emit(issue=115, draft=run())
        return
    if args.command == "reconcile-fixture":
        with lock("loop"), lock("writer"):
            reconcile_fixture(db)
        return
    if args.command == "stop":
        result = db.execute("update owners set stopped=1 where role='loop'")
        emit(stop_requested=bool(result.rowcount))
        db.close()
        return
    if args.command == "once":
        try:
            with lock("loop"):
                if args.sessions:
                    session_tick(db, args.session_timeout, args.expect_issue)
                else:
                    run_job(db, args.fixture)
        finally:
            db.close()
        return
    if args.command == "manual":
        run_job(db, args.fixture, True)
        return
    with lock("loop"):
        token = uuid.uuid4().hex
        db.execute("insert or replace into owners values('loop',?,?,0)", (token, os.getpid()))
        stopping = False
        def stop(*_):
            nonlocal stopping
            stopping = True
        signal.signal(signal.SIGINT, stop)
        signal.signal(signal.SIGTERM, stop)
        def stopped():
            return stopping or db.execute("select stopped from owners where token=?", (token,)).fetchone()[0]
        try:
            remaining = args.iterations if args.sessions else (args.iterations or 1)
            anchor = time.monotonic()
            slot = 0
            while not stopped():
                if args.sessions:
                    try:
                        session_tick(db, args.session_timeout)
                    except (OSError, ValueError, RuntimeError, sqlite3.Error, subprocess.SubprocessError) as exc:
                        emit(deferred=str(exc))
                    next_slot = max(slot + 1, math.floor((time.monotonic() - anchor) / args.interval) + 1)
                    if next_slot > slot + 1:
                        emit(state="skipped", reason="poll still in progress", skipped_ticks=next_slot-slot-1,
                             first_skipped_offset=(slot+1)*args.interval, next_tick_offset=next_slot*args.interval)
                    slot = next_slot
                elif args.command == "watch":
                    from operator_queue import poll
                    try:
                        with lock("writer"):
                            if db.execute("select 1 from owners where role='writer'").fetchone() or db.execute(
                                "select 1 from jobs where phase not in ('pilot-complete','failed')"
                            ).fetchone():
                                raise RuntimeError("unfinished work; inspect status")
                            poll(ROOT, emit, stopped)
                    except (OSError, ValueError, RuntimeError, sqlite3.Error) as exc:
                        emit(blocked=str(exc))
                elif args.command == "start-text":
                    from approved_readme import tick
                    with lock("writer"):
                        if db.execute("select 1 from owners where role='writer'").fetchone() or db.execute(
                            "select 1 from jobs where phase not in ('pilot-complete','failed')"
                        ).fetchone():
                            raise RuntimeError("unfinished work; reconcile before publication")
                        emit(**tick(db))
                    remaining -= 1
                    if not remaining:
                        break
                else:
                    try:
                        run_job(db, args.fixture)
                    except (OSError, ValueError, RuntimeError, sqlite3.Error) as exc:
                        emit(deferred=type(exc).__name__, detail=str(exc) if isinstance(exc, RuntimeError) else "input or infrastructure unavailable")
                if args.sessions and remaining is not None:
                    remaining -= 1
                    if not remaining:
                        break
                until = anchor + slot * args.interval if args.sessions else time.monotonic() + args.interval
                while not stopped() and time.monotonic() < until:
                    time.sleep(min(.2, max(0, until-time.monotonic())))
        finally:
            db.execute("delete from owners where token=?", (token,))
            db.close()


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, OSError, ValueError, sqlite3.Error, subprocess.SubprocessError) as error:
        emit(error=str(error) if isinstance(error, RuntimeError) else type(error).__name__)
        sys.exit(1)
