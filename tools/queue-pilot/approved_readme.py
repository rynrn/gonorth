"""One approved README edit on one pinned base, invoked only by explicit command."""
import base64
import hashlib
import json
import subprocess
from dataclasses import dataclass

REPO = "rynrn/gonorth"
ISSUE = 115
BASE = "ca75b43438590b9ffe6562fc0749f4742a25e9cd"
BRANCH = "demo-115-readme-introduction"
BODY_HASH = "e7c40b1231faf62926967893d4357f99b55bf9c88a131e5cea863d77e9133aaf"
OLD = "אתר תיירות בעברית לצפון ישראל, מבוסס WordPress ו־GeoDirectory."
NEW = "GoNorth הוא אתר בעברית למציאת מקומות, אטרקציות ומסלולי טיול בצפון ישראל, המבוסס על WordPress ו־GeoDirectory."


@dataclass(frozen=True)
class Task:
    number: int
    kind: str
    digest: str
    title: str
    branch: str = ""
    old: str = ""
    new: str = ""


LEGACY = Task(ISSUE, "repo-change", BODY_HASH, "Clarify the GoNorth README introduction", BRANCH, OLD, NEW)
QUEUE = (Task(117, "repo-change", "f6c918490e668ff0963bcc96e6f5b5acf337d894598374909dc9e8b37c536a23", "Identify the place-facts guide in the README",
              "queue-117-readme-guide", "[`place-facts/`](place-facts/README.md)",
              "[`place-facts/README.md`](place-facts/README.md)"),)


def api(path, payload=None):
    args = ["gh", "api", "--hostname", "github.com", f"repos/{REPO}/{path}"]
    data = None
    if payload is not None:
        args.extend(["--method", "POST", "--input", "-"])
        data = json.dumps(payload).encode()
    return json.loads(subprocess.check_output(args, input=data, timeout=60))


def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def readme(ref):
    entry = api(f"contents/README.md?ref={ref}")
    require(entry["type"] == "file" and entry["encoding"] == "base64", "unexpected README format")
    return base64.b64decode(entry["content"]).decode("utf-8")


def verify_commit(head, expected):
    change = api(f"commits/{head}")
    require([p["sha"] for p in change["parents"]] == [BASE], "unexpected commit parent")
    require([(f["filename"], f["status"], f["additions"], f["deletions"]) for f in change["files"]]
            == [("README.md", "modified", 1, 1)], "unexpected diff")
    require(readme(head) == expected, "unexpected README contents")


def run(task=LEGACY):
    issue = api(f"issues/{task.number}")
    digest = hashlib.sha256(issue["body"].replace("\r\n", "\n").encode()).hexdigest()
    require(issue["state"] == "open" and not issue["assignees"] and digest == task.digest,
            "issue differs from approved task")
    require(api("git/ref/heads/main")["object"]["sha"] == BASE, "main differs from approved base")
    original = readme(BASE)
    require(original.count(task.old) == 1 and task.new not in original,
            "approved line differs")
    expected = original.replace(task.old, task.new, 1)
    pulls = api(f"pulls?state=all&head=rynrn:{task.branch}")
    refs = api(f"git/matching-refs/heads/{task.branch}")
    if refs:
        require(len(refs) == 1 and refs[0]["ref"] == f"refs/heads/{task.branch}", "unexpected branch")
        head = refs[0]["object"]["sha"]
        verify_commit(head, expected)
    else:
        require(not pulls, "previous draft exists")
        base_tree = api(f"git/commits/{BASE}")["tree"]["sha"]
        tree = api("git/trees", {"base_tree": base_tree, "tree": [
            {"path": "README.md", "mode": "100644", "type": "blob", "content": expected}]})
        head = api("git/commits", {"message": task.title,
                                  "tree": tree["sha"], "parents": [BASE]})["sha"]
        verify_commit(head, expected)
        api("git/refs", {"ref": f"refs/heads/{task.branch}", "sha": head})
    require(api("git/ref/heads/main")["object"]["sha"] == BASE, "base moved before publication")
    if not pulls:
        draft = api("pulls", {"base": "main", "head": task.branch, "draft": True,
                             "title": task.title,
                             "body": f"One approved README line for #{task.number}. Submitted for review."})
    else:
        require(len(pulls) == 1, "ambiguous publication history")
        draft = pulls[0]
    pr = api(f"pulls/{draft['number']}")
    require(pr["state"] == "open" and pr["draft"] and pr["head"]["sha"] == head
            and pr["base"]["sha"] == BASE and pr["base"]["ref"] == "main"
            and pr["changed_files"] == pr["additions"] == pr["deletions"] == 1, "draft differs")
    return pr["html_url"]

def report(db, task):
    """Record a README line count against the pinned revision, keyed by issue."""
    result = {"repository": REPO, "issue": task.number, "base": BASE, "file": "README.md",
              "lines": len(readme(BASE).splitlines())}
    db.execute("insert into text_reports(issue,result) values (?,?)", (task.number, json.dumps(result)))
    return result


def tick(db):
    db.execute("create table if not exists text_reports(issue integer primary key, result text not null)")
    for task in QUEUE:
        if task.kind == "report-only" and db.execute(
                "select 1 from text_reports where issue=?", (task.number,)).fetchone():
            continue
        if task.kind == "repo-change" and api(f"pulls?state=all&head=rynrn:{task.branch}"):
            continue
        issue = api(f"issues/{task.number}")
        digest = hashlib.sha256(issue["body"].replace("\r\n", "\n").encode()).hexdigest()
        if ("pull_request" in issue or issue["state"] != "open" or issue["assignees"]
                or issue["comments"] or digest != task.digest):
            continue
        if api(f"issues/{task.number}/dependencies/blocked_by") or api(f"issues/{task.number}/sub_issues"):
            continue
        if any(event["event"] in {"connected", "cross-referenced"} for page in
               json.loads(subprocess.check_output(["gh", "api", "--hostname", "github.com", "--paginate",
                       "--slurp", f"repos/{REPO}/issues/{task.number}/timeline"], timeout=60))
               for event in page):
            continue
        require(api("git/ref/heads/main")["object"]["sha"] == BASE, "approved base changed")
        if task.kind == "report-only":
            return {"report": report(db, task)}
        require(task.kind == "repo-change", "unknown task type")
        return {"issue": task.number, "draft": run(task)}
    return {"selected": None}
