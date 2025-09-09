# Ad Factory

A clean, modular ad generation system that creates ads by combining products, models, and templates with different hooks, offers, and CTAs using the FAL API.

## Architecture

The project follows a clean architecture pattern with separation of concerns:

```
ad_factory/
├── main.py              # Application entry point
├── config/              # Configuration management
│   ├── __init__.py
│   └── settings.py      # Settings and environment handling
├── models/              # Data models and types
│   ├── __init__.py
│   └── ad_recipe.py     # Recipe, combination, and result models
├── services/            # Business logic services
│   ├── __init__.py
│   ├── recipe_service.py        # Recipe loading and combination generation
│   ├── prompt_service.py        # Prompt generation
│   ├── ad_generation_service.py # FAL API integration and ad generation
│   └── file_service.py          # File operations and manifest creation
├── utils/               # Utility functions
│   ├── __init__.py
│   ├── file_utils.py    # File operations (slugify, download)
│   ├── yaml_utils.py    # YAML loading
│   ├── url_utils.py     # URL handling and fal uploads
│   └── id_utils.py      # ID generation
├── recipes/             # Recipe definitions
├── assets/              # Static assets (products, models, templates)
└── outputs/             # Generated ads and manifests
```

## Setup

1. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Copy the environment template:

   ```bash
   cp .env.example .env
   ```

3. Add your FAL API key to `.env`:
   ```bash
   FAL_KEY=your_fal_api_key_here
   ```

## Usage

Run the ad generation:

```bash
python main.py
```

## Configuration

All configuration is handled through environment variables and the `config/settings.py` module:

- `FAL_KEY`: Your FAL API key (required)
- `WORKFLOW`: FAL workflow to use (default: workflows/tomsanchez2341/simple-workflow)
- `RECIPE_PATH`: Path to recipe YAML file (default: recipes/recipe1.yaml)
- `CONCURRENCY`: Number of parallel jobs (default: 2)

## Services

### RecipeService

Handles loading and validating recipe files, and generating all possible combinations.

### PromptService

Creates prompts for ad generation based on combinations and defaults.

### AdGenerationService

Interfaces with the FAL API to generate ads, handles streaming responses and file downloads.

### FileService

Manages file operations including saving the CSV manifest of generated ads.

## Models

### AdRecipe

Represents a complete recipe with all components and validation.

### AdCombination

A single combination of product, model, template, hook, offer, CTA, and seed.

### AdResult

The result of ad generation including the combination used, prompt, and generated files.
