"""
Auto B-Roll & Visual Metaphor Cutaway Intelligence for AI-Editor.
Identifies spoken analogies and mental metaphors (house, website, apps, database, AI, code)
and schedules sleek 2.2s upper-left glassmorphic visual cutaway cards.
Leaves speaker visible while boosting visual pacing and retention.
"""

from pathlib import Path
from dataclasses import dataclass
from typing import List, Dict, Any, Optional, Tuple

import config
from utils.graphics_generator import ensure_graphic_assets


@dataclass
class MetaphorOverlay:
    keyword: str
    card_key: str
    start_time: float
    end_time: float
    title: str
    color: str
    image_path: Optional[Path] = None
    animated_clip_path: Optional[Path] = None
    category: str = "general"
    is_stock_video: bool = False


def discover_stock_video_clip(category: str) -> Optional[Path]:
    """
    Discovers any user-provided copyright-free stock video (.mp4, .mov, .webm)
    placed in assets/broll/<category>/ or assets/broll/.
    Returns the path of the first valid video file found, or None.
    """
    broll_base = getattr(config, "BROLL_DIR", config.ASSETS_DIR / "broll")
    if not broll_base.exists():
        return None

    cat_dir = broll_base / category
    search_dirs = [cat_dir, broll_base] if cat_dir.exists() else [broll_base]

    for s_dir in search_dirs:
        for ext in ("*.mp4", "*.mov", "*.webm", "*.mkv"):
            for vid_f in s_dir.glob(ext):
                if vid_f.is_file() and vid_f.stat().st_size > 1024:
                    return vid_f.resolve()

    return None


METAPHOR_DICTIONARY: Dict[str, Tuple[str, str, str, str]] = {
    # 1. Coding & Software Development
    "software industry": ("code_terminal", "Software Engine", "0x00FF9D", "coding"),
    "software job": ("code_terminal", "Software Career", "0x00FF9D", "coding"),
    "it job": ("code_terminal", "Tech Career", "0x00FF9D", "coding"),
    "python": ("code_terminal", "Python Engine", "0x00FF9D", "coding"),
    "java": ("code_terminal", "Java Core", "0x00FF9D", "coding"),
    "c++": ("code_terminal", "Systems Code", "0x00FF9D", "coding"),
    "javascript": ("code_terminal", "Web Scripting", "0x00FF9D", "coding"),
    "software": ("code_terminal", "Software Engine", "0x00FF9D", "coding"),
    "developer": ("code_terminal", "Developer Flow", "0x00FF9D", "coding"),
    "programming": ("code_terminal", "Programming", "0x00FF9D", "coding"),
    "coding": ("code_terminal", "Coding Session", "0x00FF9D", "coding"),
    "code": ("code_terminal", "Source Code", "0x00FF9D", "coding"),
    "algorithm": ("code_terminal", "Algorithm", "0x00FF9D", "coding"),
    "engineer": ("code_terminal", "Engineering", "0x00FF9D", "coding"),
    "engineering": ("code_terminal", "Engineering", "0x00FF9D", "coding"),

    # 2. Finance, Salary & Compensation
    "salary": ("code_terminal", "Salary & Package", "0xFFD700", "finance"),
    "money": ("code_terminal", "Finance & Growth", "0xFFD700", "finance"),
    "package": ("code_terminal", "Compensation", "0xFFD700", "finance"),
    "income": ("code_terminal", "Income Stream", "0xFFD700", "finance"),
    "cost": ("code_terminal", "Valuation", "0xFFD700", "finance"),
    "earnings": ("code_terminal", "Earnings Growth", "0xFFD700", "finance"),
    "finance": ("code_terminal", "Financial Growth", "0xFFD700", "finance"),
    "wealth": ("code_terminal", "Wealth Creation", "0xFFD700", "finance"),
    "expensive": ("code_terminal", "High Value", "0xFFD700", "finance"),

    # 3. Lifestyle, Habits & Routine
    "habits": ("mobile_app", "Daily Habit", "0xFF5252", "lifestyle"),
    "routine": ("mobile_app", "Daily Routine", "0xFF5252", "lifestyle"),
    "morning": ("mobile_app", "Morning Setup", "0xFF5252", "lifestyle"),
    "coffee": ("mobile_app", "Focus Routine", "0xFF5252", "lifestyle"),
    "gym": ("mobile_app", "Discipline & Health", "0xFF5252", "lifestyle"),
    "workout": ("mobile_app", "Physical Focus", "0xFF5252", "lifestyle"),
    "discipline": ("mobile_app", "Self Discipline", "0xFF5252", "lifestyle"),
    "life": ("mobile_app", "Life Strategy", "0xFF5252", "lifestyle"),
    "health": ("mobile_app", "Peak Health", "0xFF5252", "lifestyle"),

    # 4. Tech, AI & Cloud Infrastructure
    "ai": ("neural_brain", "Neural Intelligence", "0xFFD700", "tech"),
    "artificial intelligence": ("neural_brain", "Neural Intelligence", "0xFFD700", "tech"),
    "machine learning": ("neural_brain", "Machine Learning", "0xFFD700", "tech"),
    "neural network": ("neural_brain", "Neural Network", "0xFFD700", "tech"),
    "cloud": ("cloud_database", "Cloud Infrastructure", "0x00F0FF", "tech"),
    "database": ("cloud_database", "Data Layer", "0x00F0FF", "tech"),
    "server": ("cloud_database", "Server Cluster", "0x00F0FF", "tech"),
    "backend": ("cloud_database", "Backend Core", "0x00F0FF", "tech"),
    "frontend": ("browser_website", "Frontend Interface", "0xC084FC", "tech"),
    "technology": ("cloud_database", "Modern Tech", "0x00F0FF", "tech"),
    "computer": ("cloud_database", "Computing Power", "0x00F0FF", "tech"),

    # 5. Focus, Skills & Mindset
    "focus": ("neural_brain", "Deep Focus", "0x00F0FF", "focus"),
    "thinking": ("neural_brain", "Critical Thinking", "0x00F0FF", "focus"),
    "mindset": ("neural_brain", "Growth Mindset", "0x00F0FF", "focus"),
    "decision": ("neural_brain", "Strategic Decision", "0x00F0FF", "focus"),
    "concentrate": ("neural_brain", "Mental Focus", "0x00F0FF", "focus"),
    "skill": ("code_terminal", "Core Skill", "0x00FF9D", "focus"),
    "skills": ("code_terminal", "Skill Builder", "0x00FF9D", "focus"),
    "skill builders": ("code_terminal", "Skill Builders", "0x00FF9D", "focus"),
    "learning": ("code_terminal", "Accelerated Learning", "0x00FF9D", "focus"),
    "learn": ("code_terminal", "Accelerated Learning", "0x00FF9D", "focus"),
    "study": ("code_terminal", "Knowledge Mastery", "0x00FF9D", "focus"),

    # 6. Time, Horizon & Urgency
    "time": ("browser_website", "Time Horizon", "0xC084FC", "time"),
    "deadline": ("browser_website", "Deadline Horizon", "0xC084FC", "time"),
    "2026": ("browser_website", "2026 Landscape", "0xC084FC", "time"),
    "hours": ("browser_website", "Time Investment", "0xC084FC", "time"),
    "quick": ("browser_website", "Fast Execution", "0xC084FC", "time"),
    "future": ("browser_website", "Future Outlook", "0xC084FC", "time"),
    "schedule": ("browser_website", "Execution Schedule", "0xC084FC", "time"),

    # 7. Architecture & System Metaphors
    "house": ("blueprint_house", "System Architecture", "0x00F0FF", "tech"),
    "building": ("blueprint_house", "System Architecture", "0x00F0FF", "tech"),
    "foundation": ("blueprint_house", "System Architecture", "0x00F0FF", "tech"),
    "architecture": ("blueprint_house", "System Architecture", "0x00F0FF", "tech"),
    "structure": ("blueprint_house", "System Architecture", "0x00F0FF", "tech"),
    "website": ("browser_website", "Web Application", "0xC084FC", "tech"),
    "browser": ("browser_website", "Web Application", "0xC084FC", "tech"),
    "web": ("browser_website", "Web Application", "0xC084FC", "tech"),
    "mobile application": ("mobile_app", "Mobile Ecosystem", "0x00FF9D", "tech"),
    "mobile app": ("mobile_app", "Mobile Ecosystem", "0x00FF9D", "tech"),
    "mobile": ("mobile_app", "Mobile Ecosystem", "0x00FF9D", "tech"),
    "app": ("mobile_app", "Mobile Ecosystem", "0x00FF9D", "tech"),
    "apps": ("mobile_app", "Mobile Ecosystem", "0x00FF9D", "tech"),
}


def detect_metaphor_overlays(
    segments: List[Any],
    duration: float = 2.2,
    min_interval: float = 6.5,
    blackout_start: float = 0.0,
    blackout_end: float = 7.5
) -> List[MetaphorOverlay]:
    """
    Detects spoken analogies and mental metaphors from speech timestamps.
    Automatically discovers and prioritizes real stock video clips from assets/broll/<category>/,
    falling back seamlessly to procedural motion graphics or high-res graphic cards.
    """
    graphic_cards = ensure_graphic_assets()
    animated_clips = {}
    try:
        from core.motion_graphics import ensure_animated_graphic_assets
        animated_clips = ensure_animated_graphic_assets()
    except Exception:
        pass

    overlays: List[MetaphorOverlay] = []
    last_overlay_time = -999.0

    # Flatten words with timing
    flat_words = []
    for seg in segments:
        words = getattr(seg, "words", []) or []
        for w in words:
            w_text = getattr(w, "word", "").strip().lower()
            st = getattr(w, "start", 0.0)
            et = getattr(w, "end", st + 0.3)
            clean_w = "".join(c for c in w_text if c.isalnum() or c == "-").strip()
            if clean_w:
                flat_words.append((clean_w, st, et))

    i = 0
    while i < len(flat_words):
        w_cur, st, et = flat_words[i]

        # Don't show during lower-third speaker banner
        if blackout_start <= st <= blackout_end:
            i += 1
            continue

        # Respect pacing cooldown
        if (st - last_overlay_time) < min_interval:
            i += 1
            continue

        matched = False
        target_key = ""
        card_title = ""
        accent_col = "0x00F0FF"
        category = "general"
        words_consumed = 1

        # Check bigrams then unigrams
        if i + 1 < len(flat_words):
            bigram = f"{w_cur} {flat_words[i + 1][0]}"
            if bigram in METAPHOR_DICTIONARY:
                entry = METAPHOR_DICTIONARY[bigram]
                target_key, card_title, accent_col = entry[0], entry[1], entry[2]
                category = entry[3] if len(entry) > 3 else "general"
                matched = True
                words_consumed = 2

        if not matched and w_cur in METAPHOR_DICTIONARY:
            entry = METAPHOR_DICTIONARY[w_cur]
            target_key, card_title, accent_col = entry[0], entry[1], entry[2]
            category = entry[3] if len(entry) > 3 else "general"
            matched = True
            words_consumed = 1

        if matched:
            # 1. First priority: Check for real copyright-free stock video clip in assets/broll/<category>/
            stock_clip = discover_stock_video_clip(category)

            # 2. Second priority: Procedural animated .mov clip
            anim_file: Optional[Path] = stock_clip if stock_clip else animated_clips.get(target_key, None)

            # 3. Third priority: Procedural PNG card
            img_file: Optional[Path] = graphic_cards.get(target_key, next(iter(graphic_cards.values()), None))

            selected_media: Optional[Path] = img_file if img_file is not None else anim_file

            if selected_media is not None:
                end_t = round(st + duration, 2)
                overlays.append(MetaphorOverlay(
                    keyword=w_cur,
                    card_key=target_key,
                    start_time=round(st, 2),
                    end_time=end_t,
                    title=card_title,
                    color=accent_col,
                    image_path=selected_media,
                    animated_clip_path=anim_file,
                    category=category,
                    is_stock_video=(stock_clip is not None)
                ))
                last_overlay_time = end_t
                i += words_consumed
            else:
                i += 1
        else:
            i += 1

    return overlays
