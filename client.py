import asyncio
import sys
from typing import Optional
from contextlib import AsyncExitStack

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class HubSpotMCPClient:
    def __init__(self):
        self.session: Optional[ClientSession] = None
        self.exit_stack = AsyncExitStack()

    async def connect_to_server(self, server_script_path: str):
        """Connect to HubSpot MCP server"""
        server_params = StdioServerParameters(
            command="python",
            args=[server_script_path],
            env=None
        )

        stdio_transport = await self.exit_stack.enter_async_context(stdio_client(server_params))
        self.stdio, self.write = stdio_transport
        self.session = await self.exit_stack.enter_async_context(ClientSession(self.stdio, self.write))

        await self.session.initialize()

        response = await self.session.list_tools()
        tools = response.tools
        print("\n✅ Connected to HubSpot Server with tools:", [tool.name for tool in tools])

    async def process_query(self, tool_name: str, params: dict):
        """Directly call server tool"""
        if not self.session:
            print("⚠️ Not connected to server.")
            return

        result = await self.session.call_tool(tool_name, params)
        print("\n📋 Result:\n", result.content[0].text)

    async def chat_loop(self):
        """Simple interactive loop"""
        print("\n🤖 HubSpot CRM Client Started!")
        print("Available tools: get_contacts, create_contact, get_deals")
        print("Type 'quit' to exit.\n")

        while True:
            cmd = input("Enter command (get_contacts/create_contact/get_deals): ").strip()
            if cmd.lower() == "quit":
                break

            try:
                if cmd == "get_contacts":
                    limit = input("Enter limit (default 10): ").strip()
                    limit = int(limit) if limit else 10
                    await self.process_query(cmd, {"limit": limit})

                elif cmd == "create_contact":
                    firstname = input("Enter first name: ").strip()
                    lastname = input("Enter last name: ").strip()
                    email = input("Enter email: ").strip()
                    
                    if not firstname or not email:
                        print("❌ First name and email are required!")
                        continue
                    
                    await self.process_query(cmd, {
                        "firstname": firstname,
                        "lastname": lastname,
                        "email": email
                    })

                elif cmd == "get_deals":
                    limit = input("Enter limit (default 10): ").strip()
                    limit = int(limit) if limit else 10
                    await self.process_query(cmd, {"limit": limit})

                else:
                    print("❌ Unknown command. Available: get_contacts, create_contact, get_deals")
                    
            except Exception as e:
                print(f"❌ Error: {e}")

    async def cleanup(self):
        await self.exit_stack.aclose()


async def main():
    if len(sys.argv) < 2:
        print("Usage: python hubspot_mcp_client.py hubspot_mcp_server.py")
        sys.exit(1)

    client = HubSpotMCPClient()
    try:
        await client.connect_to_server(sys.argv[1])
        await client.chat_loop()
    finally:
        await client.cleanup()


if __name__ == "__main__":
    asyncio.run(main())