"""
Shorts Sync & Tanglish Viral Editing Pipeline.
Automates the exact workflow for screen-recorded or pre-rendered vertical/horizontal clips
paired with a separate voiceover audio track:
1. Trims opening/trailing dead UI or loop frames (--trim-start / --trim-end)
2. Crops out phone status bars / app headers (--crop auto or W:H:X:Y) to crisp 1080x1920 @ 30fps
3. Optionally reorders scenes to match narration via a JSON scene plan (--scene-plan)
   or smoothly stretches video PTS to match external audio duration
4. Keeps external audio untouched by default (zero clipping/EQ distortion, mono-safe stereo pan)
5. Generates & burns 1080x1920 Tanglish kinetic subtitles (never auto-translating Telugu words)
6. Exports YouTube-optimized H.264 High Profile MP4 with automated QA validation
"""

import json
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Tuple, Dict, Any

import config
from core.exporter import Exporter
from core.transcriber import Transcriber, SubtitleSegment, load_srt_as_segments
from utils.ffmpeg_utils import probe_media, escape_filter_path, run_ffmpeg_checked


@dataclass
class ShortSyncConfig:
    trim_start: float = 0.0
    trim_end: Optional[float] = None
    crop: str = "auto"                  # "auto", "none", or "W:H:X:Y"
    tanglish: bool = True               # True = keep Telugu words in English script; False = translate
    keep_audio: bool = True             # True = use external audio as-is (recommended for clean voiceovers)
    crf: int = 17
    preset: str = "fast"
    color_boost: bool = True


@dataclass
class ShortSyncResult:
    output_video: Path
    srt_path: Path
    ass_path: Path
    duration_sec: float
    qa_passed: bool
    qa_issues: List[str]


def detect_fade_scenes(video_path: Path, threshold: float = 0.08) -> List[float]:
    """
    Detects scene transition timestamps (in seconds) using FFmpeg scene-change scoring.
    Useful for inspecting clip boundaries before building a --scene-plan JSON.
    """
    cmd = [
        "ffmpeg", "-y",
        "-i", str(Path(video_path).resolve()),
        "-vf", f"select='gt(scene,{threshold})',showinfo",
        "-f", "null", "-"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    times: List[float] = []
    for line in res.stderr.splitlines():
        m = re.search(r"pts_time:([0-9.]+)", line)
        if m:
            t = round(float(m.group(1)), 3)
            if not times or (t - times[-1]) >= 0.4:
                times.append(t)
    return times


def detect_canvas_crop(video_path: Path, sample_time: float = 5.0) -> Optional[str]:
    """
    Probes video dimensions and runs FFmpeg cropdetect at sample_time to strip black bars.
    Returns an FFmpeg crop expression 'W:H:X:Y' or None if no crop is needed.
    """
    video_path = Path(video_path).resolve()
    info = probe_media(video_path)
    v_st = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
    w = int(v_st.get("width", 1080))
    h = int(v_st.get("height", 1920))

    cmd = [
        "ffmpeg", "-y",
        "-ss", f"{sample_time:.2f}",
        "-t", "2.0",
        "-i", str(video_path),
        "-vf", "cropdetect=24:16:0",
        "-f", "null", "-"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    crops = re.findall(r"crop=(\d+:\d+:\d+:\d+)", res.stderr)
    if not crops:
        return None
    cw, ch, cx, cy = [int(v) for v in crops[-1].split(":")]
    if cw == w and ch == h:
        return None
    return f"{cw}:{ch}:{cx}:{cy}"


class ShortsSyncPipeline:
    """Reusable 1-command pipeline for frame-synced, Tanglish-subtitled YouTube Shorts."""

    def __init__(self, cfg: Optional[ShortSyncConfig] = None):
        self.cfg = cfg or ShortSyncConfig()
        config.ensure_directories()

    def run(
        self,
        video_path: Path,
        audio_path: Path,
        output_path: Optional[Path] = None,
        scene_plan_path: Optional[Path] = None,
        srt_override_path: Optional[Path] = None,
    ) -> ShortSyncResult:
        video_path = Path(video_path).resolve()
        audio_path = Path(audio_path).resolve()
        if not video_path.exists():
            raise FileNotFoundError(f"Video not found: {video_path}")
        if not audio_path.exists():
            raise FileNotFoundError(f"Audio not found: {audio_path}")

        v_info = probe_media(video_path)
        a_info = probe_media(audio_path)
        raw_v_dur = float(v_info.get("format", {}).get("duration", 0.0))
        audio_dur = float(a_info.get("format", {}).get("duration", 0.0))
        a_stream = next((s for s in a_info.get("streams", []) if s.get("codec_type") == "audio"), {})
        a_channels = int(a_stream.get("channels", 1))

        trim_start = max(0.0, self.cfg.trim_start)
        trim_end = self.cfg.trim_end if (self.cfg.trim_end and self.cfg.trim_end > trim_start) else raw_v_dur
        film_dur = max(0.5, trim_end - trim_start)

        # Resolve crop expression
        crop_filter = ""
        if self.cfg.crop and self.cfg.crop.lower() != "none":
            if self.cfg.crop.lower() == "auto":
                detected = detect_canvas_crop(video_path, sample_time=min(trim_start + 3.0, raw_v_dur * 0.5))
                if detected:
                    crop_filter = f"crop={detected},"
            else:
                crop_filter = f"crop={self.cfg.crop},"

        grade_filter = "eq=contrast=1.04:saturation=1.08:brightness=0.01,vignette=PI/14," if self.cfg.color_boost else ""

        # Step 1: Prepare clean 1080x1920 @ 30fps base video (either reordered via scene_plan or PTS-synced)
        synced_video = config.TEMP_DIR / f"{video_path.stem}_shorts_synced.mp4"
        if scene_plan_path and Path(scene_plan_path).exists():
            self._build_reordered_video(
                video_path=video_path,
                scene_plan_path=Path(scene_plan_path),
                trim_start=trim_start,
                trim_end=trim_end,
                crop_filter=crop_filter,
                grade_filter=grade_filter,
                output_video=synced_video,
            )
        else:
            pts_factor = (audio_dur + 0.04) / film_dur
            vf = (
                f"{crop_filter}"
                f"scale=1080:1920:flags=lanczos,"
                f"setpts={pts_factor:.6f}*PTS,"
                f"fps=30,"
                f"{grade_filter.rstrip(',')}"
            )
            run_ffmpeg_checked([
                "ffmpeg", "-y",
                "-ss", f"{trim_start:.3f}",
                "-to", f"{trim_end:.3f}",
                "-i", str(video_path),
                "-an",
                "-vf", vf,
                "-c:v", "libx264",
                "-crf", "16",
                "-preset", self.cfg.preset,
                "-pix_fmt", "yuv420p",
                str(synced_video)
            ], desc="Crop & sync vertical video")

        # Step 2: Subtitles (Tanglish by default, or verified SRT override)
        srt_path = config.OUTPUT_SUBTITLES_DIR / f"{video_path.stem}.srt"
        ass_path = config.OUTPUT_SUBTITLES_DIR / f"{video_path.stem}.ass"

        if srt_override_path and Path(srt_override_path).exists():
            segments = load_srt_as_segments(Path(srt_override_path))
        else:
            t_cfg = config.TranscriptionConfig(
                model_size="large-v3-turbo",
                language="te",
                task="transcribe" if self.cfg.tanglish else "translate",
                translate_to_english=(not self.cfg.tanglish),
            )
            transcriber = Transcriber(t_cfg)
            segments = transcriber.transcribe(audio_path)

        sub_writer = Transcriber()
        sub_writer.export_srt(segments, srt_path)
        sub_writer.export_ass(
            segments,
            ass_path,
            style_cfg=config.SubtitleConfig(
                font_name="Montserrat",
                font_size=62,
                primary_color="&H00FFFFFF",
                secondary_color="&H0000D7FF",
                outline_width=6,
                shadow_width=3,
                margin_bottom=390,
                format="shorts",
            ),
        )

        # Step 3: Burn subtitles & mux audio in one clean YouTube-optimized pass
        final_mp4 = Path(output_path).resolve() if output_path else (config.OUTPUT_FINAL_DIR / f"{video_path.stem}_Shorts_Master.mp4")
        final_mp4.parent.mkdir(parents=True, exist_ok=True)

        escaped_ass = escape_filter_path(ass_path)
        fonts_dir = getattr(config, "FONTS_DIR", config.ASSETS_DIR / "fonts")
        escaped_fonts = escape_filter_path(fonts_dir)
        ass_filter = f"ass=filename='{escaped_ass}':fontsdir='{escaped_fonts}'" if fonts_dir.exists() else f"ass=filename='{escaped_ass}'"

        cmd = [
            "ffmpeg", "-y",
            "-i", str(synced_video),
            "-i", str(audio_path),
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-vf", ass_filter,
            "-c:v", "libx264",
            "-profile:v", "high",
            "-crf", str(self.cfg.crf),
            "-preset", self.cfg.preset,
            "-pix_fmt", "yuv420p",
            "-g", "60",
        ]
        if self.cfg.keep_audio and a_channels == 1:
            cmd.extend(["-af", "pan=stereo|c0=c0|c1=c0"])
        cmd.extend([
            "-c:a", "aac",
            "-b:a", "320k",
            "-ar", "48000",
            "-movflags", "+faststart",
            str(final_mp4),
        ])
        run_ffmpeg_checked(cmd, desc="Burn Tanglish Shorts subtitles & export master")

        qa_ok, qa_issues = Exporter().validate_export(final_mp4)
        return ShortSyncResult(
            output_video=final_mp4,
            srt_path=srt_path,
            ass_path=ass_path,
            duration_sec=audio_dur,
            qa_passed=qa_ok,
            qa_issues=qa_issues,
        )

    def _build_reordered_video(
        self,
        video_path: Path,
        scene_plan_path: Path,
        trim_start: float,
        trim_end: float,
        crop_filter: str,
        grade_filter: str,
        output_video: Path,
    ):
        """Trims, crops, scales, and reorders clips according to a JSON scene plan."""
        plan_data: List[Dict[str, Any]] = json.loads(scene_plan_path.read_text(encoding="utf-8"))
        if not plan_data:
            raise ValueError(f"Scene plan JSON is empty: {scene_plan_path}")

        base_prep = config.TEMP_DIR / f"{video_path.stem}_cropped_base.mp4"
        vf_base = (
            f"{crop_filter}"
            f"scale=1080:1920:flags=lanczos,"
            f"fps=30,"
            f"{grade_filter.rstrip(',')}"
        ).rstrip(",")

        run_ffmpeg_checked([
            "ffmpeg", "-y",
            "-ss", f"{trim_start:.3f}",
            "-to", f"{trim_end:.3f}",
            "-i", str(video_path),
            "-an",
            "-vf", vf_base,
            "-c:v", "libx264",
            "-crf", "16",
            "-preset", self.cfg.preset,
            "-pix_fmt", "yuv420p",
            str(base_prep)
        ], desc="Prepare cropped 1080x1920 base")

        filter_parts = []
        concat_tags = []
        for idx, item in enumerate(plan_data):
            st = float(item["src_start"])
            et = float(item["src_end"])
            tgt = float(item["target_dur"])
            pts_scale = tgt / max(0.1, et - st)
            filter_parts.append(
                f"[0:v]trim=start={st:.3f}:end={et:.3f},setpts=PTS-STARTPTS,"
                f"setpts={pts_scale:.6f}*PTS,fps=30,settb=AVTB[v{idx}];"
            )
            concat_tags.append(f"[v{idx}]")

        filter_parts.append(f"{''.join(concat_tags)}concat=n={len(plan_data)}:v=1:a=0[vout]")
        run_ffmpeg_checked([
            "ffmpeg", "-y",
            "-i", str(base_prep),
            "-filter_complex", "".join(filter_parts),
            "-map", "[vout]",
            "-c:v", "libx264",
            "-crf", "16",
            "-preset", self.cfg.preset,
            "-pix_fmt", "yuv420p",
            str(output_video)
        ], desc="Assemble reordered scenes")
