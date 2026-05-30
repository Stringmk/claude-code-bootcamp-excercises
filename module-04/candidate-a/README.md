# Notes API

A small Notes API (FastAPI + Pydantic v2) persisting to SQLite via the stdlib `sqlite3` module. The schema is initialised at startup; no migrations framework.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload   # docs at http://127.0.0.1:8000/docs
```

Endpoints: `POST /notes` (201), `GET /notes?q=<search>` (200), `GET /notes/{id}` (200/404), `PUT /notes/{id}` (200/404), `DELETE /notes/{id}` (204/404).
