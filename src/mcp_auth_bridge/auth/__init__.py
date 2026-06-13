from .none import build_none_auth
from .oauth import build_oauth_auth

def build_auth_provider(auth_mode: str):
    if auth_mode == "none":
        return build_none_auth()   # returns None
    if auth_mode == "oauth":
        return build_oauth_auth()  # returns OAuthProxy
    raise ValueError(f"Unknown AUTH_MODE: {auth_mode}")