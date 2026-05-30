# Notes API

A simple REST API for notes, backed by SQLite.

```bash
pip install fastapi uvicorn
uvicorn notes_api:app --reload
```

Endpoints: `POST /notes`, `GET /notes?q=<search>`, `GET /notes/{id}`, `PUT /notes/{id}`, `DELETE /notes/{id}`
