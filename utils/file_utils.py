"""File-related utility functions."""

from pathlib import Path
import requests


def slugify(s: str) -> str:
    """Convert string to a slug-safe format."""
    return "".join(c if c.isalnum() else "-" for c in s.lower()).strip("-").strip()


def download(url: str, dest: Path) -> None:
    """Download a file from URL to destination path."""
    response = requests.get(url, timeout=180)
    response.raise_for_status()
    dest.write_bytes(response.content)
