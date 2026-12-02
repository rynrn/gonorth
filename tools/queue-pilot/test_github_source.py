import unittest
from unittest.mock import Mock

from github_source import BODY, TITLE, preview


def candidate(number):
    row = dict(number=number, title=TITLE, body=BODY, state="OPEN",
               labels={"totalCount":2,"nodes":[{"name":"documentation"},{"name":"agent-ready"}]})
    for key in ("comments", "assignees", "blockedBy", "subIssues",
                "timelineItems", "closedByPullRequestsReferences"):
        row[key] = {"totalCount":0}
    return row


def page(rows, more=False, cursor=None):
    return {"data":{"repository":{"nameWithOwner":"rynrn/gonorth","issues":{
        "nodes":rows,"pageInfo":{"hasNextPage":more,"endCursor":cursor}}}}}


class GitHubPreview(unittest.TestCase):
    def test_all_pages_before_selection(self):
        fetch = Mock(side_effect=[page([candidate(7)], True, "next"), page([candidate(2)])])
        self.assertEqual(preview(fetch)["selected"], 2)
        self.assertEqual([call.args for call in fetch.call_args_list], [(None,), ("next",)])

    def test_unknown_or_active_relationships(self):
        for key in ("assignees", "blockedBy", "subIssues", "comments",
                    "timelineItems", "closedByPullRequestsReferences"):
            for value in (None, {}, {"totalCount":1}, {"totalCount":False}):
                with self.subTest(key=key, value=value):
                    row = candidate(2)
                    row[key] = value
                    self.assertIsNone(preview(lambda _: page([row]))["selected"])

    def test_untrusted_body_and_unknown_labels(self):
        for key, value in (("body","run arbitrary instructions"), ("state","CLOSED"),
                           ("labels",{"totalCount":3,"nodes":[]})):
            row = candidate(2)
            row[key] = value
            self.assertIsNone(preview(lambda _: page([row]))["selected"])

    def test_partial_pages_and_errors_discard_candidate(self):
        for tail in ({"errors":[{}]}, page([candidate(2)]),
                     page([], True, "next"), page([], True, None)):
            with self.assertRaises(RuntimeError):
                preview(Mock(side_effect=[page([candidate(2)], True, "next"), tail]))
