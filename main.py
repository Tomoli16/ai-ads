"""Ad Factory - Clean Architecture Implementation."""

import asyncio
from typing import List

from config import Settings
from models import AdResult
from services import RecipeService, AdGenerationService, FileService


async def main():
    """Main application entry point."""
    # Load configuration
    settings = Settings.load()
    
    # Load and validate recipe
    recipe = RecipeService.load_recipe(settings.recipe_path)
    
    # Initialize services
    ad_service = AdGenerationService(settings.workflow, settings.output_dir)
    
    # Generate all combinations
    combinations = list(RecipeService.generate_combinations(recipe))
    
    # Create semaphore for concurrency control
    semaphore = asyncio.Semaphore(settings.concurrency)
    
    # Generate ads for all combinations
    tasks = [
        ad_service.generate_ad(combination, recipe.defaults, semaphore)
        for combination in combinations
    ]
    
    results: List[AdResult] = await asyncio.gather(*tasks)
    
    # Save manifest
    manifest_path = FileService.save_manifest(results, settings.output_dir)
    
    print(f"\n✅ Complete! Outputs & Manifest: {settings.output_dir}")
    print(f"📄 Manifest: {manifest_path}")


if __name__ == "__main__":
    asyncio.run(main())
