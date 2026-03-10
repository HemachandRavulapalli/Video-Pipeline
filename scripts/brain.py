import os
import json
import requests
import google.generativeai as genai
from pathlib import Path
from config import GEMINI_API_KEY, BRAIN_DIR

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

# Multi-model fallback logic
MODELS = ['models/gemini-2.0-flash', 'models/gemini-1.5-flash', 'models/gemini-1.5-pro', 'models/gemini-pro']
model = None

def get_pollinations_script(prompt):
    print("Trying Pollinations.ai for script generation...")
    encoded_prompt = requests.utils.quote(prompt)
    url = f"https://text.pollinations.ai/{encoded_prompt}?model=openai"
    try:
        response = requests.get(url)
        if response.status_code == 200:
            return response.text
    except Exception as e:
        print(f"Pollinations AI failed: {e}")
    return None

def get_model():
    if not GEMINI_API_KEY or "AIzaSy" not in GEMINI_API_KEY:
        return None
    global model
    if model: return model
    for m in MODELS:
        try:
            print(f"Trying Gemini model: {m}...")
            test_model = genai.GenerativeModel(m)
            test_model.generate_content("test", generation_config={"max_output_tokens": 1})
            model = test_model
            print(f"Successfully selected Gemini model: {m}")
            return model
        except Exception as e:
            print(f"Gemini model {m} failed: {e}")
    return None

def shortlist_idea():
    """Generates 5 ideas and picks the best one for a Zack D. Films style video."""
    print("Shortlisting trending ideas...")
    prompt = """
    Generate 5 highly interesting, slightly creepy, or medically fascinating "hidden" processes 
    that would make a great 30-second 'Zack D. Films' style video. 
    Focus on anatomy, mechanics, or common medical myths.
    
    Return the result as a JSON list of objects:
    [
        {"topic": "Brief topic title", "reason": "Why this is visually shocking/interesting"},
        ...
    ]
    Return ONLY raw JSON.
    """
    
    model_instance = get_model()
    text = None
    if model_instance:
        try:
            response = model_instance.generate_content(prompt)
            text = response.text
        except: pass
    
    if not text:
        text = get_pollinations_script(prompt)
        
    try:
        text = text.replace("```json", "").replace("```", "").strip()
        ideas = json.loads(text)
        winner = ideas[0]["topic"]
        print(f"WINNING TOPIC: {winner}")
        return winner
    except Exception as e:
        print(f"Idea shortlisting failed: {e}. Using fallback.")
        return "how a parasite enters the human eye"

def generate_script(topic=None):
    if not topic:
        topic = shortlist_idea()
        
    print(f"Generating script for: {topic}...")
    prompt_text = f"""
    Create a script for a 30-second short video in the style of 'Zack D. Films' about: {topic}. 
    The content MUST focus on a medical, anatomical, or mechanical "how it works" hidden process.
    
    The script should be informative, fast-paced, and clinical yet engaging.
    
    Output the result in JSON format:
    {{
        "title": "Short catchy title",
        "hook": "Shocking hook sentence",
        "body": "Full smooth narration text",
        "scenes": [
            {{
                "text": "Very short portion of script (3-5 seconds max)",
                "visual_prompt": "Detailed 3D visual description including cross-sections, internal views, and glossy textures"
            }}
        ]
    }}
    Ensure visual prompts explicitly mention: "3D internal cross-section," "microscopic view," or "anatomical detail."
    Return ONLY the raw JSON. No markdown formatting.
    """
    
    text = None
    model_instance = get_model()
    if model_instance:
        try:
            response = model_instance.generate_content(prompt_text)
            text = response.text
        except Exception as e:
            print(f"Gemini failed: {e}")
            
    if not text:
        text = get_pollinations_script(prompt_text)
        
    if not text:
        print("ERROR: All script generation methods failed.")
        return None

    try:
        text = text.replace("```json", "").replace("```", "").strip()
        data = json.loads(text)
        
        safe_title = "".join([c if c.isalnum() else "_" for c in data.get('title', 'script')])
        output_file = BRAIN_DIR / f"{safe_title.lower()}.json"
        with open(output_file, "w") as f:
            json.dump(data, f, indent=4)
        print(f"File saved to: {output_file}")
        return str(output_file)
    except Exception as e:
        print(f"Error parsing response: {e}")
        return None

if __name__ == "__main__":
    generate_script()
