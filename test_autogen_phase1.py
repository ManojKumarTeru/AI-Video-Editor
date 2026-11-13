"""
Test Suite: Phase 1 - Voice Profile Extraction & Anchoring.
Verifies reference extraction from sample_audio.mp4 and acoustic profiling.
"""

import sys
from pathlib import Path

# Add project root to path
ROOT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT_DIR))

import config
from core.autogen.voice_profile import (
    extract_reference_audio,
    analyze_wav_profile,
    get_active_voice_profile,
    SPEAKER_REF_WAV,
    SPEAKER_PROFILE_JSON
)


def run_test():
    print("=" * 60)
    print("PHASE 1 TEST: Voice Profile Extraction & Acoustic Analysis")
    print("=" * 60)

    # 1. Locate source audio
    source_media = config.INPUT_AUDIO_DIR / "sample_audio.mp4"
    print(f"Step 1: Locating source audio at {source_media}...")
    assert source_media.exists(), f"Source media {source_media} not found!"
    print(f"  [PASS] Found source media: {source_media.name} ({source_media.stat().st_size / 1024 / 1024:.2f} MB)")

    # 2. Extract reference clip
    print("\nStep 2: Extracting 30-second normalized mono reference WAV...")
    ref_wav = extract_reference_audio(source_media, start_sec=5.0, duration_sec=30.0)
    assert ref_wav.exists(), "Reference WAV was not created!"
    print(f"  [PASS] Created reference WAV at {ref_wav} ({ref_wav.stat().st_size / 1024:.1f} KB)")

    # 3. Analyze acoustic profile
    print("\nStep 3: Analyzing acoustic profile & computing metrics...")
    profile = analyze_wav_profile(ref_wav)
    assert profile is not None, "Profile analysis returned None!"
    print(f"  [PASS] Duration: {profile.duration_sec}s")
    print(f"  [PASS] Sample Rate: {profile.sample_rate} Hz (Mono)")
    print(f"  [PASS] RMS Energy: {profile.rms_energy}")
    print(f"  [PASS] Peak Amplitude: {profile.peak_amplitude}")

    # 4. Verify saved profile JSON
    print("\nStep 4: Verifying profile JSON persistence...")
    assert SPEAKER_PROFILE_JSON.exists(), "profile.json was not created!"
    loaded = get_active_voice_profile()
    assert loaded is not None, "Failed to load active voice profile!"
    assert loaded.sample_rate == profile.sample_rate
    print(f"  [PASS] Successfully persisted & verified profile at {SPEAKER_PROFILE_JSON.name}")

    print("\n" + "=" * 60)
    print("ALL PHASE 1 TESTS PASSED SUCCESSFULLY!")
    print("=" * 60)


if __name__ == "__main__":
    run_test()

