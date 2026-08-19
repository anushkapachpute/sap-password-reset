import asyncio

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    server_params = StdioServerParameters(
        command="python",
        args=["-m", "app.mcp.server"],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:

            await session.initialize()

            tools = await session.list_tools()

            print("\nMCP tools available:")

            for tool in tools.tools:
                print(f"- {tool.name}")

            result = await session.call_tool(
                "reset_sap_password",
                {
                    "employee_id": "U1001",
                    # "employee_id": "U1003",
                },
            )

            print("\nreset_sap_password result:")
            print(result)   


if __name__ == "__main__":
    asyncio.run(main())