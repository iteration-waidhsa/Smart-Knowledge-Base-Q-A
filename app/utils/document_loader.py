import warnings
from pathlib import Path
from typing import List
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

warnings.filterwarnings("ignore", message=".*langchain-community is being sunset.*")
from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader,
    Docx2txtLoader,
)
from app.config import get_settings


SUPPORTED_EXTENSIONS = {
    ".pdf": PyPDFLoader,
    ".txt": TextLoader,
    ".md": TextLoader,
    ".docx": Docx2txtLoader,
}


def load_document(file_path: str) -> List[Document]:
    path = Path(file_path)
    extension = path.suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"不支持的文件格式: {extension}")

    loader_class = SUPPORTED_EXTENSIONS[extension]
    if loader_class == TextLoader:
        loader = loader_class(str(path), encoding="utf-8")
    else:
        loader = loader_class(str(path))
    return loader.load()


def split_documents(documents: List[Document]) -> List[Document]:
    settings = get_settings()
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", "。", "！", "？", ".", "!", "?", " ", ""],
    )
    return text_splitter.split_documents(documents)


def process_document(file_path: str) -> List[Document]:
    return split_documents(load_document(file_path))
