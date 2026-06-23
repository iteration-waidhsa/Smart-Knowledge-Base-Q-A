import pytest
from unittest.mock import patch, MagicMock
from app.core.rag import RAGEngine


@pytest.fixture
def mock_embeddings():
    with patch("app.core.rag.get_embeddings") as mock:
        mock.return_value = MagicMock()
        yield mock


@pytest.fixture
def mock_chroma():
    with patch("app.core.rag.Chroma") as mock:
        yield mock


def test_rag_engine_init(mock_embeddings, mock_chroma):
    engine = RAGEngine()
    assert engine is not None
    mock_chroma.assert_called_once()


def test_rag_search(mock_embeddings, mock_chroma):
    mock_instance = MagicMock()
    mock_chroma.return_value = mock_instance
    mock_instance.similarity_search.return_value = [
        MagicMock(page_content="测试内容", metadata={"source": "test.pdf"})
    ]

    engine = RAGEngine()
    results = engine.search("测试问题")

    assert len(results) == 1
    mock_instance.similarity_search.assert_called_once()


def test_rag_add_documents(mock_embeddings, mock_chroma):
    mock_instance = MagicMock()
    mock_chroma.return_value = mock_instance

    engine = RAGEngine()

    from langchain_core.documents import Document
    docs = [
        Document(page_content="测试内容", metadata={}),
    ]

    count = engine.add_documents(docs, "test_doc_id")
    assert count == 1
    mock_instance.add_documents.assert_called_once()
