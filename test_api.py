import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app import ai
from app.database import Base, get_db
from app.main import app


@pytest.fixture
def client(tmp_path):
    engine = create_engine(
        f"sqlite:///{tmp_path / 'test.db'}", connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine)

    def test_db():
        with sessions() as db:
            yield db

    app.dependency_overrides[get_db] = test_db
    # The dependency override uses a separate on-disk database.
    yield TestClient(app)
    app.dependency_overrides.clear()
    engine.dispose()


def test_crud_and_persistence(client):
    assert client.get("/health").json() == {"status": "ok"}
    created = client.post("/notes", json={"title": "First", "content": "Hello"})
    assert created.status_code == 201
    note_id = created.json()["id"]
    assert client.get("/notes").json()[0]["id"] == note_id
    assert client.get(f"/notes/{note_id}").json()["title"] == "First"
    updated = client.put(f"/notes/{note_id}", json={"title": "Edited", "content": "Updated"})
    assert updated.json()["title"] == "Edited"
    assert client.delete(f"/notes/{note_id}").status_code == 204
    for method in ("get", "put", "delete"):
        kwargs = {"json": {"title": "X", "content": "Y"}} if method == "put" else {}
        assert getattr(client, method)(f"/notes/{note_id}", **kwargs).status_code == 404
    assert client.post("/notes", json={"title": "", "content": "x"}).status_code == 422


def test_ai_history_persists(client, monkeypatch):
    monkeypatch.setattr(ai, "ask_model", lambda question: "A test answer.")
    response = client.post("/ai/ask", json={"question": "What is an API?"})
    assert response.status_code == 200
    row = response.json()
    assert row["answer"] == "A test answer."
    assert row["created_at"]
    assert client.get("/ai/history").json()[0]["id"] == row["id"]


def test_ollama_unavailable(client, monkeypatch):
    def unavailable(question):
        raise ai.OllamaError("Ollama unavailable")

    monkeypatch.setattr(ai, "ask_model", unavailable)
    assert client.post("/ai/ask", json={"question": "Hello"}).status_code == 503
    assert client.get("/ai/history").json() == []


def test_home_and_docs(client):
    assert "Local AI Workspace" in client.get("/").text
    assert client.get("/docs").status_code == 200
    assert "/ai/ask" in client.get("/openapi.json").json()["paths"]
