import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Project Paths
BASE_DIR = Path(__file__).parent.parent
SCRIPTS_DIR = BASE_DIR / "scripts"
ASSETS_DIR = BASE_DIR / "assets"
OUTPUT_DIR = BASE_DIR / "output"
BRAIN_DIR = BASE_DIR / "brain"

# Ensure directories exist
for d in [ASSETS_DIR, OUTPUT_DIR, BRAIN_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# API Keys (to be filled by user in .env)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
VOICE_NAME = "en-US-GuyNeural" # Zack D. Films style voice
VOICE_RATE = "+15%" # Faster clinical pace

# Refined 3D Style Suffix for prompts
STYLIZED_3D_SUFFIX = ", 3D medical cross-section, anatomical detail, glossy plastic textures, Pixar style lighting, blueprint background, clean 3D render, octa-render, blender, 4k"
