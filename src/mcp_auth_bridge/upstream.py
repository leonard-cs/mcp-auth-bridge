from fastmcp.server.providers.proxy import ProxyClient

def build_stdio_upstream_client() -> ProxyClient:
    """Bridge stdio server."""
    from fastmcp.client.transports import StdioTransport
    
    transport = StdioTransport(
        command="",
        args=[""],
        env={},
    )
    return ProxyClient(transport)

def build_header_upstream_client() -> ProxyClient:
    """Bridge header-auth server."""
    from fastmcp.client.transports import StreamableHttpTransport
    
    transport = StreamableHttpTransport(
        url="",
        headers={"": ""},
    )
    return ProxyClient(transport)