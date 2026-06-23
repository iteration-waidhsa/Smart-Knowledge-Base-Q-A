from langchain_anthropic import ChatAnthropic
from app.config import get_settings


def get_llm() -> ChatAnthropic:
    settings = get_settings()
    if not settings.anthropic_api_key:
        raise ValueError("ANTHROPIC_API_KEY 未配置，请在 .env 文件中设置")
    return ChatAnthropic(
        model=settings.anthropic_model,
        anthropic_api_key=settings.anthropic_api_key,
        anthropic_api_url=settings.anthropic_api_base,
        temperature=0.1,
        max_tokens=2000,
    )
