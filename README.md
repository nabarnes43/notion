# Notion Weekly Automation

Two scripts that run every Monday to set up the week in Notion and backfill last week's stats.

---

## Scripts

### `monday_setup.py` — Run every Monday morning
Does three things in order:
1. **Creates this week's tasks** — spins up recurring daily tasks (workout, journal, Mastercard job, etc.) across the right days, with templates and checklists applied
2. **Creates the weekly tracker row** — adds a row to the tracker DB with this week's estimated minutes
3. **Backfills last week** — queries completed tasks from last week and writes the total minutes logged to last week's tracker row

```bash
python3 monday_setup.py
```

Every run writes a log to `run_logs/run_YYYY-MM-DD_HH-MM-SS.json` listing every page created (ID, task name, date).

---

### `delete.py` — Undo a run
Archives all Notion pages created in a given run log and deletes the log file. Use this to roll back a bad run before re-running.

```bash
python3 delete.py run_logs/run_2026-06-08_20-30-09.json
```

---

## Typical workflow

```bash
# Run the Monday script
python3 monday_setup.py

# Something went wrong — undo it
python3 delete.py run_logs/<most-recent-log>.json

# Fix the issue, then re-run
python3 monday_setup.py
```

---

## run_logs/
Each file is a JSON record of one run: timestamp, week start date, and the list of pages created. Keep these — `delete.py` needs them to know what to archive.
