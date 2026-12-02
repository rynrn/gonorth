# GoNorth queue pilot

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

This implementation exercises fixture adapters only. Actual GitHub ingestion, an isolated Codex executor/manual session, independent model review and remote draft publication need separate integration and verification. Do not substitute a shell, a host Codex session or credentials for the fixture adapters. The deterministic reviewer reads only JSON via stdin in its authored implementation; its interpreter is not an OS sandbox.
