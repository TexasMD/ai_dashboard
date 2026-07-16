"""
Data aggregation helpers for AI Dashboard.
Provides a pure, local, read-only layer to compute usage metrics and groupings
from task rows, independent of the database and presentation logic.
"""

import collections
from datetime import datetime
from typing import Any, Iterable, Mapping

UNSPECIFIED_LABEL = "(Unspecified)"

def _get_field(row: Mapping[str, Any], field: str) -> Any:
    # sqlite3.Row supports keys() and __getitem__, but not get()
    try:
        return row[field]
    except (KeyError, IndexError):
        return None

def _is_blank(value: Any) -> bool:
    if value is None:
        return True
    return str(value).strip() == ""

def _get_string_value(row: Mapping[str, Any], field: str) -> str:
    val = _get_field(row, field)
    if _is_blank(val):
        return UNSPECIFIED_LABEL
    return str(val).strip()

def calculate_elapsed_seconds(start: Any, end: Any) -> int | None:
    """
    Returns valid elapsed seconds between ISO 8601 start and end timestamps.
    Returns None if missing, malformed, or if end is before start.
    """
    if _is_blank(start) or _is_blank(end):
        return None
    try:
        start_dt = datetime.fromisoformat(str(start).strip())
        end_dt = datetime.fromisoformat(str(end).strip())
        seconds = int((end_dt - start_dt).total_seconds())
        if seconds >= 0:
            return seconds
    except ValueError:
        pass
    return None

def group_by(rows: Iterable[Mapping[str, Any]], field: str) -> list[tuple[str, int]]:
    """
    Groups rows by a field's string value, returning (label, count) pairs.
    Blank values map to `UNSPECIFIED_LABEL`.
    Ordered by count descending, then by label (case-insensitive).
    """
    counts = collections.Counter()
    for row in rows:
        label = _get_string_value(row, field)
        counts[label] += 1
    return sorted(counts.items(), key=lambda x: (-x[1], x[0].lower()))

def get_recent_tasks(rows: Iterable[Mapping[str, Any]], limit: int) -> list[Mapping[str, Any]]:
    """
    Returns a sorted list of tasks by numeric 'id' descending, capped at 'limit'.
    Leaves original row objects unchanged.
    """
    def get_id(row: Mapping[str, Any]) -> int:
        try:
            return int(_get_field(row, "id") or 0)
        except (ValueError, TypeError):
            return 0

    return sorted(rows, key=get_id, reverse=True)[:limit]

class DashboardSummary:
    """
    A narrow summary object to compute standard dashboard metrics in one pass.
    Accepts an iterable of row-like mappings (like dict or sqlite3.Row).
    """

    def __init__(self, rows: Iterable[Mapping[str, Any]]):
        self.total_tasks = 0
        self.active_tasks = 0
        self.completed_tasks = 0
        self.delegated_tasks = 0

        self.total_elapsed_seconds = 0
        self.elapsed_task_count = 0

        self._tool_counts = collections.Counter()
        self._project_counts = collections.Counter()

        for row in rows:
            self.total_tasks += 1

            if _is_blank(_get_field(row, "end_time")):
                self.active_tasks += 1
            else:
                self.completed_tasks += 1

            if not _is_blank(_get_field(row, "delegated_to")):
                self.delegated_tasks += 1

            elapsed = calculate_elapsed_seconds(_get_field(row, "start_time"), _get_field(row, "end_time"))
            if elapsed is not None:
                self.total_elapsed_seconds += elapsed
                self.elapsed_task_count += 1

            self._tool_counts[_get_string_value(row, "ai_tool")] += 1
            self._project_counts[_get_string_value(row, "project_path")] += 1

    def get_tool_groups(self) -> list[tuple[str, int]]:
        """Returns deterministic task counts grouped by ai_tool."""
        return sorted(self._tool_counts.items(), key=lambda x: (-x[1], x[0].lower()))

    def get_project_groups(self) -> list[tuple[str, int]]:
        """Returns deterministic task counts grouped by project_path."""
        return sorted(self._project_counts.items(), key=lambda x: (-x[1], x[0].lower()))
