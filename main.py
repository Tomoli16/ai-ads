import asyncio
import os
from dotenv import load_dotenv
import fal_client
import requests
from pathlib import Path

load_dotenv()
assert os.getenv("FAL_KEY"), "FAL_KEY fehlt (.env)."

WORKFLOW = "workflows/tomsanchez2341/simple-workflow"

# Lokale Bildpfade, beliebig viele
LOCAL_IMAGES = [
    "images/sloth.jpeg",
    "images/croc-socks.webp"
]

OUT_DIR = Path("outputs")
OUT_DIR.mkdir(parents=True, exist_ok=True)

def download_image(url: str, filename: str | None = None):
    """Download file from url into outputs/"""
    if not filename:
        filename = url.split("?")[0].split("/")[-1] or "output.jpeg"
    dest = OUT_DIR / filename
    r = requests.get(url, timeout=60)
    r.raise_for_status()
    dest.write_bytes(r.content)
    print(f"💾 Gespeichert: {dest}")
    return dest

async def main():
    # 1) Alle lokalen Dateien zu fal hochladen -> URLs sammeln
    uploaded = []
    for path in LOCAL_IMAGES:
        up = fal_client.upload_file(path)  # {'url': 'https://...'}
        uploaded.append(up)         # nur die URL speichern!

    # 2) Workflow mit mehreren Bild-URLs starten
    stream = fal_client.stream_async(
        WORKFLOW,
        arguments={
            "prompt": "Make her wear the sloth socks instead of the croc socks",
            "image_urls": uploaded,
            "num_images": 1,
        },
    )

    # 3) Events lesen
    async for event in stream:
        t = event["type"]
        if t == "submit":
            print(f"🚀 Workflow gestartet: {event['request_id']}")
        elif t == "completion":
            print("✅ Workflow fertig")
        elif t == "output":
            print("📥 Output erhalten:")
            for i, img in enumerate(event["output"].get("images", [])):
                url = img["url"]
                fname = img.get("file_name") or f"output_{i}.jpg"
                download_image(url, fname)

if __name__ == "__main__":
    asyncio.run(main())
