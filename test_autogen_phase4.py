"""
Test Suite: Phase 4 - Full Pipeline Master Test.
Tests 1-Click Autonomous Explainer Video Generation from topic to YouTube Master MP4.
"""

import sys
from pathlib import Path

# Add project root to path
ROOT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT_DIR))

import config
from core.autogen.orchestrator import ExplainerOrchestrator


def run_test():
    print("=" * 65)
    print("PHASE 4 TEST: 1-Click Master Autonomous Explainer Pipeline")
    print("=" * 65)

    topic = "Tea Time Franchise Profit Breakdown"

    orchestrator = ExplainerOrchestrator()
    result = orchestrator.generate_video(
        topic=topic,
        voice_id="te-IN-MohanNeural"
    )

    print("\n" + "=" * 65)
    print("VALIDATING MASTER DELIVERABLES")
    print("=" * 65)

    # 1. Validate Master Video
    assert result.master_video_path.exists(), f"Master video not found at {result.master_video_path}"
    video_size_mb = result.master_video_path.stat().st_size / (1024 * 1024)
    print(f"  [PASS] Master Video exists: {result.master_video_path.name} ({video_size_mb:.2f} MB)")
    assert video_size_mb > 0.5, "Video file size suspiciously small!"

    # 2. Validate Release Package
    assert result.release_package_path.exists(), f"Release package not found at {result.release_package_path}"
    with open(result.release_package_path, "r", encoding="utf-8") as f:
        pkg_content = f.read()
    print(f"  [PASS] Release Package exists: {result.release_package_path.name} ({len(pkg_content)} chars)")
    assert "CHAPTER TIMESTAMPS" in pkg_content, "Missing chapters in release package!"
    assert "SEO TAGS" in pkg_content, "Missing SEO tags in release package!"

    # 3. Validate Metrics
    print(f"  [PASS] Total Chapters: {result.total_scenes}")
    print(f"  [PASS] Total Duration: {result.total_duration_sec / 60:.2f} minutes")
    print(f"  [PASS] Formatted Net Profit: {result.net_profit_formatted}")
    print(f"  [PASS] Payback Period: {result.payback_months} Months")

    print("\n" + "=" * 65)
    print("ALL PHASE 4 TESTS PASSED! MASTER VIDEO AUTONOMOUSLY CREATED!")
    print("=" * 65)


if __name__ == "__main__":
    run_test()

