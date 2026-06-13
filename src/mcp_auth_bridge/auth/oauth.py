from fastmcp.server.auth import RemoteAuthProvider
from mcp.server.auth.settings import ClientRegistrationOptions
from fastmcp.server.auth.providers.in_memory import InMemoryOAuthProvider
from fastmcp.server.auth.providers.jwt import JWTVerifier

# Public base URL this bridge is reachable at. Must match where clients connect,
# since it's advertised in the OAuth metadata clients discover.
BRIDGE_BASE_URL = "http://localhost:8000"


def build_oauth_auth():
    """Local, self-contained OAuth 2.1 server for testing the oauth path.

    Testing/dev only; tokens live in memory and reset on restart.
    """
    return InMemoryOAuthProvider(
        base_url=BRIDGE_BASE_URL,
        client_registration_options=ClientRegistrationOptions(enabled=True),
    )


def build_oauth_jwt():
    """Real-IdP path: validate JWTs issued by an external authorization server."""
    token_verifier = JWTVerifier(jwks_uri="", issuer="", audience="")
    return RemoteAuthProvider(
        token_verifier=token_verifier,
        authorization_servers=[],
        base_url=BRIDGE_BASE_URL,
    )
