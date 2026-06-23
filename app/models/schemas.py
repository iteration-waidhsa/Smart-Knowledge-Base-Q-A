from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum


class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class ChatMessage(BaseModel):
    role: MessageRole
    content: str


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    use_agent: bool = Field(default=False)
    session_id: Optional[str] = Field(default=None)
    chat_history: Optional[List[ChatMessage]] = Field(default=None)


class ChatResponse(BaseModel):
    answer: str
    sources: Optional[List[str]] = None
    session_id: str
    use_agent: bool = False


class DocumentUploadResponse(BaseModel):
    filename: str
    doc_id: str
    chunk_count: int
    message: str


class DocumentInfo(BaseModel):
    doc_id: str
    filename: str
    chunk_count: int
    upload_time: str


class DocumentListResponse(BaseModel):
    documents: List[DocumentInfo]
    total: int


class HealthResponse(BaseModel):
    status: str = "ok"
    version: str = "1.0.0"


class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
