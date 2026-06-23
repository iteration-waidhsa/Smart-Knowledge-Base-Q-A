import uuid
import json
import logging
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import Dict

from app.models.schemas import (
    DocumentUploadResponse,
    DocumentInfo,
    DocumentListResponse,
)
from app.core.rag import get_rag_engine
from app.utils.document_loader import process_document, SUPPORTED_EXTENSIONS


logger = logging.getLogger("uvicorn")
router = APIRouter()

METADATA_FILE = Path("./data/document_metadata.json")
document_store: Dict[str, DocumentInfo] = {}


def load_metadata():
    global document_store
    if METADATA_FILE.exists():
        try:
            with open(METADATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                for doc_id, info in data.items():
                    document_store[doc_id] = DocumentInfo(**info)
        except Exception as e:
            logger.warning(f"加载文档元数据失败: {e}")


def save_metadata():
    METADATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    data = {doc_id: info.model_dump() for doc_id, info in document_store.items()}
    with open(METADATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


load_metadata()


@router.post("/documents/upload", response_model=DocumentUploadResponse)
async def upload_document(file: UploadFile = File(...)):
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件格式: {file_ext}。支持: {', '.join(SUPPORTED_EXTENSIONS.keys())}"
        )

    upload_dir = Path("./data/uploads")
    upload_dir.mkdir(parents=True, exist_ok=True)

    doc_id = str(uuid.uuid4())[:8]
    file_path = upload_dir / f"{doc_id}{file_ext}"

    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    try:
        chunks = process_document(str(file_path))
        rag = get_rag_engine()
        chunk_count = rag.add_documents(chunks, doc_id)

        doc_info = DocumentInfo(
            doc_id=doc_id,
            filename=file.filename,
            chunk_count=chunk_count,
            upload_time=str(file_path.stat().st_mtime),
        )
        document_store[doc_id] = doc_info
        save_metadata()

        return DocumentUploadResponse(
            filename=file.filename,
            doc_id=doc_id,
            chunk_count=chunk_count,
            message=f"文档上传成功，已分割为 {chunk_count} 个文本块",
        )

    except Exception as e:
        file_path.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail=f"文档处理失败: {str(e)}")


@router.get("/documents", response_model=DocumentListResponse)
async def list_documents():
    documents = list(document_store.values())
    return DocumentListResponse(documents=documents, total=len(documents))


@router.delete("/documents/{doc_id}")
async def delete_document(doc_id: str):
    if doc_id not in document_store:
        raise HTTPException(status_code=404, detail="文档不存在")

    try:
        rag = get_rag_engine()
        rag.delete_by_doc_id(doc_id)

        doc_info = document_store.pop(doc_id)
        save_metadata()

        for f in Path("./data/uploads").glob(f"{doc_id}.*"):
            f.unlink(missing_ok=True)

        return {"message": f"文档 {doc_info.filename} 已删除"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除失败: {str(e)}")


@router.post("/documents/scan")
async def scan_documents():
    scan_dir = Path("./data/documents")
    if not scan_dir.exists():
        scan_dir.mkdir(parents=True, exist_ok=True)
        return {"message": "目录已创建，请将文档放入 data/documents/ 后重新扫描", "imported": 0}

    rag = get_rag_engine()
    imported = 0

    for file_path in scan_dir.iterdir():
        if not file_path.is_file():
            continue

        ext = file_path.suffix.lower()
        if ext not in SUPPORTED_EXTENSIONS:
            continue

        already_imported = any(
            info.filename == file_path.name for info in document_store.values()
        )
        if already_imported:
            continue

        try:
            doc_id = str(uuid.uuid4())[:8]
            chunks = process_document(str(file_path))
            chunk_count = rag.add_documents(chunks, doc_id)

            doc_info = DocumentInfo(
                doc_id=doc_id,
                filename=file_path.name,
                chunk_count=chunk_count,
                upload_time=str(file_path.stat().st_mtime),
            )
            document_store[doc_id] = doc_info
            imported += 1
        except Exception as e:
            logger.warning(f"扫描导入失败: {file_path.name} - {e}")
            continue

    if imported > 0:
        save_metadata()

    return {"message": f"扫描完成，新导入 {imported} 个文档", "imported": imported}
