"""
Voice Profile Manager & Audio Extraction Engine.
Extracts clean vocal conditioning samples from input media and prepares voice profiling.
"""

import os
import json
import wave
import struct
import math
import subprocess
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Optional, Dict, Any, List

import config

VOICE_PROFILE_DIR = config.ASSETS_DIR / "voice_profile"
SPEAKER_REF_WAV = VOICE_PROFILE_DIR / "speaker_ref.wav"
SPEAKER_PROFILE_JSON = VOICE_PROFILE_DIR / "profile.json"


@dataclass
class VoiceProfileMetadata:
    source_file: str
    sample_rate: int
    channels: int
    duration_sec: float
    rms_energy: float
    peak_amplitude: float
    reference_wav_path: str
    language_hint: str = "te+en"
    notes: str = "Extracted reference profile for Tanglish voice cloning"


def extract_reference_audio(
    source_media: Path,
    output_wav: Optional[Path] = None,
    start_sec: float = 5.0,
    duration_sec: float = 30.0,
    sample_rate: int = 22050
) -> Path:
    """
    Extracts a clean, normalized mono WAV reference clip from source media using FFmpeg.
    """
    source_media = Path(source_media).resolve()
    if not source_media.exists():
        raise FileNotFoundError(f"Source media not found: {source_media}")

    target_wav = output_wav or SPEAKER_REF_WAV
    target_wav.parent.mkdir(parents=True, exist_ok=True)

    # Use FFmpeg to cut, convert to mono, target sample rate, and apply gentle highpass filter
    cmd = [
        "ffmpeg", "-y",
        "-ss", str(start_sec),
        "-t", str(duration_sec),
        "-i", str(source_media),
        "-vn",
        "-af", "highpass=f=80,lowpass=f=10000,loudnorm=I=-16:TP=-1.5:LRA=11",
        "-ar", str(sample_rate),
        "-ac", "1",
        "-c:a", "pcm_s16le",
        str(target_wav)
    ]

    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if result.returncode != 0 or not target_wav.exists():
        raise RuntimeError(f"FFmpeg audio extraction failed: {result.stderr}")

    return target_wav


def analyze_wav_profile(wav_path: Path) -> VoiceProfileMetadata:
    """
    Reads a 16-bit PCM WAV file and computes acoustic metrics.
    """
    wav_path = Path(wav_path).resolve()
    if not wav_path.exists():
        raise FileNotFoundError(f"WAV file not found: {wav_path}")

    with wave.open(str(wav_path), "rb") as wf:
        n_channels = wf.getnchannels()
        sampwidth = wf.getsampwidth()
        framerate = wf.getframerate()
        n_frames = wf.getnframes()
        raw_bytes = wf.readframes(n_frames)

    duration = n_frames / float(framerate) if framerate > 0 else 0.0

    # Calculate RMS energy and peak amplitude from 16-bit PCM
    total_sq = 0.0
    peak = 0.0
    count = n_frames * n_channels

    if count > 0 and sampwidth == 2:
        shorts = struct.unpack(f"<{count}h", raw_bytes)
        for s in shorts:
            val = abs(s) / 32768.0
            if val > peak:
                peak = val
            total_sq += val * val
        rms = math.sqrt(total_sq / count)
    else:
        rms = 0.0

    profile = VoiceProfileMetadata(
        source_file=wav_path.name,
        sample_rate=framerate,
        channels=n_channels,
        duration_sec=round(duration, 2),
        rms_energy=round(rms, 4),
        peak_amplitude=round(peak, 4),
        reference_wav_path=str(wav_path)
    )

    # Persist profile JSON
    SPEAKER_PROFILE_JSON.parent.mkdir(parents=True, exist_ok=True)
    with open(SPEAKER_PROFILE_JSON, "w", encoding="utf-8") as f:
        json.dump(asdict(profile), f, indent=2)

    return profile


def get_active_voice_profile() -> Optional[VoiceProfileMetadata]:
    """Returns the cached voice profile if available."""
    if SPEAKER_PROFILE_JSON.exists():
        try:
            with open(SPEAKER_PROFILE_JSON, "r", encoding="utf-8") as f:
                data = json.load(f)
            return VoiceProfileMetadata(**data)
        except Exception:
            return None
    return None

