"""Prompt generation service."""

from typing import Dict, Any
from models.ad_recipe import AdCombination


class PromptService:
    """Service for generating prompts for ad creation."""
    
    @staticmethod
    def build_prompt(combination: AdCombination, defaults: Dict[str, Any]) -> str:
        """Build a prompt for ad generation based on combination and defaults."""
        style = defaults.get("style", "warm, friendly, minimal")
        
        return (
            f"Use the provided images to compose a high-converting ad. "
            f"Primary subject should wear/show the product clearly. "
            f"Hook: '{combination.hook}'. Offer: '{combination.offer}'. "
            f"CTA: '{combination.cta}'. Style: {style}. "
            f"Keep text readable, brand-safe."
        )
