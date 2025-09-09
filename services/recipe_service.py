"""Recipe loading and validation service."""

from typing import Iterator
from models.ad_recipe import AdRecipe, AdCombination
from utils.yaml_utils import load_yaml


class RecipeService:
    """Service for handling recipe operations."""
    
    @staticmethod
    def load_recipe(recipe_path: str) -> AdRecipe:
        """Load and validate a recipe from a YAML file."""
        data = load_yaml(recipe_path)
        recipe = AdRecipe.from_dict(data)
        recipe.validate()
        return recipe
    
    @staticmethod
    def generate_combinations(recipe: AdRecipe) -> Iterator[AdCombination]:
        """Generate all possible combinations from a recipe."""
        seed = 1000
        
        for product in recipe.products:
            for model in recipe.models:
                for template in recipe.templates:
                    for hook in recipe.hooks:
                        for offer in recipe.offers:
                            for cta in recipe.ctas:
                                yield AdCombination(
                                    product=product,
                                    model=model,
                                    template=template,
                                    hook=hook,
                                    offer=offer,
                                    cta=cta,
                                    seed=seed
                                )
                                seed += 1
