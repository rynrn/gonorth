"""Read only GitHub queue preview. No mutation or executor entry point."""
import json
import subprocess

QUERY = """
query($cursor:String) {
  repository(owner:"rynrn",name:"gonorth") {
    nameWithOwner
    issues(first:50,after:$cursor,states:OPEN,labels:["agent-ready"],
           orderBy:{field:CREATED_AT,direction:ASC}) {
      pageInfo { hasNextPage endCursor }
      nodes {
        number state title body
        labels(first:10) { totalCount nodes { name } }
        assignees(first:1) { totalCount }
        blockedBy(first:1) { totalCount }
        subIssues(first:1) { totalCount }
        comments(first:1) { totalCount }
        timelineItems(first:1,itemTypes:[CROSS_REFERENCED_EVENT,CONNECTED_EVENT]) { totalCount }
        closedByPullRequestsReferences(first:1,includeClosedPrs:false) { totalCount }
      }
    }
  }
}
"""
TITLE = "GoNorth documentation pilot"
BODY = "Template: pilot-heading\nAcceptance: exact-pilot-heading"


def fetch(cursor):
    args = ["gh", "api", "--hostname", "github.com", "graphql", "-f", "query=" + QUERY]
    if cursor is not None:
        args.extend(["-f", "cursor=" + cursor])
    result = subprocess.run(args, capture_output=True, timeout=30, encoding="utf8")
    if result.returncode:
        raise RuntimeError("GitHub preview unavailable; no selection")
    return json.loads(result.stdout)


def reason(row):
    if row.get("state") != "OPEN":
        return "state"
    labels = row.get("labels") or {}
    nodes = labels.get("nodes") or []
    if (labels.get("totalCount") != 2 or len(nodes) != 2 or
        {n.get("name") for n in nodes if isinstance(n, dict)} != {"documentation", "agent-ready"}):
        return "unverified labels"
    for field in ("assignees", "blockedBy", "subIssues", "closedByPullRequestsReferences",
                  "timelineItems", "comments"):
        count = (row.get(field) or {}).get("totalCount")
        if type(count) is not int or count != 0:
            return field
    if row.get("title") != TITLE or row.get("body", "").strip().splitlines() != BODY.splitlines():
        return "unregistered task or acceptance"
    return "eligible"


def preview(read=fetch, decide=reason):
    cursor = None
    cursors = set()
    reasons = {}
    while True:
        payload = read(cursor)
        repo = (payload.get("data") or {}).get("repository") or {}
        if payload.get("errors") or repo.get("nameWithOwner") != "rynrn/gonorth":
            raise RuntimeError("incomplete GitHub response; no selection")
        page = repo.get("issues") or {}
        info = page.get("pageInfo") or {}
        if type(info.get("hasNextPage")) is not bool or not isinstance(page.get("nodes"), list):
            raise RuntimeError("incomplete GitHub page; no selection")
        for row in page["nodes"]:
            number = row.get("number") if isinstance(row, dict) else None
            if type(number) is not int or number <= 0 or number in reasons:
                raise RuntimeError("inconsistent GitHub snapshot; retry preview")
            reasons[number] = decide(row)
        if not info["hasNextPage"]:
            break
        cursor = info.get("endCursor")
        if not isinstance(cursor, str) or not cursor or cursor in cursors:
            raise RuntimeError("incomplete GitHub pagination; no selection")
        cursors.add(cursor)
    return {"source":"github", "selected":min((n for n in reasons if reasons[n]=="eligible"), default=None),
            "pages":len(cursors)+1, "decisions":reasons}

def session_reason(row):
    """Preselection only. Issue text cannot grant a session or delivery capability."""
    if row.get("state") != "OPEN":
        return "not open"
    labels = row.get("labels") or {}
    names = {item.get("name") for item in labels.get("nodes", [])}
    if len(names) != labels.get("totalCount") or "agent-ready" not in names:
        return "incomplete labels or missing agent-ready"
    if names - {"agent-ready", "documentation", "enhancement", "bug", "good first issue"}:
        return "unverified label or deferred task"
    for key in ("assignees", "blockedBy", "subIssues", "closedByPullRequestsReferences", "timelineItems"):
        count = (row.get(key) or {}).get("totalCount")
        if type(count) is not int or count != 0:
            return key
    body = row.get("body") or ""
    if not any(line.strip().startswith("- [ ] ") for line in body.splitlines()):
        return "missing explicit acceptance checklist"
    return "eligible"
