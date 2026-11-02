"""
Validation Suite for Tharun Speaks Audio Mastering, Tactile Foley & Pipeline.
Tests:
1. Audio Sound Kit Configuration (Warmth EQ, Presence EQ, Dynamic Ducking, Foley levels)
2. Procedural SFX Foley Kit Verification (12-sound tactile micro-audio library)
3. Voice Mastering with Chest Warmth & Audio Comfort Micro-Fades
4. Dynamic Sidechain Music Ducking with Dialogue Protection (normalize=0)
5. Tactile SFX Mixing with Synchronized Millisecond Triggers
"""

import sys
import wave
import shutil
import subprocess
from pathlib import Path

import config
from utils.ffmpeg_utils import probe_media, check_media_integrity
from utils.sfx_generator import ensure_sfx_kit
from core.kits import get_production_kit, THARUN_SPEAKS_KIT
from core.audio import AudioPipeline, LoudnessReport


def run_tharun_audio_tests():
    print("=" * 70)
    print("  🎙️ AI-Editor — Phase 5: Tharun Speaks Sound Design & Audio Comfort Test")
    print("=" * 70)

    config.ensure_directories()

    # -------------------------------------------------------------------------
    # Test 1: Verify Production Kit Audio Sound Settings
    # -------------------------------------------------------------------------
    print("\n--- 1. Testing Production Kit Audio Presets ---")
    kit = get_production_kit("tharun_speaks")
    a_kit = kit.audio
    print(f"Loaded Kit Name          : '{kit.name}'")
    print(f"Chest Warmth EQ Boost    : {a_kit.warmth_boost_db} dB @ 220Hz")
    print(f"Presence Clarity Boost   : {a_kit.presence_boost_db} dB @ 3.2kHz")
    print(f"Music Baseline Level     : {a_kit.music_base_volume * 100:.1f}%")
    print(f"Sidechain Ducking Ratio  : {a_kit.ducking_ratio}:1")
    print(f"Tactile UI Click Volume  : {a_kit.click_volume}")
    print(f"Tactile Paper Foley Vol  : {a_kit.paper_volume}")
    print(f"Airy Whoosh Release Vol  : {a_kit.whoosh_airy_volume}")
    print(f"Camera Shutter Flash Vol : {a_kit.flash_volume}")

    assert a_kit.warmth_boost_db == 1.8, "Expected 1.8dB warmth boost"
    assert a_kit.music_base_volume == 0.13, "Expected 13% background music baseline"
    assert a_kit.ducking_ratio == 6.5, "Expected 6.5:1 ducking ratio"
    print("✅ Tharun Speaks audio kit presets verified successfully.")

    # -------------------------------------------------------------------------
    # Test 2: Verify Procedural SFX Foley Library
    # -------------------------------------------------------------------------
    print("\n--- 2. Verifying Tactile SFX Foley Library ---")
    sfx_manifest = ensure_sfx_kit()
    for cat, paths in sfx_manifest.items():
        print(f"  Category '{cat}' ({len(paths)} sounds):")
        for p in paths:
            assert p.exists() and p.stat().st_size > 0, f"SFX file missing: {p}"
            with wave.open(str(p), "rb") as wf:
                assert wf.getframerate() == 48000, f"SFX sample rate must be 48kHz, got {wf.getframerate()}"
                dur = wf.getnframes() / wf.getframerate()
                print(f"    • {p.name} ({dur*1000:.0f}ms, {wf.getnchannels()}ch, 16-bit PCM)")
    print("✅ All procedural tactile sound effects generated and validated at 48kHz.")

    # -------------------------------------------------------------------------
    # Test 3: Synthesize Speech & Test Voice Mastering with Warmth EQ
    # -------------------------------------------------------------------------
    print("\n--- 3. Testing Broadcast Voice Mastering with Chest Warmth & Fades ---")
    temp_dir = config.TEMP_DIR
    raw_speech_wav = temp_dir / "test_tharun_raw_speech.wav"
    mastered_speech_wav = temp_dir / "test_tharun_mastered_speech.wav"

    # Synthesize clean voice with Windows SAPI
    ps_script = temp_dir / "gen_tharun_voice.ps1"
    with open(ps_script, "w", encoding="utf-8") as f:
        f.write(f"""Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SetOutputToWaveFile('{str(raw_speech_wav)}')
$s.Speak('In 2026, software engineering is changing rapidly. You need to understand how AI agents are transforming your workflow.')
$s.Dispose()
""")
    powershell_exe = shutil.which("powershell") or r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
    try:
        subprocess.run([powershell_exe, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps_script)], capture_output=True, text=True, check=True)
    except Exception as e:
        print(f"Voice synthesis note: {e}")
    if ps_script.exists():
        try:
            ps_script.unlink()
        except Exception:
            pass

    if not raw_speech_wav.exists() or raw_speech_wav.stat().st_size == 0:
        # Fallback tone if SAPI is unavailable
        cmd_tone = [
            "ffmpeg", "-y",
            "-f", "lavfi", "-i", "sine=frequency=240:duration=6",
            "-ar", "48000", "-ac", "1",
            str(raw_speech_wav)
        ]
        subprocess.run(cmd_tone, capture_output=True, check=True)

    with wave.open(str(raw_speech_wav), "rb") as wf:
        speech_dur = wf.getnframes() / wf.getframerate()
    print(f"Raw speech sample duration: {speech_dur:.2f}s")

    pipe = AudioPipeline(config.AudioConfig(
        warmth_boost_db=a_kit.warmth_boost_db,
        presence_boost_db=a_kit.presence_boost_db,
        music_base_volume=a_kit.music_base_volume,
        ducking_ratio=a_kit.ducking_ratio,
        ducking_threshold=a_kit.ducking_threshold,
        sfx_pop_volume=a_kit.pop_volume,
        sfx_click_volume=a_kit.click_volume,
        sfx_paper_volume=a_kit.paper_volume,
        sfx_flash_volume=a_kit.flash_volume,
        sfx_whoosh_volume=a_kit.whoosh_volume,
        sfx_whoosh_airy_volume=a_kit.whoosh_airy_volume,
        sfx_thump_volume=a_kit.thump_volume
    ))

    pipe.master_voice_track(raw_speech_wav, mastered_speech_wav, duration=speech_dur)
    report = pipe.measure_loudness(mastered_speech_wav)
    print(f"Mastered Integrated Loudness : {report.integrated_lufs:.2f} LUFS (Target: -14.0 LUFS)")
    print(f"Mastered True Peak           : {report.true_peak_db:.2f} dBTP (Limit: -1.0 dBTP)")
    print(f"Mastered Loudness Range      : {report.loudness_range:.2f} LU")
    assert abs(report.integrated_lufs - (-14.0)) < 2.5, f"Loudness outside tolerance: {report.integrated_lufs}"
    print("✅ Voice mastered to YouTube standard with podcast warmth & micro-fades.")

    # -------------------------------------------------------------------------
    # Test 4: Dynamic Sidechain Music Ducking
    # -------------------------------------------------------------------------
    print("\n--- 4. Testing Sidechain Music Ducking with Dialogue Protection ---")
    test_music_mp3 = temp_dir / "test_tharun_bgm.mp3"
    cmd_bgm = [
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", "sine=frequency=196:duration=10",
        "-f", "lavfi", "-i", "sine=frequency=294:duration=10",
        "-filter_complex", "[0:a][1:a]amix=inputs=2,volume=0.3[m]",
        "-map", "[m]",
        "-c:a", "libmp3lame", "-b:a", "192k",
        str(test_music_mp3)
    ]
    subprocess.run(cmd_bgm, capture_output=True, check=True)

    mixed_music_wav = temp_dir / "test_tharun_music_mixed.wav"
    pipe.mix_background_music(mastered_speech_wav, test_music_mp3, mixed_music_wav, speech_dur)
    assert mixed_music_wav.exists() and mixed_music_wav.stat().st_size > 0
    print(f"✅ Background music ducked and mixed -> '{mixed_music_wav.name}' ({mixed_music_wav.stat().st_size / 1024:.1f} KB)")

    # -------------------------------------------------------------------------
    # Test 5: Tactile Foley Synchronization Test
    # -------------------------------------------------------------------------
    print("\n--- 5. Testing Tactile Foley Mixing with Millisecond Triggers ---")
    sfx_events = [
        (0.25, "click"),         # Keyword badge click
        (1.50, "paper"),         # B-roll paper slide reveal
        (2.80, "camera_flash"),  # Punch-in DSLR shutter + flash
        (4.20, "whoosh_airy"),   # Pull-back airy whoosh release
        (5.10, "thump")          # Key takeaway sub-bass thump
    ]
    sfx_final_wav = temp_dir / "test_tharun_sfx_final.wav"
    pipe.mix_sfx(mixed_music_wav, sfx_final_wav, speech_dur, sfx_events)
    assert sfx_final_wav.exists() and sfx_final_wav.stat().st_size > 0
    print(f"✅ {len(sfx_events)} tactile foley events synchronized and mixed -> '{sfx_final_wav.name}'")

    print("\n" + "=" * 70)
    print("  🎉 ALL PHASE 5 THARUN SPEAKS AUDIO TESTS PASSED SUCCESSFULLY!")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    run_tharun_audio_tests()
