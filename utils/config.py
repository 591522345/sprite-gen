"""API key management. Stores to ~/.claude/sprite-gen-config.json — never in git."""

import json
import os
from pathlib import Path
from typing import Optional, Dict

CONFIG_PATH = Path.home() / ".claude" / "sprite-gen-config.json"


def _ensure_claude_dir() -> None:
    """Create .claude directory if it doesn't exist."""
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)


def _read_config() -> Dict:
    """Read config file, return empty dict if missing or corrupt."""
    if not CONFIG_PATH.exists():
        return {}
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return {}


def _write_config(data: Dict) -> None:
    """Write config file atomically."""
    _ensure_claude_dir()
    tmp_path = CONFIG_PATH.with_suffix(".tmp")
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    tmp_path.replace(CONFIG_PATH)


def get_api_key(api_name: str) -> Optional[str]:
    """Get API key for the given adapter. Returns None if not configured."""
    config = _read_config()
    return config.get("api_keys", {}).get(api_name)


def set_api_key(api_name: str, key: str) -> None:
    """Save API key for the given adapter."""
    config = _read_config()
    if "api_keys" not in config:
        config["api_keys"] = {}
    config["api_keys"][api_name] = key
    _write_config(config)


def get_default_api() -> Optional[str]:
    """Get the last-used or default API name."""
    config = _read_config()
    return config.get("default_api")


def set_default_api(api_name: str) -> None:
    """Set the default API for future use."""
    config = _read_config()
    config["default_api"] = api_name
    _write_config(config)
