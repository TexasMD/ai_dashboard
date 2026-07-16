#!/usr/bin/env python3
"""Local SQLite-backed AI usage dashboard."""

from __future__ import annotations

import argparse
import csv
import html
import sqlite3
from datetime import datetime
from pathlib import Path

FIELDS = [
    "task_name", "project_path", "ai_tool", "model", "speed", "effort",
    "delegated_to", "start_time", "end_time", "outcome", "pr_branch_link",
    "token_cost_notes", "next_action",
]

SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_name TEXT NOT NULL,
    project_path TEXT NOT NULL DEFAULT '',
    ai_tool TEXT NOT NULL DEFAULT '',
    model TEXT NOT NULL DEFAULT '',
    speed TEXT NOT NULL DEFAULT '',
    effort TEXT NOT NULL DEFAULT '',
    delegated_to TEXT NOT NULL DEFAULT '',
    start_time TEXT NOT NULL DEFAULT '',
    end_time TEXT NOT NULL DEFAULT '',
    outcome TEXT NOT NULL DEFAULT '',
    pr_branch_link TEXT NOT NULL DEFAULT '',
    token_cost_notes TEXT NOT NULL DEFAULT '',
    next_action TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
)
"""


def connect(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute(SCHEMA)
    return db


def elapsed(start: str, end: str) -> str:
    if not start or not end:
        return ""
    try:
        seconds = int((datetime.fromisoformat(end) - datetime.fromisoformat(start)).total_seconds())
    except ValueError:
        return ""
    hours, remainder = divmod(max(seconds, 0), 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def add_task(db: sqlite3.Connection, values: dict[str, str]) -> int:
    columns = ", ".join(FIELDS)
    marks = ", ".join("?" for _ in FIELDS)
    cursor = db.execute(
        f"INSERT INTO tasks ({columns}) VALUES ({marks})",
        [values.get(field, "") for field in FIELDS],
    )
    db.commit()
    return int(cursor.lastrowid)


def print_tasks(rows: list[sqlite3.Row]) -> None:
    if not rows:
        print("No tasks found.")
        return
    print(f"{'ID':>3}  {'TASK':30}  {'TOOL':14}  {'STATUS/OUTCOME':30}  ELAPSED")
    for row in rows:
        print(f"{row['id']:>3}  {row['task_name'][:30]:30}  {row['ai_tool'][:14]:14}  "
              f"{row['outcome'][:30]:30}  {elapsed(row['start_time'], row['end_time'])}")


def export_csv(db: sqlite3.Connection, path: Path) -> None:
    rows = db.execute("SELECT * FROM tasks ORDER BY id").fetchall()
    columns = ["id", *FIELDS, "elapsed", "created_at", "updated_at"]
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        for row in rows:
            item = dict(row)
            item["elapsed"] = elapsed(row["start_time"], row["end_time"])
            writer.writerow({column: item.get(column, "") for column in columns})


def import_csv(db: sqlite3.Connection, path: Path) -> int:
    count = 0
    with path.open(newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            if not row.get("task_name"):
                continue
            add_task(db, row)
            count += 1
    return count


def render_dashboard(db: sqlite3.Connection, path: Path) -> None:
    import json
    rows = db.execute("SELECT * FROM tasks ORDER BY id DESC").fetchall()
    
    tasks_list = []
    for row in rows:
        tasks_list.append({
            "id": row["id"],
            "task_name": str(row["task_name"] or ""),
            "project_path": str(row["project_path"] or ""),
            "ai_tool": str(row["ai_tool"] or ""),
            "model": str(row["model"] or ""),
            "speed": str(row["speed"] or ""),
            "effort": str(row["effort"] or ""),
            "delegated_to": str(row["delegated_to"] or ""),
            "start_time": str(row["start_time"] or ""),
            "end_time": str(row["end_time"] or ""),
            "outcome": str(row["outcome"] or ""),
            "pr_branch_link": str(row["pr_branch_link"] or ""),
            "token_cost_notes": str(row["token_cost_notes"] or ""),
            "next_action": str(row["next_action"] or ""),
            "elapsed": elapsed(row["start_time"], row["end_time"]),
        })
    
    escaped_tasks_json = html.escape(json.dumps(tasks_list))
    generated_time = datetime.now().astimezone().isoformat(timespec='seconds')
    
    document = f"""<!doctype html>
<html lang="en" class="dark">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>AI Architect | Usage Dashboard</title>
  <style>
    /* RESET & SYSTEM VARS */
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    
    :root {{
      --color-bg: #0b1326;
      --color-surface: #0b1326;
      --color-surface-container-lowest: #060e20;
      --color-surface-container-low: #131b2e;
      --color-surface-container: #171f33;
      --color-surface-container-high: #222a3d;
      --color-surface-container-highest: #2d3449;
      --color-on-surface: #dae2fd;
      --color-on-surface-variant: #c2c6d6;
      --color-outline: #8c909f;
      --color-outline-variant: #424754;
      --color-primary: #adc6ff;
      --color-on-primary: #002e6a;
      --color-primary-container: #4d8eff;
      --color-on-primary-container: #00285d;
      --color-secondary: #b7c8e1;
      --color-on-secondary: #213145;
      --color-secondary-container: #3a4a5f;
      --color-on-secondary-container: #a9bad3;
      --color-tertiary: #ffb786;
      --color-on-tertiary: #502400;
      --color-error: #ffb4ab;
      --color-on-error: #690005;
      --color-error-container: #93000a;
      --color-on-error-container: #ffdad6;
      
      --font-sans: 'Inter', system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      
      --sidebar-width: 240px;
      --toolbar-height: 40px;
      --spacing-unit: 4px;
    }}
    
    body {{
      background-color: var(--color-bg);
      color: var(--color-on-surface);
      font-family: var(--font-sans);
      display: flex;
      height: 100vh;
      width: 100vw;
      overflow: hidden;
    }}
    
    /* SCROLLBARS */
    ::-webkit-scrollbar {{
      width: 6px;
      height: 6px;
    }}
    ::-webkit-scrollbar-track {{
      background: var(--color-surface-container-lowest);
    }}
    ::-webkit-scrollbar-thumb {{
      background: var(--color-outline-variant);
      border-radius: 3px;
    }}
    ::-webkit-scrollbar-thumb:hover {{
      background: var(--color-outline);
    }}
    
    /* LANDMARKS */
    aside {{
      width: var(--sidebar-width);
      background-color: var(--color-surface-container-low);
      border-right: 1px solid var(--color-outline-variant);
      display: flex;
      flex-direction: column;
      flex-shrink: 0;
    }}
    
    main {{
      flex: 1;
      display: flex;
      flex-direction: column;
      min-width: 0;
      background-color: var(--color-bg);
    }}
    
    header {{
      height: var(--toolbar-height);
      border-bottom: 1px solid var(--color-outline-variant);
      background-color: var(--color-surface);
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 0 12px;
      flex-shrink: 0;
    }}
    
    .icon {{
      width: 16px;
      height: 16px;
      stroke: currentColor;
      fill: none;
      vertical-align: middle;
      display: inline-block;
    }}
    
    /* SIDEBAR NAVIGATION */
    .brand-section {{
      padding: 16px;
      display: flex;
      align-items: center;
      gap: 8px;
      border-bottom: 1px solid var(--color-outline-variant);
      margin-bottom: 12px;
    }}
    .brand-logo {{
      width: 28px;
      height: 28px;
      background: var(--color-primary);
      border-radius: 4px;
      display: flex;
      align-items: center;
      justify-content: center;
      color: var(--color-on-primary);
      flex-shrink: 0;
    }}
    .brand-logo .icon {{
      width: 18px;
      height: 18px;
    }}
    .brand-text {{
      display: flex;
      flex-direction: column;
    }}
    .brand-title {{
      font-size: 14px;
      font-weight: 700;
      letter-spacing: -0.01em;
      color: var(--color-on-surface);
      line-height: 1.2;
    }}
    .brand-version {{
      font-size: 9px;
      color: var(--color-on-surface-variant);
      opacity: 0.6;
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }}
    
    .nav-links {{
      display: flex;
      flex-direction: column;
      gap: 2px;
      padding: 0 8px;
    }}
    .nav-item {{
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 8px 12px;
      color: var(--color-on-surface-variant);
      text-decoration: none;
      font-size: 12px;
      font-weight: 500;
      border-radius: 4px;
      transition: background-color 0.15s, color 0.15s;
    }}
    .nav-item:hover {{
      background-color: var(--color-surface-container-high);
      color: var(--color-on-surface);
    }}
    .nav-item.active {{
      color: var(--color-primary);
      font-weight: 700;
      background-color: rgba(173, 198, 255, 0.08);
      border-left: 2px solid var(--color-primary);
      border-radius: 0 4px 4px 0;
    }}
    
    .sidebar-footer {{
      margin-top: auto;
      padding: 12px 16px;
      border-top: 1px solid var(--color-outline-variant);
      display: flex;
      flex-direction: column;
      gap: 6px;
    }}
    
    /* HEADER STYLES */
    .header-left {{
      display: flex;
      align-items: center;
      gap: 16px;
    }}
    .header-title {{
      font-size: 14px;
      font-weight: 700;
      color: var(--color-on-surface);
    }}
    .search-wrapper {{
      display: flex;
      align-items: center;
      background-color: var(--color-surface-container-high);
      border: 1px solid var(--color-outline-variant);
      border-radius: 4px;
      padding: 2px 8px;
      height: 28px;
      gap: 6px;
    }}
    .search-input {{
      background: transparent;
      border: none;
      outline: none;
      color: var(--color-on-surface);
      font-size: 11px;
      width: 180px;
    }}
    .search-input::placeholder {{
      color: var(--color-on-surface-variant);
      opacity: 0.6;
    }}
    
    .header-right {{
      display: flex;
      align-items: center;
      gap: 16px;
    }}
    .header-actions {{
      display: flex;
      align-items: center;
      gap: 12px;
      border-right: 1px solid var(--color-outline-variant);
      padding-right: 16px;
    }}
    .icon-btn {{
      background: transparent;
      border: none;
      color: var(--color-on-surface-variant);
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 4px;
      border-radius: 4px;
      transition: color 0.15s;
    }}
    .icon-btn:hover {{
      color: var(--color-primary);
    }}
    .add-task-btn {{
      background-color: var(--color-primary);
      color: var(--color-on-primary);
      border: none;
      border-radius: 4px;
      padding: 4px 12px;
      font-size: 11px;
      font-weight: 700;
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 4px;
      height: 28px;
    }}
    
    /* FILTER TOOLBAR */
    .filter-toolbar {{
      height: var(--toolbar-height);
      background-color: var(--color-surface-container-low);
      border-bottom: 1px solid var(--color-outline-variant);
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 0 12px;
      flex-shrink: 0;
    }}
    .filters-group {{
      display: flex;
      align-items: center;
      gap: 16px;
    }}
    .filter-item {{
      display: flex;
      align-items: center;
      gap: 6px;
      font-size: 10px;
      color: var(--color-on-surface-variant);
      text-transform: uppercase;
      font-weight: 600;
      letter-spacing: 0.05em;
    }}
    .filter-select {{
      background: transparent;
      border: none;
      color: var(--color-primary);
      font-size: 11px;
      font-weight: 700;
      outline: none;
      cursor: pointer;
      padding: 2px 4px;
      border-radius: 2px;
    }}
    .filter-select:focus-visible {{
      background-color: var(--color-surface-container-high);
    }}
    
    .divider {{
      width: 1px;
      height: 16px;
      background-color: var(--color-outline-variant);
    }}
    
    /* METRICS STRIP */
    .metrics-strip {{
      display: grid;
      grid-template-columns: repeat(6, 1fr);
      background-color: var(--color-surface-container-lowest);
      border-bottom: 1px solid var(--color-outline-variant);
      flex-shrink: 0;
    }}
    .metric-card {{
      padding: 10px 16px;
      border-right: 1px solid var(--color-outline-variant);
      display: flex;
      flex-direction: column;
      justify-content: center;
    }}
    .metric-card:last-child {{
      border-right: none;
    }}
    .metric-label {{
      font-size: 9px;
      color: var(--color-on-surface-variant);
      text-transform: uppercase;
      font-weight: 600;
      letter-spacing: 0.05em;
      margin-bottom: 2px;
    }}
    .metric-value {{
      font-size: 20px;
      font-weight: 700;
      color: var(--color-on-surface);
      line-height: 1.2;
    }}
    .metric-value.primary {{ color: var(--color-primary); }}
    .metric-value.secondary {{ color: var(--color-secondary); }}
    .metric-value.tertiary {{ color: var(--color-tertiary); }}
    .metric-value.mono {{ font-family: var(--font-mono); }}
    .metric-value.unavailable {{ color: var(--color-outline); font-size: 11px; font-style: italic; font-weight: normal; }}
    
    .delegated-progress-container {{
      display: flex;
      align-items: center;
      gap: 8px;
      margin-top: 4px;
    }}
    .progress-bar-bg {{
      flex: 1;
      height: 4px;
      background-color: var(--color-surface-container-highest);
      border-radius: 2px;
      overflow: hidden;
    }}
    .progress-bar-fill {{
      height: 100%;
      background-color: var(--color-tertiary);
      width: 0%;
      transition: width 0.3s;
    }}
    
    /* CONTENT GRID */
    .content-container {{
      flex: 1;
      padding: 8px;
      overflow-y: auto;
      background-color: var(--color-surface-container-lowest);
    }}
    .grid-layout {{
      display: grid;
      grid-template-columns: repeat(12, 1fr);
      gap: 8px;
    }}
    
    .panel {{
      background-color: var(--color-surface);
      border: 1px solid var(--color-outline-variant);
      border-radius: 4px;
      display: flex;
      flex-direction: column;
    }}
    .panel-header {{
      height: 36px;
      border-bottom: 1px solid var(--color-outline-variant);
      padding: 0 12px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      background-color: var(--color-surface-container-low);
      border-radius: 3px 3px 0 0;
      flex-shrink: 0;
    }}
    .panel-title {{
      font-size: 10px;
      font-weight: 700;
      color: var(--color-on-surface-variant);
      text-transform: uppercase;
      letter-spacing: 0.05em;
      display: flex;
      align-items: center;
      gap: 6px;
    }}
    
    .col-span-8 {{ grid-column: span 8 / span 8; }}
    .col-span-4 {{ grid-column: span 4 / span 4; }}
    
    /* RECENT ACTIVITY TABLE */
    .table-wrapper {{
      overflow-x: auto;
      flex: 1;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 12px;
      text-align: left;
    }}
    th {{
      font-size: 10px;
      color: var(--color-on-surface-variant);
      text-transform: uppercase;
      font-weight: 600;
      padding: 8px 12px;
      border-bottom: 1px solid var(--color-outline-variant);
      background-color: var(--color-surface-container-low);
    }}
    td {{
      padding: 8px 12px;
      border-bottom: 1px solid rgba(66, 71, 84, 0.3);
      vertical-align: middle;
    }}
    tr:last-child td {{
      border-bottom: none;
    }}
    tr.hoverable:hover {{
      background-color: var(--color-surface-container-high);
    }}
    
    .mono-cell {{
      font-family: var(--font-mono);
      font-size: 11px;
    }}
    
    /* BADGES */
    .status-badge {{
      display: inline-block;
      padding: 2px 6px;
      font-size: 9px;
      font-weight: 700;
      border-radius: 2px;
      text-transform: uppercase;
      font-family: var(--font-mono);
    }}
    .status-badge.active {{
      background-color: rgba(255, 183, 134, 0.15);
      color: var(--color-tertiary);
      border: 1px solid var(--color-tertiary);
    }}
    .status-badge.completed {{
      background-color: rgba(183, 200, 225, 0.15);
      color: var(--color-secondary);
      border: 1px solid var(--color-secondary);
    }}
    
    /* PROGRESS BAR CHART LISTS */
    .chart-list {{
      padding: 12px;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }}
    .chart-item {{
      display: flex;
      flex-direction: column;
      gap: 4px;
    }}
    .chart-item-header {{
      display: flex;
      justify-content: space-between;
      font-size: 11px;
      color: var(--color-on-surface);
    }}
    .chart-item-bar-wrapper {{
      height: 8px;
      background-color: var(--color-surface-container-high);
      border-radius: 4px;
      overflow: hidden;
    }}
    .chart-item-bar {{
      height: 100%;
      border-radius: 4px;
      transition: width 0.3s;
    }}
    .chart-item-bar.primary {{ background-color: var(--color-primary); }}
    .chart-item-bar.secondary {{ background-color: var(--color-secondary); }}
    .chart-item-bar.tertiary {{ background-color: var(--color-tertiary); }}
    
    /* PROJECT HORIZONTAL CHART */
    .project-chart-item {{
      display: flex;
      align-items: center;
      gap: 12px;
      font-size: 11px;
    }}
    .project-name {{
      width: 120px;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      color: var(--color-on-surface);
    }}
    .project-bar-container {{
      flex: 1;
      height: 16px;
      background-color: var(--color-surface-container-high);
      border: 1px solid var(--color-outline-variant);
      position: relative;
      overflow: hidden;
      border-radius: 2px;
    }}
    .project-bar-fill {{
      height: 100%;
      background-color: rgba(173, 198, 255, 0.25);
      width: 0%;
      transition: width 0.3s;
    }}
    .project-bar-label {{
      position: absolute;
      right: 6px;
      top: 0;
      font-size: 9px;
      font-family: var(--font-mono);
      line-height: 14px;
      color: var(--color-on-surface);
    }}
    
    /* SYSTEM FOOTER */
    footer {{
      height: 24px;
      background-color: var(--color-surface-container-lowest);
      border-top: 1px solid var(--color-outline-variant);
      padding: 0 12px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      font-size: 9px;
      color: var(--color-outline);
      text-transform: uppercase;
      letter-spacing: 0.05em;
      flex-shrink: 0;
    }}
    .footer-left {{
      display: flex;
      align-items: center;
      gap: 16px;
    }}
    .status-pip {{
      width: 6px;
      height: 6px;
      background-color: #55c470;
      border-radius: 50%;
      display: inline-block;
    }}
    
    /* ZERO TASK STATE */
    .empty-hero {{
      text-align: center;
      padding: 64px 16px;
      max-width: 540px;
      margin: 80px auto;
    }}
    .empty-hero-icon {{
      width: 64px;
      height: 64px;
      background-color: rgba(173, 198, 255, 0.08);
      border: 1px solid rgba(173, 198, 255, 0.2);
      border-radius: 8px;
      display: flex;
      align-items: center;
      justify-content: center;
      color: var(--color-primary);
      margin: 0 auto 24px;
    }}
    .empty-hero-icon svg {{
      width: 32px;
      height: 32px;
    }}
    .empty-hero-title {{
      font-size: 18px;
      font-weight: 700;
      margin-bottom: 8px;
      color: var(--color-on-surface);
    }}
    .empty-hero-desc {{
      font-size: 12px;
      color: var(--color-on-surface-variant);
      margin-bottom: 24px;
      line-height: 1.5;
    }}
    
    .bento-actions {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 1px;
      background-color: var(--color-outline-variant);
      border: 1px solid var(--color-outline-variant);
      border-radius: 4px;
      text-align: left;
    }}
    .bento-card {{
      background-color: var(--color-surface-container);
      padding: 16px;
      transition: background-color 0.15s;
      text-decoration: none;
      color: inherit;
    }}
    .bento-card:hover {{
      background-color: var(--color-surface-container-high);
    }}
    .bento-card.col-span-2 {{
      grid-column: span 2;
    }}
    .bento-title {{
      font-size: 12px;
      font-weight: 700;
      color: var(--color-on-surface);
      margin-bottom: 4px;
      display: flex;
      align-items: center;
      gap: 6px;
    }}
    .bento-desc {{
      font-size: 11px;
      color: var(--color-on-surface-variant);
      line-height: 1.4;
    }}
    
    /* COLLAPSIBLE SIDEBAR TOGGLE & BOTTOM NAV FOR RESPONSIVE */
    .bottom-nav {{
      display: none;
      position: fixed;
      bottom: 0;
      left: 0;
      right: 0;
      height: 56px;
      background-color: var(--color-surface-container-low);
      border-top: 1px solid var(--color-outline-variant);
      z-index: 100;
      align-items: center;
      justify-content: space-around;
      padding-bottom: env(safe-area-inset-bottom);
    }}
    .bottom-nav-item {{
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 2px;
      color: var(--color-on-surface-variant);
      opacity: 0.6;
      text-decoration: none;
      font-size: 10px;
      font-weight: 600;
    }}
    .bottom-nav-item.active {{
      color: var(--color-primary);
      opacity: 1;
    }}
    
    /* RESPONSIVE LAYOUT */
    @media (max-width: 768px) {{
      body {{
        flex-direction: column;
        overflow-y: auto;
        height: auto;
      }}
      aside {{
        display: none;
      }}
      main {{
        height: auto;
        min-height: 100vh;
        padding-bottom: 56px;
      }}
      .metrics-strip {{
        grid-template-columns: repeat(2, 1fr);
      }}
      .metric-card {{
        border-right: none;
        border-bottom: 1px solid var(--color-outline-variant);
      }}
      .metric-card:nth-child(even) {{
        border-left: 1px solid var(--color-outline-variant);
      }}
      .grid-layout {{
        grid-template-columns: 1fr;
      }}
      .col-span-8, .col-span-4 {{
        grid-column: span 12 / span 12;
      }}
      .bottom-nav {{
        display: flex;
      }}
      header {{
        position: sticky;
        top: 0;
        z-index: 50;
      }}
      .filter-toolbar {{
        flex-direction: column;
        height: auto;
        padding: 8px 12px;
        align-items: flex-start;
        gap: 8px;
      }}
      .filters-group {{
        flex-wrap: wrap;
        gap: 12px;
      }}
      .project-name {{
        width: 80px;
      }}
      .bento-actions {{
        grid-template-columns: 1fr;
      }}
      .bento-card.col-span-2 {{
        grid-column: span 1;
      }}
    }}
    
    /* ACCESSIBILITY & MOTION */
    @media (prefers-reduced-motion: reduce) {{
      * {{
        animation: none !important;
        transition: none !important;
      }}
    }}
    .focusable:focus-visible {{
      outline: 2px solid var(--color-primary);
      outline-offset: -2px;
    }}
  </style>
</head>
<body class="select-none">

  <!-- SIDEBAR NAVIGATION -->
  <aside>
    <div class="brand-section">
      <div class="brand-logo">
        <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
          <rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect>
          <line x1="9" y1="3" x2="9" y2="21"></line>
          <line x1="9" y1="9" x2="21" y2="9"></line>
          <line x1="9" y1="15" x2="21" y2="15"></line>
        </svg>
      </div>
      <div class="brand-text">
        <span class="brand-title">AI Architect</span>
        <span class="brand-version">v0.9.4-alpha</span>
      </div>
    </div>
    
    <nav class="nav-links">
      <a href="#" class="nav-item active focusable">
        <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <rect x="3" y="3" width="7" height="9"></rect>
          <rect x="14" y="3" width="7" height="5"></rect>
          <rect x="14" y="12" width="7" height="9"></rect>
          <rect x="3" y="16" width="7" height="5"></rect>
        </svg>
        <span>Overview</span>
      </a>
      <a href="#" class="nav-item focusable">
        <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
          <polyline points="14 2 14 8 20 8"></polyline>
          <line x1="16" y1="13" x2="8" y2="13"></line>
          <line x1="16" y1="17" x2="8" y2="17"></line>
          <polyline points="10 9 9 9 8 9"></polyline>
        </svg>
        <span>Tasks</span>
      </a>
      <a href="#" class="nav-item focusable">
        <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <line x1="18" y1="20" x2="18" y2="10"></line>
          <line x1="12" y1="20" x2="12" y2="4"></line>
          <line x1="6" y1="20" x2="6" y2="14"></line>
        </svg>
        <span>Reports</span>
      </a>
      <a href="#" class="nav-item focusable">
        <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M9 21h6"></path>
          <path d="M9 17h6"></path>
          <path d="M12 2v1a5 5 0 0 0-5 5v3.586a1 1 0 0 1-.293.707l-1.414 1.414A1 1 0 0 0 6 18h12a1 1 0 0 0 .707-1.707l-1.414-1.414a1 1 0 0 1-.293-.707V8a5 5 0 0 0-5-5z"></path>
        </svg>
        <span>Recommendations</span>
      </a>
      <a href="#" class="nav-item focusable">
        <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <circle cx="12" cy="12" r="3"></circle>
          <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"></path>
        </svg>
        <span>Settings</span>
      </a>
    </nav>
    
    <div class="sidebar-footer">
      <a href="#" class="nav-item focusable" style="padding: 6px 12px;">
        <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <line x1="4" y1="21" x2="4" y2="14"></line>
          <line x1="4" y1="10" x2="4" y2="3"></line>
          <line x1="12" y1="21" x2="12" y2="12"></line>
          <line x1="12" y1="8" x2="12" y2="3"></line>
          <line x1="20" y1="21" x2="20" y2="16"></line>
          <line x1="20" y1="12" x2="20" y2="3"></line>
          <line x1="1" y1="14" x2="7" y2="14"></line>
          <line x1="9" y1="8" x2="15" y2="8"></line>
          <line x1="17" y1="16" x2="23" y2="16"></line>
        </svg>
        <span>Local Network</span>
      </a>
      <a href="#" class="nav-item focusable" style="padding: 6px 12px;">
        <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"></path>
          <path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"></path>
        </svg>
        <span>Documentation</span>
      </a>
    </div>
  </aside>

  <!-- MAIN WORKSPACE -->
  <main>
    <!-- TOP NAVIGATION BAR -->
    <header>
      <div class="header-left">
        <span class="header-title">AI Usage Dashboard</span>
        <div class="search-wrapper">
          <svg class="icon" style="color: var(--color-on-surface-variant);" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="11" cy="11" r="8"></circle>
            <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
          </svg>
          <input type="text" id="search-input" class="search-input focusable" placeholder="Search tasks...">
        </div>
      </div>
      
      <div class="header-right">
        <div class="header-actions">
          <button class="icon-btn focusable" title="QR Code">
            <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <rect x="3" y="3" width="7" height="7"></rect>
              <rect x="14" y="3" width="7" height="7"></rect>
              <rect x="14" y="14" width="7" height="7"></rect>
              <rect x="3" y="14" width="7" height="7"></rect>
              <line x1="7" y1="7" x2="7" y2="7.01"></line>
              <line x1="17" y1="7" x2="17" y2="7.01"></line>
              <line x1="17" y1="17" x2="17" y2="17.01"></line>
              <line x1="7" y1="17" x2="7" y2="17.01"></line>
            </svg>
          </button>
          <button class="icon-btn focusable" title="Notifications" style="position: relative;">
            <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"></path>
              <path d="M13.73 21a2 2 0 0 1-3.46 0"></path>
            </svg>
            <span style="position: absolute; top: 2px; right: 2px; width: 6px; height: 6px; background-color: var(--color-error); border-radius: 50%;"></span>
          </button>
          <button class="icon-btn focusable" title="Profile">
            <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path>
              <circle cx="12" cy="7" r="4"></circle>
            </svg>
          </button>
        </div>
        <button class="add-task-btn focusable" onclick="alert('Interactive adding is currently unassigned (UI-001B boundary). Use the CLI to log tasks.')">
          <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
            <line x1="12" y1="5" x2="12" y2="19"></line>
            <line x1="5" y1="12" x2="19" y2="12"></line>
          </svg>
          <span>Add Task</span>
        </button>
      </div>
    </header>
    
    <!-- DYNAMIC VIEW AREA -->
    <div id="normal-view" style="display: none; flex: 1; display: flex; flex-direction: column; overflow: hidden;">
      
      <!-- FILTER TOOLBAR -->
      <div class="filter-toolbar">
        <div class="filters-group">
          <div class="filter-item">
            <span>Project:</span>
            <select id="project-filter" class="filter-select focusable">
              <option value="ALL">All Projects</option>
            </select>
          </div>
          <div class="divider"></div>
          <div class="filter-item">
            <span>AI Tool:</span>
            <select id="tool-filter" class="filter-select focusable">
              <option value="ALL">All AI Tools</option>
            </select>
          </div>
          <div class="divider"></div>
          <div class="filter-item">
            <span>Status:</span>
            <select id="status-filter" class="filter-select focusable">
              <option value="ALL">All Statuses</option>
              <option value="ACTIVE">Active</option>
              <option value="COMPLETED">Completed</option>
              <option value="DELEGATED">Delegated</option>
            </select>
          </div>
        </div>
      </div>
      
      <!-- COMPACT METRIC STRIP -->
      <div class="metrics-strip">
        <div class="metric-card">
          <span class="metric-label">Active Tasks</span>
          <span id="m-active-tasks" class="metric-value primary">0</span>
        </div>
        <div class="metric-card">
          <span class="metric-label">Completed</span>
          <span id="m-completed" class="metric-value">0</span>
        </div>
        <div class="metric-card">
          <span class="metric-label">Total Elapsed</span>
          <span id="m-total-elapsed" class="metric-value secondary mono">0h 0m</span>
        </div>
        <div class="metric-card">
          <span class="metric-label">Delegated</span>
          <div class="delegated-progress-container">
            <span id="m-delegated-percent" class="metric-value mono">0%</span>
            <div class="progress-bar-bg">
              <div id="m-delegated-fill" class="progress-bar-fill"></div>
            </div>
          </div>
        </div>
        <div class="metric-card">
          <span class="metric-label">Est. Cost</span>
          <span class="metric-value unavailable">Unavailable</span>
        </div>
        <div class="metric-card">
          <span class="metric-label">Context Risk</span>
          <span class="metric-value unavailable">Unavailable</span>
        </div>
      </div>
      
      <!-- GRID PANELS -->
      <div class="content-container">
        <div class="grid-layout">
          <!-- Recent Task Activity Panel -->
          <section class="panel col-span-8">
            <header class="panel-header">
              <h3 class="panel-title">
                <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                  <polyline points="14 2 14 8 20 8"></polyline>
                  <line x1="16" y1="13" x2="8" y2="13"></line>
                  <line x1="16" y1="17" x2="8" y2="17"></line>
                  <polyline points="10 9 9 9 8 9"></polyline>
                </svg>
                <span>Recent Task Activity</span>
              </h3>
            </header>
            <div class="table-wrapper">
              <table>
                <thead>
                  <tr>
                    <th>Task Name</th>
                    <th>Project Path</th>
                    <th>AI Tool</th>
                    <th>Duration</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody id="tasks-table-body">
                  <!-- JS Rendered rows -->
                </tbody>
              </table>
            </div>
          </section>
          
          <!-- Column side panels -->
          <div class="col-span-4" style="display: flex; flex-direction: column; gap: 8px;">
            <!-- Usage by AI Tool -->
            <section class="panel">
              <header class="panel-header">
                <h3 class="panel-title">
                  <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline>
                  </svg>
                  <span>Usage by AI Tool</span>
                </h3>
              </header>
              <div id="tool-chart-list" class="chart-list">
                <!-- JS Rendered bar charts -->
              </div>
            </section>
            
            <!-- Usage by Project -->
            <section class="panel">
              <header class="panel-header">
                <h3 class="panel-title">
                  <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"></path>
                  </svg>
                  <span>Usage by Project</span>
                </h3>
              </header>
              <div id="project-chart-list" class="chart-list">
                <!-- JS Rendered horizontal charts -->
              </div>
            </section>
          </div>
        </div>
      </div>
    </div>
    
    <!-- EMPTY STATE HERO -->
    <div id="empty-hero" style="display: none;">
      <div class="empty-hero">
        <div class="empty-hero-icon">
          <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <polyline points="22 12 16 12 14 15 10 15 8 12 2 12"></polyline>
            <path d="M5.45 5.11L2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"></path>
          </svg>
        </div>
        <h2 class="empty-hero-title">Welcome to AI Manager</h2>
        <p class="empty-hero-desc">
          The local operational hub for tracking AI-assisted work. No tasks have been logged in this database yet. Create your first task using the CLI to initialize.
        </p>
        
        <div class="bento-actions">
          <div class="bento-card col-span-2">
            <h3 class="bento-title">
              <svg class="icon" style="color: var(--color-primary);" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="16"></line><line x1="8" y1="12" x2="16" y2="12"></line>
              </svg>
              <span>Add Your First Task</span>
            </h3>
            <p class="bento-desc">Use the local CLI terminal command: <br><code style="font-family: var(--font-mono); color: var(--color-primary); background-color: var(--color-surface-container-lowest); padding: 1px 4px; border-radius: 2px;">py .\ai_dashboard.py add --task-name "My first task"</code></p>
          </div>
          <a href="#" class="bento-card focusable" onclick="alert('Database connection is managed by CLI parameters. See README.md.')">
            <h4 class="bento-title">
              <svg class="icon" style="color: var(--color-secondary);" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <ellipse cx="12" cy="5" rx="9" ry="3"></ellipse><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"></path><path d="M3 12c0 1.66 4 3 9 3s9-1.34 9-3"></path>
              </svg>
              <span>Database</span>
            </h4>
            <p class="bento-desc">Stores records offline in `data/ai_dashboard.db`.</p>
          </a>
        </div>
      </div>
    </div>
    
    <!-- SYSTEM FOOTER -->
    <footer>
      <div class="footer-left">
        <span>
          <span class="status-pip"></span> Engine: Local-Only
        </span>
        <span>Generated: {generated_time}</span>
      </div>
      <div>
        <span>SQLite Local Storage</span>
      </div>
    </footer>
    
    <!-- PHONE VIEW NAVIGATION SHELL -->
    <nav class="bottom-nav">
      <a href="#" class="bottom-nav-item active focusable">
        <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <rect x="3" y="3" width="7" height="9"></rect>
          <rect x="14" y="3" width="7" height="5"></rect>
          <rect x="14" y="12" width="7" height="9"></rect>
          <rect x="3" y="16" width="7" height="5"></rect>
        </svg>
        <span>Overview</span>
      </a>
      <a href="#" class="bottom-nav-item focusable" onclick="alert('Task Management UI is unassigned (UI-001B backlog).')">
        <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
          <polyline points="14 2 14 8 20 8"></polyline>
        </svg>
        <span>Tasks</span>
      </a>
      <a href="#" class="bottom-nav-item focusable" onclick="alert('Reports UI is unassigned (UI-001B backlog).')">
        <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <line x1="18" y1="20" x2="18" y2="10"></line>
          <line x1="12" y1="20" x2="12" y2="4"></line>
          <line x1="6" y1="20" x2="6" y2="14"></line>
        </svg>
        <span>Reports</span>
      </a>
      <a href="#" class="bottom-nav-item focusable" onclick="alert('Settings UI is unassigned (UI-001B backlog).')">
        <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <circle cx="12" cy="12" r="3"></circle>
          <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82V9a1.65 1.65 0 0 0 1.51 1"></path>
        </svg>
        <span>Settings</span>
      </a>
    </nav>
  </main>

  <!-- DATA SEED & CONTROLLER SCRIPT -->
  <div id="tasks-data" data-tasks="{escaped_tasks_json}" style="display:none;"></div>
  <script>
    (function() {{
      const rawData = document.getElementById('tasks-data').getAttribute('data-tasks');
      const TASKS_DATA = JSON.parse(rawData);
      
      // Elements
      const searchInput = document.getElementById('search-input');
      const projectFilter = document.getElementById('project-filter');
      const toolFilter = document.getElementById('tool-filter');
      const statusFilter = document.getElementById('status-filter');
      const tasksTableBody = document.getElementById('tasks-table-body');
      const emptyHero = document.getElementById('empty-hero');
      const normalView = document.getElementById('normal-view');
      
      // Metric elements
      const valActiveTasks = document.getElementById('m-active-tasks');
      const valCompleted = document.getElementById('m-completed');
      const valTotalElapsed = document.getElementById('m-total-elapsed');
      const valDelegatedPercent = document.getElementById('m-delegated-percent');
      const fillDelegated = document.getElementById('m-delegated-fill');
      
      // Lists
      const toolChartList = document.getElementById('tool-chart-list');
      const projectChartList = document.getElementById('project-chart-list');
      
      // HTML Escaping helper
      function escapeHtml(str) {{
        if (!str) return '';
        return str
          .replace(/&/g, '&amp;')
          .replace(/</g, '&lt;')
          .replace(/>/g, '&gt;')
          .replace(/"/g, '&quot;')
          .replace(/'/g, '&#039;');
      }}
      
      // Format duration from seconds
      function formatDuration(totalSeconds) {{
        const hours = Math.floor(totalSeconds / 3600);
        const minutes = Math.floor((totalSeconds % 3600) / 60);
        return `${{hours}}h ${{minutes}}m`;
      }}
      
      // Parse duration from ISO string
      function parseDuration(start, end) {{
        if (!start || !end) return 0;
        try {{
          const s = new Date(start);
          const e = new Date(end);
          if (isNaN(s.getTime()) || isNaN(e.getTime())) return 0;
          return Math.max(0, Math.floor((e - s) / 1000));
        }} catch (err) {{
          return 0;
        }}
      }}
      // Setup dynamic filters dropdown
      function setupFilters() {{
        const projects = new Set();
        const tools = new Set();
        
        TASKS_DATA.forEach(t => {{
          if (t.project_path) projects.add(t.project_path);
          if (t.ai_tool) tools.add(t.ai_tool);
        }});
        
        // Sort and add to selects
        [...projects].sort().forEach(p => {{
          const opt = document.createElement('option');
          opt.value = p;
          opt.textContent = p;
          projectFilter.appendChild(opt);
        }});
        
        [...tools].sort().forEach(t => {{
          const opt = document.createElement('option');
          opt.value = t;
          opt.textContent = t;
          toolFilter.appendChild(opt);
        }});
      }}
      
      // Render core dashboard view
      function updateDashboard() {{
        if (TASKS_DATA.length === 0) {{
          normalView.style.display = 'none';
          emptyHero.style.display = 'block';
          return;
        }}
        
        normalView.style.display = 'flex';
        emptyHero.style.display = 'none';
        
        const searchVal = searchInput.value.toLowerCase();
        const projVal = projectFilter.value;
        const toolVal = toolFilter.value;
        const statusVal = statusFilter.value;
        
        // Apply filters
        const filtered = TASKS_DATA.filter(t => {{
          // Search filter
          const matchSearch = !searchVal || 
            t.task_name.toLowerCase().includes(searchVal) ||
            t.project_path.toLowerCase().includes(searchVal) ||
            t.ai_tool.toLowerCase().includes(searchVal) ||
            t.outcome.toLowerCase().includes(searchVal);
            
          // Project filter
          const matchProj = projVal === 'ALL' || t.project_path === projVal;
          
          // Tool filter
          const matchTool = toolVal === 'ALL' || t.ai_tool === toolVal;
          
          // Status filter
          let matchStatus = true;
          const isActive = !t.end_time;
          if (statusVal === 'ACTIVE') {{
            matchStatus = isActive;
          }} else if (statusVal === 'COMPLETED') {{
            matchStatus = !isActive;
          }} else if (statusVal === 'DELEGATED') {{
            matchStatus = !!t.delegated_to;
          }}
          
          return matchSearch && matchProj && matchTool && matchStatus;
        }});
        
        // Update Metrics
        let activeCount = 0;
        let completedCount = 0;
        let delegatedCount = 0;
        let totalSeconds = 0;
        
        filtered.forEach(t => {{
          const isActive = !t.end_time;
          if (isActive) activeCount++;
          else completedCount++;
          
          if (t.delegated_to) delegatedCount++;
          
          totalSeconds += parseDuration(t.start_time, t.end_time);
        }});
        
        valActiveTasks.textContent = activeCount;
        valCompleted.textContent = completedCount;
        valTotalElapsed.textContent = formatDuration(totalSeconds);
        
        const delegatedPercent = filtered.length > 0 ? Math.round((delegatedCount / filtered.length) * 100) : 0;
        valDelegatedPercent.textContent = `${{delegatedPercent}}%`;
        fillDelegated.style.width = `${{delegatedPercent}}%`;
        
        // Render Recent Tasks Table (up to 50 rows)
        if (filtered.length === 0) {{
          tasksTableBody.innerHTML = '<tr><td colspan="5" style="text-align: center; color: var(--color-outline); padding: 24px;">No tasks match current filters.</td></tr>';
        }} else {{
          tasksTableBody.innerHTML = filtered.slice(0, 50).map(t => {{
            const isActive = !t.end_time;
            const statusText = isActive ? 'Active' : 'Completed';
            const statusClass = isActive ? 'active' : 'completed';
            const durationStr = isActive ? 'In progress' : t.elapsed || '00:00:00';
            
            return `<tr class="hoverable">
              <td style="font-weight: 600; color: var(--color-on-surface);">${{escapeHtml(t.task_name)}}</td>
              <td class="mono-cell" style="color: var(--color-on-surface-variant); opacity: 0.8;">${{escapeHtml(t.project_path)}}</td>
              <td>${{escapeHtml(t.ai_tool)}}</td>
              <td class="mono-cell">${{escapeHtml(durationStr)}}</td>
              <td><span class="status-badge ${{statusClass}}">${{statusText}}</span></td>
            </tr>`;
          }}).join('');
        }}
        
        // Update AI Tool counts list
        const toolsMap = {{}};
        filtered.forEach(t => {{
          if (t.ai_tool) {{
            toolsMap[t.ai_tool] = (toolsMap[t.ai_tool] || 0) + 1;
          }}
        }});
        const sortedTools = Object.entries(toolsMap).sort((a, b) => b[1] - a[1]);
        const maxToolCount = sortedTools[0]?.[1] || 1;
        
        if (sortedTools.length === 0) {{
          toolChartList.innerHTML = '<div style="font-size: 11px; color: var(--color-outline); text-align: center; padding: 12px 0;">No tools usage data.</div>';
        }} else {{
          toolChartList.innerHTML = sortedTools.map(([tool, count], idx) => {{
            const percent = Math.round((count / maxToolCount) * 100);
            const barClass = idx === 0 ? 'primary' : (idx === 1 ? 'secondary' : 'tertiary');
            return `<div class="chart-item">
              <div class="chart-item-header">
                <span>${{escapeHtml(tool)}}</span>
                <span class="mono-cell" style="font-weight: 600;">${{count}}</span>
              </div>
              <div class="chart-item-bar-wrapper">
                <div class="chart-item-bar ${{barClass}}" style="width: ${{percent}}%"></div>
              </div>
            </div>`;
          }}).join('');
        }}
        
        // Update Project counts list
        const projectsMap = {{}};
        filtered.forEach(t => {{
          if (t.project_path) {{
            projectsMap[t.project_path] = (projectsMap[t.project_path] || 0) + 1;
          }}
        }});
        const sortedProjects = Object.entries(projectsMap).sort((a, b) => b[1] - a[1]);
        const maxProjCount = sortedProjects[0]?.[1] || 1;
        
        if (sortedProjects.length === 0) {{
          projectChartList.innerHTML = '<div style="font-size: 11px; color: var(--color-outline); text-align: center; padding: 12px 0;">No projects data.</div>';
        }} else {{
          projectChartList.innerHTML = sortedProjects.map(([proj, count]) => {{
            const percent = Math.round((count / maxProjCount) * 100);
            return `<div class="project-chart-item">
              <div class="project-name" title="${{escapeHtml(proj)}}">${{escapeHtml(proj)}}</div>
              <div class="project-bar-container">
                <div class="project-bar-fill" style="width: ${{percent}}%"></div>
                <span class="project-bar-label">${{count}}</span>
              </div>
            </div>`;
          }}).join('');
        }}
      }}
      
      // Listeners
      searchInput.addEventListener('input', updateDashboard);
      projectFilter.addEventListener('change', updateDashboard);
      toolFilter.addEventListener('change', updateDashboard);
      statusFilter.addEventListener('change', updateDashboard);
      
      // Init
      setupFilters();
      updateDashboard();
    }})();
  </script>
</body>
</html>
"""
    path.write_text(document, encoding="utf-8")



def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path("data/ai_dashboard.db"))
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init")
    add = sub.add_parser("add")
    for field in FIELDS:
        add.add_argument("--" + field.replace("_", "-"), required=(field == "task_name"))
    listing = sub.add_parser("list")
    listing.add_argument("--limit", type=int, default=50)
    update = sub.add_parser("update")
    update.add_argument("id", type=int)
    for field in FIELDS:
        update.add_argument("--" + field.replace("_", "-"))
    report = sub.add_parser("report")
    report.add_argument("--output", type=Path, default=Path("dashboard.html"))
    exp = sub.add_parser("export-csv")
    exp.add_argument("--output", type=Path, default=Path("ai_tasks.csv"))
    imp = sub.add_parser("import-csv")
    imp.add_argument("input", type=Path)
    sub.add_parser("seed")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    with connect(args.db) as db:
        if args.command == "init":
            print(f"Initialized {args.db.resolve()}")
        elif args.command == "add":
            print(f"Added task {add_task(db, vars(args))}")
        elif args.command == "list":
            print_tasks(db.execute("SELECT * FROM tasks ORDER BY id DESC LIMIT ?", (args.limit,)).fetchall())
        elif args.command == "update":
            changes = {field: getattr(args, field) for field in FIELDS if getattr(args, field) is not None}
            if not changes:
                raise SystemExit("Provide at least one field to update.")
            sql = ", ".join(f"{field} = ?" for field in changes)
            cursor = db.execute(f"UPDATE tasks SET {sql}, updated_at = CURRENT_TIMESTAMP WHERE id = ?", [*changes.values(), args.id])
            db.commit()
            if not cursor.rowcount:
                raise SystemExit(f"Task {args.id} not found.")
            print(f"Updated task {args.id}")
        elif args.command == "report":
            render_dashboard(db, args.output)
            print(f"Wrote {args.output.resolve()}")
        elif args.command == "export-csv":
            export_csv(db, args.output)
            print(f"Wrote {args.output.resolve()}")
        elif args.command == "import-csv":
            print(f"Imported {import_csv(db, args.input)} task(s)")
        elif args.command == "seed":
            sample = dict.fromkeys(FIELDS, "")
            sample.update(task_name="MusicDB reorganization", project_path=r"D:\Music\MusicDB", ai_tool="Codex/ChatGPT",
                          model="GPT-5", speed="High", effort="Medium", delegated_to="",
                          start_time="2026-07-15T09:00:00-05:00", end_time="2026-07-15T10:30:00-05:00",
                          outcome="Planned reviewable staged cleanup", pr_branch_link="",
                          token_cost_notes="Rough note: medium context; verify actual usage separately",
                          next_action="Inventory active vs staged database changes")
            print(f"Added sample task {add_task(db, sample)}")


if __name__ == "__main__":
    main()
