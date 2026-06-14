from pydantic import AnyHttpUrl
from fastmcp.server.auth import RemoteAuthProvider
from fastmcp.server.auth.providers.in_memory import InMemoryOAuthProvider
from fastmcp.server.auth.providers.jwt import JWTVerifier
from mcp.server.auth.settings import ClientRegistrationOptions


def build_oauth_auth(settings):
    """Select the OAuth provider via OAUTH_PROVIDER (memory | remote).

    Defaults to the local in-memory provider so the oauth path is testable
    out of the box; set OAUTH_PROVIDER=remote for a real IdP.
    """
    if settings.oauth_provider.lower() == "remote":
        return build_oauth_remote(settings)
    return build_oauth_memory(settings)


def build_oauth_memory(settings):
    """Local, self-contained OAuth 2.1 server for testing the oauth path.

    Testing/dev only; tokens reset on restart.
    """
    return InMemoryOAuthProvider(
        base_url=settings.bridge_public_url,
        client_registration_options=ClientRegistrationOptions(enabled=True),
    )


def build_oauth_remote(settings):
    """Generic OIDC resource-server auth — works with any DCR-capable provider
    (WorkOS AuthKit, Descope, Scalekit, Keycloak, ...).

    The bridge only verifies JWTs against the provider's JWKS and advertises
    that provider to clients; the IdP handles login/registration.
    """
    missing = [
        name
        for name, value in (
            ("OAUTH_ISSUER", settings.oauth_issuer),
            ("OAUTH_JWKS_URI", settings.oauth_jwks_uri),
        )
        if not value
    ]
    if settings.bridge_public_url.startswith("http://localhost"):
        missing.append("BRIDGE_PUBLIC_URL (must be a public https URL)")
    if missing:
        raise ValueError(
            "OAUTH_PROVIDER=remote requires: " + ", ".join(missing)
        )

    verifier = JWTVerifier(
        jwks_uri=settings.oauth_jwks_uri,
        issuer=settings.oauth_issuer,
        audience=settings.oauth_audience,
        algorithm=settings.oauth_algorithm,
    )
    return RemoteAuthProvider(
        token_verifier=verifier,
        authorization_servers=[
            AnyHttpUrl(settings.oauth_auth_server or settings.oauth_issuer)
        ],
        base_url=settings.bridge_public_url,
    )
