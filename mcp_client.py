# python
import asyncio
import json
import sys
from typing import Optional

from mcp import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters


async def run_client(server_script_path: str, tool_to_call: Optional[str] = None, tool_args: Optional[dict] = None):
    # Start de server als subprocess via stdio
    server_params = StdioServerParameters(
        command=sys.executable,           # gebruik dezelfde Python interpreter
        args=["-u", server_script_path],  # -u = unbuffered IO, belangrijk voor stdio
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize MCP handshake
            await session.initialize()

            # Tools ophalen
            tools = await session.list_tools()
            print("Tools op server:")
            for t in tools.tools:
                print(f"- {t.name}: {t.description or ''}")

            # Optioneel: tool aanroepen
            if tool_to_call:
                print(f"\nRoep tool aan: {tool_to_call} met args: {tool_args or {}}")
                result = await session.call_tool(name=tool_to_call, arguments=tool_args or {})
                # Resultaat tonen (afhankelijk van content type)
                for item in result.content:
                    if hasattr(item, "text") and item.text is not None:
                        print("Result (text):", item.text)
                    else:
                        print("Result (raw):", json.dumps(item.model_dump(), ensure_ascii=False, indent=2))


def main():
    if len(sys.argv) < 2:
        print("Gebruik: python client.py pad/naar/mcp_server.py [toolnaam] [tool_args_json]")
        print("Voorbeeld: python client.py mcp_server.py count_letters '{\"word\":\"hello\",\"letter\":\"l\"}'")
        sys.exit(1)

    server_script = sys.argv[1]
    tool_name = sys.argv[2] if len(sys.argv) >= 3 else None
    tool_args = json.loads(sys.argv[3]) if len(sys.argv) >= 4 else None

    asyncio.run(run_client(server_script, tool_name, tool_args))


if __name__ == "__main__":
    main()
