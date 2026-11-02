"""
Production Kit Engine for AI-Editor.
Defines modular, reusable styling and sound presets for video production.
Kits bundle typography, text highlights, badge aesthetics, color grading, and SFX profiles.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional, Tuple, List
from pathlib import Path


@dataclass
class SubtitleKit:
    font_name: str = "Arial"
    font_size: int = 50
    primary_color: str = "&H00FFFFFF"      # Crisp White (ASS format: &HAABBGGRR)
    secondary_color: str = "&H0000E5FF"    # Ultra-Bright Electric Gold active word (&H00BBGGRR)
    outline_color: str = "&H00000000"      # Pure Black
    outline_width: int = 4                 # Thicker 4px stroke for high contrast
    shadow_width: int = 2                  # 2px drop-shadow for 3D depth
    shadow_color: str = "&H80000000"      # 50% semi-transparent shadow
    margin_bottom: int = 68                # YouTube safe-zone margin
    kinetic_scale: int = 120               # 120% spring pop on active word
    background_pill: bool = True           # High-contrast backing for maximum highlight


@dataclass
class VisualGradeKit:
    contrast: float = 1.015                # Gentle natural contrast (tamed down from 1.04)
    saturation: float = 1.03               # Natural vibrance (tamed down from 1.10)
    gamma: float = 1.00                    # Preserves clean midtone skin exposure
    s_curve_str: str = "0/0 0.25/0.235 0.75/0.775 1/1"  # Mild broadcast-safe S-curve
    vignette_angle: str = "PI/14"          # Ultra-soft 12° edge falloff (tamed down from harsh PI/5)
    retention_bar_color: str = "0x00F0FF"  # Glowing Cyber Cyan progress line


@dataclass
class BadgeKit:
    card_bg_alpha: float = 0.90            # Dark obsidian glass opacity
    border_width: int = 2                  # Glowing neon border width
    category_color_map: Dict[str, Tuple[str, str]] = field(default_factory=lambda: {
        "AI": ("✦ AI", "0xC084FC"),           # Electric Violet / Purple
        "TECH": ("⚡ TECH", "0x00F0FF"),       # Cyberpunk Cyan
        "KEY": ("★ KEY", "0xFFD700"),         # Electric Gold
        "SKILL": ("● SKILL", "0x00FF9D"),     # Neon Mint Green
        "POPULAR": ("◆ TOPIC", "0xFF5252"),   # Radiant Coral
    })


@dataclass
class AudioSoundKit:
    pop_volume: float = 0.22
    click_volume: float = 0.24            # Crisp UI clicks (Tharun Speaks style)
    paper_volume: float = 0.28            # Textured paper slide foley (Tharun Speaks style)
    flash_volume: float = 0.45            # DSLR camera shutter + flash cut
    whoosh_volume: float = 0.40           # Dynamic whoosh
    whoosh_airy_volume: float = 0.36      # Clean high-frequency airy release whoosh
    thump_volume: float = 0.35            # Sub-bass takeaway impact
    warmth_boost_db: float = 1.8          # Vocal chest warmth (220Hz boost)
    presence_boost_db: float = 2.5        # Vocal clarity presence (3.2kHz boost)
    music_base_volume: float = 0.14       # Background music baseline volume
    ducking_ratio: float = 6.0            # Sidechain ducking compression ratio
    ducking_threshold: float = 0.03       # Voice threshold for music ducking
    music_fade_out_sec: float = 0.60      # Velvet smooth music tail fade-out
    default_pop_variant: str = "clean"
    default_whoosh_variant: str = "fast"


@dataclass
class MotionGraphicsKit:
    spring_overshoot: bool = True
    specular_sheen_wipe: bool = True
    background_defocus: bool = True
    background_defocus_sigma: float = 2.5
    chart_draw_duration: float = 0.50
    sheen_intensity: float = 0.40


@dataclass
class CameraZoomKit:
    scale_medium: float = 1.15
    scale_tight: float = 1.20
    headroom_factor: float = 0.35
    wide_hold_longform: float = 4.0
    zoom_hold_longform: float = 3.2
    wide_hold_shorts: float = 1.8
    zoom_hold_shorts: float = 2.4


@dataclass
class ProductionKit:
    name: str
    display_name: str
    description: str
    subtitles: SubtitleKit = field(default_factory=SubtitleKit)
    grading: VisualGradeKit = field(default_factory=VisualGradeKit)
    badges: BadgeKit = field(default_factory=BadgeKit)
    audio: AudioSoundKit = field(default_factory=AudioSoundKit)
    motion: MotionGraphicsKit = field(default_factory=MotionGraphicsKit)
    camera: CameraZoomKit = field(default_factory=CameraZoomKit)


# --- BUILT-IN PRODUCTION KITS ---

CREATOR_ELITE_KIT = ProductionKit(
    name="creator_elite",
    display_name="🏆 Creator Elite (MrBeast / Ali Abdaal Standard)",
    description="High-visibility electric gold & mint highlights, natural skin grading, and organic tactile SFX.",
    subtitles=SubtitleKit(
        font_name="Arial",
        font_size=52,
        primary_color="&H00FFFFFF",
        secondary_color="&H0000E5FF",  # Vivid Gold active highlight
        outline_width=4,
        shadow_width=2,
        margin_bottom=70,
        kinetic_scale=120,
        background_pill=False
    ),
    grading=VisualGradeKit(
        contrast=1.015,
        saturation=1.03,
        gamma=1.00,
        s_curve_str="0/0 0.25/0.235 0.75/0.775 1/1",
        vignette_angle="PI/14",
        retention_bar_color="0xFFD700"
    ),
    badges=BadgeKit(
        card_bg_alpha=0.90,
        border_width=2
    ),
    audio=AudioSoundKit(
        pop_volume=0.24,
        click_volume=0.24,
        paper_volume=0.26,
        flash_volume=0.45,
        whoosh_volume=0.42,
        whoosh_airy_volume=0.38,
        thump_volume=0.35,
        warmth_boost_db=1.4,
        presence_boost_db=2.5,
        music_base_volume=0.16,
        ducking_ratio=6.0,
        ducking_threshold=0.03,
        music_fade_out_sec=0.60
    )
)

NEON_CYBER_KIT = ProductionKit(
    name="neon_cyber",
    display_name="⚡ Neon Cyberpunk (Tech & Code Focus)",
    description="Vibrant Cyber Cyan & Neon Purple accents, glassmorphic glow borders, and snappy digital micro-clicks.",
    subtitles=SubtitleKit(
        font_name="Arial",
        font_size=50,
        primary_color="&H00FFFFFF",
        secondary_color="&H00FFFF00",  # Vivid Cyan active highlight
        outline_width=4,
        shadow_width=3,
        margin_bottom=68,
        kinetic_scale=122,
        background_pill=True
    ),
    grading=VisualGradeKit(
        contrast=1.025,
        saturation=1.05,
        gamma=0.99,
        s_curve_str="0/0 0.25/0.225 0.75/0.785 1/1",
        vignette_angle="PI/12",
        retention_bar_color="0x00F0FF"
    ),
    badges=BadgeKit(
        card_bg_alpha=0.92,
        border_width=2
    ),
    audio=AudioSoundKit(
        pop_volume=0.22,
        click_volume=0.25,
        paper_volume=0.25,
        flash_volume=0.48,
        whoosh_volume=0.45,
        whoosh_airy_volume=0.40,
        thump_volume=0.38,
        warmth_boost_db=1.2,
        presence_boost_db=2.8,
        music_base_volume=0.18,
        ducking_ratio=6.0,
        ducking_threshold=0.03,
        music_fade_out_sec=0.50
    )
)

MINIMAL_STUDIO_KIT = ProductionKit(
    name="minimal_studio",
    display_name="🎬 Minimal Studio (Clean & Natural)",
    description="Clean white and champagne gold typography, ultra-natural broadcast grade, and soft organic acoustic SFX.",
    subtitles=SubtitleKit(
        font_name="Arial",
        font_size=48,
        primary_color="&H00FFFFFF",
        secondary_color="&H0080EAFF",  # Champagne / Warm Gold
        outline_width=3,
        shadow_width=1,
        margin_bottom=65,
        kinetic_scale=115,
        background_pill=False
    ),
    grading=VisualGradeKit(
        contrast=1.010,
        saturation=1.02,
        gamma=1.00,
        s_curve_str="0/0 0.25/0.245 0.75/0.765 1/1",
        vignette_angle="PI/18",
        retention_bar_color="0xFFD700"
    ),
    badges=BadgeKit(
        card_bg_alpha=0.85,
        border_width=1
    ),
    audio=AudioSoundKit(
        pop_volume=0.18,
        click_volume=0.18,
        paper_volume=0.22,
        flash_volume=0.35,
        whoosh_volume=0.32,
        whoosh_airy_volume=0.30,
        thump_volume=0.28,
        warmth_boost_db=1.0,
        presence_boost_db=1.8,
        music_base_volume=0.12,
        ducking_ratio=5.0,
        ducking_threshold=0.03,
        music_fade_out_sec=0.80
    )
)

THARUN_SPEAKS_KIT = ProductionKit(
    name="tharun_speaks",
    display_name="🎙️ Tharun Speaks (High-Density Storytelling & Editorial Aesthetic)",
    description="Minimalist high-contrast typography, warm amber-gold highlights, tactile digital UI & paper foley, and cinematic natural skin grade.",
    subtitles=SubtitleKit(
        font_name="Montserrat",
        font_size=52,
        primary_color="&H00FFFFFF",
        secondary_color="&H0007C1FF",  # Warm Amber Gold (&H00BBGGRR -> R=FF, G=C1, B=07)
        outline_width=4,
        shadow_width=2,
        margin_bottom=70,
        kinetic_scale=118,
        background_pill=False          # Clean borderless floating text (editorial standard)
    ),
    grading=VisualGradeKit(
        contrast=1.020,
        saturation=1.035,
        gamma=1.00,
        s_curve_str="0/0 0.25/0.230 0.75/0.780 1/1",
        vignette_angle="PI/16",
        retention_bar_color="0xFFC107" # Warm Amber Gold
    ),
    badges=BadgeKit(
        card_bg_alpha=0.92,
        border_width=2,
        category_color_map={
            "AI": ("✦ AI", "0xC084FC"),
            "TECH": ("⚡ TECH", "0x00F0FF"),
            "KEY": ("★ KEY", "0xFFC107"),
            "SKILL": ("● SKILL", "0x00FF9D"),
            "POPULAR": ("◆ TOPIC", "0xFF5252"),
        }
    ),
    audio=AudioSoundKit(
        pop_volume=0.22,
        click_volume=0.24,
        paper_volume=0.28,
        flash_volume=0.45,
        whoosh_volume=0.38,
        whoosh_airy_volume=0.36,
        thump_volume=0.32,
        warmth_boost_db=1.8,             # Intimate podcast chest warmth (+1.8dB @ 220Hz)
        presence_boost_db=2.5,           # Crisp vocal articulation (+2.5dB @ 3.2kHz)
        music_base_volume=0.13,          # Subtle ambient music backdrop (13% volume)
        ducking_ratio=6.5,               # Deep sidechain ducking (-14dB drop behind voice)
        ducking_threshold=0.03,
        music_fade_out_sec=0.80          # Gentle 800ms tail fade on music
    ),
    camera=CameraZoomKit(
        scale_medium=1.16,
        scale_tight=1.22,
        headroom_factor=0.34,          # Precise eye-line anchor (never cuts off hair/forehead)
        wide_hold_longform=3.5,        # Snappier editorial pace
        zoom_hold_longform=3.0,
        wide_hold_shorts=1.6,          # Rapid pattern interrupts for Shorts
        zoom_hold_shorts=2.2
    )
)

AVAILABLE_KITS: Dict[str, ProductionKit] = {
    "creator_elite": CREATOR_ELITE_KIT,
    "neon_cyber": NEON_CYBER_KIT,
    "minimal_studio": MINIMAL_STUDIO_KIT,
    "tharun_speaks": THARUN_SPEAKS_KIT,
}


def get_production_kit(kit_name: Optional[str] = None) -> ProductionKit:
    """Returns the requested ProductionKit or defaults to 'creator_elite'."""
    if not kit_name:
        return CREATOR_ELITE_KIT
    clean_name = kit_name.strip().lower()
    return AVAILABLE_KITS.get(clean_name, CREATOR_ELITE_KIT)
