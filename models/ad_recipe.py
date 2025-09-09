"""Data models for ad generation."""

from dataclasses import dataclass
from typing import Dict, Any, List, Optional
from pathlib import Path


@dataclass
class AdRecipe:
    """Recipe containing all the components for ad generation."""
    products: List[str]
    models: List[str]
    templates: List[str]
    hooks: List[str]
    offers: List[str]
    ctas: List[str]
    defaults: Dict[str, Any]

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AdRecipe":
        """Create AdRecipe from dictionary data."""
        return cls(
            products=data.get("products", []),
            models=data.get("models", []),
            templates=data.get("templates", []),
            hooks=data.get("hooks", []),
            offers=data.get("offers", []),
            ctas=data.get("ctas", []),
            defaults=data.get("defaults", {})
        )

    def validate(self) -> None:
        """Validate that all required fields are non-empty."""
        fields = {
            "products": self.products,
            "models": self.models,
            "templates": self.templates,
            "hooks": self.hooks,
            "offers": self.offers,
            "ctas": self.ctas
        }
        
        for field_name, field_value in fields.items():
            if not field_value:
                raise ValueError(f"'{field_name}' cannot be empty")


@dataclass
class AdCombination:
    """A single combination of ad components."""
    product: str
    model: str
    template: str
    hook: str
    offer: str
    cta: str
    seed: int


@dataclass
class AdResult:
    """Result of ad generation."""
    combination: AdCombination
    prompt: str
    inputs: str
    files: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for CSV export."""
        return {
            "product": self.combination.product,
            "model": self.combination.model,
            "template": self.combination.template,
            "hook": self.combination.hook,
            "offer": self.combination.offer,
            "cta": self.combination.cta,
            "prompt": self.prompt,
            "inputs": self.inputs,
            "seed": self.combination.seed,
            "files": "|".join(self.files)
        }
