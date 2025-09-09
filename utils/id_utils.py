"""ID generation utilities."""

import hashlib
from typing import List, Optional


def combo_uid(prompt: str, image_urls: List[str], seed: Optional[int]) -> str:
    """Generate a unique identifier for a combination of prompt, URLs, and seed."""
    base = f"{prompt}|{image_urls}|{seed}"
    return hashlib.sha1(base.encode()).hexdigest()[:10]
