"""
Automated Font Manager & Typography Engine for AI-Editor.
Ensures high-retention fonts (Montserrat, Montserrat-Black, Inter) are available in assets/fonts/.
Downloads royalty-free Google Fonts automatically or falls back gracefully to system fonts.
"""

import urllib.request
from pathlib import Path
from typing import Optional

import config

MONTSERRAT_BOLD_URL = "https://raw.githubusercontent.com/google/fonts/main/ofl/montserrat/Montserrat-Bold.ttf"
MONTSERRAT_BLACK_URL = "https://raw.githubusercontent.com/google/fonts/main/ofl/montserrat/Montserrat-Black.ttf"


def ensure_font_assets() -> Path:
    """
    Ensures Montserrat TrueType font files exist in assets/fonts/.
    Attempts offline-first check, then standard Google Fonts download, falling back gracefully.
    Returns the path to assets/fonts/.
    """
    fonts_dir = getattr(config, "FONTS_DIR", config.ASSETS_DIR / "fonts")
    fonts_dir.mkdir(parents=True, exist_ok=True)

    bold_font = fonts_dir / "Montserrat-Bold.ttf"
    black_font = fonts_dir / "Montserrat-Black.ttf"

    # Check Windows system fonts first (if user already has Montserrat installed)
    win_fonts = Path("C:/Windows/Fonts")
    for f_name in ("Montserrat-Bold.ttf", "Montserrat-Black.ttf", "Montserrat-Regular.ttf"):
        win_f = win_fonts / f_name
        if win_f.exists() and not (fonts_dir / f_name).exists():
            try:
                import shutil
                shutil.copy2(win_f, fonts_dir / f_name)
            except Exception:
                pass

    # Download from official Google Fonts OFL repository if missing
    fonts_to_download = [
        (bold_font, MONTSERRAT_BOLD_URL),
        (black_font, MONTSERRAT_BLACK_URL)
    ]

    for local_path, url in fonts_to_download:
        if not local_path.exists() or local_path.stat().st_size < 1024:
            try:
                req = urllib.request.Request(
                    url,
                    headers={"User-Agent": "AI-Editor-Local-Pipeline/1.0"}
                )
                with urllib.request.urlopen(req, timeout=6.0) as resp:
                    data = resp.read()
                    if len(data) > 1024:
                        local_path.write_bytes(data)
                        print(f"🔤 Downloaded editorial font -> {local_path.name}")
            except Exception:
                # Offline or restricted network - graceful fallback to system fonts
                pass

    return fonts_dir


def resolve_font_family(preferred: str = "Montserrat") -> str:
    """
    Resolves the actual font family name for libass/FFmpeg.
    Verifies existence in assets/fonts/ or C:/Windows/Fonts, returning safest compatible name.
    """
    fonts_dir = getattr(config, "FONTS_DIR", config.ASSETS_DIR / "fonts")
    if (fonts_dir / "Montserrat-Bold.ttf").exists() or (fonts_dir / "Montserrat-Black.ttf").exists():
        return preferred

    win_fonts = Path("C:/Windows/Fonts")
    for f in win_fonts.glob("*montserrat*.ttf"):
        return preferred

    # System fallbacks
    if (win_fonts / "ariblk.ttf").exists():
        return "Arial Black"
    if (win_fonts / "segoeuib.ttf").exists():
        return "Segoe UI"
    return "Arial"
