# Stack
- Python 3.11+ — uses `list[dict]` / `int | None` builtins and `X | None` syntax; don't write 3.10-incompatible code, but don't add `typing.List` either.
- Standard library only. There is no package manager, virtualenv, or `requirements.txt` — and there must not be.

# Conventions
- Everything lives in `task.py` (single file). Do not split into a package or add new modules.
- Start every module with `from __future__ import annotations`.
- Public functions get a one-line docstring; type-annotate all params and returns.
- Each subcommand is a `cmd_<name>(args)` function returning an exit code, wired in `build_parser` via `set_defaults(func=...)`.
- Raise `UserError` for bad input (exit 1) and `InternalError` for I/O/corruption (exit 2); never call `sys.exit` outside `main`.
- Success messages go to stdout; all error text goes to stderr.
- Suppress a ruff warning with an inline `# noqa: <CODE>` plus a reason, matching the existing `BLE001` guard.

# Commands
- Run: `python3 task.py <add|list|done|delete> ...` (no install needed).
- There is no test suite. If asked to add tests, use `pytest` and call `main([...])` directly — do not shell out.
- Lint: `ruff check task.py` (ruff is the implied linter; noqa codes are ruff's).

# Do-not
- Never add a third-party dependency — propose it and stop; stdlib-only is the whole point.
- Never hand-edit, reformat, or commit `tasks.json` — it is runtime data written atomically by `save_tasks`.
- Never change the exit-code contract (0/1/2) or the `tasks.json` schema (`id`, `text`, `status`, `created_at`) without being asked; downstream README examples depend on both.
- Never store timestamps as local time — use `_now()` (ISO-8601 UTC, seconds precision).

# Glossary
- store — the `tasks.json` file in the cwd; accessed only via `load_tasks` / `save_tasks`.
- status — a task is either `"open"` or `"done"`; no other values exist.
- user error — caused by input (exit 1); internal error — corruption/I/O (exit 2).
