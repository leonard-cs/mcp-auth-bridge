A FastMCP proxy that wraps any MCP server — remote (header-auth or none) or local stdio — and re-exposes it over HTTP with header-auth, OAuth, or no-auth, bridging servers to clients whose auth or transport support differs.

uv run -m mcp_auth_bridge
npx @modelcontextprotocol/inspector