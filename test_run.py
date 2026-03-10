import sys
import os
import subprocess
from pathlib import Path

def run_step(command, description):
    print(f"\n>>> {description}...")
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"FAILED: {description}")
        print(result.stderr)
        return False, None
    print(f"SUCCESS: {description}")
    return True, result.stdout.strip()

def main():
    print("Starting Automated Video Pipeline Test Run...")
    
    # 1. Brain
    success, output = run_step("python scripts/brain.py", "Generating Script & Prompts")
    if not success: return
    
    # Get the script path from brain.py output or list brain dir
    brain_dir = Path("brain")
    scripts = sorted(brain_dir.glob("*.json"), key=os.path.getmtime, reverse=True)
    if not scripts:
        print("No script found!")
        return
    script_path = str(scripts[0])
    print(f"Script Path: {script_path}")
    
    # 2. Audio
    success, _ = run_step(f"python scripts/audio.py {script_path}", "Generating Voiceover")
    if not success: return
    
    # 3. Visuals
    success, _ = run_step(f"python scripts/visuals.py {script_path}", "Generating Scenery")
    if not success: return
    
    # 4. Assembly
    success, _ = run_step(f"python scripts/assemble.py {script_path}", "Assembling Final Video")
    if not success: return
    
    print("\n" + "="*40)
    print("PIPELINE RUN COMPLETED SUCCESSFULLY!")
    print("="*40)

if __name__ == "__main__":
    main()
