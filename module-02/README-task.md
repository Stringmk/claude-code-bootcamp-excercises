# task — a CLI task manager

A single-file, dependency-free TODO manager for your terminal. Tasks are stored
in a `tasks.json` file in the current working directory.

## Requirements

- Python 3.11+ (standard library only — nothing to install)

## Install

Make the script executable and put it on your `PATH`:

```sh
chmod +x task.py
ln -s "$(pwd)/task.py" /usr/local/bin/task
```

Or just run it directly with `python3 task.py ...`.

## Commands

| Command | What it does | Example |
| --- | --- | --- |
| `add <text>` | Add a new task | `task add "Write the spec"` |
| `list` | Show all tasks in a table | `task list` |
| `done <id>` | Mark a task as done | `task done 1` |
| `delete <id>` | Delete a task | `task delete 1` |

### Examples

```sh
$ task add "Write the spec"
Added task #1: Write the spec

$ task list
ID  STATUS  CREATED_AT            TEXT
--  ------  -------------------  --------------
1   open    2026-05-30T12:00:00+00:00  Write the spec

$ task done 1
Marked #1 as done

$ task delete 99
No task with id 99        # (printed to stderr, exit code 1)
```

## Exit codes

- `0` — success
- `1` — user error (empty text, unknown task id, bad arguments)
- `2` — internal error (corrupt or unreadable `tasks.json`)
