"""File management service."""

import csv
from typing import List
from pathlib import Path
from models.ad_recipe import AdResult


class FileService:
    """Service for file operations."""
    
    @staticmethod
    def save_manifest(results: List[AdResult], output_dir: Path) -> Path:
        """Save results to a CSV manifest file."""
        manifest_path = output_dir / "manifest.csv"
        
        if not results:
            return manifest_path
        
        # Get fieldnames from first result
        fieldnames = list(results[0].to_dict().keys())
        
        with open(manifest_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for result in results:
                writer.writerow(result.to_dict())
        
        return manifest_path
