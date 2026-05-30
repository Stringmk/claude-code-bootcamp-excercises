#!/usr/bin/env python3
"""A single-file CLI task manager.

Stores TODOs in a JSON file (tasks.json) in the current working directory.
Commands: add, list, done, delete.

Exit codes:
  0  success
  1  user error (bad input, missing task, etc.)
  2  internal error (corrupt store, I/O failure, etc.)
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

STORE = Path("tasks.json")

EXIT_OK = 0
EXIT_USER_ERROR = 1
EXIT_INTERNAL_ERROR = 2


class UserError(Exception):
    """Raised for problems caused by user input (exit code 1)."""


class InternalError(Exception):
    """Raised for problems not caused by the user (exit code 2)."""


def _now() -> str:
    """Return the current time as an ISO-8601 UTC string (seconds precision)."""
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def load_tasks() -> list[dict]:
    """Read and validate the task list from the store file."""
    if not STORE.exists():
        return []
    try:
        raw = STORE.read_text(encoding="utf-8")
    except OSError as exc:
        raise InternalError(f"Could not read {STORE}: {exc}") from exc

    if not raw.strip():
        return []

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise InternalError(f"{STORE} is corrupt and is not valid JSON: {exc}") from exc

    if not isinstance(data, list):
        raise InternalError(f"{STORE} is corrupt: expected a list of tasks.")
    return data


def save_tasks(tasks: list[dict]) -> None:
    """Write the task list back to the store file atomically."""
    tmp = STORE.with_suffix(".json.tmp")
    try:
        tmp.write_text(json.dumps(tasks, indent=2) + "\n", encoding="utf-8")
        tmp.replace(STORE)
    except OSError as exc:
        raise InternalError(f"Could not write {STORE}: {exc}") from exc


def next_id(tasks: list[dict]) -> int:
    """Return the next monotonically-increasing id."""
    return max((t["id"] for t in tasks), default=0) + 1


def find_task(tasks: list[dict], task_id: int) -> dict:
    """Return the task with the given id, or raise UserError if absent."""
    for t in tasks:
        if t["id"] == task_id:
            return t
    raise UserError(f"No task with id {task_id}")


def cmd_add(args: argparse.Namespace) -> int:
    text = args.text.strip()
    if not text:
        raise UserError("Task text must not be empty")
    tasks = load_tasks()
    task = {
        "id": next_id(tasks),
        "text": text,
        "status": "open",
        "created_at": _now(),
    }
    tasks.append(task)
    save_tasks(tasks)
    print(f"Added task #{task['id']}: {task['text']}")
    return EXIT_OK


def cmd_list(args: argparse.Namespace) -> int:
    tasks = load_tasks()
    if not tasks:
        print("No tasks yet. Add one with: task add \"...\"")
        return EXIT_OK

    headers = ("ID", "STATUS", "CREATED_AT", "TEXT")
    rows = [
        (str(t["id"]), t["status"], t["created_at"], t["text"])
        for t in tasks
    ]
    widths = [
        max(len(headers[i]), max(len(r[i]) for r in rows))
        for i in range(len(headers))
    ]

    def fmt(cols: tuple[str, ...]) -> str:
        return "  ".join(c.ljust(widths[i]) for i, c in enumerate(cols)).rstrip()

    print(fmt(headers))
    print("  ".join("-" * w for w in widths))
    for row in rows:
        print(fmt(row))
    return EXIT_OK


def cmd_done(args: argparse.Namespace) -> int:
    tasks = load_tasks()
    task = find_task(tasks, args.id)
    task["status"] = "done"
    save_tasks(tasks)
    print(f"Marked #{task['id']} as done")
    return EXIT_OK


def cmd_delete(args: argparse.Namespace) -> int:
    tasks = load_tasks()
    task = find_task(tasks, args.id)
    tasks.remove(task)
    save_tasks(tasks)
    print(f"Deleted task #{task['id']}")
    return EXIT_OK


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="task",
        description="Manage TODOs from the terminal.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Add a new task")
    p_add.add_argument("text", help="The task description")
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="List all tasks")
    p_list.set_defaults(func=cmd_list)

    p_done = sub.add_parser("done", help="Mark a task as done")
    p_done.add_argument("id", type=int, help="The task id")
    p_done.set_defaults(func=cmd_done)

    p_delete = sub.add_parser("delete", help="Delete a task")
    p_delete.add_argument("id", type=int, help="The task id")
    p_delete.set_defaults(func=cmd_delete)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except UserError as exc:
        print(str(exc), file=sys.stderr)
        return EXIT_USER_ERROR
    except InternalError as exc:
        print(f"Internal error: {exc}", file=sys.stderr)
        return EXIT_INTERNAL_ERROR
    except Exception as exc:  # noqa: BLE001 - last-resort guard
        print(f"Internal error: {exc}", file=sys.stderr)
        return EXIT_INTERNAL_ERROR


if __name__ == "__main__":
    sys.exit(main())
