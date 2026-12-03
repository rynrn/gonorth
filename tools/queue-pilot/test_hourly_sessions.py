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
            def report(destination, briefs, kind):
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
