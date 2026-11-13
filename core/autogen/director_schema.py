"""
Director Schema: Structured Scene Graph & Data Models for Long-Form Videos.
Defines all scene types, visual directives, financial tables, and audio cues.
"""

from dataclasses import dataclass, field, asdict
from typing import List, Optional, Dict, Any
from enum import Enum


class SceneType(str, Enum):
    HOOK = "HOOK"                                  # 0:00-0:30: Shocking contrast & provocative question
    BRAND_STORY = "BRAND_STORY"                    # 0:30-1:30: Company background & store formats
    CAPEX_LEDGER = "CAPEX_LEDGER"                  # 1:30-3:00: Setup capital cost itemized ledger
    DAILY_MATH = "DAILY_MATH"                      # 3:00-4:45: Customer footfall & daily revenue math
    MONTHLY_OPEX_WATERFALL = "MONTHLY_OPEX"        # 4:45-6:15: Waterfall deduction of raw material, rent, labor
    HIDDEN_TRAPS = "HIDDEN_TRAPS"                  # 6:15-7:15: Wastage, royalties, local competition risks
    VERDICT_SCORECARD = "VERDICT_SCORECARD"        # 7:15-End: Real in-hand profit & payback period verdict


@dataclass
class FinancialItem:
    label: str
    amount: float
    formatted_amount: str
    category: str = "expense"                      # "expense", "revenue", "capex", "profit"
    highlight: bool = False
    is_deduction: bool = True


@dataclass
class ExplainerScene:
    scene_id: int
    scene_type: SceneType
    chapter_title: str
    headline: str
    voiceover_tanglish: str                        # Conversational Telugu + English narration
    sfx_cue: str = "whoosh"                        # "whoosh", "pop", "cash_register", "paper_flip", "thump"
    broll_query: Optional[str] = None
    items: List[FinancialItem] = field(default_factory=list)
    metric_label: Optional[str] = None
    metric_value: Optional[str] = None
    subtext: Optional[str] = None
    duration_est_sec: float = 45.0


@dataclass
class FinancialModelSummary:
    topic: str
    total_capex: float
    formatted_capex: str
    daily_orders: int
    average_order_value: float
    monthly_gross_revenue: float
    formatted_gross_revenue: str
    cogs_percentage: float                         # Cost of goods sold (raw material %)
    monthly_opex: float
    formatted_opex: str
    monthly_net_profit: float
    formatted_net_profit: str
    net_margin_percentage: float
    payback_period_months: float
    risk_level: str                                # "Low", "Moderate", "High", "Very High"
    verdict: str


@dataclass
class DirectorScript:
    topic: str
    language: str                                  # "tanglish"
    target_duration_sec: float
    financial_model: FinancialModelSummary
    scenes: List[ExplainerScene]

    def to_dict(self) -> Dict[str, Any]:
        """Convert script to clean JSON-serializable dictionary."""
        data = asdict(self)
        # Ensure enum values are serialized as plain strings
        for sc in data.get("scenes", []):
            if isinstance(sc.get("scene_type"), SceneType):
                sc["scene_type"] = sc["scene_type"].value
        return data

