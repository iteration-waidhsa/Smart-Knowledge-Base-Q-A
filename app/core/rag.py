from typing import List, Optional
from langchain_chroma import Chroma
from langchain_core.documents import Document
from app.core.embeddings import get_embeddings
from app.config import get_settings


class RAGEngine:
    def __init__(self):
        self.settings = get_settings()
        self.embeddings = get_embeddings()
        self.vectorstore = Chroma(
            collection_name=self.settings.chroma_collection_name,
            embedding_function=self.embeddings,
            persist_directory=self.settings.chroma_persist_dir,
        )

    def add_documents(self, documents: List[Document], doc_id: str) -> int:
        for doc in documents:
            doc.metadata["doc_id"] = doc_id
        self.vectorstore.add_documents(documents)
        return len(documents)

    def search(self, query: str, top_k: Optional[int] = None) -> List[Document]:
        k = top_k or self.settings.top_k
        return self.vectorstore.similarity_search(query, k=k)

    def search_with_score(self, query: str, top_k: Optional[int] = None):
        k = top_k or self.settings.top_k
        return self.vectorstore.similarity_search_with_score(query, k=k)

    def delete_by_doc_id(self, doc_id: str) -> bool:
        try:
            self.vectorstore.delete(where={"doc_id": doc_id})
            return True
        except Exception:
            return False

    def get_retriever(self, top_k: Optional[int] = None):
        k = top_k or self.settings.top_k
        return self.vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={"k": k},
        )


_rag_engine: Optional[RAGEngine] = None


def get_rag_engine() -> RAGEngine:
    global _rag_engine
    if _rag_engine is None:
        _rag_engine = RAGEngine()
    return _rag_engine
