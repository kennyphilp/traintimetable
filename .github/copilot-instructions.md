Repository-specific Copilot instructions

Big picture:
- **Purpose:**: Small utilities to parse Network Rail JSON timetable extracts (see `toc-sample`/`toc-full`) and a tiny Flask demo app in `my_project/`.
- **Data flow:**: `parse_tiploc.py` reads line-oriented JSON records, extracts objects keyed by `TiplocV1`, validates them with the Pydantic model `models/TipLocV1.py`, and prints either the validated model or validation errors.

Key files to inspect:
- **`parse_tiploc.py`**: Primary script for parsing line-delimited JSON records and instantiating `TiplocV1` models.
- **`models/TipLocV1.py`**: Single Pydantic model used for validation. The project accepts extra keys (Config.extra = "ignore").
- **`toc-sample` / `toc-full`**: Example data files (line-delimited JSON). `parse_tiploc.py` defaults to `toc-sample` when no path is provided.
- **`scripts/start_flask_debug.zsh`**: Helper to run the Flask app in `my_project/` (kills any process on the port then runs `flask run`). If it fails with `126`, make it executable or run it with `zsh`.
- **`my_project/app.py`** and templates: Minimal Flask app (debug mode) serving `templates/index.html`.
- **`requirements.txt`**: Lists `flask` and `pydantic` — install these before running scripts.

Developer workflows (commands / examples):
- **Create & activate venv:**: `python3 -m venv .venv && source .venv/bin/activate`
- **Install deps:**: `pip install -r requirements.txt`
- **Run parser against sample:**: `python3 parse_tiploc.py toc-sample` (or pass path to `toc-full`).
- **Run Flask (recommended):**: `source .venv/bin/activate` then `./scripts/start_flask_debug.zsh` or `FLASK_APP=my_project/app.py FLASK_ENV=development flask run --debug --port 5000`
- **If `scripts/start_flask_debug.zsh` is permission-denied:**: `chmod +x scripts/start_flask_debug.zsh` or run `zsh scripts/start_flask_debug.zsh`.

Project-specific patterns & gotchas:
- **Line-oriented JSON input:**: The parser expects one JSON object per line. Lines can contain non-JSON text; `extract_json_substring()` is used to pull a `{...}` substring before parsing.
- **Top-level key filtering:**: `parse_tiploc.py` only acts on objects where the top-level key is `TiplocV1`.
- **Pydantic v1/v2 compatibility:**: The code prefers `model_dump_json()` but falls back to `model_dump()` or `.dict()`; handle both versions when editing or extending models.
- **Validation errors are preserved:**: When a record fails validation, the script appends the ValidationError instance to the results for visibility — avoid swallowing these errors silently when changing behavior.

Guidance for AI code agents (actionable):
- **Keep changes minimal and obvious:**: This repo intentionally small and explicit. Prefer small, focused edits and tests. Don't refactor public CLI behaviors unless requested.
- **If you add new fields to `TiplocV1`:**: Update `models/TipLocV1.py` and ensure `parse_tiploc.py` printing still works with both Pydantic versions (use the existing dual-path `model_dump_json` / `model_dump` fallback).
- **When modifying the parser:**: Preserve the substring extraction logic — some lines are not pure JSON. Add unit tests (small fixtures from `toc-sample`) if you broaden parsing behavior.
- **Flask app changes:**: `my_project/app.py` is a minimal demo — run via `scripts/start_flask_debug.zsh` during development. Port is 5000 by default.

Checklist for common tasks:
- **Add a new model field:**: update `models/TipLocV1.py` → run `python3 parse_tiploc.py toc-sample` → verify no new validation exceptions unless intended.
- **Include new runtime dependency:**: add to `requirements.txt` and include an install step in PR description.
- **Run the Flask app locally:**: activate `.venv`, run the start script, visit `http://127.0.0.1:5000`.

Where to ask questions / next steps:
- If behaviour is ambiguous (e.g., change how `TiplocV1` transaction types are handled), open an issue or ask the repo owner before making wide-reaching changes.

Summary: focus on `parse_tiploc.py` + `models/TipLocV1.py` for parsing/validation changes, and use `scripts/start_flask_debug.zsh` / `my_project/app.py` for the small Flask demo. Keep edits small and run the provided commands to validate changes.
