from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Bridge configuration, loaded from environment / .env."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # --- This bridge ---
    auth_mode: str = "none"  # none | header | oauth
    host: str = "0.0.0.0"
    port: int = 8000
    mcp_config: str = ".mcp.json"  # upstream definition (mcpServers schema)

    # --- OAuth ---
    oauth_provider: str = "memory"  # memory | remote
    bridge_public_url: str = "http://localhost:8000"
    oauth_issuer: str | None = None
    oauth_jwks_uri: str | None = None
    oauth_auth_server: str | None = None  # defaults to oauth_issuer
    oauth_audience: str | None = None
    oauth_algorithm: str = "RS256"

    @field_validator(
        "oauth_issuer",
        "oauth_jwks_uri",
        "oauth_auth_server",
        "oauth_audience",
        mode="before",
    )
    @classmethod
    def _empty_to_none(cls, v):
        # .env entries left blank (e.g. OAUTH_AUDIENCE=) arrive as "" — treat as unset.
        if isinstance(v, str) and v.strip() == "":
            return None
        return v

    @field_validator("bridge_public_url", mode="before")
    @classmethod
    def _blank_keeps_default(cls, v):
        # A blank BRIDGE_PUBLIC_URL in .env must not override the default.
        if isinstance(v, str) and v.strip() == "":
            return "http://localhost:8000"
        return v


settings = Settings()
