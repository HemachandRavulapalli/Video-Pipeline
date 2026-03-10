import json
import os
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from moviepy import (
    VideoFileClip, AudioFileClip, 
    CompositeVideoClip, ColorClip, ImageClip,
    concatenate_videoclips, vfx
)
from config import OUTPUT_DIR

def create_word_caption(text, duration, size=(720, 1280), fontsize=90, color='white', stroke_color='black', stroke_width=6):
    """Creates a high-impact Zack D. Films style caption (bold, outlined)."""
    try:
        img = Image.new('RGBA', size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # Zack D. Films uses a very bold font
        font_paths = [
            "C:/Windows/Fonts/ariblk.ttf", # Arial Black
            "C:/Windows/Fonts/arialbd.ttf", # Arial Bold
            "arial.ttf"
        ]
        font = None
        for p in font_paths:
            try:
                font = ImageFont.truetype(p, fontsize)
                break
            except: continue
        if not font: font = ImageFont.load_default()
            
        # Draw background shadow/outline for readability
        # Center the text
        draw.text((size[0]//2, size[1]*0.75), text.upper(), font=font, fill=color, 
                  anchor="mm", align="center", stroke_width=stroke_width, stroke_fill=stroke_color)
        
        img_np = np.array(img)
        return ImageClip(img_np).with_duration(duration)
    except Exception as e:
        print(f"Caption creation failed: {e}")
        return None

def apply_ken_burns(clip, duration, zoom_start=1.0, zoom_end=1.2):
    """Applies a smooth zoom effect."""
    return clip.resized(lambda t: zoom_start + (zoom_end - zoom_start) * (t / duration))

def assemble_video(script_path):
    with open(script_path, "r") as f:
        data = json.load(f)
    
    script_id = Path(script_path).stem
    full_audio_path = data.get("full_audio_path")
    if not full_audio_path or not os.path.exists(full_audio_path):
        print("Full audio not found. Cannot assemble refined video.")
        return None
        
    full_audio = AudioFileClip(full_audio_path)
    
    # 1. Assemble the visual background (True Motion preferred)
    bg_clips = []
    last_valid_visual = None
    
    # Pre-scan for at least one valid visual (image or video)
    for scene in data["scenes"]:
        v_path = scene.get("video_path")
        i_path = scene.get("image_path")
        if v_path and os.path.exists(v_path):
            last_valid_visual = (v_path, "video")
            break
        if i_path and os.path.exists(i_path):
            last_valid_visual = (i_path, "image")
            break
            
    for i, scene in enumerate(data["scenes"]):
        vid_path = scene.get("video_path")
        img_path = scene.get("image_path")
        
        # Determine duration
        try:
            scene_audio = AudioFileClip(scene.get("audio_path"))
            d = scene_audio.duration
        except:
            d = 4.0

        clip = None
        # Try Video first (True Motion)
        if vid_path and os.path.exists(vid_path):
            print(f"Using Video for Scene {i}: {vid_path}")
            # Loop the video if shorter than audio, crop if longer
            clip = VideoFileClip(vid_path).with_duration(d)
            # Ensure 720x1280 scale for consistency
            clip = clip.resized(height=1280).cropped(width=720, height=1280, x_center=clip.w/2, y_center=clip.h/2)
            last_valid_visual = (vid_path, "video")
        
        # Fallback to Image (Ken Burns)
        elif img_path and os.path.exists(img_path):
            print(f"Using Image (Ken Burns) for Scene {i}")
            clip = ImageClip(img_path).with_duration(d)
            clip = apply_ken_burns(clip, d)
            last_valid_visual = (img_path, "image")
            
        # Global Fallback (Nearest neighbor)
        elif last_valid_visual:
            print(f"Warning: Scene {i} visual missing. Using global fallback.")
            path, v_type = last_valid_visual
            if v_type == "video":
                clip = VideoFileClip(path).with_duration(d).resized(height=1280).cropped(width=720, height=1280, x_center=640, y_center=720) # Approx centers
            else:
                clip = ImageClip(path).with_duration(d)
                clip = apply_ken_burns(clip, d)
        
        if clip:
            bg_clips.append(clip)
        
    if not bg_clips: return None
    
    final_bg = concatenate_videoclips(bg_clips, method="compose").with_audio(full_audio)
    
    from moviepy import CompositeAudioClip
    
    # 2. Overlay word-by-word captions
    word_clips = []
    word_timestamps = data.get("word_timestamps", [])
    
    for word_info in word_timestamps:
        w = word_info["word"]
        s = word_info["start"]
        e = word_info["end"]
        dur = e - s
        if dur <= 0: continue
        
        cap = create_word_caption(w, dur)
        if cap:
            cap = cap.with_start(s)
            word_clips.append(cap)
            
    # 3. Final Composite Video with word overlays
    video = CompositeVideoClip([final_bg] + word_clips)
    
    # 4. Add Zack-style SFX (Jugaad Sound Design)
    try:
        from config import ASSETS_DIR
        sfx_dir = ASSETS_DIR / "sfx"
        whoosh_path = str(sfx_dir / "whoosh.mp3")
        impact_path = str(sfx_dir / "impact.mp3")
        
        if os.path.exists(whoosh_path) and os.path.exists(impact_path):
            sfx_clips = []
            current_t = 0
            for i, scene in enumerate(data["scenes"]):
                try:
                    # Get duration for the next start time
                    scene_audio = AudioFileClip(scene.get("audio_path"))
                    d = scene_audio.duration
                except: d = 4.0
                
                # Whoosh slightly before/during transition (starting from 2nd scene)
                if i > 0:
                    whoosh = AudioFileClip(whoosh_path).with_start(current_t - 0.2).with_volume_scaled(0.3)
                    sfx_clips.append(whoosh)
                
                # Impact on scene start
                impact = AudioFileClip(impact_path).with_start(current_t).with_volume_scaled(0.2)
                sfx_clips.append(impact)
                
                current_t += d
            
            # Layer SFX over the existing video audio (full narration)
            final_audio = CompositeAudioClip([full_audio] + sfx_clips)
            video = video.with_audio(final_audio)
        else:
            video = video.with_audio(full_audio)
    except Exception as e:
        print(f"SFX insertion failed: {e}")
        video = video.with_audio(full_audio)

    output_path = OUTPUT_DIR / f"{script_id}_refined.mp4"
    video.write_videofile(str(output_path), fps=24, codec="libx264", audio_codec="aac")
    return str(output_path)

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        assemble_video(sys.argv[1])
    else:
        print("Usage: python assemble.py <script_json_path>")
