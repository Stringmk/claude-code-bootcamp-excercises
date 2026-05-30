# Claude Code Bootcamp Exercises

Worked exercises and reference solutions from the Claude Code bootcamp. Each
numbered `module-NN/` directory holds the slides' exercise and a working
solution, built to be completed in order during the live session.

## Modules

| Module | Topic | Contents |
| --- | --- | --- |
| `module-01` | Setup | Starter module (currently empty). |
| `module-02` | CLI basics | `task.py` — a stdlib-only CLI task manager backed by `tasks.json`. |
| `module-03` | Testing | `greet.py` — an argparse greeter with `test_greet.py`. |
| `module-04` | Comparing solutions | A Notes API (FastAPI + SQLite) with `candidate-a`, `candidate-b`, and the chosen `winner`. |
| `module-05` | Review & iteration | The Notes API plus a `code-review-rubric.md` and `test_app.py`. |

## Stack

- Python 3.11+
- JSON for data files
- Each solution is either standard-library-only or declares its runtime deps
  in a `requirements.txt`.

## Running a solution

Each module is self-contained — `cd` into its directory and follow that
module's `README.md`.

Stdlib-only solutions (e.g. `module-02`, `module-03`) run directly:

```bash
cd module-02
python3 task.py list
```

Solutions with dependencies (e.g. `module-04/winner`, `module-05`) use a local
virtual environment:

```bash
cd module-05
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload   # docs at http://127.0.0.1:8000/docs
```

## Development

`black` and `ruff` are dev-only tools (not shipped as runtime deps):

```bash
python3 -m pytest -q   # run tests
ruff check .           # lint
```

See `CLAUDE.md` for the full conventions used across these exercises.
