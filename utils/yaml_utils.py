"""YAML loading utilities."""

import json
from typing import Dict, Any


def load_yaml(path: str) -> Dict[str, Any]:
    """Load YAML file with fallback to JSON parsing."""
    try:
        import yaml
        with open(path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    except ModuleNotFoundError:
        # Fallback: simple JSON parsing if PyYAML not available
        with open(path, "r", encoding="utf-8") as f:
            return json.loads(f.read())
