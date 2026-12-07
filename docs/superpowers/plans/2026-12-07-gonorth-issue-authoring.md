# GoNorth GitHub issue authoring implementation plan

## Goal

Turn GoNorth requests to open or refine a GitHub issue into complete Hebrew tickets that a human or the hourly dispatcher can execute and verify. Keep issue authoring separate from queue execution.

## Evidence and decisions

| Source | Observed failure or constraint | Requirement |
| --- | --- | --- |
| Issue #121 and this chat | A draft was a valid ticket deliverable, while the owner expected the place to appear on the live site. | State the observable finish line and delivery destination. A publication ticket ends with a verified public URL. |
| Issue #122 and this chat | The repository pilot expressly requested a local-only change. The word “publish” could have been applied to it by association. | Preserve explicit local-only boundaries and distinguish local changes, PR delivery, and live publication. |
| Issue #124 and this chat | The follow-up initially described manual handoff. The owner clarified that relevant subagents should do independent checks and that a human approves only where explicitly required. | Record the independent reviewer and an explicit human approval gate only when applicable. Respect existing records, permissions and place creation as pending before review and authorized promotion. |
| The hourly and weekly GoNorth chats | A global collision rule stopped the first queue run. Some work can coexist, and shared resources do require exclusivity. | Add readiness only when asked or covered by standing instruction. Apply only existing, justified concurrency labels and preserve active claims. |
| GoNorth #110 chat and PR #120 | The execution route and independent reviewer capabilities depend on the runtime. PR #120 is an unmerged dispatcher, with different pilot constraints. | Supply handoff and outcome criteria, leave execution mechanics to the selected runtime. Missing tools or authority are execution blockers. |
| Issue #123 and the recent monitoring chat | An external publishing deadline was reported, but the hour and access were unknown. | Distinguish verified evidence from assumptions. Record real dependencies, gates and deadlines without inventing facts. |

## Options

- GitHub Issue Forms alone enforce fixed fields for interactive users. Automated authoring still needs interpretation, deduplication and intent checks.
- Extending the hourly dispatcher would couple issue creation to an execution route and to an unmerged PR.
- **Chosen** A project-discoverable `gonorth-issue` skill with a compact workflow and a reference for ticket bodies and delivery-specific acceptance criteria. Reuse the existing GoNorth contract and specialist skills. Add no workflow or runtime script.

## Files and work

1. Create `.agents/skills/gonorth-issue/SKILL.md` and make its description route creation and editing of GoNorth Issues from conversation, including Hebrew requests. Keep drafting and authorized GitHub writes distinct from work execution.
2. Add `.agents/skills/gonorth-issue/references/issue-body.md`. Provide a reusable Hebrew body covering purpose, destination, scope, evidence/dependencies, observable acceptance and queue handoff. Cover publication and places, repository/local-only work, audits and media. Use concrete criteria appropriate to each task and trim empty fields.
3. Include the safe GitHub workflow. Verify repository, search open and closed issues and related PRs, preserve owner-authored context and claims, edit existing same-intent issues when authorized, use existing labels only, read back after writes and search before retrying an uncertain result. Model tasks waiting for owner approval separately from execution-ready tasks.
4. Register the skill in the repository `AGENTS.md` skill table. Keep the registry change narrow and base it on origin/main to preserve unrelated local edits.
5. Align the tracked `gn-place` approval steps with the confirmed owner rule for authorized GitHub publication tickets. Preserve independent review, initial `pending`, promotion by an authorized administrator, explicit human gates, and existing manual requests outside that route. Make clear that an issue or label cannot grant runtime authority. Independently review the plan before implementing these changes.
6. Verify skill structure with the bundled validator, validate reference paths and staged diff, and use a separate read-only review agent to dry-run cases without creating issues or writing to WordPress. Exercise a request for a live blog post, a place with independent review and authorized promotion from pending, a ticket explicitly requiring human approval, a local-only #122-like pilot and an existing active ticket. Verify expected outcomes and check that following `gn-place` from the place ticket reaches the same approval decision. Reject scope regressions.
7. Commit only these files and this plan. Fetch the current default branch, publish a focused PR if checks or branch conventions warrant one, and integrate into `main` as authorized. Never force-push and preserve unrelated local changes. Verify the integrated files and remote commit independently.

## Boundaries

Issue authoring does not claim queued work, run a job, change automation settings, publish WordPress, or add repository labels. Existing permissions and explicitly scoped project workflows stay in effect. This plan does not land PR #120 or modify unrelated tickets.

## Independent plan review

The reviewer found that the tracked `gn-place` skill's unconditional user approval would cause authorized GitHub publication tickets to wait even after independent review. The plan now updates that route in the specialist skill and tests the handoff for consistency. Administrator capability and the optional human approval step are separate. The reviewer also requested explicit trust boundaries for issue content and labels.

## Forward test

The independent reviewer applied the skill to five scenarios without GitHub or WordPress writes. The live article, existing place follow-up, explicit human gate, local-only pilot, and active claimant cases reached the expected outcomes. The reviewer identified one gap. When the place workflow requires acceptable imagery, the ticket must treat the absence of an authorized asset or compliant display as a publication blocker. The reference now records that condition.
