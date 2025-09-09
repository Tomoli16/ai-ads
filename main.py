import asyncio, csv, hashlib, os, time, json
from pathlib import Path
from typing import Dict, Any, List
import requests
import fal_client
from dotenv import load_dotenv

# ---------- Konfig ----------
WORKFLOW = "workflows/tomsanchez2341/simple-workflow"  # <— anpassen, falls nötig
RECIPE_PATH = "recipes/recipe1.yaml"                 # <— Rezept wählen
CONCURRENCY = 2                                        # parallele Jobs
RUN_ID = time.strftime("%Y-%m-%dT%H-%M-%S")
OUT_DIR = Path("outputs") / RUN_ID
OUT_DIR.mkdir(parents=True, exist_ok=True)

# ---------- Utils ----------
def slugify(s: str) -> str:
    return "".join(c if c.isalnum() else "-" for c in s.lower()).strip("-").strip()

def download(url: str, dest: Path):
    r = requests.get(url, timeout=180)
    r.raise_for_status()
    dest.write_bytes(r.content)

def load_yaml(path: str) -> Dict[str, Any]:
    # minimales YAML ohne externe lib (funktioniert für einfache Listen/Strings)
    # Wenn du PyYAML möchtest: pip install pyyaml und dann yaml.safe_load(...)
    try:
        import yaml  # type: ignore
        with open(path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    except ModuleNotFoundError:
        # Fallback: sehr simples "YAML" via JSON, wenn jemand JSON in .yaml legt
        with open(path, "r", encoding="utf-8") as f:
            return json.loads(f.read())

def ensure_urls(paths: List[str]) -> List[str]:
    """
    Nimmt lokale Datei-Pfade ODER bereits-URLs.
    Lokale Dateien werden zu fal hochgeladen und als URLs zurückgegeben.
    """
    urls = []
    for p in paths:
        if p.startswith("http://") or p.startswith("https://"):
            urls.append(p)
        else:
            res = fal_client.upload_file(p)  # {'url': 'https://...'}
            urls.append(res)
    return urls

def build_prompt(product_path: str, model_path: str, template_path: str,
                 hook: str, offer: str, cta: str, defaults: Dict[str, Any]) -> str:
    style = defaults.get("style", "warm, friendly, minimal")
    return (
        f"Use the provided images to compose a high-converting ad. "
        f"Primary subject should wear/show the product clearly. "
        f"Hook: '{hook}'. Offer: '{offer}'. CTA: '{cta}'. "
        f"Style: {style}. Keep text readable, brand-safe."
    )

def combo_uid(prompt: str, image_urls: List[str], seed: int | None) -> str:
    base = f"{prompt}|{image_urls}|{seed}"
    return hashlib.sha1(base.encode()).hexdigest()[:10]

# ---------- Core ----------
async def render_one(sema: asyncio.Semaphore,
                     product: str, model: str, template: str,
                     hook: str, offer: str, cta: str,
                     defaults: Dict[str, Any], seed: int) -> Dict[str, Any]:
    async with sema:
        # 1) Assets → URLs
        image_urls = ensure_urls([product, model, template])

        # 2) Prompt
        prompt = build_prompt(product, model, template, hook, offer, cta, defaults)

        # 3) stabiler Name
        uid = combo_uid(prompt, image_urls, seed)
        base = f"{slugify(Path(product).stem)}__{slugify(Path(model).stem)}__{slugify(Path(template).stem)}__{slugify(hook)}__{slugify(offer)}__{slugify(cta)}__{uid}"

        # 4) Stream starten
        args: Dict[str, Any] = {
            "prompt": prompt,
            "image_urls": image_urls,
            "num_images": int(defaults.get("num_images", 1)),
        }
        if "aspect_ratio" in defaults:
            args["aspect_ratio"] = defaults["aspect_ratio"]
        if seed is not None:
            args["seed"] = seed  # nur wenn dein Workflow Seeds annimmt

        stream = fal_client.stream_async(WORKFLOW, arguments=args)

        result_files: List[str] = []
        async for event in stream:
            t = event.get("type")
            if t == "output":
                # erwartete Struktur: {'output': {'images': [{'url':..., 'file_name':...}, ...]}}
                out = event.get("output", {})
                images = out.get("images", [])
                for i, img in enumerate(images):
                    url = img["url"]
                    fname = img.get("file_name")
                    stem, ext = os.path.splitext(fname)
                    fname = f"{stem}_{i}{ext}" 
                    

                    dest = OUT_DIR / fname
                    try:
                        download(url, dest)
                        result_files.append(str(dest))
                        print("💾", dest)
                    except Exception as e:
                        print("⚠️ Download-Fehler:", e)

        return {
            "product": product,
            "model": model,
            "template": template,
            "hook": hook,
            "offer": offer,
            "cta": cta,
            "prompt": prompt,
            "inputs": "|".join(image_urls),
            "seed": seed,
            "files": "|".join(result_files)
        }

async def main():
    load_dotenv()
    assert os.getenv("FAL_KEY"), "FAL_KEY fehlt (.env)."

    recipe = load_yaml(RECIPE_PATH)
    products  = recipe.get("products", [])
    models    = recipe.get("models", [])
    templates = recipe.get("templates", [])
    hooks     = recipe.get("hooks", [])
    offers    = recipe.get("offers", [])
    ctas      = recipe.get("ctas", [])
    defaults  = recipe.get("defaults", {})

    # kleine Validierung
    for key, arr in [("products", products), ("models", models), ("templates", templates),
                     ("hooks", hooks), ("offers", offers), ("ctas", ctas)]:
        if not arr:
            raise ValueError(f"'{key}' ist leer in {RECIPE_PATH}")

    sema = asyncio.Semaphore(CONCURRENCY)
    tasks = []
    seed = 1000
    for p in products:
        for m in models:
            for t in templates:
                for h in hooks:
                    for o in offers:
                        for c in ctas:
                            tasks.append(render_one(sema, p, m, t, h, o, c, defaults, seed))
                            seed += 1  # Varianz

    rows = await asyncio.gather(*tasks)

    # Manifest
    manifest_path = OUT_DIR / "manifest.csv"
    fieldnames = list(rows[0].keys())
    with open(manifest_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow(r)

    print(f"\n✅ Fertig. Outputs & Manifest: {OUT_DIR}\n{manifest_path}")

if __name__ == "__main__":
    asyncio.run(main())
