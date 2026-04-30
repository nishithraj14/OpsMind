from .registry import TOOL_REGISTRY


class MCPServer:

    async def call_tool(self, tool_name: str, payload: dict):
        if tool_name not in TOOL_REGISTRY:
            raise Exception(f"Tool {tool_name} not found")

        tool = TOOL_REGISTRY[tool_name]

        return await tool(payload)