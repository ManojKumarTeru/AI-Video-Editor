"""
Conversational Tanglish Scriptwriter for Long-Form Explainer Videos.
Transforms verified unit economics into high-retention 7-chapter scripts
matching @NiharExplains' natural storytelling, pacing, and visual directives.
"""

from typing import Optional, Dict, Any, List
from core.autogen.director_schema import (
    SceneType,
    ExplainerScene,
    DirectorScript,
    FinancialModelSummary
)
from core.autogen.research_agent import ResearchAgent


class ScriptWriter:
    """
    Produces complete, structured 7-chapter DirectorScript objects in Tanglish.
    """

    def __init__(self, researcher: Optional[ResearchAgent] = None):
        self.researcher = researcher or ResearchAgent()

    def generate_script(
        self,
        topic: str,
        target_duration_sec: float = 480.0,
        user_overrides: Optional[Dict[str, Any]] = None,
        sample_mode: bool = False
    ) -> DirectorScript:
        """
        Generates a complete long-form DirectorScript with verified financial numbers.
        If sample_mode is True, generates a focused 25-30 second 2-scene teaser video.
        """
        # Step 1: Compute verified financial model
        model = self.researcher.research_topic(topic, user_overrides=user_overrides)
        capex_items = self.researcher.get_capex_breakdown(topic)
        opex_items = self.researcher.get_opex_breakdown(topic, model.monthly_gross_revenue)

        # Step 2: Build Chapters
        scenes: List[ExplainerScene] = []

        if sample_mode:
            # 25-30 Second Sample Teaser (2 Scenes)
            scenes.append(ExplainerScene(
                scene_id=1,
                scene_type=SceneType.HOOK,
                chapter_title="The Viral Claim vs Ground Reality",
                headline=f"{topic}: Real In-Hand Profit?",
                voiceover_tanglish=(
                    f"Social media lo {topic} petti nelaki rendu lakshalu direct profit cheyochani viral avthundi. "
                    f"Kani ground reality lo shop rent, staff, and raw materials cut ayyaka mee pocket loki actual ga entha miguluthundi?"
                ),
                sfx_cue="whoosh",
                metric_label="Viral Claimed Turnover",
                metric_value=model.formatted_gross_revenue,
                duration_est_sec=12.0
            ))

            scenes.append(ExplainerScene(
                scene_id=2,
                scene_type=SceneType.VERDICT_SCORECARD,
                chapter_title="Final Real Profit Verdict",
                headline=f"Net In-Hand Monthly Profit: {model.formatted_net_profit}",
                voiceover_tanglish=(
                    f"Real calculations chusthe: Initial setup investment {model.formatted_capex}, and monthly billing {model.formatted_gross_revenue}. "
                    f"Dheenlo nunchi opex {model.formatted_opex} cut ayyaka, mee real in-hand net cash exactly {model.formatted_net_profit} matrame! "
                    f"Investment recover avvadaniki {model.payback_period_months} months paduthundi!"
                ),
                sfx_cue="cash_register",
                metric_label="Net In-Hand Cash",
                metric_value=model.formatted_net_profit,
                subtext=f"Payback: ~{model.payback_period_months} Mo | Margin: {model.net_margin_percentage}%",
                duration_est_sec=16.0
            ))

            return DirectorScript(
                topic=topic,
                language="tanglish",
                target_duration_sec=sum(sc.duration_est_sec for sc in scenes),
                financial_model=model,
                scenes=scenes
            )

        # Chapter 1: The Hook & Reality Check (0:00 - 0:35)
        scenes.append(ExplainerScene(
            scene_id=1,
            scene_type=SceneType.HOOK,
            chapter_title="The Viral Dream vs Reality",
            headline=f"{topic}: Real In-Hand Profit?",
            voiceover_tanglish=(
                f"Ippudu ekkada chusina, prathi main road corner lo {topic} chala fast ga open avthunnai. "
                f"Social media lo chala mandi anukuntaru, ilanti business pettadam valla nelaki 2 nunchi 3 lakhs direct profit vasthundani. "
                f"Kani ground reality lo, oka shop rent, staff salaries, and raw materials cut ayyaka mee pocket loki actual ga entha cash miguluthundi? "
                f"Ee video lo real calculations, itemized expenses, and final profit math ni step-by-step ga breakdown chesi chuddam."
            ),
            sfx_cue="whoosh",
            broll_query="indian retail street storefront customer rush",
            metric_label="Claimed Monthly Turnaround",
            metric_value=model.formatted_gross_revenue,
            duration_est_sec=35.0
        ))

        # Chapter 2: Brand Context & Store Formats (0:35 - 1:35)
        scenes.append(ExplainerScene(
            scene_id=2,
            scene_type=SceneType.BRAND_STORY,
            chapter_title="The Business Model & Location Dynamics",
            headline="Format: High Footfall Kiosk vs High Street",
            voiceover_tanglish=(
                f"First of all, ee business model motham oka single key factor meeda depend ayyi untundi — ade customer footfall and volume. "
                f"Ikkada margin per cup or per order chala thakkuva untundi, kabatti high turnover unte tappa survive avvaleru. "
                f"Chala mandi chesthuna biggest mistake entante, thakkuva rent undani interior streets lo shop theesukuntaru. "
                f"Kani high footfall areas like metro stations, bus stops, colleges, or IT tech parks daggara pedithe ne sales generate avthayi."
            ),
            sfx_cue="pop",
            broll_query="busy metro station footfall retail crowd",
            subtext="Survival Rule: High Volume > High Margin",
            duration_est_sec=60.0
        ))

        # Chapter 3: Capex: Setup Capital Cost Ledger (1:35 - 3:00)
        scenes.append(ExplainerScene(
            scene_id=3,
            scene_type=SceneType.CAPEX_LEDGER,
            chapter_title="Initial Setup Capital (Capex)",
            headline=f"Total Initial Investment: {model.formatted_capex}",
            voiceover_tanglish=(
                f"Ippudu shop open cheyadaniki one-time initial investment entha avthundo item by item chuddam. "
                f"First, brand franchise license and setup agreement ki almost {capex_items[0].formatted_amount} pay cheyali. "
                f"Next, heavy commercial kitchen machinery and freezers ki around {capex_items[1].formatted_amount} avthundi. "
                f"Daanitho paatu shop interior branding, neon sign boards, and counters ki maro {capex_items[2].formatted_amount}. "
                f"Initial raw material stock and refundable security deposit tho kalipi, mee total setup capex exactly {model.formatted_capex} touch avthundi."
            ),
            sfx_cue="cash_register",
            items=capex_items,
            metric_label="Total Initial Capex",
            metric_value=model.formatted_capex,
            duration_est_sec=85.0
        ))

        # Chapter 4: Daily Sales Math & Footfall (3:00 - 4:40)
        scenes.append(ExplainerScene(
            scene_id=4,
            scene_type=SceneType.DAILY_MATH,
            chapter_title="Daily Footfall & Gross Revenue Math",
            headline=f"{model.daily_orders} Orders/Day × ₹{int(model.average_order_value)} Average Ticket",
            voiceover_tanglish=(
                f"Sare, shop start chesam. Ippudu daily collection math chuddam. "
                f"Oka standard decent location lo roju ki average ga {model.daily_orders} orders consider cheddam. "
                f"Morning peak rush lo 120 orders, afternoon lean time lo 60, and evening busy hours lo 170 orders reach avvochu. "
                f"Average ticket size ₹{int(model.average_order_value)} anukunte, daily gross revenue almost ₹{int(model.daily_orders * model.average_order_value)} vasthundi. "
                f"Dheenini 30 days tho multiply chesthe, mee total monthly gross billing {model.formatted_gross_revenue} avthundi. "
                f"Chala mandi ee number chusi impress avtharu, kani idi profit kaadu, strictly gross revenue matrame!"
            ),
            sfx_cue="pop",
            metric_label="Monthly Gross Turnover",
            metric_value=model.formatted_gross_revenue,
            subtext=f"Daily Billing: ₹{int(model.daily_orders * model.average_order_value)} / day",
            duration_est_sec=100.0
        ))

        # Chapter 5: Monthly P&L Waterfall Deductions (4:40 - 6:15)
        scenes.append(ExplainerScene(
            scene_id=5,
            scene_type=SceneType.MONTHLY_OPEX_WATERFALL,
            chapter_title="Monthly P&L: Step-by-Step Deductions",
            headline=f"Total Monthly Operating Costs: {model.formatted_opex}",
            voiceover_tanglish=(
                f"Ippudu asalu katha start avthundi — monthly operating expenses deductions. "
                f"Mana total gross revenue {model.formatted_gross_revenue} nunchi: "
                f"First and biggest cut, raw materials and packaging almost {int(model.cogs_percentage)} percent, ante {opex_items[0].formatted_amount} straight ga deduct avthundi. "
                f"Daanitho paatu, high traffic shop rent {opex_items[1].formatted_amount}. "
                f"Two working staff salaries {opex_items[2].formatted_amount}. "
                f"Commercial electricity and gas bills {opex_items[3].formatted_amount}, plus daily maintenance and wastage {opex_items[4].formatted_amount}. "
                f"Mothangaa mee monthly fixed and variable opex kalipi {model.formatted_opex} out of pocket velthundi."
            ),
            sfx_cue="paper_flip",
            items=opex_items,
            metric_label="Monthly Fixed & Variable Opex",
            metric_value=model.formatted_opex,
            duration_est_sec=95.0
        ))

        # Chapter 6: Hidden Traps, Wastage & Market Risks (6:15 - 7:15)
        scenes.append(ExplainerScene(
            scene_id=6,
            scene_type=SceneType.HIDDEN_TRAPS,
            chapter_title="The Hidden Traps & Ground Realities",
            headline=f"Risk Level: {model.risk_level}",
            voiceover_tanglish=(
                f"Kaani franchise brochures lo cheppani konni ground reality challenges unnai. "
                f"First, milk and raw materials price sudden ga hike ayina, meeru cup price ni ventane raise cheyaleru. "
                f"Second, rainy days or festival holidays appudu footfall 40 percent varaku drop avthundi, kani rent and staff salary fixed ga pay cheyali. "
                f"Third, mee shop hit ayyaka, adhe street lo competitors and other tea outlets open ayye high risk undi."
            ),
            sfx_cue="thump",
            broll_query="competitor shops street business challenge",
            metric_label="Primary Risk Factor",
            metric_value=f"{model.risk_level} Risk",
            duration_est_sec=60.0
        ))

        # Chapter 7: The Final Verdict & Scorecard (7:15 - End)
        scenes.append(ExplainerScene(
            scene_id=7,
            scene_type=SceneType.VERDICT_SCORECARD,
            chapter_title="Final Scorecard & Payback Verdict",
            headline=f"Net In-Hand Monthly Profit: {model.formatted_net_profit}",
            voiceover_tanglish=(
                f"Finally, total gross turnover {model.formatted_gross_revenue} nunchi {model.formatted_opex} opex deduct cheyaga, "
                f"mee pocket loki vachhe real net in-hand monthly profit roughly {model.formatted_net_profit}. "
                f"Ante net profit margin exactly {model.net_margin_percentage} percent untundi. "
                f"Ee rate lo meeru pettina {model.formatted_capex} total investment recover avvadaniki approximately {model.payback_period_months} months payback period paduthundi. "
                f"So final verdict entante: Meeru full-time shop lo undi manage chesi, 300 plus daily orders maintain cheyagalgithe ne idi profitable business. "
                f"Ilanti in depth transparent business breakdowns kosam channel ni subscribe chesukovadam marchipokandi!"
            ),
            sfx_cue="cash_register",
            metric_label="Net Monthly In-Hand Cash",
            metric_value=model.formatted_net_profit,
            subtext=f"Payback Period: ~{model.payback_period_months} Months | Net Margin: {model.net_margin_percentage}%",
            duration_est_sec=65.0
        ))

        return DirectorScript(
            topic=topic,
            language="tanglish",
            target_duration_sec=sum(sc.duration_est_sec for sc in scenes),
            financial_model=model,
            scenes=scenes
        )

