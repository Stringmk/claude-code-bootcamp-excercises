# Stack

- Python 3.11+
- JSON for data files (indent: 2 spaces)
- Git for version control
- Venv for isolation — a module that declares deps installs them into a local `.venv` (`python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`); never into the system interpreter

# Conventions

Python files:
- Shebang: `#!/usr/bin/env python3`
- Docstrings: one-line only (e.g., `"""Load tasks from JSON file."""`)
- Argv parsing: use `argparse` with subcommands (not Click or Fire)
- CLI exit codes: 0 (success), 1 (user error), 2 (internal error)
- Timestamps: ISO 8601 UTC (`datetime.now(timezone.utc).isoformat()`)

Layout (one solution per working directory):
- `task.py` — the reference solution
- `README.md` — usage docs for that solution
- `tasks.json` — sample data file

Format/lint: `black` and `ruff` are dev-only tools (allowed; they are not shipped deps).

# Commands

```bash
python3 task.py list                # run the CLI
python3 -m pytest -q                # run tests
ruff check .                        # lint
```

# Do-not

- Each solution is either stdlib-only or declares its *runtime* deps in `requirements.txt`; don't add runtime deps to a stdlib-only solution without adding that file.
- Never commit non-template data files; `.gitignore` generated `tasks.json`.

# Glossary

- Reference solution — working implementation of an exercise (lives in the working directory).
- Module — numbered bootcamp part (01–11); each has slides, an exercise, and a solution.
- Bootcamp — the live virtual event; students work modules in order during the session.