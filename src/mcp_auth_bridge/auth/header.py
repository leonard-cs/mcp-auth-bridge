from fastmcp.server.auth.providers.jwt import StaticTokenVerifier

# Static bearer tokens the bridge accepts from clients. Each request must send:
#   Authorization: Bearer <token>
# NOTE: plaintext tokens — for local testing/dev only, never production.
BRIDGE_TOKENS = {
    "test-secret-token-123": {
        "client_id": "test-client",
        "scopes": [],
    },
}


def build_header_auth():
    return StaticTokenVerifier(tokens=BRIDGE_TOKENS)
