#!/usr/bin/env python3
"""End-to-end tests for the Notes API, run in-process over httpx (no network)."""

import httpx
import pytest_asyncio

import app as notes


@pytest_asyncio.fixture
async def client(tmp_path, monkeypatch):
    """Yield an httpx client bound to the ASGI app with a fresh temp SQLite DB."""
    monkeypatch.setattr(notes, "DB_PATH", tmp_path / "notes.db")
    notes.init_db()
    transport = httpx.ASGITransport(app=notes.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


async def _make_note(client, title="First", body="Hello world"):
    """Create a note and return its JSON body."""
    resp = await client.post("/notes", json={"title": title, "body": body})
    assert resp.status_code == 201
    return resp.json()


# --- create ---------------------------------------------------------------


async def test_create_returns_201_and_persisted_note(client):
    note = await _make_note(client, "Groceries", "milk, eggs")
    assert note["id"] == 1
    assert note["title"] == "Groceries"
    assert note["body"] == "milk, eggs"
    assert note["created_at"] == note["updated_at"]
    assert note["created_at"]  # non-empty ISO timestamp


# --- list ------------------------------------------------------------------


async def test_list_empty(client):
    resp = await client.get("/notes")
    assert resp.status_code == 200
    assert resp.json() == []


async def test_list_returns_all_in_id_order(client):
    await _make_note(client, "A", "first")
    await _make_note(client, "B", "second")
    resp = await client.get("/notes")
    assert resp.status_code == 200
    titles = [n["title"] for n in resp.json()]
    assert titles == ["A", "B"]


# --- search ----------------------------------------------------------------


async def test_search_matches_title_or_body(client):
    await _make_note(client, "Shopping", "buy milk")
    await _make_note(client, "Work", "milk the deadline metaphor")
    await _make_note(client, "Unrelated", "nothing here")

    resp = await client.get("/notes", params={"q": "milk"})
    assert resp.status_code == 200
    titles = {n["title"] for n in resp.json()}
    assert titles == {"Shopping", "Work"}


async def test_search_no_match_returns_empty(client):
    await _make_note(client, "Shopping", "buy milk")
    resp = await client.get("/notes", params={"q": "zzz-nope"})
    assert resp.status_code == 200
    assert resp.json() == []


# --- get one ---------------------------------------------------------------


async def test_get_one_returns_note(client):
    created = await _make_note(client, "Solo", "body text")
    resp = await client.get(f"/notes/{created['id']}")
    assert resp.status_code == 200
    assert resp.json() == created


# --- update ----------------------------------------------------------------


async def test_update_replaces_fields(client):
    created = await _make_note(client, "Old", "old body")
    resp = await client.put(
        f"/notes/{created['id']}",
        json={"title": "New", "body": "new body"},
    )
    assert resp.status_code == 200
    updated = resp.json()
    assert updated["id"] == created["id"]
    assert updated["title"] == "New"
    assert updated["body"] == "new body"
    assert updated["created_at"] == created["created_at"]


# --- delete ----------------------------------------------------------------


async def test_delete_removes_note(client):
    created = await _make_note(client, "Doomed", "delete me")
    resp = await client.delete(f"/notes/{created['id']}")
    assert resp.status_code == 204
    assert resp.content == b""
    # gone afterwards
    assert (await client.get(f"/notes/{created['id']}")).status_code == 404


# --- 404 -------------------------------------------------------------------


async def test_get_missing_returns_404(client):
    resp = await client.get("/notes/999")
    assert resp.status_code == 404
    assert resp.json() == {"error": "not found"}


async def test_update_missing_returns_404(client):
    resp = await client.put("/notes/999", json={"title": "x", "body": "y"})
    assert resp.status_code == 404
    assert resp.json() == {"error": "not found"}


async def test_delete_missing_returns_404(client):
    resp = await client.delete("/notes/999")
    assert resp.status_code == 404
    assert resp.json() == {"error": "not found"}


# --- 422 (validation) ------------------------------------------------------


async def test_create_missing_field_returns_422(client):
    resp = await client.post("/notes", json={"title": "no body"})
    assert resp.status_code == 422


async def test_create_empty_title_returns_422(client):
    resp = await client.post("/notes", json={"title": "", "body": "x"})
    assert resp.status_code == 422


async def test_get_non_integer_id_returns_422(client):
    resp = await client.get("/notes/not-an-int")
    assert resp.status_code == 422
