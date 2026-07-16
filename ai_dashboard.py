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
    rows = db.execute("SELECT * FROM tasks ORDER BY id DESC").fetchall()
    cards = []
    for row in rows:
        def e(field: str) -> str:
            return html.escape(str(row[field] or ""))
        link = e("pr_branch_link")
        link_html = f'<a href="{link}">{link}</a>' if link.startswith(("http://", "https://")) else link
        cards.append(f"""
        <tr><td>{row['id']}</td><td><strong>{e('task_name')}</strong><small>{e('project_path')}</small></td>
        <td>{e('ai_tool')}<small>{e('model')}</small></td><td>{e('speed')}<small>Effort: {e('effort')}</small></td>
        <td>{e('delegated_to')}</td><td>{e('start_time')}<small>{e('end_time')} · {elapsed(row['start_time'], row['end_time'])}</small></td>
        <td>{e('outcome')}</td><td>{link_html}</td><td>{e('token_cost_notes')}</td><td>{e('next_action')}</td></tr>""")
    body = "\n".join(cards) or '<tr><td colspan="10">No tasks yet. Use the CLI to add one.</td></tr>'
    document = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>AI Usage Dashboard</title>
<style>
:root{{--bg:#0b1020;--panel:#121a2e;--ink:#edf2ff;--muted:#9cabc9;--accent:#68d5c1;--line:#263450}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:14px/1.45 system-ui,sans-serif}}
main{{max-width:1800px;margin:auto;padding:32px}}h1{{margin:0}}p{{color:var(--muted)}}.table{{overflow:auto;border:1px solid var(--line);border-radius:12px}}
table{{width:100%;border-collapse:collapse;background:var(--panel)}}th,td{{padding:12px;text-align:left;vertical-align:top;border-bottom:1px solid var(--line);min-width:110px}}
th{{color:var(--accent);position:sticky;top:0;background:#16213a}}small{{display:block;color:var(--muted);margin-top:4px;max-width:260px}}a{{color:var(--accent)}}
</style></head><body><main><h1>AI Usage Dashboard</h1><p>{len(rows)} recorded task(s) · generated {datetime.now().astimezone().isoformat(timespec='seconds')}</p>
<div class="table"><table><thead><tr><th>ID</th><th>Task / project</th><th>Tool / model</th><th>Speed / effort</th><th>Delegated to</th><th>Time / elapsed</th><th>Outcome</th><th>PR / branch / link</th><th>Token / cost notes</th><th>Next action</th></tr></thead><tbody>{body}</tbody></table></div>
</main></body></html>"""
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
