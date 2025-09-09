"""Application settings and configuration."""

import os
import time
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv


@dataclass
class Settings:
    """Application settings."""
    workflow: str
    recipe_path: str
    concurrency: int
    run_id: str
    output_dir: Path
    fal_key: str
    
    @classmethod
    def load(cls) -> "Settings":
        """Load settings from environment and defaults."""
        load_dotenv()
        
        # Load FAL API key
        fal_key = os.getenv("FAL_KEY")
        if not fal_key:
            raise ValueError("FAL_KEY environment variable is required")
        
        # Generate run ID
        run_id = time.strftime("%Y-%m-%dT%H-%M-%S")
        
        # Create output directory
        output_dir = Path("outputs") / run_id
        output_dir.mkdir(parents=True, exist_ok=True)
        
        return cls(
            workflow=os.getenv("WORKFLOW", "workflows/tomsanchez2341/simple-workflow"),
            recipe_path=os.getenv("RECIPE_PATH", "recipes/recipe1.yaml"),
            concurrency=int(os.getenv("CONCURRENCY", "2")),
            run_id=run_id,
            output_dir=output_dir,
            fal_key=fal_key
        )
