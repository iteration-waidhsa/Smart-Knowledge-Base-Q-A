import pytest
from unittest.mock import patch, MagicMock
from app.core.agent import get_tools, calculator, current_time


def test_get_tools():
    tools = get_tools()
    assert len(tools) == 3

    tool_names = [t.name for t in tools]
    assert "knowledge_search" in tool_names
    assert "current_time" in tool_names
    assert "calculator" in tool_names


def test_calculator():
    result = calculator.invoke("1 + 1")
    assert "2" in result

    result = calculator.invoke("10 * 5")
    assert "50" in result


def test_calculator_invalid():
    result = calculator.invoke("abc")
    assert "错误" in result


def test_calculator_security():
    result = calculator.invoke("__import__('os').system('ls')")
    assert "错误" in result


def test_get_current_time():
    result = current_time.invoke("")
    assert result
    assert "-" in result
