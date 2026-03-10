import os
import requests
import json
from pathlib import Path
from config import ASSETS_DIR

# Hardcoded URLs for free SFX assets (using Pixabay or similar open sources for "jugaad" automation)
SFX_LIBRARY = {
    "whoosh": "https://pixabay.com/static/audio/2022/03/10/audio_5b6e2e04f1.mp3", # Simple whoosh
    "impact": "https://pixabay.com/static/audio/2022/03/24/audio_34d101d293.mp3", # Bass hit
    "organic": "https://pixabay.com/static/audio/2022/03/15/audio_2d8b4b1a2c.mp3" # Squishy sound
}

def download_sfx():
    sfx_dir = ASSETS_DIR / "sfx"
    sfx_dir.mkdir(parents=True, exist_ok=True)
    
    downloaded = {}
    for name, url in SFX_LIBRARY.items():
        path = sfx_dir / f"{name}.mp3"
        if not path.exists():
            print(f"Downloading SFX: {name}...")
            res = requests.get(url)
            if res.status_code == 200:
                with open(path, "wb") as f:
                    f.write(res.content)
                downloaded[name] = str(path)
        else:
            downloaded[name] = str(path)
    return downloaded

if __name__ == "__main__":
    download_sfx()
