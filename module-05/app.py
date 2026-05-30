#!/usr/bin/env python3
"""Notes API persisting to SQLite."""

import sqlite3
from contextlib import asynccontextmanager, contextmanager
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

DB_PATH = Path(__file__).with_name("notes.db")


def now_iso() -> str:
    """Return the current time as an ISO 8601 UTC string."""
    return datetime.now(timezone.utc).isoformat()


@contextmanager
def connect():
    """Open a SQLite connection, committing on success and always closing."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    """Create the notes table if it does not exist."""
    with connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                body TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialise the schema at startup."""
    init_db()
    yield


app = FastAPI(title="Notes API", lifespan=lifespan)


class NoteIn(BaseModel):
    """Request body for creating or updating a note."""

    title: str = Field(min_length=1)
    body: str = Field(min_length=1)


class Note(BaseModel):
    """A persisted note."""

    id: int
    title: str
    body: str
    created_at: str
    updated_at: str


@app.exception_handler(404)
async def not_found_handler(request, exc):
    """Render 404 responses as {"error": "not found"}."""
    return JSONResponse(status_code=404, content={"error": "not found"})


@app.post("/notes", status_code=201)
def create_note(note: NoteIn) -> Note:
    """Create a note."""
    ts = now_iso()
    with connect() as conn:
        cur = conn.execute(
            "INSERT INTO notes (title, body, created_at, updated_at) VALUES (?, ?, ?, ?)",
            (note.title, note.body, ts, ts),
        )
        row = conn.execute(
            "SELECT * FROM notes WHERE id = ?", (cur.lastrowid,)
        ).fetchone()
    return Note(**dict(row))


@app.get("/notes")
def list_notes(q: str | None = Query(default=None)) -> list[Note]:
    """List notes, optionally filtering by a substring of title or body."""
    with connect() as conn:
        if q:
            like = f"%{q}%"
            rows = conn.execute(
                "SELECT * FROM notes WHERE title LIKE ? OR body LIKE ? ORDER BY id",
                (like, like),
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM notes ORDER BY id").fetchall()
    return [Note(**dict(r)) for r in rows]


@app.get("/notes/{note_id}")
def get_note(note_id: int) -> Note:
    """Fetch a single note by id."""
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM notes WHERE id = ?", (note_id,)
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404)
    return Note(**dict(row))


@app.put("/notes/{note_id}")
def update_note(note_id: int, note: NoteIn) -> Note:
    """Replace a note's title and body."""
    ts = now_iso()
    with connect() as conn:
        cur = conn.execute(
            "UPDATE notes SET title = ?, body = ?, updated_at = ? WHERE id = ?",
            (note.title, note.body, ts, note_id),
        )
        if cur.rowcount == 0:
            raise HTTPException(status_code=404)
        row = conn.execute(
            "SELECT * FROM notes WHERE id = ?", (note_id,)
        ).fetchone()
    return Note(**dict(row))


@app.delete("/notes/{note_id}", status_code=204)
def delete_note(note_id: int) -> None:
    """Delete a note by id."""
    with connect() as conn:
        cur = conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404)
