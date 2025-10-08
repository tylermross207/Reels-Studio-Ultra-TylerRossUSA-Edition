# Reels Studio Ultra — TylerRossUSA Edition

State-of-the-art 4K cinematic reel creator with AI voiceover, branding, and pro effects.

## Features
- 4K/8K vertical export
- AI script-to-video generation
- Offline TTS with cinematic voices
- Color grading (TealOrange, Noir, Gold, Neon, Vintage)
- Ken Burns pan/zoom
- Animated text overlays
- Background music with auto-ducking
- TylerRossUSA branding (gold theme, watermark, outro)
- Export presets for Reels, TikTok, Shorts, Instagram

## Setup
1. Unzip the folder.
2. Run the launcher: `./run_reelsstudio.sh` (macOS/Linux) or `run_reelsstudio.bat` (Windows).
3. Or manually:
   ```
   python3 -m venv .venv
   source .venv/bin/activate  # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   streamlit run app.py
   ```
4. Open http://localhost:8501

## Assets
- Add backgrounds to `assets/backgrounds/`
- Add fonts to `assets/` (Poppins-Bold.ttf, Lato-Regular.ttf)
- Add logo to `assets/logo.png`
- Voices in `voices/` (pyttsx3 handles offline)

## Demo
Load "TylerRossUSA Promo Reel" from the app for a sample.

Enjoy creating cinematic reels!
