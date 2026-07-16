# Google Jules Bootstrap Prompt

Copy everything between the horizontal rules into a new Jules task.

---

Work on the private GitHub repository `TexasMD/ai_dashboard` as a bounded
implementation contributor. Codex is the technical lead and integration
coordinator; do not change architecture or broaden scope without a Codex review.

## Repository state

- Repository: `https://github.com/TexasMD/ai_dashboard`
- Base branch: `main`
- Required starting commit:
  `9ab6a4f96ee8761bf6863cfb78a3c75ce0deb9b4`
- That commit merged PR #1, Antigravity's completed `UI-001A` responsive
  standalone overview.
- The app remains Python standard-library only, local-first, SQLite-backed, and
  generates a self-contained offline HTML dashboard.
- The imported Stitch concepts are design references, not production code.

If you cannot access this private repository or `origin/main` does not contain
the required starting commit, stop and report the exact blocker. Do not work
from the older initial baseline `69577be`.

Before editing, read:

1. `AGENTS.md`
2. `docs/COORDINATION.md`
3. `docs/UI_IMPLEMENTATION_PLAN.md`
4. `docs/design/stitch/README.md`
5. the current `render_dashboard()` implementation in `ai_dashboard.py`
6. the current report tests in `tests/test_dashboard.py`

## Assignment

Implement only `DATA-001`: a pure, tested aggregation contract that Codex can
later integrate into the merged overview and that `UI-001B` can reuse for
reports and recommendations.

Create branch `jules/dashboard-aggregates` directly from the required
`origin/main` commit. Confirm the base before editing:

```bash
git fetch origin
git switch -c jules/dashboard-aggregates origin/main
git merge-base --is-ancestor 9ab6a4f96ee8761bf6863cfb78a3c75ce0deb9b4 HEAD
```

The last command must succeed.

Your owned files are exactly:

- new `dashboard_aggregates.py`
- new `tests/test_dashboard_aggregates.py`

Do not edit `ai_dashboard.py`, `tests/test_dashboard.py`, the database schema,
README or coordination files, Stitch exports, generated HTML, or Antigravity's
UI. `CSV-001` is a separate future assignment and must not be included here.

## Required contract

Implement a small, typed, documented public API over an iterable of read-only
task rows. It must work with ordinary dictionaries and with the read access
pattern of `sqlite3.Row`. It must not:

- open or mutate a database;
- mutate input rows;
- read or write files;
- render HTML;
- inspect environment variables;
- perform network access; or
- use third-party packages.

Prefer a narrow summary object plus reusable helpers instead of many
UI-specific functions. At minimum, expose enough stable behavior for Codex to
obtain:

- total task count;
- active count: blank `end_time`;
- completed count: nonblank `end_time`, independent of free-text `outcome`;
- delegated count: nonblank `delegated_to`;
- total valid elapsed seconds and the count of rows contributing to it;
- deterministic task counts grouped by `ai_tool` and `project_path`;
- reusable grouping for model, speed, effort, or outcome if it keeps the API
  smaller rather than larger; and
- recent tasks in descending numeric `id` order with an explicit limit.

Rules that must be documented and tested:

- Strip whitespace when deciding whether text is blank.
- Use one stable label, such as `(Unspecified)`, for blank grouping keys.
- Group ordering must be deterministic: count descending, then label using a
  documented case-insensitive tie-breaker.
- A nonblank but malformed `end_time` still counts as completed; it simply does
  not contribute elapsed duration.
- Elapsed duration contributes only when both timestamps parse and subtraction
  is valid. Ignore negative or otherwise invalid durations rather than
  fabricating a value.
- Do not infer missing facts from `outcome`, task names, model names, or notes.
- Do not calculate provider prices, tokens, requests, latency, quotas, risk,
  model health, or any metric absent from the current rows.

Inspect the merged overview's current aggregation logic before designing the
API, but do not modify it. In the pull-request description, include a concise
mapping from the new public API to the specific overview logic that Codex can
replace during integration. Avoid duplicating UI formatting rules in the data
module.

## Tests

Add focused standard-library `unittest` coverage for:

- empty input;
- one active task;
- mixed active, completed, and delegated tasks;
- whitespace-only and missing values;
- blank grouping labels;
- deterministic group ordering and tie-breaking;
- valid timezone-aware timestamps;
- missing, malformed, incompatible, and negative timestamp ranges;
- descending numeric recent-task ordering and limit behavior;
- dictionary rows and `sqlite3.Row` rows; and
- proof that input dictionaries remain unchanged.

Run both commands and record the exact results:

```powershell
py -m unittest tests.test_dashboard_aggregates -v
py -m unittest discover -s .\tests -v
```

## Delivery

Make one small, reviewable commit. Push the branch and open a draft pull request
targeting `main`. Do not merge it and do not update the coordination board.

The handoff and PR description must include:

- assignment `DATA-001` and branch name;
- files changed;
- public API and every non-obvious rule;
- exact test commands and results;
- the mapping to current overview aggregation logic;
- known limitations or integration risks;
- commit and draft pull-request link; and
- recommended next action for Codex.

Stop and ask Codex before proceeding if the work would require a schema change,
renderer edit, third-party dependency, pricing assumption, file-ownership
overlap, or architectural decision.

---
