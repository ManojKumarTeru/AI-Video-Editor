# Repeatable YouTube Shorts Workflow (`shorts-sync`)

Use `shorts-sync` whenever you have:
- A raw video or phone screen recording in `input/video/`
- A separate clean voiceover audio file in `input/audio/`

It automatically trims dead intro/loop frames, crops phone UI/black bars to `1080x1920 @ 30fps`, syncs video timing to audio, keeps your audio **completely untouched** (no clipping/EQ distortion), and burns **Tanglish** kinetic subtitles (Telugu words in English letters, never auto-translated to English).

---

## 1. Quick 1-Command Run

```powershell
.\run.bat main.py shorts-sync --video input/video/Video1.mp4 --audio input/audio/audio1.wav --trim-start 2.62 --trim-end 52.35
```

- **Default behavior:**
  - `--tanglish` is **ON** by default (Telugu words stay in English letters like `Nenu`, `Meeru`, `telusa`). Pass `--translate` only if you want English translation.
  - `--keep-audio` is **ON** by default (external audio is kept untouched at its original level).
  - `--crop auto` automatically detects and removes black bars / phone headers. You can also pass an exact box like `--crop 1075:1912:2:430`.

---

## 2. Reordering Scenes to Match Narration (Optional)

If your raw video's scenes appear in the wrong order for your voiceover:

1. **Inspect scene transition timestamps:**
   ```powershell
   .\run.bat main.py shorts-sync --video input/video/Video1.mp4 --detect-scenes
   ```
2. **Create a `scene_plan.json`** mapping source clips to narration timing:
   ```json
   [
     { "src_start": 0.00,  "src_end": 8.57,  "target_dur": 6.80 },
     { "src_start": 20.27, "src_end": 28.67, "target_dur": 6.20 },
     { "src_start": 8.57,  "src_end": 12.20, "target_dur": 6.50 }
   ]
   ```
3. **Run with `--scene-plan` (and optional verified `--srt`):**
   ```powershell
   .\run.bat main.py shorts-sync --video input/video/Video1.mp4 --audio input/audio/audio1.wav --trim-start 2.62 --trim-end 52.35 --crop 1075:1912:2:430 --scene-plan scene_plan.json --srt output/subtitles/Video1.srt
   ```

---

## 3. Outputs
- **Final Master Video:** `output/final/<video_name>_Shorts_Master.mp4` (`1080x1920`, H.264 High Profile, 30fps, `+faststart`, QA validated)
- **Subtitles:** `output/subtitles/<video_name>.srt` and `output/subtitles/<video_name>.ass`
