import os
import requests
import json
import time
from pathlib import Path
from gradio_client import Client, handle_file
from config import ASSETS_DIR, STYLIZED_3D_SUFFIX

# Pollinations.ai for 3D Images
def generate_3d_image(prompt, output_path):
    styled_prompt = prompt + STYLIZED_3D_SUFFIX
    seed = int(time.time() * 1000) % 1000000
    url = f"https://image.pollinations.ai/prompt/{requests.utils.quote(styled_prompt)}?width=720&height=1280&seed={seed}&nologo=true"
    
    try:
        response = requests.get(url, timeout=45)
        if response.status_code == 200:
            if len(response.content) < 10000:
                return None
            with open(output_path, "wb") as f:
                f.write(response.content)
            return str(output_path)
    except Exception as e:
        print(f"  Error generating image: {e}")
    return None

# AI Video Generation (Image-to-Video)
def generate_video_clip(image_path, output_path):
    print(f"  Attempting AI Video Generation for: {image_path.name}")
    # Targeted spaces that are known to be free/publicly accessible without constant auth walls
    spaces = [
        "vdo/Wan2.1-I2V-480P", # Faster, lower res is okay for a "jugaad" start
        "LanguageBind/VideoCrafter2",
        "fffiloni/stable-video-diffusion",
        "TencentARC/VideoCrafter"
    ]
    
    for space in spaces:
        try:
            print(f"    Trying Hugging Face Space: {space}...")
            client = Client(space)
            
            # Use the most common prediction patterns for these specific spaces
            if "Wan" in space:
                result = client.predict(
                    image=handle_file(str(image_path)),
                    prompt="anatomical 3D animation, medical cross-section movement, high quality",
                    api_name="/predict"
                )
            else:
                result = client.predict(
                    image=handle_file(str(image_path)),
                    api_name="/predict"
                )
            
            if result and os.path.exists(result):
                # Sometimes result is a list or a dictionary depending on the space version
                actual_path = result if isinstance(result, str) else result[0]
                if os.path.exists(actual_path):
                    os.replace(actual_path, output_path)
                    print(f"    SUCCESS: Video generated via {space}")
                    return str(output_path)
        except Exception as e:
            print(f"    Space {space} failed or busy: {e}")
            continue
            
    print("  Failed to generate AI video after trying available spaces.")
    return None

def process_visuals(script_path):
    with open(script_path, "r") as f:
        data = json.load(f)
    
    script_id = Path(script_path).stem
    visuals_dir = ASSETS_DIR / script_id / "visuals"
    visuals_dir.mkdir(parents=True, exist_ok=True)
    
    # Process only the first scene first to verify "True Motion" success
    for i, scene in enumerate(data["scenes"]):
        img_path = visuals_dir / f"scene_{i}.png"
        vid_path = visuals_dir / f"scene_{i}.mp4"
        
        # 1. Ensure high-quality still exists
        if not img_path.exists() or img_path.stat().st_size < 10000:
            print(f"Generating image for scene {i}...")
            generate_3d_image(scene["visual_prompt"], img_path)
        
        # 2. Generate Video Clip if missing (True Motion)
        if img_path.exists() and (not vid_path.exists() or vid_path.stat().st_size < 1000):
            res_vid = generate_video_clip(img_path, vid_path)
            if res_vid:
                data["scenes"][i]["video_path"] = str(vid_path)
            else:
                data["scenes"][i]["video_path"] = None

    # Save progress
    with open(script_path, "w") as f:
        json.dump(data, f, indent=4)
    
    print("Visuals (Stills + True Motion) processing complete.")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        process_visuals(sys.argv[1])
    else:
        print("Usage: python visuals.py <script_json_path>")
