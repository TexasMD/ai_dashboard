# Stitch UI Reference

This directory contains the July 15, 2026 `.zip` export of the Stitch project
`AI Forge Dashboard`. The export is checked in as design reference, not as
production application code.

## Source material

| Concept | Reference files | Intended product use |
|---|---|---|
| Overview dashboard | `overview_dashboard_desktop/` | Primary desktop report hierarchy |
| Overview dashboard, iPhone | `overview_dashboard_iphone/` | Responsive behavior and mobile navigation |
| Task list and details | `task_list_details_desktop/` | Future task workspace |
| Reports and visualizations | `reports_visualizations_desktop/` | Truthful aggregates from local task data |
| Settings | `settings_desktop/` | Future local preferences; not credential storage |
| Add task | `add_task_desktop/` | Future interactive task entry |
| Recommendations | `recommendations_desktop/` | Recommendations derived from recorded data only |
| CSV import preview | `csv_import_preview_desktop/` | Preview, mapping, validation, then explicit import |
| Empty state | `empty_state_desktop/` | Zero-task experience and truthful calls to action |
| Model management | `model_management_desktop/` | Future provider/model configuration after a security design |
| Rational Precision | `rational_precision/DESIGN.md` | Shared tokens, density, typography, and component rules |

Every screen directory contains the Stitch `code.html` export and `screen.png`.
Open the PNG for the visual source of truth. Use the HTML to inspect structure,
not as a copy-paste implementation.

## Integration rules

- Preserve the standard-library, local-first application unless an assignment
  explicitly changes the architecture.
- Production output must remain self-contained: no Tailwind CDN, Google Fonts,
  remote icon fonts, or other runtime network dependency.
- Do not reproduce invented telemetry, costs, risk scores, API keys, provider
  quotas, or model status from the mockups. Show only data that can be derived
  from the SQLite records, or label a feature unavailable.
- Never place API credentials in generated HTML or committed files.
- Keep the 4px grid, compact default density, 40px toolbars, thin borders,
  small typography, and restrained motion from Rational Precision.
- Desktop and mobile concepts are one responsive product, not separate pages.
- Imported files are read-only references. Product changes belong in the
  application and its tests.

See `docs/UI_IMPLEMENTATION_PLAN.md` and `docs/COORDINATION.md` for ownership,
sequencing, and acceptance criteria.
