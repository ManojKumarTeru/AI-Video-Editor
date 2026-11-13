"""
Test Suite: Phase 2 - Autonomous Business Researcher & Tanglish Scriptwriter.
Validates mathematical consistency of unit economics and 7-chapter scene graph.
"""

import sys
import json
from pathlib import Path

# Add project root to path
ROOT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT_DIR))

from core.autogen.director_schema import SceneType
from core.autogen.research_agent import ResearchAgent
from core.autogen.scriptwriter import ScriptWriter


def run_test():
    print("=" * 65)
    print("PHASE 2 TEST: Autonomous Business Research & Tanglish Scriptwriter")
    print("=" * 65)

    topic = "Tea Time Franchise Profit Breakdown"

    # Step 1: Test Research Agent
    print(f"\nStep 1: Running ResearchAgent for topic '{topic}'...")
    agent = ResearchAgent()
    model = agent.research_topic(topic)

    print(f"  [PASS] Total Capex: {model.formatted_capex} ({model.total_capex:,.2f})")
    print(f"  [PASS] Monthly Gross Revenue: {model.formatted_gross_revenue} ({model.monthly_gross_revenue:,.2f})")
    print(f"  [PASS] Monthly Opex: {model.formatted_opex} ({model.monthly_opex:,.2f})")
    print(f"  [PASS] Monthly Net Profit: {model.formatted_net_profit} ({model.monthly_net_profit:,.2f})")
    print(f"  [PASS] Net Margin: {model.net_margin_percentage}%")
    print(f"  [PASS] Payback Period: {model.payback_period_months} Months")

    # Step 2: Validate Mathematical Invariants
    print("\nStep 2: Validating Mathematical Invariants...")
    capex_items = agent.get_capex_breakdown(topic)
    sum_capex = sum(item.amount for item in capex_items)
    assert abs(sum_capex - model.total_capex) < 0.01, f"Capex mismatch: {sum_capex} vs {model.total_capex}"
    print("  [PASS] Capex items sum matches total_capex exactly.")

    opex_items = agent.get_opex_breakdown(topic, model.monthly_gross_revenue)
    sum_opex = sum(item.amount for item in opex_items)
    assert abs(sum_opex - model.monthly_opex) < 0.01, f"Opex mismatch: {sum_opex} vs {model.monthly_opex}"
    print("  [PASS] Opex items sum matches monthly_opex exactly.")

    expected_profit = model.monthly_gross_revenue - model.monthly_opex
    assert abs(expected_profit - model.monthly_net_profit) < 0.01, "Net profit calculation mismatch!"
    print("  [PASS] Net Profit = Gross Revenue - Opex invariant holds.")

    expected_payback = model.total_capex / model.monthly_net_profit
    assert abs(expected_payback - model.payback_period_months) < 0.1, "Payback period mismatch!"
    print("  [PASS] Payback period formula verified.")

    # Step 3: Test Scriptwriter
    print("\nStep 3: Generating 7-Chapter Long-Form Script via ScriptWriter...")
    writer = ScriptWriter(researcher=agent)
    script = writer.generate_script(topic)

    assert len(script.scenes) == 7, f"Expected 7 scenes, got {len(script.scenes)}"
    print(f"  [PASS] Successfully generated all {len(script.scenes)} scenes.")
    print(f"  [PASS] Estimated Total Video Duration: {script.target_duration_sec / 60:.1f} minutes")

    # Verify each chapter type
    expected_types = [
        SceneType.HOOK,
        SceneType.BRAND_STORY,
        SceneType.CAPEX_LEDGER,
        SceneType.DAILY_MATH,
        SceneType.MONTHLY_OPEX_WATERFALL,
        SceneType.HIDDEN_TRAPS,
        SceneType.VERDICT_SCORECARD
    ]

    for idx, (sc, exp_type) in enumerate(zip(script.scenes, expected_types)):
        assert sc.scene_type == exp_type, f"Scene {idx+1} expected {exp_type}, got {sc.scene_type}"
        assert len(sc.voiceover_tanglish) > 50, f"Scene {idx+1} voiceover text is too short!"
        assert sc.sfx_cue in ["whoosh", "pop", "cash_register", "paper_flip", "thump"], f"Invalid SFX cue: {sc.sfx_cue}"
        print(f"  [PASS] Chapter {sc.scene_id} [{sc.scene_type.value}]: '{sc.chapter_title}' (SFX: {sc.sfx_cue})")

    # Step 4: Verify JSON Serialization
    print("\nStep 4: Verifying JSON serialization...")
    script_dict = script.to_dict()
    json_str = json.dumps(script_dict, indent=2)
    assert len(json_str) > 1000, "JSON payload unexpectedly small!"
    print(f"  [PASS] Script cleanly serializes to valid JSON ({len(json_str)} bytes).")

    print("\n" + "=" * 65)
    print("ALL PHASE 2 TESTS PASSED SUCCESSFULLY!")
    print("=" * 65)


if __name__ == "__main__":
    run_test()

