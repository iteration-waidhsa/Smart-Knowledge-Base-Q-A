import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock

from app.main import app


client = TestClient(app)


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "version" in data


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"


@patch("app.api.chat.get_rag_engine")
def test_chat_rag_mode(mock_rag):
    mock_engine = MagicMock()
    mock_rag.return_value = mock_engine
    mock_engine.search.return_value = []

    response = client.post(
        "/api/chat",
        json={"message": "测试问题", "use_agent": False},
    )
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data
    assert "session_id" in data


def test_chat_empty_message():
    response = client.post(
        "/api/chat",
        json={"message": "", "use_agent": False},
    )
    assert response.status_code == 422


def test_list_documents():
    response = client.get("/api/documents")
    assert response.status_code == 200
    data = response.json()
    assert "documents" in data
    assert "total" in data
