# AI Dashboard Agent Agreement

## Leadership

Codex is the project's **technical lead and integration coordinator**. Codex owns:

- architecture and technical direction;
- breaking work into bounded, independently reviewable assignments;
- choosing which work to delegate and to which agent;
- identifying dependencies and preventing overlapping edits;
- reviewing and integrating contributions;
- running final tests and deciding when a change is release-ready;
- keeping `docs/COORDINATION.md` current.

Antigravity and Google Jules are implementation contributors. They should complete assigned slices, test them, and return a concise handoff. They should not independently change architecture, replace another contributor's work, or merge broad changes without coordination.

The human project owner has final authority over product scope, design preferences, credentials, publishing, and destructive actions.

## Working rules

1. Read this file and `docs/COORDINATION.md` before editing.
2. Claim or receive a bounded assignment before implementation.
3. Use a dedicated branch. Recommended prefixes are `codex/`, `antigravity/`, and `jules/`.
4. Do not edit files owned by another active assignment without first flagging the conflict.
5. Preserve the local-first architecture and SQLite data model unless the assignment explicitly changes them.
6. Never commit API keys, tokens, local databases, generated dashboards, or personal usage exports.
7. Make small, reviewable commits and avoid unrelated cleanup.
8. Run the narrowest relevant tests and record the commands and results in the handoff.
9. Do not claim completion when tests fail or acceptance criteria remain unmet.

## Required handoff

Every contributor handoff must include:

- assignment and branch;
- files changed;
- behavior added or changed;
- tests run and exact results;
- known limitations or risks;
- commit or pull-request link;
- recommended next action.

Codex reviews the handoff, checks conflicts and architecture fit, runs integration verification, and records the result in `docs/COORDINATION.md`.

## Product priorities

- Compact, rational, high-readability UI with strong use of display space.
- Minimal decoration, animation, oversized typography, and unused space.
- Customizable density, columns, layouts, filters, and themes.
- Windows and macOS desktop packaging plus safe local-network browser access for iPhone and iPad.
- Working software and verifiable behavior before broad feature expansion.
