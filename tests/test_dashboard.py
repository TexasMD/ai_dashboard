import sqlite3
import tempfile
import unittest
import html
import json
from pathlib import Path

import ai_dashboard as app


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.db = app.connect(self.root / "test.db")

    def tearDown(self):
        self.db.close()
        self.temp.cleanup()

    def test_add_update_report_and_csv_round_trip(self):
        item = dict.fromkeys(app.FIELDS, "")
        item.update(task_name="Test task", ai_tool="Codex", start_time="2026-07-15T10:00:00", end_time="2026-07-15T10:05:30")
        task_id = app.add_task(self.db, item)
        self.db.execute("UPDATE tasks SET outcome = ? WHERE id = ?", ("Done", task_id))
        self.db.commit()
        self.assertEqual("00:05:30", app.elapsed(item["start_time"], item["end_time"]))

        report = self.root / "dashboard.html"
        app.render_dashboard(self.db, report)
        self.assertIn("Test task", report.read_text(encoding="utf-8"))

        exported = self.root / "tasks.csv"
        app.export_csv(self.db, exported)
        other = app.connect(self.root / "import.db")
        try:
            self.assertEqual(1, app.import_csv(other, exported))
            self.assertEqual(1, other.execute("SELECT COUNT(*) FROM tasks").fetchone()[0])
        finally:
            other.close()

    def test_invalid_elapsed_is_blank(self):
        self.assertEqual("", app.elapsed("not-a-date", "also-not-a-date"))

    def test_empty_database_rendering(self):
        report = self.root / "dashboard.html"
        app.render_dashboard(self.db, report)
        content = report.read_text(encoding="utf-8")
        self.assertIn("Welcome to AI Manager", content)
        self.assertIn("No tasks have been logged", content)

    def test_truthful_aggregate_status_output(self):
        item1 = dict.fromkeys(app.FIELDS, "")
        item1.update(task_name="Completed Task", ai_tool="Tool A", project_path="Proj A", start_time="2026-07-15T10:00:00", end_time="2026-07-15T10:05:30")
        app.add_task(self.db, item1)

        item2 = dict.fromkeys(app.FIELDS, "")
        item2.update(task_name="Active Task", ai_tool="Tool B", project_path="Proj B", start_time="2026-07-15T11:00:00")
        app.add_task(self.db, item2)

        item3 = dict.fromkeys(app.FIELDS, "")
        item3.update(task_name="Delegated Task", ai_tool="Tool A", project_path="Proj A", start_time="2026-07-15T12:00:00", end_time="2026-07-15T12:10:00", delegated_to="Jules")
        app.add_task(self.db, item3)

        report = self.root / "dashboard.html"
        app.render_dashboard(self.db, report)
        content = report.read_text(encoding="utf-8")

        self.assertIn("data-tasks", content)
        self.assertIn("Completed Task", content)
        self.assertIn("Active Task", content)
        self.assertIn("Delegated Task", content)
        self.assertIn("Tool A", content)
        self.assertIn("Tool B", content)
        self.assertIn("Proj A", content)
        self.assertIn("Proj B", content)
        self.assertIn("Jules", content)

    def test_malicious_html_input_remains_escaped(self):
        item = dict.fromkeys(app.FIELDS, "")
        item.update(task_name="<script>alert('xss')</script>", ai_tool="Codex")
        app.add_task(self.db, item)

        report = self.root / "dashboard.html"
        app.render_dashboard(self.db, report)
        content = report.read_text(encoding="utf-8")
        self.assertNotIn("<script>alert", content)
        self.assertIn("&lt;script&gt;alert(", content)

    def test_unsafe_link_content_is_not_emitted_as_executable_markup(self):
        item = dict.fromkeys(app.FIELDS, "")
        item.update(task_name="Task with Unsafe Link", pr_branch_link="javascript:alert(1)")
        app.add_task(self.db, item)

        report = self.root / "dashboard.html"
        app.render_dashboard(self.db, report)
        content = report.read_text(encoding="utf-8")
        self.assertNotIn('href="javascript:alert(1)"', content)

    def test_no_external_runtime_assets(self):
        report = self.root / "dashboard.html"
        app.render_dashboard(self.db, report)
        content = report.read_text(encoding="utf-8")
        
        self.assertNotIn('<script src="http', content)
        self.assertNotIn("<script src='http'", content)
        self.assertNotIn('<link rel="stylesheet" href="http', content)
        self.assertNotIn("<link rel='stylesheet' href='http", content)
        self.assertNotIn("fonts.googleapis.com", content)
        self.assertNotIn("fonts.gstatic.com", content)

    def test_responsive_viewport_and_semantic_landmarks(self):
        report = self.root / "dashboard.html"
        app.render_dashboard(self.db, report)
        content = report.read_text(encoding="utf-8")
        self.assertIn('<meta name="viewport"', content)
        self.assertIn("<aside>", content)
        self.assertIn("</aside>", content)
        self.assertIn("<main>", content)
        self.assertIn("</main>", content)
        self.assertIn("<header>", content)
        self.assertIn("</header>", content)
        self.assertIn("<footer>", content)
        self.assertIn("</footer>", content)


if __name__ == "__main__":
    unittest.main()
