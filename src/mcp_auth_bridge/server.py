from fastmcp import FastMCP
from fastmcp.server.providers.proxy import FastMCPProxy

from .auth import build_auth_provider
from .upstream import load_upstream_config


def build_server() -> FastMCPProxy:
    config = load_upstream_config()
    auth = build_auth_provider("oauth")  # none | header | oauth

    proxy = FastMCP.as_proxy(config, name="My FastMCP Proxy", auth=auth)
    return proxy
