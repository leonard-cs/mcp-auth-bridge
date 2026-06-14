from .none import build_none_auth
from .header import build_header_auth
from .oauth import build_oauth_auth

def build_auth_provider(settings):
    auth_mode = settings.auth_mode
    if auth_mode == "none":
        return build_none_auth()          # returns None
    if auth_mode == "header":
        return build_header_auth()         # returns StaticTokenVerifier
    if auth_mode == "oauth":
        return build_oauth_auth(settings)  # InMemoryOAuthProvider | RemoteAuthProvider
    raise ValueError(f"Unknown AUTH_MODE: {auth_mode}")