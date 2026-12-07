# Issue body patterns

Use only the parts that make the work executable. Carry facts with their sources and access dates when relevant. Mark facts that still need verification. Do not write completed checkboxes without evidence.

```markdown
## מטרה ותוצר סיום

[מה צריך להיות קיים בסיום ואיפה]

## היקף ומצב נוכחי

[מה כלול, גבול חשוב, וקישורים לטיוטה, כרטיס מקור או PR]

## תנאי קבלה

- [ ] [תוצאה שניתן לבדוק והראיה שתישמר]
- [ ] [בדיקה או ביקורת עצמאית, כשהיא חלק מהעבודה]
- [ ] [מסירה, אימות וקישור לתוצר]

## תלות ואישור

[רק כשיש תלות, מגבלת זמן או דרישה לאישור אנושי, ומה יאפשר להמשיך]
```

## Live GoNorth content or place

- State that the outcome is a public page on GoNorth. Identify the article or place and link the current draft or source ticket. Have the orchestrator assign an independent content-quality reviewer and relevant specialists. Review the intended version before publishing and repeat affected checks if it changes.
- For an article, select applicable checks for facts, currency, Hebrew and RTL, source links, image rights and SEO. For a place, include duplicates across published and pending records, verified navigation and coordinates, region, category and usable image rights as applicable. Use `wp-content` or `gn-place` for the respective workflow. If the applicable place workflow requires a photo and no authorized image or compliant display is available, record the blocker and keep publication open.
- Include the applicable pre-change snapshot and rollback, the canonical update, and verification of both the stored record and the public URL. Close after linking the public page and posting evidence of the agreed checks.
- A new place starts as `pending`. After independent approval, promote the existing record via the canonical interface with an authenticated account that can edit it and has the publishing capability for its post type. Verify the effective capabilities and any interface-specific requirement. An Administrator role is a separate requirement only when the issue or interface explicitly requires it. Record a human gate only when explicitly required by the owner or required by a binding rule. A missing reviewer, capability or required approval is a blocker to document, with the issue left open.
- Example finish line: “דף המקום זמין בכתובת ציבורית, ובכרטיס צורפו תוצאות אימות הקטגוריה, האזור, הניווט, התוכן והקישורים.” For an explicitly requested draft, name its destination and draft checks and leave publication out of its acceptance criteria.

## Repository work

- Identify the files or behavior, relevant baseline, and checks. For PR delivery, request the PR link and test results. State any merge or deploy requirement only when part of the owner's scope. Preserve any relevant SDLC requirement.
- For a local-only pilot, require the worktree or local artifact location and verification. Carry forward any express limits on push, PR, merge, or closing the issue. Example: “שורה אחת בקובץ המבוקש, diff ממוקד, ו־`git diff --check` עובר.”
- For shared infrastructure, identify the affected resource. Classify concurrency only after the scope is understood and only with existing labels.

## Research, audits and media

- For research or an audit, state the report destination, comparison scope, sources, what counts as verification, and unresolved questions. If the request is for a finding, document it without assigning an unrequested remediation or deployment.
- For media, specify the required artifact and destination, relevant format and rights checks, and any separately requested upload or publication. Link the actual artifact in the handoff.
