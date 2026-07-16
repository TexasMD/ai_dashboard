# Stitch UI Implementation Plan

## Technical direction

The first implementation slice upgrades the existing standalone report rather
than introducing a server or desktop wrapper. This is the lowest-risk way to
validate the Rational Precision shell, responsive behavior, and truthful data
presentation while preserving the current CLI, SQLite schema, and offline use.

The Stitch HTML is prototype code. It uses remote dependencies and mock data,
so contributors should adapt its information hierarchy and visual system rather
than merge it directly.

## Dependency order

1. Start contributor branches from the project-owner-approved initial baseline.
2. `UI-001A`: build and verify the responsive standalone overview.
3. In parallel after the overview contract is stable:
   - `DATA-001`: add tested, truthful aggregation helpers.
   - `CSV-001`: add a pure CSV preview and validation layer without changing
     the database during preview.
4. `UI-001B`: integrate reports and recommendations using `DATA-001`.
5. `ARCH-001`: decide whether interactive task entry/import/settings should use
   a localhost standard-library server, a desktop wrapper, or another local
   runtime. Only then schedule Add Task, task detail editing, and confirmed CSV
   import UI.
6. Keep Settings and Model Management visual-only/backlog until preferences,
   model metadata, and secret storage have explicit data and security designs.

## Assignment contracts

### UI-001A — Responsive standalone overview

- Owner: Antigravity
- Branch: `antigravity/ui-overview-report`
- Files: `ai_dashboard.py`, `tests/test_dashboard.py`
- References: desktop overview, iPhone overview, Rational Precision
- Scope: replace the wide-table report with compact offline HTML/CSS/vanilla
  JavaScript; preserve the `report` command and every non-report CLI behavior.
- Truthful metrics: task count, active/completed from `end_time`, elapsed time
  from valid timestamps, delegation count, tasks by tool/project, recent tasks.
- Exclusions: fabricated requests, token counts, cost totals, risk scores, live
  execution state, LAN status, and remote assets.
- Acceptance: usable empty state; escaped user content; keyboard-labelled
  controls; no runtime `http(s)` assets; dense 1440px layout; no page-level
  horizontal overflow at 390px; full unit suite passes.

### DATA-001 — Aggregation contract

- Owner: Google Jules
- Branch: `jules/dashboard-aggregates`
- Files: new `dashboard_aggregates.py`, new `tests/test_dashboard_aggregates.py`
- Scope: pure helpers for status, duration, grouping, and recommendation inputs
  over task-row mappings. Do not edit the schema, report renderer, or imported
  Stitch files.
- Acceptance: deterministic output; malformed timestamps do not crash; blank
  tool/project/delegate values are handled explicitly; no pricing assumptions;
  focused tests pass with empty, single-row, and mixed datasets.

### CSV-001 — Preview and validation core

- Owner: Google Jules
- Branch: `jules/csv-preview-core`
- Files: new `csv_preview.py`, new `tests/test_csv_preview.py`
- Scope: UTF-8/UTF-8-SIG CSV inspection, header validation, first-ten-row
  preview, explicit source-to-`FIELDS` mapping, and validation results. Preview
  must not write to SQLite. Do not implement upload UI or duplicate controls.
- Acceptance: required `task_name` mapping enforced; empty/malformed inputs
  return actionable errors; unmapped columns are ignored; valid rows are
  normalized without fabricating values; focused tests pass.

### UI-001B — Reports and recommendations

- Owner: Antigravity
- Branch: `antigravity/ui-reports-recommendations`
- Depends on: accepted `UI-001A` and `DATA-001`
- Files: assigned after `UI-001A` establishes the renderer boundary
- References: reports and recommendations concepts
- Scope: integrate compact charts/tables using only local aggregates. Prefer
  CSS/SVG generated in the report; do not add chart libraries or remote assets.
- Acceptance: every number traces to a helper and test fixture; empty datasets
  remain useful; charts have accessible text equivalents; desktop/mobile visual
  checks and the full unit suite pass.

### ARCH-001 — Interactive UI decision and integration

- Owner: Codex
- Branch: `codex/interactive-ui-decision`
- Scope: review contributor handoffs, define the renderer/module boundary, and
  write the runtime/security decision for task editing, import confirmation,
  settings, model management, packaging, and later opt-in LAN access.
- Acceptance: no secret-bearing values in generated HTML; localhost remains the
  default if a server is selected; responsibilities and follow-on file ownership
  are explicit; all accepted contributions pass integration tests.

## Handoff requirement

Each contributor must report the assignment and branch, files changed, behavior,
exact test commands/results, limitations, commit or pull request, and recommended
next action. Codex performs integration review and updates the coordination board.
