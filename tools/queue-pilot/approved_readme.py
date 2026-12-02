"""One approved README edit on one pinned base, invoked only by explicit command."""
import base64
import hashlib
import json
import subprocess

REPO = "rynrn/gonorth"
ISSUE = 115
BASE = "ca75b43438590b9ffe6562fc0749f4742a25e9cd"
BRANCH = "demo-115-readme-introduction"
BODY_HASH = "e7c40b1231faf62926967893d4357f99b55bf9c88a131e5cea863d77e9133aaf"
OLD = "אתר תיירות בעברית לצפון ישראל, מבוסס WordPress ו־GeoDirectory."
NEW = "GoNorth הוא אתר בעברית למציאת מקומות, אטרקציות ומסלולי טיול בצפון ישראל, המבוסס על WordPress ו־GeoDirectory."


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


def run():
    issue = api(f"issues/{ISSUE}")
    digest = hashlib.sha256(issue["body"].replace("\r\n", "\n").encode()).hexdigest()
    require(issue["state"] == "open" and not issue["assignees"] and digest == BODY_HASH,
            "issue differs from approved task")
    require(api("git/ref/heads/main")["object"]["sha"] == BASE, "main differs from approved base")
    original = readme(BASE)
    require(original.splitlines().count(OLD) == 1 and original.count(OLD) == 1 and NEW not in original,
            "approved line differs")
    expected = original.replace(OLD, NEW, 1)
    pulls = api(f"pulls?state=all&head=rynrn:{BRANCH}")
    refs = api(f"git/matching-refs/heads/{BRANCH}")
    if refs:
        require(len(refs) == 1 and refs[0]["ref"] == f"refs/heads/{BRANCH}", "unexpected branch")
        head = refs[0]["object"]["sha"]
        verify_commit(head, expected)
    else:
        require(not pulls, "previous draft exists")
        base_tree = api(f"git/commits/{BASE}")["tree"]["sha"]
        tree = api("git/trees", {"base_tree": base_tree, "tree": [
            {"path": "README.md", "mode": "100644", "type": "blob", "content": expected}]})
        head = api("git/commits", {"message": "Clarify the GoNorth README introduction",
                                  "tree": tree["sha"], "parents": [BASE]})["sha"]
        verify_commit(head, expected)
        api("git/refs", {"ref": f"refs/heads/{BRANCH}", "sha": head})
    require(api("git/ref/heads/main")["object"]["sha"] == BASE, "base moved before publication")
    if not pulls:
        draft = api("pulls", {"base": "main", "head": BRANCH, "draft": True,
                             "title": "Clarify the GoNorth README introduction",
                             "body": "One approved README line for #115. Submitted for review."})
    else:
        require(len(pulls) == 1, "ambiguous publication history")
        draft = pulls[0]
    pr = api(f"pulls/{draft['number']}")
    require(pr["state"] == "open" and pr["draft"] and pr["head"]["sha"] == head
            and pr["base"]["sha"] == BASE and pr["base"]["ref"] == "main"
            and pr["changed_files"] == pr["additions"] == pr["deletions"] == 1, "draft differs")
    return pr["html_url"]
