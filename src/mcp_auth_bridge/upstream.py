import json
import os
from pathlib import Path


DEFAULT_MCP_CONFIG = ".mcp.json"


def load_upstream_config(path: str | None = None) -> dict:
    """Load the upstream MCP server definition from an mcp.json file."""
    config_path = Path(path or os.environ.get("MCP_CONFIG", DEFAULT_MCP_CONFIG))
    with config_path.open() as f:
        return json.load(f)
