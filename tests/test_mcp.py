import asyncio

from app.mcp.server import mcp


def get_tools():
    return asyncio.run(mcp.list_tools())


def test_mcp_server_has_check_user_tool():
    tools = get_tools()

    tool_names = {tool.name for tool in tools}

    assert "check_user" in tool_names


def test_mcp_server_has_validate_user_tool():
    tools = get_tools()

    tool_names = {tool.name for tool in tools}

    assert "validate_user" in tool_names