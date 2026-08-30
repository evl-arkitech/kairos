"""
E V O L V 3 D  A R K I T E C H T U R E
KAIROS Model Context Protocol (MCP) Client
Connects the local Python agent ecosystem to the Cloudflare Edge MCP Server.
"""

import aiohttp
import json
import logging
from typing import Any, Dict

logger = logging.getLogger("kairos.mcp_client")

class KairosMCPClient:
    def __init__(self, endpoint_url: str = "https://kairos-mcp-server.evl-arkitech.workers.dev"):
        """
        Initializes the MCP Client. 
        Defaults to local Wrangler dev environment, but can point to production Cloudflare URL.
        """
        self.endpoint_url = endpoint_url

    async def _send_jsonrpc(self, method: str, params: Dict[str, Any] = None) -> Dict[str, Any]:
        payload = {
            "jsonrpc": "2.0",
            "method": method,
            "id": 1
        }
        if params:
            payload["params"] = params

        async with aiohttp.ClientSession() as session:
            try:
                async with session.post(self.endpoint_url, json=payload, headers={"Content-Type": "application/json"}) as response:
                    if response.status != 200:
                        raw_text = await response.text()
                        logger.error(f"MCP Server HTTP Error {response.status}: {raw_text}")
                        return {}
                    
                    data = await response.json()
                    if "error" in data:
                        logger.error(f"MCP JSON-RPC Error: {data['error']}")
                        return {}
                    
                    return data.get("result", {})
            except Exception as e:
                logger.error(f"MCP Connection failed: {e}")
                return {}

    async def initialize(self) -> Dict[str, Any]:
        """
        Executes the MCP handshake to discover server capabilities.
        """
        return await self._send_jsonrpc("initialize")

    async def list_tools(self) -> Dict[str, Any]:
        """
        Queries the MCP server for available tools.
        """
        return await self._send_jsonrpc("tools/list")

    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executes an edge tool (e.g., query_world_graph) on the Cloudflare MCP Server.
        """
        params = {
            "name": tool_name,
            "arguments": arguments
        }
        return await self._send_jsonrpc("tools/call", params)

async def test_mcp():
    client = KairosMCPClient()
    print("1. Initializing MCP Edge Server...")
    init = await client.initialize()
    print(init)

    print("\n2. Discovering Edge Tools...")
    tools = await client.list_tools()
    print(tools)

    print("\n3. Querying D1 World Graph (Sector Alpha)...")
    res = await client.call_tool("query_world_graph", {"sector": "Alpha"})
    print(res)

if __name__ == "__main__":
    import asyncio
    asyncio.run(test_mcp())
