import asyncio

from app.mcp.server import mcp


async def main():
    tools = await mcp.list_tools()

    print("\nAvailable MCP tools:\n")

    for tool in tools:
        print(f"- {tool.name}")
        print(f"  Description: {tool.description}")
        print()


if __name__ == "__main__":
    asyncio.run(main())