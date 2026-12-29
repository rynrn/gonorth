"""Bounded Windows check of two independent sessions with public, fixed inputs."""
import json
import os
import re
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

SESSION_TIMEOUT_SECONDS = 4 * 60 * 60
METADATA_TIMEOUT_SECONDS = 30

BRIEFS = {
    113: "A public directory search returned zero results for one spelling of a place name. Explain what this establishes and how private drafts limit certainty.",
    110: "A queue polls hourly and processes one task at a time. A task takes 75 minutes. Explain the correct action at minute 60 and the evidence to record.",
}


def run_reports(root, briefs, kind=None, session_timeout=SESSION_TIMEOUT_SECONDS):
    cli = str(Path(os.environ["APPDATA"]) / "npm" / "codex.cmd")
    env = {k: v for k, v in os.environ.items() if k.upper() in {
        "APPDATA", "LOCALAPPDATA", "USERPROFILE", "SYSTEMROOT", "SYSTEMDRIVE", "COMSPEC",
        "PATH", "PATHEXT", "TEMP", "TMP", "PROGRAMFILES", "PROGRAMFILES(X86)"}}
    with tempfile.TemporaryDirectory() as cwd:
        def call(args, prompt=None, timeout=METADATA_TIMEOUT_SECONDS):
            return subprocess.run([cli, *args], cwd=cwd, env=env, input=prompt,
                                  capture_output=True, encoding="utf8", errors="replace", timeout=timeout,
                                  creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)

        auth = call(["login", "status"])
        if auth.returncode or "Logged in using ChatGPT" not in auth.stdout + auth.stderr:
            raise RuntimeError("ChatGPT login required")
        flags = ["--disable", "apps", "--disable", "plugins", "--disable", "shell_tool"]
        def servers():
            result = call([*flags, "mcp", "list", "--json"])
            result.check_returncode()
            return [server["name"] for server in json.loads(result.stdout) if server["enabled"]]

        for name in servers():
            if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
                raise RuntimeError("unsupported connector identifier")
            flags.extend(["-c", f"mcp_servers.{name}.enabled=false"])
        if servers():
            raise RuntimeError("connectors still enabled")
        output = []
        for number, brief in briefs.items():
            metadata = subprocess.check_output(["gh", "issue", "view", str(number), "-R", "rynrn/gonorth",
                                                "--json", "number,state"], timeout=METADATA_TIMEOUT_SECONDS)
            if json.loads(metadata) != {"number": number, "state": "OPEN"}:
                raise RuntimeError("registered issue no longer open")
            start = datetime.now(timezone.utc).isoformat()
            result = call([*flags, "-a", "never", "exec", "--sandbox", "read-only", "--ignore-user-config",
                           "--skip-git-repo-check", "--json", "-m", "gpt-6.1-terra",
                           "-c", "project_doc_max_bytes=0", "-c", "web_search='disabled'", "-"],
                          "Use only these supplied facts, without tools. Write a concise report distinguishing observations, inference and limitations. " + brief,
                          timeout=session_timeout)
            end = datetime.now(timezone.utc).isoformat()
            events = [json.loads(line) for line in result.stdout.splitlines() if line.startswith("{")]
            errors = [e.get("message", "") for e in events if e.get("type") == "error"]
            if result.returncode or errors or "AuthRequired" in result.stderr:
                raise RuntimeError(errors[-1] if errors else "session failed or requested authentication")
            ids = [e["thread_id"] for e in events if e["type"] == "thread.started"]
            items = [e["item"] for e in events if e["type"] == "item.completed"]
            if (len(ids) != 1 or not any(e["type"] == "turn.completed" for e in events)
                    or any(i["type"] not in ("reasoning", "agent_message") for i in items)):
                raise RuntimeError("unexpected session events")
            report = "\n".join(i["text"] for i in items if i["type"] == "agent_message")
            if not report or any(r["session"] == ids[0] for r in output):
                raise RuntimeError("missing report or duplicate session")
            record = dict(issue=number, session=ids[0], started=start, ended=end, report=report)
            path = root / f"verification-{number}-{ids[0]}.json"
            if kind:
                path = root / f"session-report-{number}.json"
                record.update(kind=kind, issue_url=f"https://github.com/rynrn/gonorth/issues/{number}",
                              public_brief=brief)
            with path.open("x", encoding="utf8") as f:
                json.dump(record, f, ensure_ascii=False, indent=2)
                f.flush()
                os.fsync(f.fileno())
            output.append(record)
            print(json.dumps(record), flush=True)

    return output


def verify(root):
    run_reports(root, BRIEFS)
