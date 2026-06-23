from contextlib import asynccontextmanager
from pathlib import Path
import logging
import uuid
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import health, chat, documents
from app.api.documents import document_store, save_metadata
from app.config import get_settings
from app.core.rag import get_rag_engine
from app.models.schemas import DocumentInfo
from app.utils.document_loader import process_document, SUPPORTED_EXTENSIONS


settings = get_settings()

app = FastAPI(
    title="智能知识库问答系统",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api", tags=["健康检查"])
app.include_router(chat.router, prefix="/api", tags=["对话"])
app.include_router(documents.router, prefix="/api", tags=["文档管理"])


@asynccontextmanager
async def lifespan(application: FastAPI):
    logger = logging.getLogger("uvicorn")
    try:
        scan_dir = Path("./data/documents")
        if not scan_dir.exists():
            scan_dir.mkdir(parents=True, exist_ok=True)
            logger.info("已创建 data/documents/ 目录，请将文档放入后重启或调用 /api/documents/scan")
        else:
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
                    logger.info(f"已导入: {file_path.name} ({chunk_count} 个文本块)")
                except Exception as e:
                    logger.warning(f"导入失败: {file_path.name} - {e}")
                    continue

            if imported > 0:
                save_metadata()
                logger.info(f"启动时自动导入 {imported} 个文档")
            else:
                logger.info("data/documents/ 目录无新文档需要导入")
    except Exception as e:
        logger.warning(f"自动扫描失败: {e}")

    yield
    logger.info("服务关闭")


app.lifespan = lifespan


@app.get("/")
async def root():
    return {
        "message": "欢迎使用智能知识库问答系统",
        "docs": "/docs",
        "version": "1.0.0",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=settings.debug,
    )
