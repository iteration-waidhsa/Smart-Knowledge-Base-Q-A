import uuid
from fastapi import APIRouter, HTTPException

from app.models.schemas import ChatRequest, ChatResponse
from app.core.rag import get_rag_engine
from app.core.llm import get_llm
from app.core.agent import chat_with_agent


router = APIRouter()

RAG_SYSTEM_PROMPT = "基于以下参考资料回答用户问题。如果参考资料中没有相关信息，请说明。\n\n参考资料：\n{context}\n\n请用中文回答。"


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    session_id = request.session_id or str(uuid.uuid4())[:8]

    try:
        history = []
        if request.chat_history:
            for msg in request.chat_history:
                history.append({"role": msg.role.value, "content": msg.content})

        if request.use_agent:
            result = chat_with_agent(request.message, chat_history=history)
            return ChatResponse(
                answer=result["answer"],
                sources=None,
                session_id=session_id,
                use_agent=True,
            )

        rag = get_rag_engine()
        docs = rag.search(request.message)

        if not docs:
            return ChatResponse(
                answer="抱歉，知识库中未找到相关信息。请尝试上传相关文档或换个问题。",
                sources=[],
                session_id=session_id,
                use_agent=False,
            )

        context = "\n\n".join([doc.page_content for doc in docs])
        sources = list(set([
            doc.metadata.get("source", "未知来源")
            for doc in docs
        ]))

        llm = get_llm()
        messages = [
            {"role": "system", "content": RAG_SYSTEM_PROMPT.format(context=context)},
            *history,
            {"role": "user", "content": request.message},
        ]

        response = llm.invoke(messages)

        content = response.content
        if isinstance(content, list):
            text_parts = [b.get("text", "") for b in content if b.get("type") == "text"]
            content = "\n".join(text_parts) if text_parts else str(content)

        return ChatResponse(
            answer=content,
            sources=sources,
            session_id=session_id,
            use_agent=False,
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"对话失败: {str(e)}")
