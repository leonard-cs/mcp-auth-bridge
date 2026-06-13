from fastmcp.server.auth.providers.jwt import JWTVerifier
from fastmcp.server.auth import RemoteAuthProvider


def build_oauth_auth(settings):
    token_verifier = JWTVerifier(jwks_uri="", issuer="", audience="")

    auth = RemoteAuthProvider(
        token_verifier=token_verifier, authorization_servers=[], base_url=""
    )
    return auth
