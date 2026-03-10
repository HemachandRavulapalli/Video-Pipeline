import os
import json
import shutil
from pathlib import Path
from config import OUTPUT_DIR

DIST_DIR = Path("dist")

def publish_video(script_path):
    DIST_DIR.mkdir(exist_ok=True)
    
    with open(script_path, "r") as f:
        data = json.load(f)
    
    script_id = Path(script_path).stem
    video_path = OUTPUT_DIR / f"{script_id}_refined.mp4"
    
    if video_path.exists():
        target = DIST_DIR / f"{script_id}_final.mp4"
        shutil.copy(video_path, target)
        print(f"Successfully published to dist: {target}")
    else:
        print(f"Could not find video at {video_path}")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        publish_video(sys.argv[1])
    else:
        print("Usage: python publish.py <script_json_path>")
