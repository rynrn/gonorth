import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import queue_cli as cli


class HourlyReports(unittest.TestCase):
    def test_registered_tick_dedup_and_uncertain_owner(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(cli, "ROOT", Path(tmp)):
            root = Path(tmp)
            tasks = [dict(issue=n, kind=kind, public_brief="Operator supplied facts.")
                     for n, kind in [(110, "test-analysis"), (113, "research")]]
            (root / "sessions.json").write_text(json.dumps(tasks))
            def metadata(args, timeout):
                self.assertEqual(args[-1], "number,state")
                return json.dumps(dict(number=int(args[3]), state="OPEN"))
            def report(destination, briefs, kind, session_timeout):
                self.assertEqual(session_timeout, 14400)
                number, brief = next(iter(briefs.items()))
                self.assertEqual(brief, "Operator supplied facts.")
                (destination / f"session-report-{number}.json").write_text("{}")
                return [{"session": str(number)}]
            with patch.object(cli.subprocess, "check_output", side_effect=metadata), patch(
                "session_verification.run_reports", side_effect=report
            ) as launch, patch("sys.argv", ["queue", "start", "--sessions", "--iterations", "1"]):
                cli.main()
                cli.main()
                cli.main()
                self.assertEqual(launch.call_count, 2)
                (root / "session-report-113.json").unlink()
                launch.side_effect = RuntimeError("worker outcome uncertain")
                cli.main()
                cli.main()
                self.assertEqual(launch.call_count, 3)
                db = cli.getdb()
                self.assertTrue(db.execute("select 1 from owners where role='writer'").fetchone())
                self.assertIn("uncertain", db.execute("select result from session_poll").fetchone()[0])
                db.close()

    def test_once_expected_issue(self):
        args = ["queue", "once", "--sessions", "--expect-issue", "113"]
        with tempfile.TemporaryDirectory() as tmp, patch.object(cli, "ROOT", Path(tmp)), patch(
            "sys.argv", args
        ), patch.object(cli.subprocess, "check_output") as lookup, patch(
            "session_verification.run_reports"
        ) as launch:
            root = Path(tmp)
            rows = [dict(issue=n, kind="research", public_brief="Local brief") for n in (110, 113)]
            (root / "sessions.json").write_text(json.dumps(rows))
            lookup.return_value = '{"number":110,"state":"OPEN"}'
            cli.main()
            launch.assert_not_called()
            (root / "session-report-110.json").write_text("{}")
            metadata = dict(number=113, state="OPEN")
            lookup.side_effect = [
                json.dumps(metadata), json.dumps(dict(metadata, labels=[])),
                json.dumps(metadata), json.dumps(dict(metadata, labels=[{"name": "agent-ready"}])),
            ]
            cli.main()
            launch.assert_not_called()
            launch.return_value = [{"session": "test"}]
            cli.main()
            launch.assert_called_once_with(root, {113: "Local brief"}, "research", 14400)
            self.assertEqual(lookup.call_args.args[0][-1], "number,state,labels")
            (root / "session-report-113.json").write_text("{}")
            cli.main()
            self.assertEqual(launch.call_count, 1)

    def test_hourly_anchor_after_75_minute_task(self):
        now = 0.0
        starts = []

        def advance(seconds):
            nonlocal now
            now += seconds

        def worker(db, timeout):
            self.assertEqual(timeout, 7200)
            starts.append(now)
            if len(starts) == 1:
                advance(75 * 60)

        with tempfile.TemporaryDirectory() as tmp, patch.object(cli, "ROOT", Path(tmp)), patch.object(
            cli, "session_tick", side_effect=worker
        ), patch.object(cli.time, "monotonic", side_effect=lambda: now), patch.object(
            cli.time, "sleep", side_effect=advance
        ), patch.object(cli, "emit") as emitted, patch("sys.argv", [
            "queue", "start", "--sessions", "--iterations", "2", "--session-timeout", "7200"
        ]):
            cli.main()
        self.assertEqual(starts, [0, 7200])
        emitted.assert_called_once_with(state="skipped", reason="poll still in progress",
                                        skipped_ticks=1, first_skipped_offset=3600, next_tick_offset=7200)

    def test_session_stop_drains_current_poll(self):
        events = []
        def worker(db, timeout):
            events.append("started")
            with patch("sys.argv", ["queue", "stop"]):
                cli.main()
            self.assertEqual(db.execute("select stopped from owners where role='loop'").fetchone(), (1,))
            events.append("finished")

        with tempfile.TemporaryDirectory() as tmp, patch.object(cli, "ROOT", Path(tmp)), patch.object(
            cli, "session_tick", side_effect=worker
        ), patch("sys.argv", ["queue", "start", "--sessions", "--iterations", "2"]):
            cli.main()
            self.assertEqual(events, ["started", "finished"])
            db = cli.getdb()
            self.assertEqual(db.execute("select count(*) from owners").fetchone(), (0,))
            db.close()
