import os
import sys
import subprocess
from pathlib import Path

def run_step(name, cmd):
    print(f"\n>>> STEP: {name}")
    print(f"Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=False, text=True)
    if result.returncode != 0:
        print(f"ERROR: {name} failed with exit code {result.returncode}")
        sys.exit(1)
    print(f"SUCCESS: {name} complete.")

def main():
    # 1. Brain (Idea -> Script)
    run_step("Brain (Idea Shortlisting & Scripting)", ["python", "scripts/brain.py"])
    
    # We need to find the latest JSON in the brain folder because it's dynamic
    brain_dir = Path("brain")
    json_files = sorted(brain_dir.glob("*.json"), key=os.path.getmtime, reverse=True)
    if not json_files:
        print("No script found to process.")
        sys.exit(1)
    
    latest_script = str(json_files[0])
    print(f"Latest script detected: {latest_script}")
    
    # 2. Audio (TTS)
    run_step("Audio Generation", ["python", "scripts/audio.py", latest_script])
    
    # 3. Visuals (Images/Videos)
    run_step("Visuals Generation", ["python", "scripts/visuals.py", latest_script])
    
    # 4. Sound Effects (Ensuring they exist)
    run_step("SFX Preparation", ["python", "scripts/sfx.py"])
    
    # 5. Assembly (MoviePy)
    run_step("Final Assembly", ["python", "scripts/assemble.py", latest_script])
    
    # 6. Publishing (Move to Dist)
    run_step("Publishing", ["python", "scripts/publish.py", latest_script])

    print("\n" + "="*40)
    print("PIPELINE COMPLETE: Video is ready in the 'dist' folder!")
    print("="*40)

if __name__ == "__main__":
    main()
