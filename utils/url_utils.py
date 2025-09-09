"""URL handling utilities."""

from typing import List
import fal_client


def ensure_urls(paths: List[str]) -> List[str]:
    """
    Convert local file paths to URLs by uploading to fal.
    Paths that are already URLs are returned as-is.
    """
    urls = []
    for path in paths:
        if path.startswith("http://") or path.startswith("https://"):
            urls.append(path)
        else:
            # Upload local file to fal and get URL
            result = fal_client.upload_file(path)
            urls.append(result)
    return urls
