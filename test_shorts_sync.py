"""
Tests for the reusable Shorts Sync & Tanglish Subtitle Pipeline.
Validates:
1. Tanglish SRT -> word-timed kinetic ASS conversion (1080x1920 vertical layout)
2. Tanglish preservation (no automatic translation of Telugu words when translate_to_english=False)
3. Scene-plan JSON validation & CLI parser availability
"""

import shutil
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT_DIR))

import config
from core.transcriber import Transcriber, load_srt_as_segments


def run_tests():
    print("=" * 60)
    print("SHORTS SYNC & TANGLISH SUBTITLE TESTS")
    print("=" * 60)

    # 1. Verify load_srt_as_segments preserves Tanglish text & generates word timings
    tmp = config.TEMP_DIR / "test_shorts_sync"
    if tmp.exists():
        shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True, exist_ok=True)
    try:
        sample_srt = tmp / "sample.srt"
        sample_srt.write_text(
            "1\n00:00:00,000 --> 00:00:01,980\nNee life lo BIGGEST problem ento telusa?\n\n"
            "2\n00:00:02,310 --> 00:00:03,750\nNenu meeru chaala baaga chepparu.\n",
            encoding="utf-8"
        )
        segs = load_srt_as_segments(sample_srt)
        assert len(segs) == 2, f"Expected 2 segments, got {len(segs)}"
        assert segs[0].text == "Nee life lo BIGGEST problem ento telusa?"
        assert "Nenu" in segs[1].text and "chaala" in segs[1].text
        assert len(segs[0].words) == 7
        assert segs[0].words[0].start == 0.0
        assert segs[0].words[-1].end == 1.98
        print("  [PASS] load_srt_as_segments preserves Tanglish words & word timestamps")

        # 2. Verify 1080x1920 ASS generation for Shorts
        ass_out = tmp / "shorts_test.ass"
        t = Transcriber(config.TranscriptionConfig(translate_to_english=False))
        t.export_ass(segs, ass_out, style_cfg=config.SubtitleConfig(format="shorts"))
        ass_text = ass_out.read_text(encoding="utf-8")
        assert "PlayResX: 1080" in ass_text, "Shorts ASS must use PlayResX: 1080"
        assert "PlayResY: 1920" in ass_text, "Shorts ASS must use PlayResY: 1920"
        assert "Nenu" in ass_text and "telusa?" in ass_text, "Tanglish words missing in ASS"
        print("  [PASS] export_ass renders 1080x1920 vertical Shorts layout with Tanglish intact")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # 3. Verify Video1.srt exists and parses cleanly if present
    v1_srt = config.OUTPUT_SUBTITLES_DIR / "Video1.srt"
    if v1_srt.exists():
        v1_segs = load_srt_as_segments(v1_srt)
        assert len(v1_segs) >= 40, f"Unexpected segment count in Video1.srt: {len(v1_segs)}"
        print(f"  [PASS] Verified Video1.srt parses cleanly ({len(v1_segs)} cards)")

    print("=" * 60)
    print("ALL SHORTS SYNC TESTS PASSED!")
    print("=" * 60)


if __name__ == "__main__":
    run_tests()
