"""A registered report is delivered locally exactly once."""
import hashlib
import json
import sqlite3
import unittest
from unittest.mock import patch

import approved_readme as queue


class ReportTest(unittest.TestCase):
    def test_report_has_no_publication(self):
        task = queue.Task(900, "report-only", hashlib.sha256(b"Count README lines").hexdigest(),
                          "Count README lines")
        replies = {
            "issues/900": {"state": "open", "body": "Count README lines", "assignees": [], "comments": 0},
            "issues/900/sub_issues": [], "issues/900/dependencies/blocked_by": [],
            "git/ref/heads/main": {"object": {"sha": queue.BASE}},
            f"contents/README.md?ref={queue.BASE}": {"type": "file", "encoding": "base64", "content": "YQpiCg=="},
        }
        with sqlite3.connect(":memory:") as db, patch.object(queue, "QUEUE", (task,)), patch.object(
            queue, "api", side_effect=replies.__getitem__
        ), patch.object(queue.subprocess, "check_output", return_value=b"[[]]") as timeline:
            result = queue.tick(db)["report"]
            self.assertEqual(result["lines"], 2)
            self.assertEqual(json.loads(db.execute("select result from text_reports where issue=900").fetchone()[0]), result)
            self.assertEqual(queue.tick(db), {"selected": None})
            timeline.assert_called_once()
            self.assertIn("repos/rynrn/gonorth/issues/900/timeline", timeline.call_args.args[0])
