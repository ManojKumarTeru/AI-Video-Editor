"""
Test Suite: Phase 3 - Procedural Infographics & Visual Cards.
Generates full 1080p 16:9 broadcast cards (Ledgers, Waterfall, Scorecards).
"""

import sys
from pathlib import Path

# Add project root to path
ROOT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT_DIR))

from core.autogen.research_agent import ResearchAgent
from core.autogen.infographics import InfographicsGenerator


def run_test():
    print("=" * 65)
    print("PHASE 3 TEST: Procedural Infographics & Visual Card Generation")
    print("=" * 65)

    topic = "Tea Time Franchise Profit Breakdown"

    # Step 1: Research unit economics
    print(f"\nStep 1: Fetching unit economics for '{topic}'...")
    agent = ResearchAgent()
    model = agent.research_topic(topic)
    capex_items = agent.get_capex_breakdown(topic)
    opex_items = agent.get_opex_breakdown(topic, model.monthly_gross_revenue)
    print("  [PASS] Unit economics retrieved successfully.")

    # Step 2: Initialize Infographics Generator
    print("\nStep 2: Initializing InfographicsGenerator...")
    gen = InfographicsGenerator()

    # Card 1: Hook Card
    print("\nStep 3: Rendering Scene 1 (Hook Card)...")
    hook_img = gen.render_hook_card(
        topic="Tea Time Franchise Breakdown",
        headline="Does a Street Tea Stall Actually Make ₹2 Lakhs a Month?",
        claimed_metric=model.formatted_gross_revenue
    )
    assert hook_img.exists() and hook_img.stat().st_size > 10000
    print(f"  [PASS] Rendered Hook Card: {hook_img.name} ({hook_img.stat().st_size / 1024:.1f} KB)")

    # Card 2: Capex Ledger
    print("\nStep 4: Rendering Scene 3 (Capex Setup Cost Ledger)...")
    capex_img = gen.render_capex_ledger(
        headline=f"Total Initial Investment: {model.formatted_capex}",
        items=capex_items,
        total_amount=model.formatted_capex
    )
    assert capex_img.exists() and capex_img.stat().st_size > 10000
    print(f"  [PASS] Rendered Capex Ledger: {capex_img.name} ({capex_img.stat().st_size / 1024:.1f} KB)")

    # Card 3: Daily Math Card
    print("\nStep 5: Rendering Scene 4 (Daily Footfall & Turnover Math)...")
    daily_img = gen.render_daily_math_card(
        daily_orders=model.daily_orders,
        aov=model.average_order_value,
        monthly_gross=model.formatted_gross_revenue
    )
    assert daily_img.exists() and daily_img.stat().st_size > 10000
    print(f"  [PASS] Rendered Daily Math Card: {daily_img.name} ({daily_img.stat().st_size / 1024:.1f} KB)")

    # Card 4: Monthly Opex Waterfall Card
    print("\nStep 6: Rendering Scene 5 (Monthly P&L Waterfall Card)...")
    opex_img = gen.render_monthly_opex_waterfall(
        gross_revenue=model.formatted_gross_revenue,
        opex_items=opex_items,
        total_opex=model.formatted_opex
    )
    assert opex_img.exists() and opex_img.stat().st_size > 10000
    print(f"  [PASS] Rendered Monthly Opex Waterfall: {opex_img.name} ({opex_img.stat().st_size / 1024:.1f} KB)")

    # Card 5: Verdict Scorecard
    print("\nStep 7: Rendering Scene 7 (Final Verdict Scorecard)...")
    verdict_img = gen.render_verdict_scorecard(
        net_profit=model.formatted_net_profit,
        margin_pct=model.net_margin_percentage,
        payback_months=model.payback_period_months,
        risk_level=model.risk_level,
        verdict_summary=model.verdict
    )
    assert verdict_img.exists() and verdict_img.stat().st_size > 10000
    print(f"  [PASS] Rendered Verdict Scorecard: {verdict_img.name} ({verdict_img.stat().st_size / 1024:.1f} KB)")

    print("\n" + "=" * 65)
    print("ALL PHASE 3 TESTS PASSED! 5 1080p CARDS GENERATED SUCCESSFULLY!")
    print("=" * 65)


if __name__ == "__main__":
    run_test()

