import streamlit as st
import requests
import os
from typing import List, Dict

API_BASE = os.getenv("API_BASE", "http://localhost:8000")


def init_session_state():
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "session_id" not in st.session_state:
        st.session_state.session_id = None


def chat_with_api(message: str, use_agent: bool = False) -> Dict:
    try:
        history = []
        for msg in st.session_state.messages[-20:]:
            history.append({
                "role": msg["role"],
                "content": msg["content"],
            })

        response = requests.post(
            f"{API_BASE}/api/chat",
            json={
                "message": message,
                "use_agent": use_agent,
                "session_id": st.session_state.session_id,
                "chat_history": history,
            },
            timeout=60,
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": str(e)}


def upload_document(file) -> Dict:
    try:
        files = {"file": (file.name, file, file.type)}
        response = requests.post(
            f"{API_BASE}/api/documents/upload",
            files=files,
            timeout=120,
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": str(e)}


def get_documents() -> List[Dict]:
    try:
        response = requests.get(f"{API_BASE}/api/documents", timeout=10)
        response.raise_for_status()
        return response.json().get("documents", [])
    except requests.exceptions.RequestException:
        return []


def delete_document(doc_id: str) -> Dict:
    try:
        response = requests.delete(
            f"{API_BASE}/api/documents/{doc_id}",
            timeout=10,
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": str(e)}


def main():
    st.set_page_config(
        page_title="智能知识库问答系统",
        page_icon="🤖",
        layout="wide",
    )

    st.title("🤖 智能知识库问答系统")
    st.caption("基于 RAG + Agent 的智能问答 | FastAPI + LangChain + ChromaDB")

    init_session_state()

    with st.sidebar:
        st.header("⚙️ 设置")

        use_agent = st.toggle("启用 Agent 模式", value=False)
        if use_agent:
            st.info("Agent 模式：支持工具调用（知识库检索、时间查询、计算器）")

        st.divider()

        st.header("📚 文档管理")

        uploaded_file = st.file_uploader(
            "上传文档",
            type=["pdf", "txt", "md", "docx"],
            help="支持 PDF、TXT、Markdown、DOCX 格式",
        )

        if uploaded_file:
            if st.button("📤 上传到知识库"):
                with st.spinner("正在上传和处理文档..."):
                    result = upload_document(uploaded_file)
                    if "error" in result:
                        st.error(f"上传失败: {result['error']}")
                    else:
                        st.success(f"✅ {result['message']}")
                        st.rerun()

        st.divider()

        st.header("📋 已上传文档")
        documents = get_documents()

        if documents:
            for doc in documents:
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.text(f"📄 {doc['filename']}")
                    st.caption(f"文本块: {doc['chunk_count']}")
                with col2:
                    if st.button("🗑️", key=f"del_{doc['doc_id']}"):
                        result = delete_document(doc['doc_id'])
                        if "error" in result:
                            st.error(f"删除失败: {result['error']}")
                        else:
                            st.success("已删除")
                            st.rerun()
        else:
            st.info("暂无文档，请上传")

    st.header("💬 对话")

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("sources"):
                with st.expander("📎 参考来源"):
                    for source in msg["sources"]:
                        st.markdown(f"- {source}")

    if prompt := st.chat_input("输入你的问题..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("思考中..."):
                result = chat_with_api(prompt, use_agent)

                if "error" in result:
                    st.error(f"错误: {result['error']}")
                    answer = "抱歉，发生了错误，请稍后重试。"
                    sources = None
                else:
                    answer = result["answer"]
                    sources = result.get("sources")

                    if result.get("session_id"):
                        st.session_state.session_id = result["session_id"]

                st.markdown(answer)

                if sources:
                    with st.expander("📎 参考来源"):
                        for source in sources:
                            st.markdown(f"- {source}")

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources,
                })

    if st.session_state.messages:
        if st.sidebar.button("🗑️ 清空对话"):
            st.session_state.messages = []
            st.session_state.session_id = None
            st.rerun()


if __name__ == "__main__":
    main()
