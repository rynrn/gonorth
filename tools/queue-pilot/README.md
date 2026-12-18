# GoNorth queue pilot

## Quick start: operator queue

From the checkout containing this PR, start the foreground worker:

```powershell
python -B tools/queue-pilot/queue_cli.py watch
```

It checks the operator registry every five minutes, runs one registered report at a time,
prints the local report path or blocking reason, and waits when idle. Ctrl+C or
`python -B tools/queue-pilot/queue_cli.py stop` in another terminal stops it after the current task.
Use `status` to inspect loop ownership.

Register tasks by saving a UTF-8 JSON array in `%USERPROFILE%\.gonorth-queue\tasks.json`.
The directory is created on first start. Edit the array to add tasks without restarting.
For example, this entry checks the public GoNorth search index for one place:

```json
[{"kind":"report","issue":113,"query":"עין קשתות"}]
```

Use an open, unassigned issue in rynrn/gonorth. Each issue appears once per registry.
The report is a timestamped JSON file next to tasks.json with the issue number, query,
source URL, result count and first page of results. A saved result consumes that
issue/query pair on future polls. Private drafts and unindexed entries are outside its scope.

A repo-text entry takes issue, kind, file ("README.md"), old and new (single-line
strings). The watch command reports these entries as blocked pending independent
model review. It has no GitHub or WordPress write path.


Use Python 3.11+ and run from this directory. All commands require manual invocation.
The fixture models a documentation change with exact acceptance, an independent deterministic reviewer and a simulated draft receipt. No GitHub token, site credentials, network or model credits are needed for the pilot.

```sh
python queue_cli.py dry-run
python queue_cli.py once
python queue_cli.py start --interval 3600
python queue_cli.py status
python queue_cli.py stop
python queue_cli.py manual
python verify.py
```

Use a second terminal for status and stop. Manual mode accepts only `sample` and `exit`, to demonstrate an editor participating in the writer lock. The interval is in seconds. Dry run reads the local fixture and journal. The lowest eligible fixture number wins. Unknown templates, extra labels, unresolved dependencies, existing PRs and assigned items are skipped. Issue text never becomes executable input. The automated simulation creates a sample file and a local JSON draft receipt under the user's home in `.gonorth-queue`. Nothing installs a service, schedules future work, or restarts a loop.

Both locks are SQLite exclusive transactions in that same directory, shared across clones for one OS account on one machine. A persisted writer record conservatively blocks new writers after a crash. Inspect status, the fixture file, and the receipt before offline reconciliation. A stale loop record after a crash is replaced on manual restart. Completion is per fixture number. Keep state between runs. A SQLite lock does not coordinate direct WordPress/GeoDirectory editing, other accounts, other computers, or external integrations. Direct link insertion by Scaup is an example of an external writer. Any future separately authorized live change needs verified exclusion of all external writers throughout its change window. Review mode alone does not establish that Scaup has stopped publishing. [Scaup terms, section 4.1](https://app.scaup.io/terms)

For the optional read-only public homepage probe install Python Playwright in a separate virtual environment and use an existing Microsoft Edge installation. Run `python verify.py --public-health`. The probe requests the homepage with JavaScript disabled. HTTP status is reported separately from a browser or transport error. The probe does not check interactive desktop or mobile flows.

This implementation exercises fixture adapters only. The real GitHub source supports read-only preview. An isolated Codex executor/manual session, independent model review and remote draft publication still need separate integration and verification. Do not substitute a shell, a host Codex session or credentials for the fixture adapters. The deterministic reviewer reads only JSON via stdin in its authored implementation; its interpreter is not an OS sandbox.

## Read the GitHub queue

Run `python queue_cli.py dry-run --github` with GitHub CLI authenticated for repository and issue reads. It uses a fixed GraphQL query to github.com for rynrn/gonorth, paginates all open agent-ready issues and prints only issue numbers and decision reasons. A failed or inconsistent page invalidates the whole selection. Only this preview uses GitHub credentials. It starts no worker, reviewer or loop and writes no journal.

Eligibility currently covers one predefined documentation task. It requires exactly the labels agent-ready and documentation, the title "GoNorth documentation pilot", and the two body lines "Template: pilot-heading" and "Acceptance: exact-pilot-heading". Any assignee, recorded dependency (even if closed), child issue, comment, linked open PR, connected event or cross-reference disqualifies it. Missing relationship counts disqualify it too. The result describes relationships visible to the GitHub account at query time. Unlinked work on another machine is outside its coverage. No GitHub-sourced task can execute.

## Recover a simulated publication

After a crash during fixture publication, run `python queue_cli.py reconcile-fixture`. It takes both locks and compares the outstanding intent with the existing simulated draft receipt, operation token and verified file contents. Exact evidence completes the journal without retrying publication. Missing, older or conflicting evidence requires offline investigation. This command only reads local publication evidence. It has no remote API adapter.

## Real Codex availability

The live executor and model reviewer are disabled. A host desktop session has access to local tools and files. This pilot has no verified sandbox that confines secrets, filesystem access, third-party tools and network access independently for worker and reviewer. The fixture reviewer is a trusted fixed program. No configuration flag enables an unrestricted agent.

## Text-only fixture and live activation

The synthetic worker receives the old heading, new heading and a fixed public sample as strings. The wrapper rejects extra fixture fields, derives the target filename from the numeric fixture ID, checks the approved baseline and exactly one occurrence, and accepts only the registered replacement. A separate deterministic process receives only the proposed unified diff on stdin. The wrapper checks the baseline again before writing and reads back the result before recording success. The loop, stop and writer locks also apply to this path.

For a live text model, the official OpenAI Responses API supports a request containing only text with `tools: []`, `tool_choice: "none"` and `store: false`. The trusted caller would submit the three public strings and make a separate request containing only the diff for review. No model output would become a command or path. API authentication and possible usage charges require a separately authorized connection. This pilot makes no API requests and has no live model adapter. Before live background execution, authorize the connection and spending limit, register one real public replacement locally, then integrate the adapter and verify one isolated run through the CLI. The current start command runs fixtures exclusively.

### One-time README demo for #115

Run `python -B tools/queue-pilot/queue_cli.py approved-115` from the repository root.
This explicit command uses the authenticated GitHub CLI to submit the pinned README
replacement as a draft PR in rynrn/gonorth. It shares the loop and writer locks,
checks the issue and base revision, and verifies the resulting commit. The fixed
head branch identifies an existing draft on retry. The polling loop runs fixtures only.

### Bounded live text queue

Run `python -B tools/queue-pilot/queue_cli.py start-text --iterations 1` from the repository root.
Each iteration checks the locally registered tasks in order and handles at most one.
The default is one iteration and the maximum is three. Between iterations the process
waits for `--interval` seconds. Use `stop` in another terminal to finish after the current task.
The live registry in approved_readme.py currently contains #117. Its repo-change
handler permits a single exact README.md substitution on the pinned main revision.
A previous PR on its dedicated branch consumes that task, including a closed PR.

A report-only entry records a README line count as JSON in the local journal.sqlite
table text_reports, keyed by issue, with repository, revision and file. This handler
only reads GitHub. Its delivery and repeat suppression are covered by a mocked test.
Independent model review has not been verified. Start the bounded queue manually.

## Hourly Codex report queue

From this PR checkout on Windows, run:

```powershell
python -B tools/queue-pilot/queue_cli.py start --sessions
```

Requires Python 3.11+, authenticated gh access to rynrn/gonorth, and the npm Codex CLI
at %APPDATA%/npm/codex.cmd logged in using ChatGPT with gpt-6.1-terra available.
The foreground command immediately checks the local registry, then checks hourly.
Use status or stop from another terminal, or Ctrl+C. For one bounded poll add
--iterations 1. The queue does not start after a reboot.

Create %USERPROFILE%/.gonorth-queue/sessions.json as UTF-8 JSON to register your
own approved public inputs. An absent file is an empty queue. Example:

```json
[{"issue":113,"kind":"research","public_brief":"Our public search for one spelling returned zero matches. Explain the limits of that observation."}]
```

Use research for analysis of supplied public facts and test-analysis for interpretation
of supplied test evidence. Include sources and dates in the brief when needed. Each open
registered issue yields one local session-report-ISSUE.json with its issue URL, input,
session ID, timestamps and report. The lowest eligible issue number runs first.
GitHub supplies only number and state. Keep raw issue text and private data out of the registry.
Dry-run with dry-run --sessions to see the selection without launching Codex.
An interrupted launch or incomplete report retains the writer marker and status
shows the uncertain issue. Inspect worker exit and local output before manual
reconciliation. No automatic orphan recovery or independent model review is claimed.
This mode has no repo or site publication path.

## Verify two fixed read-only Codex sessions on Windows

Run `python -B tools/queue-pilot/queue_cli.py verify-readonly-sessions` with the existing npm Codex CLI and ChatGPT login. This manual check holds both queue locks, checks only issue number and open state, then runs two independent sessions in an empty temporary directory with fixed public briefs. It uses the locally catalogued gpt-6.1-terra model, read-only sandbox, disabled connectors and no approvals. Reports with session IDs and UTC timestamps are saved under ~/.gonorth-queue/verification-*.json. Each explicit invocation runs a new verification. General issue execution, isolation for untrusted tasks, orphan recovery and independent review remain unverified.

Session polling is anchored to the monotonic start time. If a poll crosses a scheduled
tick, completion logs skipped_ticks and the next scheduled offset in seconds.
For example, a 75-minute job skips minute 60 and the next poll starts at minute 120.
Codex execution defaults to four hours; use --session-timeout SECONDS to override.
Login, connector inventory and issue metadata calls have a 30-second limit.
Stop drains the active session. An uncertain worker outcome retains the owner record.

### One issue per scheduler invocation

From the pilot branch root, substitute the issue number already checked by the scheduler:

```powershell
python -B tools/queue-pilot/queue_cli.py once --sessions --expect-issue 113
```
Under the writer lock the command reloads the local registry and checks that its next eligible issue matches the supplied number, has no prior session report, and is still open with the exact GitHub label `agent-ready`. Inspect the JSON result for `state` and `selected`. A mismatch skips the run. Only the registered public brief goes to Codex.
