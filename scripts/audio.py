import asyncio
import edge_tts
import json
import os
from pathlib import Path
from config import ASSETS_DIR, VOICE_NAME, VOICE_RATE

async def generate_audio(script_json_path):
    with open(script_json_path, "r") as f:
        data = json.load(f)
    
    script_id = Path(script_json_path).stem
    audio_dir = ASSETS_DIR / script_id / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    
    full_audio_path = audio_dir / "full_vo.mp3"
    
    # Collect sentence boundaries
    communicate = edge_tts.Communicate(data["body"], VOICE_NAME, rate=VOICE_RATE)
    sentence_boundaries = []
    
    with open(full_audio_path, "wb") as f:
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "SentenceBoundary":
                sentence_boundaries.append({
                    "text": chunk["text"],
                    "offset": chunk["offset"] / 10**7, # Convert 100ns to seconds
                    "duration": chunk["duration"] / 10**7
                })

    # Interpolate words within sentences
    word_timestamps = []
    for sb in sentence_boundaries:
        words = sb["text"].split()
        if not words: continue
        
        # Approximate duration per word
        word_duration = sb["duration"] / len(words)
        current_time = sb["offset"]
        
        for word in words:
            word_timestamps.append({
                "word": word.strip('.,!?;:'),
                "start": current_time,
                "end": current_time + word_duration
            })
            current_time += word_duration

    data["word_timestamps"] = word_timestamps
    data["full_audio_path"] = str(full_audio_path)

    # Generate scene-specific audio (fallback)
    for i, scene in enumerate(data["scenes"]):
        scene_audio_path = audio_dir / f"scene_{i}.mp3"
        comm = edge_tts.Communicate(scene["text"], VOICE_NAME, rate=VOICE_RATE)
        await comm.save(scene_audio_path)
        data["scenes"][i]["audio_path"] = str(scene_audio_path)
    
    with open(script_json_path, "w") as f:
        json.dump(data, f, indent=4)
        
    print(f"Audio and interpolated word timestamps generated for {script_id}")
    return str(full_audio_path)

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        asyncio.run(generate_audio(sys.argv[1]))
    else:
        print("Usage: python audio.py <script_json_path>")
