# 🎥 Automated 3D Video Pipeline (Zack D. Films Style)

A 100% programmatic, end-to-end video creation pipeline. From autonomous idea shortlisting to final high-impact assembly.

## 🌟 Features
- **Zero Manual Intervention**: Idea -> Research -> Script -> Audio -> Visuals -> SFX -> Final Video.
- **Zack D. Films Aesthetic**: Anatomical 3D style, clinical pacing, and word-sync captions.
- **Dynamic Sound Design**: Automated whooshes and impacts for visceral engagement.
- **Smart Fallbacks**: Robust handling for AI generation rate-limits.

## 🚀 Quick Start
1.  **Clone**: `git clone https://github.com/HemachandRavulapalli/Video-Pipeline.git`
2.  **Add Key**: Create a `.env` file with `GEMINI_API_KEY=your_key`.
3.  **Run**: `python scripts/pipeline.py`

## 📁 Architecture
- `scripts/brain.py`: Autonomous topic research and scripting.
- `scripts/audio.py`: TTS + word-level timing interpolation.
- `scripts/visuals.py`: 3D anatomical render generation.
- `scripts/assemble.py`: High-performance video compositor with SFX.
- `scripts/pipeline.py`: Master orchestrator.
