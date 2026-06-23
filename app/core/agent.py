import ast
import operator
from datetime import datetime
from typing import List, Optional
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent

from app.core.llm import get_llm
from app.core.rag import get_rag_engine


SYSTEM_MESSAGE = (
    "你是一个智能知识库助手。请根据用户的问题选择合适的工具来回答。"
    "如果问题涉及知识库中的内容，请优先使用知识库检索。"
    "回答时请使用中文，并保持友好和专业。"
)


_ALLOWED_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def _safe_eval(expression: str) -> str:
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError:
        return "错误：表达式语法不正确"

    def _eval(node):
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return node.value
            raise ValueError("不支持的常量")
        if isinstance(node, ast.BinOp):
            op = _ALLOWED_OPS.get(type(node.op))
            if op is None:
                raise ValueError("不支持的操作符")
            return op(_eval(node.left), _eval(node.right))
        if isinstance(node, ast.UnaryOp):
            op = _ALLOWED_OPS.get(type(node.op))
            if op is None:
                raise ValueError("不支持的操作符")
            return op(_eval(node.operand))
        raise ValueError("不支持的表达式")

    try:
        result = _eval(tree)
        return f"计算结果: {expression} = {result}"
    except Exception as e:
        return f"计算错误: {str(e)}"


@tool(description="从知识库中检索相关信息，当用户询问需要参考资料的问题时使用")
def knowledge_search(query: str) -> str:
    rag = get_rag_engine()
    docs = rag.search(query, top_k=3)
    if not docs:
        return "未找到相关知识库内容。"
    results = [
        f"[{i}] 文档ID: {doc.metadata.get('doc_id', '未知来源')}\n内容: {doc.page_content}"
        for i, doc in enumerate(docs, 1)
    ]
    return "\n\n".join(results)


@tool(description="获取当前时间，当用户询问当前时间或日期时使用")
def current_time(query: str = "") -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


@tool(description="数学计算器，当用户需要进行数学计算时使用，输入应为数学表达式")
def calculator(expression: str) -> str:
    return _safe_eval(expression)


def get_tools() -> List:
    return [knowledge_search, current_time, calculator]


def get_agent():
    llm = get_llm()
    return create_react_agent(
        model=llm,
        tools=get_tools(),
        system_message=SYSTEM_MESSAGE,
    )


def chat_with_agent(query: str, chat_history: Optional[List] = None) -> dict:
    agent = get_agent()
    messages = []
    if chat_history:
        for msg in chat_history:
            messages.append({"role": msg["role"], "content": msg["content"]})
    messages.append({"role": "user", "content": query})

    result = agent.invoke({"messages": messages})

    result_messages = result.get("messages", [])
    if not result_messages:
        answer = "抱歉，无法生成回答。"
    else:
        last = result_messages[-1].content
        if isinstance(last, list):
            text_parts = [b.get("text", "") for b in last if b.get("type") == "text"]
            answer = "\n".join(text_parts) if text_parts else str(last)
        else:
            answer = last

    return {"answer": answer, "intermediate_steps": []}
