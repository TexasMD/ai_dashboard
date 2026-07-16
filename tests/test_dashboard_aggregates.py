import unittest
import sqlite3
import copy
from datetime import datetime

from dashboard_aggregates import (
    DashboardSummary,
    group_by,
    get_recent_tasks,
    calculate_elapsed_seconds,
    UNSPECIFIED_LABEL
)

class TestDashboardAggregates(unittest.TestCase):
    def test_empty_input(self):
        summary = DashboardSummary([])
        self.assertEqual(summary.total_tasks, 0)
        self.assertEqual(summary.active_tasks, 0)
        self.assertEqual(summary.completed_tasks, 0)
        self.assertEqual(summary.delegated_tasks, 0)
        self.assertEqual(summary.total_elapsed_seconds, 0)
        self.assertEqual(summary.elapsed_task_count, 0)
        self.assertEqual(summary.get_tool_groups(), [])
        self.assertEqual(summary.get_project_groups(), [])

    def test_one_active_task(self):
        rows = [
            {"id": 1, "task_name": "Active", "start_time": "2026-07-15T10:00:00", "end_time": "  "}
        ]
        summary = DashboardSummary(rows)
        self.assertEqual(summary.total_tasks, 1)
        self.assertEqual(summary.active_tasks, 1)
        self.assertEqual(summary.completed_tasks, 0)

    def test_mixed_tasks(self):
        rows = [
            {"id": 1, "task_name": "Active", "start_time": "2026-07-15T10:00:00", "end_time": ""},
            {"id": 2, "task_name": "Completed", "start_time": "2026-07-15T10:00:00", "end_time": "2026-07-15T10:05:00"},
            {"id": 3, "task_name": "Delegated", "delegated_to": "Jules", "end_time": "bad-date"}
        ]
        summary = DashboardSummary(rows)
        self.assertEqual(summary.total_tasks, 3)
        self.assertEqual(summary.active_tasks, 1)
        self.assertEqual(summary.completed_tasks, 2)
        self.assertEqual(summary.delegated_tasks, 1)
        self.assertEqual(summary.total_elapsed_seconds, 300)
        self.assertEqual(summary.elapsed_task_count, 1)

    def test_whitespace_only_and_missing_values(self):
        rows = [
            {"ai_tool": "   ", "project_path": None, "delegated_to": "\t\n"}
        ]
        summary = DashboardSummary(rows)
        self.assertEqual(summary.delegated_tasks, 0)
        self.assertEqual(summary.get_tool_groups(), [(UNSPECIFIED_LABEL, 1)])
        self.assertEqual(summary.get_project_groups(), [(UNSPECIFIED_LABEL, 1)])

    def test_deterministic_group_ordering(self):
        rows = [
            {"outcome": "Zeta"},
            {"outcome": "Alpha"},
            {"outcome": "Alpha"},
            {"outcome": "alpha"},  # count 1 of "alpha", 2 of "Alpha" if case-sensitive key
            {"outcome": "Zeta"},
            {"outcome": "Zeta"},
            {"outcome": "Beta"},
            {"outcome": "Beta"},
        ]
        # Counts in output:
        # Zeta: 3
        # Alpha: 2
        # Beta: 2
        # alpha: 1
        # Order by count DESC, then label lower() -> Zeta(3), Alpha(2), Beta(2), alpha(1)
        grouped = group_by(rows, "outcome")
        self.assertEqual(grouped, [
            ("Zeta", 3),
            ("Alpha", 2),
            ("Beta", 2),
            ("alpha", 1),
        ])

    def test_valid_timezone_aware_timestamps(self):
        start = "2026-07-15T10:00:00-05:00"
        end = "2026-07-15T10:05:00-05:00"
        self.assertEqual(calculate_elapsed_seconds(start, end), 300)

    def test_timestamp_edge_cases(self):
        self.assertIsNone(calculate_elapsed_seconds("", "2026-07-15T10:05:00"))
        self.assertIsNone(calculate_elapsed_seconds("2026-07-15T10:00:00", None))
        self.assertIsNone(calculate_elapsed_seconds("bad", "2026-07-15T10:05:00"))
        self.assertIsNone(calculate_elapsed_seconds("2026-07-15T10:00:00", "bad"))
        # Negative elapsed
        self.assertIsNone(calculate_elapsed_seconds("2026-07-15T10:10:00", "2026-07-15T10:00:00"))

    def test_descending_numeric_recent_task_ordering(self):
        rows = [
            {"id": "5", "name": "Task 5"},
            {"id": 10, "name": "Task 10"},
            {"id": "bad", "name": "Task Bad"},
            {"id": 2, "name": "Task 2"},
            {"id": None, "name": "Task None"}
        ]
        recent = get_recent_tasks(rows, limit=3)
        self.assertEqual(len(recent), 3)
        self.assertEqual(recent[0]["name"], "Task 10")
        self.assertEqual(recent[1]["name"], "Task 5")
        self.assertEqual(recent[2]["name"], "Task 2")

    def test_sqlite3_row_compatibility(self):
        conn = sqlite3.connect(":memory:")
        conn.row_factory = sqlite3.Row
        conn.execute("CREATE TABLE tasks (id INTEGER, ai_tool TEXT, start_time TEXT, end_time TEXT)")
        conn.execute("INSERT INTO tasks VALUES (1, 'Codex', '2026-07-15T10:00:00', '2026-07-15T10:05:00')")
        conn.execute("INSERT INTO tasks VALUES (2, 'Jules', '2026-07-15T11:00:00', '')")
        rows = conn.execute("SELECT * FROM tasks").fetchall()

        summary = DashboardSummary(rows)
        self.assertEqual(summary.total_tasks, 2)
        self.assertEqual(summary.active_tasks, 1)
        self.assertEqual(summary.completed_tasks, 1)
        self.assertEqual(summary.total_elapsed_seconds, 300)

        tools = summary.get_tool_groups()
        self.assertEqual(tools, [("Codex", 1), ("Jules", 1)])
        conn.close()

    def test_proof_input_dicts_remain_unchanged(self):
        rows = [
            {"id": 1, "ai_tool": "   ", "start_time": "2026-07-15T10:00:00", "end_time": "2026-07-15T10:05:00"}
        ]
        original = copy.deepcopy(rows)

        summary = DashboardSummary(rows)
        group_by(rows, "ai_tool")
        get_recent_tasks(rows, 10)

        self.assertEqual(rows, original)


if __name__ == "__main__":
    unittest.main()
