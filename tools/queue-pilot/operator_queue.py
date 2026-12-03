"""Operator-registered public search reports. All remote operations are reads."""
import hashlib
import json
import os
import re
import subprocess
import tempfile
from datetime import datetime, timezone
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, build_opener


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def registry(root):
    config = root / "tasks.json"
    if not config.exists():
        return []
    if config.stat().st_size > 65536:
        raise ValueError("tasks.json exceeds 64 KiB")
    rows = json.loads(config.read_text("utf-8-sig"))
    if not isinstance(rows, list) or len(rows) > 100:
        raise ValueError("expected at most 100 registered tasks")
    seen = set()
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("expected task object")
        number = row.get("issue")
        if type(number) is not int or not 0 < number < 2**31 or number in seen:
            raise ValueError("invalid or duplicate issue")
        seen.add(number)
        if row.get("kind") == "report":
            if set(row) != {"kind", "issue", "query"} or not isinstance(row["query"], str) or not re.fullmatch(
                    r"[\w \u05be'’-]{2,80}", row["query"]) or not row["query"].strip():
                raise ValueError("invalid public search query")
        elif row.get("kind") == "repo-text":
            if (set(row) != {"kind", "issue", "file", "old", "new"} or row["file"] != "README.md"
                    or any(not isinstance(row[k], str) or not 0 < len(row[k]) <= 500 or
                           not row[k].isprintable() for k in ("old", "new")) or row["old"] == row["new"]):
                raise ValueError("invalid README substitution")
        else:
            raise ValueError("unknown task kind")
    return rows


def public_search(query):
    url = "https://gonorth.co.il/wp-json/wp/v2/search?" + urlencode({"search": query, "per_page": 100})
    with build_opener(NoRedirect()).open(url, timeout=20) as response:
        total = int(response.headers["X-WP-Total"])
        data = response.read(500001)
    if len(data) > 500000:
        raise ValueError("public search response exceeds size limit")
    rows = json.loads(data)
    if not isinstance(rows, list) or len(rows) != min(total, 100):
        raise ValueError("incomplete public search response")
    matches = []
    for row in rows:
        if urlsplit(row["url"]).netloc == "gonorth.co.il":
            matches.append({k: row[k] for k in ("title", "url", "subtype")})
    return {"source": url, "total": total, "first_page": matches,
            "scope": "Public search only. Drafts, aliases and unindexed listings can be missing."}


def poll(root, emit, stopped):
    done = 0
    for row in registry(root):
        if stopped():
            break
        number = row["issue"]
        if row["kind"] == "repo-text":
            emit(issue=number, blocked="independent read-only model review unavailable")
            continue
        digest = hashlib.sha256(row["query"].encode()).hexdigest()[:16]
        target = root / f"report-{number}-{digest}.json"
        if target.exists():
            continue
        try:
            issue = json.loads(subprocess.check_output(
                ["gh", "api", "--hostname", "github.com", f"repos/rynrn/gonorth/issues/{number}"],
                timeout=30))
            if issue["state"] != "open" or "pull_request" in issue or issue["assignees"]:
                emit(issue=number, blocked="requires open unassigned issue")
                continue
            result = public_search(row["query"])
            result.update(issue=number, repository="rynrn/gonorth", query=row["query"],
                          checked=datetime.now(timezone.utc).isoformat())
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf8", dir=root, delete=False) as out:
                json.dump(result, out, ensure_ascii=False, indent=2)
                out.flush()
                os.fsync(out.fileno())
            os.replace(out.name, target)
            emit(issue=number, report=str(target), total=result["total"])
            done = 1
            break
        except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
            emit(issue=number, blocked=f"public report unavailable ({type(exc).__name__})")
    if not done:
        emit(state="waiting")
