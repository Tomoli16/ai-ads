"""Ad generation service using FAL API."""

import os
import asyncio
from typing import Dict, Any, List
from pathlib import Path
import fal_client

from models.ad_recipe import AdCombination, AdResult
from services.prompt_service import PromptService
from utils.url_utils import ensure_urls
from utils.file_utils import slugify, download
from utils.id_utils import combo_uid


class AdGenerationService:
    """Service for generating ads using FAL API."""
    
    def __init__(self, workflow: str, output_dir: Path):
        self.workflow = workflow
        self.output_dir = output_dir
    
    async def generate_ad(
        self,
        combination: AdCombination,
        defaults: Dict[str, Any],
        semaphore: asyncio.Semaphore
    ) -> AdResult:
        """Generate a single ad from a combination."""
        async with semaphore:
            # Convert file paths to URLs
            image_urls = ensure_urls([
                combination.product,
                combination.model,
                combination.template
            ])
            
            # Generate prompt
            prompt = PromptService.build_prompt(combination, defaults)
            
            # Generate unique filename base
            uid = combo_uid(prompt, image_urls, combination.seed)
            base_name = self._generate_filename_base(combination, uid)
            
            # Prepare API arguments
            args = self._prepare_api_args(prompt, image_urls, combination.seed, defaults)
            
            # Generate ads via streaming API
            result_files = await self._stream_generation(args, base_name)
            
            return AdResult(
                combination=combination,
                prompt=prompt,
                inputs="|".join(image_urls),
                files=result_files
            )
    
    def _generate_filename_base(self, combination: AdCombination, uid: str) -> str:
        """Generate a base filename from combination components."""
        components = [
            slugify(Path(combination.product).stem),
            slugify(Path(combination.model).stem),
            slugify(Path(combination.template).stem),
            slugify(combination.hook),
            slugify(combination.offer),
            slugify(combination.cta),
            uid
        ]
        return "__".join(components)
    
    def _prepare_api_args(
        self,
        prompt: str,
        image_urls: List[str],
        seed: int,
        defaults: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Prepare arguments for FAL API call."""
        args = {
            "prompt": prompt,
            "image_urls": image_urls,
            "num_images": int(defaults.get("num_images", 1)),
        }
        
        if "aspect_ratio" in defaults:
            args["aspect_ratio"] = defaults["aspect_ratio"]
        
        if seed is not None:
            args["seed"] = seed
        
        return args
    
    async def _stream_generation(self, args: Dict[str, Any], base_name: str) -> List[str]:
        """Stream ad generation and download results."""
        stream = fal_client.stream_async(self.workflow, arguments=args)
        result_files = []
        
        async for event in stream:
            if event.get("type") == "output":
                output = event.get("output", {})
                images = output.get("images", [])
                
                for i, img in enumerate(images):
                    url = img["url"]
                    original_filename = img.get("file_name", "output.jpg")

                    # Use last part of URL for filename
                    url_path = Path(url)
                    filename = url_path.name

                    
                    dest = self.output_dir / filename
                    try:
                        download(url, dest)
                        result_files.append(str(dest))
                        print(f"💾 {dest}")
                    except Exception as e:
                        print(f"⚠️ Download error: {e}")
        
        return result_files
