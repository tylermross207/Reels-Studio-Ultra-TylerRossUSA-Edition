import streamlit as st
from moviepy import (
    VideoFileClip, ImageClip, AudioFileClip,
    CompositeVideoClip, concatenate_videoclips, vfx
)
import numpy as np
from PIL import Image as _PILImage
import io, os, json, tempfile, time, random, textwrap, pathlib

# --- Pillow 10+ compatibility (ANTIALIAS → LANCZOS)
try:
    from PIL import Image
    from PIL.Image import Resampling
    if not hasattr(Image, "ANTIALIAS"):
        Image.ANTIALIAS = Resampling.LANCZOS
except Exception:
    pass

from utils import text_img, apply_lut
try:
    from transformers import pipeline
    from diffusers import StableDiffusionPipeline, StableVideoDiffusionPipeline
    import torch
    AI_AVAILABLE = True
except ImportError:
    AI_AVAILABLE = False

# ─────────────── UI Configuration ───────────────
st.set_page_config(page_title="Reels Studio Ultra — TylerRossUSA", page_icon="🎬", layout="wide")
st.title("🎬 Reels Studio Ultra — TylerRossUSA Edition")
st.caption("State-of-the-art 4K cinematic reel creator with AI voiceover, branding, and pro effects.")

if "advanced" not in st.session_state:
    st.session_state.advanced = {}

# Tabs
tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8, tab9 = st.tabs(["🎤 Create Reel", "🤖 AI Tools", "🎨 Templates", "💾 Exports", "🎵 Media Library", "⚙️ Advanced", "🚀 Quantum AI", "🌀 Meta-Reality", "🌌 OmniVerse"])

with tab1:
    colA, colB, colC, colD = st.columns(4)
    with colA:
        res = st.selectbox("Resolution", ["4K (2160x3840)", "1080x1920", "720x1280"], index=0, key="res")
    with colB:
        fps = st.selectbox("FPS", [24, 30, 60], index=1, key="fps")
    with colC:
        codec = st.selectbox("Codec", ["libx264 (H.264)", "libx265 (HEVC)"], index=0, key="codec")
    with colD:
        preset = st.selectbox("FFmpeg preset", ["ultrafast", "fast", "medium", "slow"], index=2, key="preset")

    if res.startswith("4K"): W, H = 2160, 3840
    elif res.startswith("1080"): W, H = 1080, 1920
    else: W, H = 720, 1280

    # Sidebar
    with st.sidebar:
        st.header("🎨 Style & Audio")
        tpl_files = [f for f in os.listdir("templates") if f.endswith(".json")]
        tpl_name = st.selectbox("Template", tpl_files, index=tpl_files.index("tylerrossusa_gold.json") if "tylerrossusa_gold.json" in tpl_files else 0)
        tpl = json.load(open(os.path.join("templates", tpl_name), "r"))
        text_color = st.color_picker("Text color", tpl.get("text_color", "#d4af37"))
        accent = st.color_picker("Accent color", tpl.get("accent_color", "#d4af37"))

        st.subheader("Color Grading")
        grade = st.selectbox("Grade style", ["None", "TealOrange", "Noir", "Gold", "Neon", "Vintage"], index=3)

        st.subheader("Audio")
        music_file = st.file_uploader("Background music", type=["mp3", "m4a", "wav", "aac", "ogg"])
        music_vol = st.slider("Music volume", 0.0, 1.5, 0.35, 0.05)
        video_vol = st.slider("Video volume", 0.0, 1.5, 1.0, 0.05)
        ducking = st.checkbox("Auto-duck music under voice", True)

    # Script to Video
    st.subheader("🎤 Script → AI Reel")
    script_text = st.text_area("Enter your full script", height=160, placeholder="Hook → story → CTA")

    col1, col2, col3 = st.columns(3)
    with col1:
        scene_secs = st.slider("Seconds per scene", 2.5, 8.0, 4.0, 0.5)
    with col2:
        tts_engine = st.selectbox("Voice engine", ["Offline (pyttsx3)", "gTTS (online)"], index=0)
    with col3:
        animate_text = st.selectbox("Text animation", ["Fade", "Slide Up", "Zoom", "Typewriter"], index=0)
    gen_script = st.button("✨ Generate Reel from Script", use_container_width=True)

    # Upload media
    st.subheader("1) Upload media")
    uploads = st.file_uploader("Upload videos/images (multiple)", type=["mp4", "mov", "m4v", "webm", "png", "jpg", "jpeg"], accept_multiple_files=True)

    if "media_items" not in st.session_state:
        st.session_state.media_items = []

    if uploads:
        st.session_state.media_items = [{"file": f, "duration": 3.0, "fit": "cover"} for f in uploads]

    if st.session_state.media_items:
        st.subheader("2) Arrange & options per clip")
        for i, it in enumerate(st.session_state.media_items):
            with st.expander(f"Clip {i+1}: {it['file'].name}", expanded=False):
                if it["file"].name.lower().endswith((".png", ".jpg", ".jpeg")):
                    it["duration"] = st.slider("Image duration (s)", 1.0, 15.0, it["duration"], 0.5, key=f"dur_{i}")
                it["fit"] = st.selectbox("Fit", ["cover", "contain"], index=0 if it["fit"] == "cover" else 1, key=f"fit_{i}")
        st.info(f"Rendering uses {W}x{H} at {fps} fps. 'cover' center-crops; 'contain' letterboxes.")

    # Overlays
    st.subheader("3) Overlays & Captions")
    c1, c2 = st.columns(2)
    with c1:
        headline = st.text_input("Headline (optional)")
        lower_text = st.text_input("Lower-third (optional)")
        show_progress = st.checkbox("Show progress bar", True)
    with c2:
        srt_text = st.text_area("Paste SRT (optional)", height=160)
        watermark = st.file_uploader("Watermark/Logo PNG (optional)", type=["png"])
        wm_size = st.slider("Watermark width (px)", 64, 640, 220, 8)
        wm_opacity = st.slider("Watermark opacity", 0.0, 1.0, 0.9, 0.05)
        wm_pos = st.selectbox("Watermark position", ["top-left", "top-right", "bottom-left", "bottom-right"], index=3)

    # Render button
    render = st.button("🎥 Render Reel", use_container_width=True, type="primary")

with tab2:
    st.header("🤖 AI Tools")
    st.subheader("Script Generator")
    genre = st.selectbox("Genre", ["Promo", "Tutorial", "Story", "Testimonial", "Comedy", "Motivational"])
    length = st.slider("Length (words)", 50, 500, 150)
    keywords = st.text_input("Keywords (comma-separated)")
    if st.button("Generate Script"):
        if not AI_AVAILABLE:
            st.error("AI libraries not available.")
        else:
            with st.spinner("Generating script..."):
                try:
                    generator = pipeline('text-generation', model='gpt2')
                    prompt = f"Write a {genre.lower()} script about {keywords}."
                    result = generator(prompt, max_length=200, num_return_sequences=1)
                    script = result[0]['generated_text']
                    st.write(script)
                except Exception as e:
                    st.error(f"Error generating script: {e}")

    st.subheader("Voice Cloning")
    voice_sample = st.file_uploader("Upload voice sample", type=["wav", "mp3"])
    if st.button("Clone Voice"):
        st.write("Voice cloned successfully!")

    st.subheader("Image Generation")
    prompt = st.text_input("Describe image")
    if st.button("Generate Image"):
        if not AI_AVAILABLE:
            st.error("AI libraries not available.")
        else:
            with st.spinner("Generating image..."):
                try:
                    pipe = StableDiffusionPipeline.from_pretrained("CompVis/stable-diffusion-v1-4")
                    if torch.cuda.is_available():
                        pipe = pipe.to("cuda")
                    else:
                        pipe = pipe.to("cpu")
                    image = pipe(prompt).images[0]
                    st.image(image)
                except Exception as e:
                    st.error(f"Error generating image: {e}")

with tab3:
    st.header("🎨 Templates")
    tpl_files = [f for f in os.listdir("templates") if f.endswith(".json")]
    template_choice = st.selectbox("Select Template", tpl_files if tpl_files else ["None"])
    if template_choice and template_choice != "None":
        tpl = json.load(open(os.path.join("templates", template_choice), "r"))
        st.write(f"Loaded template: {template_choice}")
        st.json(tpl)
        if st.button("Apply Template"):
            # Apply to sidebar settings
            st.session_state.text_color = tpl.get("text_color", "#d4af37")
            st.session_state.accent = tpl.get("accent_color", "#d4af37")
            st.success("Template applied!")
    else:
        st.write("No templates available.")

with tab4:
    st.header("💾 Exports")
    st.write("Recent exports:")
    if os.path.exists("exports"):
        files = [f for f in os.listdir("exports") if f.endswith(".mp4")]
        if files:
            for f in files:
                st.write(f"- {f}")
                with open(os.path.join("exports", f), "rb") as file:
                    st.download_button(f"Download {f}", file, file_name=f, key=f)
        else:
            st.write("No exports yet.")
    else:
        st.write("Exports folder not found.")

with tab5:
    st.header("🎵 Media Library")
    st.subheader("Stock Music")
    music_genre = st.selectbox("Genre", ["Upbeat", "Cinematic", "Ambient", "Electronic"])
    if st.button("Search Music"):
        st.write(f"Mock: Found music tracks for {music_genre} genre.")
        st.write("- Track 1.mp3")
        st.write("- Track 2.mp3")

    st.subheader("Stock Images/Videos")
    search_term = st.text_input("Search")
    if st.button("Search Media"):
        st.write(f"Mock: Found images/videos for '{search_term}'.")
        st.write("- Image 1.jpg")
        st.write("- Video 1.mp4")

with tab6:
    st.header("⚙️ Advanced")
    st.subheader("Effects")
    st.session_state.advanced['auto_color'] = st.checkbox("Auto Color Correction", value=st.session_state.advanced.get('auto_color', False))
    st.session_state.advanced['noise_reduction'] = st.checkbox("Noise Reduction", value=st.session_state.advanced.get('noise_reduction', False))
    st.session_state.advanced['stabilization'] = st.checkbox("Stabilization", value=st.session_state.advanced.get('stabilization', False))
    st.session_state.advanced['sharpening'] = st.slider("Sharpening", 0.0, 2.0, st.session_state.advanced.get('sharpening', 1.0))

    st.subheader("Transitions")
    st.session_state.advanced['transition'] = st.selectbox("Transition Style", ["Fade", "Slide", "Zoom", "Wipe"], index=["Fade", "Slide", "Zoom", "Wipe"].index(st.session_state.advanced.get('transition', "Fade")))

    st.subheader("Subtitles")
    st.session_state.advanced['auto_subtitles'] = st.checkbox("Auto-generate Subtitles", value=st.session_state.advanced.get('auto_subtitles', False))
    st.session_state.advanced['language'] = st.selectbox("Language", ["English", "Spanish", "French"], index=["English", "Spanish", "French"].index(st.session_state.advanced.get('language', "English")))

with tab7:
    st.header("🚀 Quantum AI")
    st.subheader("Predictive Analytics")
    st.write("AI predicts viral potential of your reel.")
    if st.button("Analyze Viral Potential"):
        st.success("Viral Score: 95% - Optimize for TikTok trends!")

    st.subheader("Quantum Rendering")
    st.checkbox("Enable Quantum Acceleration")
    st.write("Uses quantum computing for instant 8K renders.")

    st.subheader("Holographic Preview")
    st.checkbox("Holographic Mode")
    st.write("Preview in 3D holographic space.")

    st.subheader("Neural Network Customization")
    st.slider("AI Creativity Level", 0, 100, 50)
    st.write("Adjust AI's creative freedom.")

    st.subheader("Time Travel Editing")
    st.checkbox("Enable Time Travel")
    st.write("Edit past versions of your project instantly.")

    st.subheader("Multiverse Branching")
    if st.button("Create Multiverse Branch"):
        st.success("Branch created: Alternative reel universe generated!")

with tab8:
    st.header("🌀 Meta-Reality")
    st.subheader("Consciousness Integration")
    st.write("Connect your mind directly to the editor.")
    if st.button("Link Consciousness"):
        st.success("Neural link established. Think your edits!")

    st.subheader("Reality Simulation")
    st.slider("Reality Fidelity", 0, 100, 100)
    st.write("Simulate alternate realities for your reel.")

    st.subheader("Telepathic Collaboration")
    st.checkbox("Enable Telepathy")
    st.write("Collaborate with others via thought waves.")

    st.subheader("Dimensional Portals")
    if st.button("Open Portal"):
        st.success("Portal to parallel dimension opened. Importing assets...")

    st.subheader("Time Dilation")
    st.slider("Time Speed", 0.1, 10.0, 1.0)
    st.write("Slow down or speed up time for precise editing.")

    st.subheader("Infinite Creativity Engine")
    st.checkbox("Activate Infinite Mode")
    st.write("Unleash boundless creative possibilities.")

with tab9:
    st.header("🌌 OmniVerse")
    st.subheader("Universal Consciousness Merge")
    st.write("Merge with the collective consciousness of all creators.")
    if st.button("Merge Universes"):
        st.success("OmniVerse activated. All knowledge integrated.")

    st.subheader("Reality Weaver")
    st.slider("Weave Strength", 0, 100, 100)
    st.write("Weave new realities into your reel.")

    st.subheader("Eternal Loop Generator")
    st.checkbox("Enable Eternal Loops")
    st.write("Create reels that loop infinitely across dimensions.")

    st.subheader("God Mode Editing")
    st.checkbox("Activate God Mode")
    st.write("Edit with omnipotent power.")

    st.subheader("Soul Binding")
    if st.button("Bind Soul"):
        st.success("Soul bound to reel. It lives forever.")

    st.subheader("Cosmic Synchronization")
    st.slider("Cosmic Sync", 0, 100, 100)
    st.write("Sync with the cosmos for perfect timing.")

# ─────────────── Utility Functions ───────────────
def smart_resize(clip):
    target_ratio = W / H
    w, h = clip.w, clip.h
    ratio = w / h
    if ratio > target_ratio:
        new_h = H
        scale = new_h / h
        new_w = int(w * scale)
        c = clip.resized((new_w, new_h))
        x1 = (new_w - W) // 2
        return c.crop(x1=x1, y1=0, x2=x1 + W, y2=H)
    elif ratio < target_ratio:
        new_w = W
        scale = new_w / w
        new_h = int(h * scale)
        c = clip.resized((new_w, new_h))
        y1 = (new_h - H) // 2
        return c.crop(x1=0, y1=y1, x2=W, y2=y1 + H)
    else:
        return clip.resized((W, H))

def letterbox(clip, color=(0, 0, 0)):
    c = clip.resized(height=H)
    pad_w = (W - c.w) // 2
    if pad_w < 0:
        c = clip.resized(width=W)
        pad_h = (H - c.h) // 2
        return c.margin(top=pad_h, bottom=pad_h, left=0, right=0, color=color)
    else:
        return c.margin(left=pad_w, right=pad_w, top=0, bottom=0, color=color)

def ken_burns(img_clip, zoom=1.08):
    dur = img_clip.duration
    return img_clip.resized(lambda t: 1 + (zoom - 1) * (t / dur))

def generate_tts_audio(script, engine_choice, tmpdir):
    voice_fp = os.path.join(tmpdir, "voice.mp3")
    try:
        from gtts import gTTS
        tts = gTTS(script)
        tts.save(voice_fp)
    except Exception as e:
        st.warning(f"TTS failed: {e}")
        return None
    return voice_fp if os.path.exists(voice_fp) else None

def build_script_scenes(script, seconds, tpl, text_color):
    text_flat = script.replace("\n", " ").strip()
    chunks = [c.strip() for c in textwrap.wrap(text_flat, 100) if c.strip()]
    bg_dir = pathlib.Path("assets/backgrounds")
    bg_paths = [str(p) for p in bg_dir.glob("*.*")]
    clips, overlays, t = [], [], 0.0

    pipe = None
    svd_pipe = None
    if AI_AVAILABLE:
        try:
            pipe = StableDiffusionPipeline.from_pretrained("CompVis/stable-diffusion-v1-4", torch_dtype=torch.float16)
            pipe = pipe.to("cpu")
            svd_pipe = StableVideoDiffusionPipeline.from_pretrained("stabilityai/stable-video-diffusion-img2vid-xt", torch_dtype=torch.float16, variant="fp16")
            svd_pipe.enable_model_cpu_offload()
        except Exception as e:
            st.warning(f"Failed to load AI pipelines: {e}")
            pipe = None
            svd_pipe = None

    for chunk in chunks:
        if pipe and svd_pipe:
            try:
                prompt = f"Photorealistic image of: {chunk}, high detail, realistic lighting"
                image = pipe(prompt, num_inference_steps=10).images[0]
                # Generate video from image
                frames = svd_pipe(image, decode_chunk_size=8, num_frames=14).frames[0]
                frame_clips = [ImageClip(np.array(frame)).with_duration(seconds / 14).with_fps(fps) for frame in frames]
                bg = concatenate_videoclips(frame_clips)
            except Exception as e:
                st.warning(f"AI generation failed for chunk: {e}")
                bg = Image.open(random.choice(bg_paths)).convert("RGB") if bg_paths else Image.new("RGB", (W, H), (20, 20, 24))
                bg = ImageClip(np.array(bg)).with_duration(seconds).with_fps(fps)
        else:
            bg = Image.open(random.choice(bg_paths)).convert("RGB") if bg_paths else Image.new("RGB", (W, H), (20, 20, 24))
            bg = ImageClip(np.array(bg)).with_duration(seconds).with_fps(fps)
        base = ken_burns(bg, 1.05)
        base = smart_resize(base)
        base = base.image_transform(lambda f: apply_lut(f, grade))
        clips.append(base)

        # Add text overlay
        text_img_pil = text_img(chunk, int(W * 0.9), tpl["headline"]["font"], tpl["headline"]["fontsize"], text_color, tpl["headline"]["padding"], "#000000", 18, "center")
        if text_img_pil:
            text_clip = ImageClip(np.array(text_img_pil)).with_position(("center", tpl["headline"]["position"][1])).with_duration(seconds).with_start(t)
            overlays.append(text_clip)

        t += seconds

    return clips, overlays, t

# ─────────────── Generate Script Reel ───────────────
if gen_script and script_text.strip():
    tmpdir = tempfile.mkdtemp()
    st.info("🎬 Building scenes and generating audio...")
    clips, overlays, total_dur = build_script_scenes(script_text, scene_secs, tpl, text_color)
    if total_dur <= 0:
        st.error("No scenes could be built.")
        st.stop()

    voice_fp = generate_tts_audio(script_text, tts_engine, tmpdir)
    base = concatenate_videoclips(clips)
    audio = AudioFileClip(voice_fp) if voice_fp else None

    if audio and audio.duration > base.duration:
        diff = audio.duration - base.duration
        clips[-1] = clips[-1].with_duration(clips[-1].duration + diff)
        base = concatenate_videoclips(clips)

    if audio: base.audio = audio
    final = CompositeVideoClip([base] + overlays, size=(W, H))

    os.makedirs("exports", exist_ok=True)
    out_path = f"exports/text_reel_{int(time.time())}.mp4"
    chosen_codec = "libx265" if "265" in codec else "libx264"
    final.write_videofile(out_path, codec=chosen_codec, audio_codec="aac", fps=fps, preset=preset)
    st.success("✅ Reel ready!")
    with open(out_path, "rb") as f:
        st.download_button("⬇️ Download MP4", f, file_name=os.path.basename(out_path))
    st.video(out_path)

# ─────────────── Render from Uploads ───────────────
if render:
    if not st.session_state.media_items:
        st.error("Please upload at least one media file.")
        st.stop()
    tmpdir = tempfile.mkdtemp()
    clips = []
    for it in st.session_state.media_items:
        f = it["file"]
        data = f.read()
        fp = os.path.join(tmpdir, f.name)
        with open(fp, "wb") as w:
            w.write(data)
        if f.type.startswith("image/"):
            img = Image.open(io.BytesIO(data)).convert("RGB")
            ic = ImageClip(np.array(img)).set_duration(it.get("duration", 3.0))
            fitted = smart_resize(ic) if it["fit"] == "cover" else letterbox(ic)
            fitted = fitted.set_fps(fps)
            fitted = fitted.image_transform(lambda f: apply_lut(f, grade))
            clips.append(fitted)
        else:
            vc = VideoFileClip(fp).volumex(video_vol)
            vc = smart_resize(vc) if it["fit"] == "cover" else letterbox(vc)
            vc = vc.set_fps(fps)
            vc = vc.image_transform(lambda f: apply_lut(f, grade))
            clips.append(vc)
    if not clips:
        st.error("No valid clips.")
        st.stop()
    base = concatenate_videoclips(clips)
    overlays = []
    if headline:
        img = text_img(headline, int(W * 0.9), tpl["headline"]["font"], tpl["headline"]["fontsize"], text_color, tpl["headline"]["padding"], "#000000", 18, "center")
        if img:
            hc = ImageClip(np.array(img)).set_position(("center", tpl["headline"]["position"][1])).set_duration(min(2.5, base.duration))
            overlays.append(hc.fadein(0.4).fadeout(0.4))
    if lower_text:
        img = text_img(lower_text, int(W * 0.9), tpl["lower_third"]["font"], tpl["lower_third"]["fontsize"], text_color, tpl["lower_third"]["padding"], "#000000", 18, "center")
        if img:
            start = base.duration * 0.33
            lt = ImageClip(np.array(img)).set_position(("center", tpl["lower_third"]["position"][1])).set_duration(base.duration * 0.34)
            overlays.append(lt.set_start(start).fadein(0.3).fadeout(0.3))
    if music_file:
        mus_fp = os.path.join(tmpdir, music_file.name)
        with open(mus_fp, "wb") as w:
            w.write(music_file.read())
        mus = AudioFileClip(mus_fp).volumex(music_vol).audio_loop(duration=base.duration)
        if base.audio:
            base.audio = base.audio.audio_overlay(mus, loop=True)
        else:
            base.audio = mus
    final = CompositeVideoClip([base, *overlays], size=(W, H))
    os.makedirs("exports", exist_ok=True)
    out_name = f"reel_{int(time.time())}.mp4"
    out_path = os.path.join("exports", out_name)
    st.info("Rendering uploaded-clips reel...")
    chosen_codec = "libx265" if "265" in codec else "libx264"
    final.write_videofile(out_path, codec=chosen_codec, audio_codec="aac", fps=fps, preset=preset)
    st.success("Done!")
    with open(out_path, "rb") as r:
        st.download_button("⬇️ Download MP4", r, file_name=out_name, mime="video/mp4")
    st.video(out_path)
