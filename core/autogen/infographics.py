"""
Procedural Infographics & Visual Motion Card Generator for AI-Editor.
Generates 1080p 16:9 broadcast cards (Ledgers, Waterfall Deductions, Metrics, Verdict Scorecards)
in the visual aesthetic of @NiharExplains using Pillow and Windows TrueType fonts.
"""

import os
from pathlib import Path
from typing import List, Optional, Tuple, Dict, Any

from PIL import Image, ImageDraw, ImageFont

import config
from core.autogen.director_schema import FinancialItem

# Visual theme constants
CANVAS_WIDTH = 1920
CANVAS_HEIGHT = 1080

COLOR_BG_DARK = (13, 17, 23)           # Deep obsidian slate
COLOR_BG_CARD = (22, 27, 34)           # Card surface background
COLOR_BORDER = (48, 54, 61)            # Card border outline
COLOR_TEXT_WHITE = (240, 246, 252)     # Primary high-contrast text
COLOR_TEXT_MUTED = (139, 148, 158)     # Secondary subtext
COLOR_ACCENT_GOLD = (255, 193, 7)      # Electric amber / gold accent
COLOR_ACCENT_GREEN = (16, 185, 129)    # Profit emerald green
COLOR_ACCENT_RED = (239, 68, 68)       # Expense deduction red
COLOR_ACCENT_CYAN = (6, 182, 212)      # Turnover cyan


def get_font(size: int, bold: bool = False, mono: bool = False) -> ImageFont.FreeTypeFont:
    """Loads scalable TrueType font from Windows system fonts."""
    if mono:
        candidates = ["consola.ttf", "consolab.ttf", "cour.ttf"]
    elif bold:
        candidates = ["segoeuib.ttf", "arialbd.ttf", "calibrib.ttf"]
    else:
        candidates = ["segoeui.ttf", "arial.ttf", "calibri.ttf"]

    for fname in candidates:
        try:
            return ImageFont.truetype(fname, size)
        except Exception:
            p = Path("C:/Windows/Fonts") / fname
            if p.exists():
                return ImageFont.truetype(str(p), size)

    return ImageFont.load_default()


def draw_rounded_rect(
    draw: ImageDraw.ImageDraw,
    xy: Tuple[int, int, int, int],
    radius: int = 16,
    fill: Optional[Tuple[int, int, int]] = None,
    outline: Optional[Tuple[int, int, int]] = None,
    width: int = 1
):
    """Draws a smooth rounded rectangle."""
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle([x1, y1, x2, y2], radius=radius, fill=fill, outline=outline, width=width)


class InfographicsGenerator:
    """
    Renders high-retention 1080p visual cards matching Nihar Explains' exact graphic style.
    """

    def __init__(self, output_dir: Optional[Path] = None):
        self.output_dir = output_dir or (config.WORKSPACE_DIR / "temp" / "cards")
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def render_hook_card(
        self,
        topic: str,
        headline: str,
        claimed_metric: str,
        subtext: str = "REAL GROUND REALITY BREAKDOWN"
    ) -> Path:
        """Renders Chapter 1 Hook Card with bold contrast."""
        img = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), COLOR_BG_DARK)
        draw = ImageDraw.Draw(img)

        # Header Badge
        draw_rounded_rect(draw, (80, 70, 420, 125), radius=28, fill=(35, 45, 60), outline=COLOR_ACCENT_GOLD, width=2)
        draw.text((105, 83), "⚡ BUSINESS BREAKDOWN", fill=COLOR_ACCENT_GOLD, font=get_font(24, bold=True))

        # Main Headline
        draw.text((80, 160), topic, fill=COLOR_TEXT_WHITE, font=get_font(68, bold=True))
        draw.text((80, 255), headline, fill=COLOR_TEXT_MUTED, font=get_font(38))

        # Center Hero Metric Card
        card_xy = (80, 360, CANVAS_WIDTH - 80, 840)
        draw_rounded_rect(draw, card_xy, radius=24, fill=COLOR_BG_CARD, outline=COLOR_BORDER, width=2)

        draw.text((130, 420), "VIRAL SOCIAL MEDIA CLAIM:", fill=COLOR_TEXT_MUTED, font=get_font(30, bold=True))
        draw.text((130, 480), f"{claimed_metric} / Month Profit?", fill=COLOR_ACCENT_GOLD, font=get_font(92, bold=True))

        draw.line([(130, 620), (CANVAS_WIDTH - 130, 620)], fill=COLOR_BORDER, width=2)

        draw.text((130, 660), "VS ACTUAL IN-HAND NET CASH:", fill=COLOR_TEXT_MUTED, font=get_font(30, bold=True))
        draw.text((130, 715), "Calculating Real Unit Economics...", fill=COLOR_ACCENT_GREEN, font=get_font(52, bold=True))

        # Footer Subtext
        draw.text((80, 960), f"• {subtext} •", fill=COLOR_TEXT_MUTED, font=get_font(26, mono=True))

        out_path = self.output_dir / "scene1_hook.png"
        img.save(out_path, "PNG")
        return out_path

    def render_capex_ledger(
        self,
        headline: str,
        items: List[FinancialItem],
        total_amount: str
    ) -> Path:
        """Renders Chapter 3 Setup Cost Itemized Ledger."""
        img = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), COLOR_BG_DARK)
        draw = ImageDraw.Draw(img)

        # Header Badge
        draw_rounded_rect(draw, (80, 60, 380, 115), radius=28, fill=(35, 45, 60), outline=COLOR_ACCENT_GOLD, width=2)
        draw.text((105, 73), "📋 CAPEX SETUP COSTS", fill=COLOR_ACCENT_GOLD, font=get_font(22, bold=True))

        # Title
        draw.text((80, 140), "One-Time Initial Setup Capital", fill=COLOR_TEXT_WHITE, font=get_font(58, bold=True))
        draw.text((80, 220), "Every expense needed before opening shop doors:", fill=COLOR_TEXT_MUTED, font=get_font(28))

        # Ledger Container
        card_x1, card_y1 = 80, 280
        card_x2, card_y2 = CANVAS_WIDTH - 80, 860
        draw_rounded_rect(draw, (card_x1, card_y1, card_x2, card_y2), radius=20, fill=COLOR_BG_CARD, outline=COLOR_BORDER, width=2)

        # Render rows
        row_y = card_y1 + 35
        for idx, item in enumerate(items[:6]):
            # Row alternating subtle background
            if idx % 2 == 1:
                draw_rounded_rect(draw, (card_x1 + 15, row_y - 10, card_x2 - 15, row_y + 55), radius=10, fill=(28, 33, 40))

            # Number badge
            draw_rounded_rect(draw, (card_x1 + 30, row_y - 2, card_x1 + 75, row_y + 42), radius=8, fill=(40, 48, 60))
            draw.text((card_x1 + 45, row_y + 4), str(idx + 1), fill=COLOR_TEXT_WHITE, font=get_font(24, bold=True))

            # Expense Label
            draw.text((card_x1 + 100, row_y + 4), item.label, fill=COLOR_TEXT_WHITE, font=get_font(30))

            # Expense Amount
            draw.text((card_x2 - 320, row_y + 4), item.formatted_amount, fill=COLOR_ACCENT_GOLD, font=get_font(34, bold=True, mono=True))

            row_y += 75

        # Total Bottom Bar
        total_bar_y = 880
        draw_rounded_rect(draw, (card_x1, total_bar_y, card_x2, total_bar_y + 110), radius=16, fill=(30, 40, 30), outline=COLOR_ACCENT_GREEN, width=2)
        draw.text((card_x1 + 40, total_bar_y + 35), "TOTAL ONE-TIME CAPEX INVESTMENT:", fill=COLOR_TEXT_WHITE, font=get_font(32, bold=True))
        draw.text((card_x2 - 350, total_bar_y + 25), total_amount, fill=COLOR_ACCENT_GREEN, font=get_font(52, bold=True, mono=True))

        out_path = self.output_dir / "scene3_capex_ledger.png"
        img.save(out_path, "PNG")
        return out_path

    def render_daily_math_card(
        self,
        daily_orders: int,
        aov: float,
        monthly_gross: str
    ) -> Path:
        """Renders Chapter 4 Daily Orders × AOV Billing Card."""
        img = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), COLOR_BG_DARK)
        draw = ImageDraw.Draw(img)

        # Header Badge
        draw_rounded_rect(draw, (80, 60, 390, 115), radius=28, fill=(20, 45, 55), outline=COLOR_ACCENT_CYAN, width=2)
        draw.text((105, 73), "📊 DAILY FOOTFALL MATH", fill=COLOR_ACCENT_CYAN, font=get_font(22, bold=True))

        draw.text((80, 140), "Customer Footfall & Turnover Calculation", fill=COLOR_TEXT_WHITE, font=get_font(58, bold=True))

        # 3 Pillar Cards: Morning / Afternoon / Evening
        pillars = [
            ("Morning Rush (7am - 11am)", f"{int(daily_orders * 0.35)} Orders", "Office & College commuters"),
            ("Afternoon Lean (11am - 4pm)", f"{int(daily_orders * 0.20)} Orders", "Casual walkthroughs"),
            ("Evening Peak (4pm - 9pm)", f"{int(daily_orders * 0.45)} Orders", "Snacks & social rush")
        ]

        card_w = 540
        card_h = 360
        y_pos = 260

        for i, (p_title, p_val, p_sub) in enumerate(pillars):
            x_pos = 80 + i * (card_w + 70)
            draw_rounded_rect(draw, (x_pos, y_pos, x_pos + card_w, y_pos + card_h), radius=16, fill=COLOR_BG_CARD, outline=COLOR_BORDER, width=2)
            draw.text((x_pos + 30, y_pos + 40), p_title, fill=COLOR_TEXT_MUTED, font=get_font(26, bold=True))
            draw.text((x_pos + 30, y_pos + 120), p_val, fill=COLOR_ACCENT_CYAN, font=get_font(60, bold=True))
            draw.text((x_pos + 30, y_pos + 260), p_sub, fill=COLOR_TEXT_WHITE, font=get_font(22))

        # Bottom Formula Banner
        banner_y = 680
        draw_rounded_rect(draw, (80, banner_y, CANVAS_WIDTH - 80, banner_y + 260), radius=20, fill=(25, 30, 40), outline=COLOR_BORDER, width=2)

        daily_bill = int(daily_orders * aov)
        draw.text((120, banner_y + 40), f"Formula: {daily_orders} Orders/Day × ₹{int(aov)} Average Ticket = ₹{daily_bill:,} / Day", fill=COLOR_TEXT_WHITE, font=get_font(34, bold=True))
        draw.line([(120, banner_y + 115), (CANVAS_WIDTH - 120, banner_y + 115)], fill=COLOR_BORDER, width=1)

        draw.text((120, banner_y + 155), "MONTHLY GROSS BILLING (× 30 DAYS):", fill=COLOR_TEXT_MUTED, font=get_font(30, bold=True))
        draw.text((CANVAS_WIDTH - 460, banner_y + 135), monthly_gross, fill=COLOR_ACCENT_GOLD, font=get_font(68, bold=True, mono=True))

        out_path = self.output_dir / "scene4_daily_math.png"
        img.save(out_path, "PNG")
        return out_path

    def render_monthly_opex_waterfall(
        self,
        gross_revenue: str,
        opex_items: List[FinancialItem],
        total_opex: str
    ) -> Path:
        """Renders Chapter 5 Waterfall Deduction Table."""
        img = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), COLOR_BG_DARK)
        draw = ImageDraw.Draw(img)

        # Header Badge
        draw_rounded_rect(draw, (80, 60, 410, 115), radius=28, fill=(45, 25, 25), outline=COLOR_ACCENT_RED, width=2)
        draw.text((105, 73), "📉 MONTHLY OPEX CUTS", fill=COLOR_ACCENT_RED, font=get_font(22, bold=True))

        draw.text((80, 140), "Monthly Operating Expense Deductions", fill=COLOR_TEXT_WHITE, font=get_font(58, bold=True))

        # Top Gross Revenue Pill
        top_y = 230
        draw_rounded_rect(draw, (80, top_y, CANVAS_WIDTH - 80, top_y + 80), radius=12, fill=(20, 35, 45), outline=COLOR_ACCENT_CYAN, width=1)
        draw.text((110, top_y + 22), "STARTING GROSS REVENUE:", fill=COLOR_TEXT_WHITE, font=get_font(28, bold=True))
        draw.text((CANVAS_WIDTH - 380, top_y + 16), gross_revenue, fill=COLOR_ACCENT_CYAN, font=get_font(40, bold=True, mono=True))

        # Expense Container
        card_x1, card_y1 = 80, 335
        card_x2, card_y2 = CANVAS_WIDTH - 80, 860
        draw_rounded_rect(draw, (card_x1, card_y1, card_x2, card_y2), radius=16, fill=COLOR_BG_CARD, outline=COLOR_BORDER, width=2)

        row_y = card_y1 + 30
        for idx, item in enumerate(opex_items[:5]):
            if idx % 2 == 1:
                draw_rounded_rect(draw, (card_x1 + 15, row_y - 8, card_x2 - 15, row_y + 55), radius=8, fill=(28, 33, 40))

            # Red minus indicator
            draw_rounded_rect(draw, (card_x1 + 30, row_y, card_x1 + 65, row_y + 40), radius=6, fill=(60, 25, 25))
            draw.text((card_x1 + 42, row_y + 5), "−", fill=COLOR_ACCENT_RED, font=get_font(28, bold=True))

            draw.text((card_x1 + 90, row_y + 6), item.label, fill=COLOR_TEXT_WHITE, font=get_font(30))
            draw.text((card_x2 - 340, row_y + 4), f"-{item.formatted_amount}", fill=COLOR_ACCENT_RED, font=get_font(34, bold=True, mono=True))

            row_y += 75

        # Bottom Total Opex
        bot_y = 880
        draw_rounded_rect(draw, (card_x1, bot_y, card_x2, bot_y + 110), radius=16, fill=(45, 25, 25), outline=COLOR_ACCENT_RED, width=2)
        draw.text((card_x1 + 40, bot_y + 35), "TOTAL MONTHLY OPEX DEDUCTED:", fill=COLOR_TEXT_WHITE, font=get_font(32, bold=True))
        draw.text((card_x2 - 380, bot_y + 25), f"-{total_opex}", fill=COLOR_ACCENT_RED, font=get_font(52, bold=True, mono=True))

        out_path = self.output_dir / "scene5_monthly_opex.png"
        img.save(out_path, "PNG")
        return out_path

    def render_verdict_scorecard(
        self,
        net_profit: str,
        margin_pct: float,
        payback_months: float,
        risk_level: str,
        verdict_summary: str
    ) -> Path:
        """Renders Chapter 7 Ultimate Verdict Scorecard."""
        img = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), COLOR_BG_DARK)
        draw = ImageDraw.Draw(img)

        # Header Badge
        draw_rounded_rect(draw, (80, 60, 390, 115), radius=28, fill=(25, 45, 30), outline=COLOR_ACCENT_GREEN, width=2)
        draw.text((105, 73), "🏆 FINAL PROFIT VERDICT", fill=COLOR_ACCENT_GREEN, font=get_font(22, bold=True))

        draw.text((80, 140), "Real Monthly Take-Home & Business Scorecard", fill=COLOR_TEXT_WHITE, font=get_font(58, bold=True))

        # 4 Metric Grid Boxes (2x2)
        metrics = [
            ("NET MONTHLY IN-HAND", net_profit, COLOR_ACCENT_GREEN, "Actual profit deposited into bank"),
            ("NET PROFIT MARGIN", f"{margin_pct}%", COLOR_ACCENT_GOLD, "Net margin on gross billing"),
            ("PAYBACK PERIOD", f"~{payback_months} Months", COLOR_ACCENT_CYAN, "Timeline to break even on capex"),
            ("RISK ASSESSMENT", risk_level, (245, 158, 11), "Location & competition risk level")
        ]

        w = 840
        h = 240
        positions = [
            (80, 250),
            (CANVAS_WIDTH - 80 - w, 250),
            (80, 520),
            (CANVAS_WIDTH - 80 - w, 520)
        ]

        for (lbl, val, color, desc), (x, y) in zip(metrics, positions):
            draw_rounded_rect(draw, (x, y, x + w, y + h), radius=18, fill=COLOR_BG_CARD, outline=COLOR_BORDER, width=2)
            draw.text((x + 35, y + 25), lbl, fill=COLOR_TEXT_MUTED, font=get_font(24, bold=True))
            draw.text((x + 35, y + 80), val, fill=color, font=get_font(68, bold=True, mono=True))
            draw.text((x + 35, y + 180), desc, fill=COLOR_TEXT_WHITE, font=get_font(22))

        # Bottom Recommendation Box
        bot_y = 800
        draw_rounded_rect(draw, (80, bot_y, CANVAS_WIDTH - 80, bot_y + 190), radius=16, fill=(25, 32, 42), outline=COLOR_ACCENT_GOLD, width=2)
        draw.text((120, bot_y + 30), "SUMMARY VERDICT & RECOMMENDATION:", fill=COLOR_ACCENT_GOLD, font=get_font(26, bold=True))
        draw.text((120, bot_y + 85), verdict_summary, fill=COLOR_TEXT_WHITE, font=get_font(30))

        out_path = self.output_dir / "scene7_verdict_scorecard.png"
        img.save(out_path, "PNG")
        return out_path

