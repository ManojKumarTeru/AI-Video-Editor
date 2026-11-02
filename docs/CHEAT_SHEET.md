# 🎬 AI-Editor — Command Cheat Sheet & Quick Reference

This cheat sheet documents all video editing modes, output formats, style presets, modular subcommands, and flags available in **AI-Editor**. Bookmark or reference this guide anytime you produce content.

---

## ⚡ Quick Platform Matrix

| Platform | Format Flag | Resolution & Aspect Ratio | Pacing & Visual Elements |
| :--- | :--- | :--- | :--- |
| **YouTube Long-Form** | `--format youtube` *(default)* | **1920×1080 (16:9 Landscape)** | • Cold open teaser hook (0:00)<br>• Animated intro & outro bumpers<br>• Lower-third ID badge at bottom-left (`y = 82%`)<br>• Conservative zoom pacing (4–5s wide / 3.8s zoom)<br>• Full YouTube upload metadata `.txt` package |
| **YouTube Shorts / Reels / TikTok** | `--format shorts` | **1080×1920 (9:16 Vertical)** | • **0 intro / 0 outro** (instant engagement hook)<br>• Host ID badge in **upper-left safe zone** (`y = 12%`) — never collides with subtitles<br>• Fast-paced retention zoom cycle (1.8s wide / 3.0s zoom)<br>• Ambient blur-fill background or central crop |

---

## 🎨 Production Style Kits (`--kit`)

Control the aesthetic theme, typography accents, and sound design with one flag:

| Kit Preset | Visual Aesthetic | Accent Color | Sound Design |
| :--- | :--- | :--- | :--- |
| **`creator_elite`** *(Default)* | Broadcast Studio Glass | **Warm Electric Gold** (`#FFD700`) | Camera flash punch-in, smooth airy whoosh, sub-bass impact |
| **`tharun_speaks`** | High-Density Storytelling & Editorial | **Warm Amber Gold** (`#FFC107`) | Digital UI clicks, paper slide foley, airy whoosh, camera flash |
| **`neon_cyber`** | High-Tech / Futuristic | **Cyber Cyan** (`#00F0FF`) | Cyber laser pops, futuristic swooshes |
| **`minimal_studio`** | Clean, Understated, Borderless | **Soft Crisp White** | Subtle acoustic clicks, gentle releases |

---

## 📋 Copy-Paste Command Recipes

### 1. YouTube Shorts (9:16 Vertical)
```powershell
# Basic 1-Click Shorts master
py main.py process --file input/video/my_video.mp4 --format shorts

# Shorts with custom presenter badge
py main.py process --file input/video/my_video.mp4 --format shorts --speaker "Manoj" --title "Creator"
```

### 2. Full-Length YouTube Video (16:9 Landscape)
```powershell
# Full long-form package with cold open, intro, outro, zooms & captions
py main.py process --file input/video/my_video.mp4 --format youtube --speaker "Manoj" --title "Creator"
```

### 3. Shorts with External Mic & Background Music
```powershell
# Auto-syncs external mic waveform and ducks music by -14dB during speech
py main.py process --file input/video/my_video.mp4 --format shorts --mic input/audio/mic.wav --music input/music/lofi.mp3
```

### 4. "Tharun Speaks" Editorial Style (High AVD, Amber Gold Accents & Tactile Foley)
```powershell
# YouTube Shorts in Tharun Speaks style:
py main.py process --file input/video/my_video.mp4 --format shorts --kit tharun_speaks

# Long-Form YouTube in Tharun Speaks style:
py main.py process --file input/video/my_video.mp4 --format youtube --kit tharun_speaks --speaker "Manoj" --title "Creator"
```

### 5. Custom Keyword Badges (Control What Pops Up on Right)
```powershell
# Specify exact words to highlight as glowing badges
py main.py process --file input/video/my_video.mp4 --format shorts --highlights "PYTHON,SOFTWARE,SALARY"
```

### 5. High-Retention Mode (Tighter cuts + top progress bar)
```powershell
# Cuts pauses down to 0.5s and adds a glowing gold progress line across the top
py main.py process --file input/video/my_video.mp4 --format shorts --min-pause 0.5 --retention-bar
```

### 6. Minimalist / Clean (No zooms, no SFX, no bumpers)
```powershell
# Clean talking head video without effects
py main.py process --file input/video/my_video.mp4 --no-zooms --no-sfx --no-intro --no-outro
```

### 7. Standalone 16:9 to 9:16 Conversion (No re-editing)
```powershell
# Ambient blur-fill background (keeps full 16:9 video centered):
py main.py shorts --file output/final/my_video.mp4 --style blur_fill

# Center-crop vertical window:
py main.py shorts --file output/final/my_video.mp4 --style center_crop
```

---

## 🔧 Modular Step-by-Step Commands

If you only want to run one specific task without running the entire pipeline:

| Command | Purpose | Example |
| :--- | :--- | :--- |
| **`inspect`** | Scans all files in `input/`, validates codecs, loudness (LUFS), and audio sync | `py main.py inspect` |
| **`edit`** | Cuts dead air / silences with configurable dB threshold | `py main.py edit --file input/video/raw.mp4 --min-pause 0.8` |
| **`audio`** | Masters voice to -14 LUFS, syncs external mic, and ducks music | `py main.py audio --file input/video/raw.mp4 --music input/music/bgm.mp3` |
| **`transcribe`** | Transcribes/translates speech and outputs `.srt` and animated `.ass` | `py main.py transcribe --file input/video/raw.mp4 --model large-v3-turbo` |
| **`polish`** | Burns subtitles, applies color grading, zoom cuts, and branding | `py main.py polish --file workspace/temp/cut.mp4 --speaker "Manoj"` |
| **`shorts`** | Direct 16:9 to 9:16 converter for any finished video | `py main.py shorts --file output/final/master.mp4` |
| **`doctor`** | Verifies FFmpeg, Python dependencies, and system fonts | `py main.py doctor` |
| **`test`** | Runs test suites for validation | `py main.py test --phase 5` |

---

## 🎛️ Complete Flags Reference (`process`)

### Media Inputs & Formats
- `--file`, `-f`: Path to specific raw video file (default: first file in `input/video/`).
- `--mic`, `-a`: Path to external microphone audio file (`.wav`, `.mp3`).
- `--music`, `-m`: Path to background music track (`.mp3`, `.wav`).
- `--format`: `'youtube'` (16:9 widescreen) or `'shorts'` (9:16 vertical).
- `--kit`: Style preset: `'creator_elite'`, `'neon_cyber'`, `'minimal_studio'`, or `'tharun_speaks'`.
- `--crf`: Video quality factor (default: `18`, visually lossless).

### Presenter & Branding
- `--speaker`: Presenter name for intro badge (e.g. `"Manoj"`).
- `--title`: Presenter title/role (e.g. `"Creator"`).
- `--no-branding`: Disables Host ID badge and watermark logo.
- `--retention-bar`: Enables dynamic glowing progress bar at top of frame.

### Subtitles & Speech
- `--language`, `-l`: Input speech language (default: `te` for Telugu input with automatic English translation).
- `--task`: `'translate'` (output English subtitles) or `'transcribe'`.
- `--model`: Whisper model: `'large-v3-turbo'` (recommended), `'small'`, `'medium'`, `'large-v3'`.
- `--force`: Bypasses transcript cache to force fresh AI transcription.
- `--no-subs`: Skips burning subtitles into the video.
- `--no-kinetic`: Disables animated word-by-word spring bounce subtitles.

### Cutting & Zooms (Virtual Multi-Cam)
- `--no-cut`: Skips dead-air removal.
- `--no-zooms`: Disables virtual multi-cam punch-in zoom cuts.
- `--zoom-scale`: Base scale factor for medium close-ups (default: `1.15`–`1.16`). High-emotion superlatives automatically punch to tight (`1.22x`).
- `--zoom-duration`: Duration to hold punch-in in seconds (default: `3.0s`–`3.8s` for YouTube, `2.2s` for Shorts).
- `--zoom-interval`: Wide shot duration between zooms (default: `3.5s`–`4.0s` for YouTube, `1.6s` for Shorts).

### Visuals, Graphics & SFX
- `--highlights`: Comma-separated custom keywords for right-side badges (e.g. `"PYTHON,AI,JOB"`).
- `--no-callouts`: Disables right-side keyword badges.
- `--callout-duration`: Time badge stays on screen (default: `1.3s`).
- `--callout-interval`: Min spacing between badges (default: `3.5s`).
- `--no-broll`: Disables automated B-roll visual metaphor cutaway cards.
- `--no-grade`: Disables studio color grading and vignette.
- `--no-sfx`: Disables micro-sound effects (camera flash, whooshes, tactile foley).
- `--no-impact`: Disables sub-bass impact thumps on key takeaways.
- `--no-intro`: Disables animated intro sequence.
- `--no-outro`: Disables outro title sequence.
- `--no-cold-open`: Disables teaser hook teaser.
- `--no-package`: Skips generating YouTube upload metadata `.txt` file.

---

## 🎬 Custom Copyright-Free Stock Video B-Roll
The engine automatically detects spoken keywords and overlays visual cutaways:
- **How to Add Your Own Clips**: Drop any royalty-free `.mp4`, `.mov`, or `.webm` clip into `assets/broll/<category>/`:
  - `assets/broll/coding/` -> triggered by *coding, developer, python, java, software, algorithm*
  - `assets/broll/finance/` -> triggered by *salary, money, package, earnings, income, wealth*
  - `assets/broll/lifestyle/` -> triggered by *habits, routine, morning, gym, coffee, workout*
  - `assets/broll/tech/` -> triggered by *ai, artificial intelligence, cloud, database, server, backend*
  - `assets/broll/focus/` -> triggered by *focus, mindset, decision, skills, learning, study*
  - `assets/broll/time/` -> triggered by *time, deadline, 2026, hours, schedule, future*
- **Automatic Fallback**: If no video clip is found in a category folder, the engine smoothly falls back to procedural animated motion clips or high-res graphic cards. You never have to worry about missing files.
- **Framing & Sound**: Video clips are automatically framed in a sleek dark glass border with subtle white specular edge and synchronized to tactile paper slide foley (`paper_slide.wav`).

---

## 🛡️ Subtitle Quality & Language Rules

1. **100% English Script Only**: All subtitles are guaranteed to be in English. Telugu or non-Latin Unicode characters (`[\u0C00-\u0C7F]`) are automatically detected and stripped.
2. **Hallucination Protection**: Silence, breathing, or background noise at the tail-end of videos is filtered out so random phantom subtitles never appear.
3. **Smart Tanglish Translation**: Mixed Telugu/English conversational words (e.g. *miru*, *chesukovali*, *software job lo*) are automatically normalized into natural English meaning while maintaining frame-perfect timing.
4. **Kinetic Dual-Layer Subtitles & Word Emphasis**: Active spoken words spring-bounce (118% scale -> 106% settle) with warm amber-gold highlights (`tharun_speaks`). Semantic keywords (numbers, tech, skills, money) receive bold white contrast and punchy kinetic accents. Automated Montserrat typography loader ensures editorial styling.

---

## 🎚️ Sound Design Polish & Audio Comfort (Phase 5)

Professional YouTube audio mastered for clarity, intimacy, and acoustic comfort:

1. **Intimate Broadcast Vocal Warmth (Tharun Speaks Style)**:
   - **Chest Warmth EQ**: Parametric boost at 220Hz (+1.8dB, Q=1.2) adds podcast-style chest resonance and close-mic proximity effect.
   - **Presence Clarity EQ**: Peak boost at 3200Hz (+2.5dB, Q=1.4) ensures clear consonant articulation and speech intelligibility.
   - **Dynamic De-Esser & Noise Gate**: Tames sibilance on *S/T* sounds and mutes room tone / handling noise below -36dB.
   - **Loudness Normalization**: Mastered to EBU R128 (-14 LUFS, -1.0 dB True Peak) with gentle soft-knee compression.

2. **Audio Comfort Micro-Fades**:
   - **100ms Micro Fade-In**: Eliminates abrupt mic clicks and preamp pops at video start.
   - **100ms Micro Fade-Out**: Eliminates abrupt cutoff pops when the video ends.

3. **Intelligent Dynamic Music Ducking**:
   - **Subtle Music Bed**: Background music sits quietly at 13%–16% baseline level.
   - **Sidechain Ducking**: Dynamically drops music by -14dB (6.5:1 ratio) whenever narrator speaks.
   - **Dynamic Release Swell**: When the speaker pauses for emphasis, music smoothly swells within 480ms to maintain emotional momentum.
   - **Dialogue Protection**: Muxes with lossless gain (`normalize=0`) so speech loudness is never compromised by background tracks.
   - **Smooth Music Tail**: 600ms–800ms gentle fade-out prevents music from cutting mid-bar at the final frame.

4. **Tactile Foley Suite**:
   - **`click_ui.wav`** (0.24 vol): Snappy digital UI mouse-click on keyword badges.
   - **`paper_slide.wav`** (0.28 vol): Organic physical fiber friction on B-roll video cutaways.
   - **`camera_flash.wav`** (0.45 vol): DSLR mechanical shutter and strobe pop on punch-in cuts.
   - **`whoosh_airy.wav`** (0.36 vol): Breath-like high-frequency airy release on zoom pull-backs.
   - **`thump_sub.wav`** (0.32 vol): 78Hz–36Hz sub-bass transient on core takeaways.

