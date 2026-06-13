from fastmcp import FastMCP
from fastmcp.server.providers.proxy import FastMCPProxy

from .auth import build_auth_provider
from .upstream import build_stdio_upstream_client


def build_server() -> FastMCPProxy:
    # Reuse one upstream session: safe only for stateless HTTP backends.
    transport = build_stdio_upstream_client().new()
    auth = build_auth_provider("header")  # none | header | oauth

    proxy = FastMCP.as_proxy(transport, name="My FastMCP Proxy", auth=auth)
    return proxy
