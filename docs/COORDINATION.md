# Coordination Board

This file is the durable source of truth for multi-agent work. Codex maintains it as technical lead and integration coordinator.

## Roles

| Participant | Role | Primary responsibility |
|---|---|---|
| Project owner | Product owner | Scope, preferences, credentials, publishing, final product decisions |
| Codex | Technical lead and integration coordinator | Architecture, assignments, review, integration, verification, release readiness |
| Antigravity | Implementation contributor | Stitch-informed UI implementation and assigned local development |
| Google Jules | Implementation contributor | Bounded asynchronous GitHub assignments and pull requests |

## Current baseline

- Python standard-library CLI
- SQLite local data store
- CSV import/export
- Generated standalone HTML dashboard
- Smoke tests in `tests/test_dashboard.py`
- Stitch project: `AI Forge Dashboard`
- Stitch export: ten screen concepts plus Rational Precision tokens under
  `docs/design/stitch/stitch_ai_forge_dashboard/`
- Initial baseline approved by the project owner on July 15, 2026; contributor
  branches can start from this commit

## Assignment board

| ID | Owner | Status | Branch/PR | Scope | Files owned | Acceptance criteria |
|---|---|---|---|---|---|---|
| COORD-001 | Codex | Active | Current workspace | Establish coordination contract and integration baseline | `AGENTS.md`, `docs/COORDINATION.md`, `docs/UI_IMPLEMENTATION_PLAN.md` | Roles, source material, assignments, dependencies, and handoff rules are documented |
| DESIGN-001 | Codex | Done | Current workspace | Import the complete Stitch export as read-only product reference | `docs/design/stitch/**` | Ten screen pairs and Rational Precision `DESIGN.md` are present and indexed |
| UI-001A | Antigravity | Done | PR #1 / `985b28a` | Responsive offline overview based on desktop/iPhone concepts | `ai_dashboard.py`, `tests/test_dashboard.py` | Merged to `main` at `9ab6a4f`; truthful local metrics, offline assets, responsive layout, and tests accepted |
| DATA-001 | Google Jules | Ready | `jules/dashboard-aggregates` | Pure aggregation helpers for overview, reports, and recommendations | `dashboard_aggregates.py`, `tests/test_dashboard_aggregates.py` | Deterministic tested aggregates; no schema or pricing assumptions |
| CSV-001 | Google Jules | Ready | `jules/csv-preview-core` | Pure CSV preview, mapping, and validation without database mutation | `csv_preview.py`, `tests/test_csv_preview.py` | UTF-8-SIG and malformed inputs covered; `task_name` mapping required; tests pass |
| UI-001B | Antigravity | Backlog | `antigravity/ui-reports-recommendations` | Reports and recommendations using accepted aggregation contract | Assigned after UI-001A boundary is known | Every value is traceable to local data; charts have text equivalents; tests pass |
| ARCH-001 | Codex | Backlog | `codex/interactive-ui-decision` | Runtime/security decision for task editing, import confirmation, settings, and model management | Decision record, integration tests, coordination docs | Local-first and secret-safe architecture; follow-on ownership is explicit |
| APP-001 | Unassigned | Backlog | — | Select and scaffold cross-platform desktop wrapper | To be assigned | Documented Windows and macOS development builds without weakening local-only defaults |
| LAN-001 | Unassigned | Backlog | — | Add opt-in LAN access and pairing design | To be assigned | Localhost is default; LAN is explicit; secret handling and threat model are documented |

Status values: `Backlog`, `Ready`, `Active`, `Review`, `Blocked`, `Done`.

## Integration gate

Before Codex marks an assignment done:

1. The handoff contains the required evidence from `AGENTS.md`.
2. The contribution is rebased or merged without unresolved conflicts.
3. Architecture and security assumptions are explicit.
4. Relevant automated tests pass.
5. Generated artifacts and secrets are not committed.
6. README instructions remain exact and runnable on Windows.

## Next coordination decision

Start `DATA-001` from current `origin/main` using the refreshed Jules prompt.
Keep `CSV-001` ready as a separate later branch. Keep packaging, LAN access, API credentials,
and interactive settings separate until the responsive report and `ARCH-001`
decision are complete. Detailed contracts are in `docs/UI_IMPLEMENTATION_PLAN.md`.

## Contributor bootstrap prompts

- Antigravity: `docs/agent_prompts/ANTIGRAVITY_BOOTSTRAP.md`
- Google Jules: `docs/agent_prompts/JULES_BOOTSTRAP.md`

These prompts are self-contained onboarding messages for the current ready
assignments. The assignment board remains authoritative if a prompt becomes
stale.
