# AI Usage Dashboard

A small, local-only tracker for AI-assisted work. It uses Python's standard library, stores data in SQLite, and generates a standalone HTML report. No server or third-party packages are required.

## Requirements

- Windows 10/11
- Python 3.10 or newer (`py --version`)

## Quick start (PowerShell)

```powershell
Set-Location 'D:\code\projects\ai_dashboard'
py .\ai_dashboard.py init
py .\ai_dashboard.py seed
py .\ai_dashboard.py report
Start-Process .\dashboard.html
```

The default database is `data\ai_dashboard.db`. The `seed` command adds one sample MusicDB task; omit it if you want an empty database.

## CLI

Add a task (only `--task-name` is required):

```powershell
py .\ai_dashboard.py add `
  --task-name 'Implement parser fix' `
  --project-path 'D:\Music\MusicDB' `
  --ai-tool 'Codex' `
  --model 'GPT-5' `
  --speed 'High' `
  --effort 'Medium' `
  --delegated-to 'Google Jules' `
  --start-time '2026-07-15T13:00:00-05:00' `
  --outcome 'In progress' `
  --pr-branch-link 'feature/parser-fix' `
  --token-cost-notes 'Medium context; no exact cost captured' `
  --next-action 'Run parser tests'
```

List and update tasks:

```powershell
py .\ai_dashboard.py list
py .\ai_dashboard.py update 1 --end-time '2026-07-15T14:10:00-05:00' --outcome 'Completed'
```

Regenerate the dashboard after changes:

```powershell
py .\ai_dashboard.py report --output .\dashboard.html
Start-Process .\dashboard.html
```

CSV backup, export, and import:

```powershell
py .\ai_dashboard.py export-csv --output .\ai_tasks.csv
py .\ai_dashboard.py --db .\data\imported.db import-csv .\ai_tasks.csv
```

Use `py .\ai_dashboard.py <command> --help` to see every field.

## Tests

```powershell
Set-Location 'D:\code\projects\ai_dashboard'
py -m unittest discover -s .\tests -v
```

## Practical usage guidance

- Use **High speed / Medium effort** for scaffolding, architecture choices, unfamiliar debugging, or changes spanning several files.
- Drop to **High speed / Low effort** for routine entries, report generation, formatting, and small mechanical fixes after the structure is stable.
- Delegate independent, well-specified tasks when another tool has unique access (for example, Jules for asynchronous GitHub work or Copilot for editor-local completion). Keep integration and final verification with one owner.
- Record a token/context warning when a task has accumulated many unrelated objectives, large logs, or several revisions. Split it into a new task before the working context becomes hard to verify.
- Cost values are intentionally notes rather than computed totals because providers expose different usage and pricing data. Record the source and date when you enter an estimate.

## Files

- `ai_dashboard.py` — CLI, SQLite schema, CSV operations, and report generator
- `tests\test_dashboard.py` — standard-library smoke tests
- `AGENTS.md` — multi-agent working agreement and ownership rules
- `docs\COORDINATION.md` — assignments, handoffs, and integration status
- `docs\UI_IMPLEMENTATION_PLAN.md` — Stitch adaptation sequence and assignment contracts
- `docs\agent_prompts\` — copy-paste onboarding prompts for Antigravity and Jules
- `docs\design\stitch\` — exported Stitch screen/code references and design tokens
- `data\ai_dashboard.db` — generated local database (not committed)
- `dashboard.html` — generated local report (not committed)
