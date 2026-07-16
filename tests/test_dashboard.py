import sqlite3
import tempfile
import unittest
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


if __name__ == "__main__":
    unittest.main()
