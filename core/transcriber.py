"""
Speech Transcription & Subtitle Engine using faster-whisper.
Runs 100% locally on CPU with int8 quantization.
Generates word-level timestamps, standard .srt, and professional styled .ass subtitles.
"""

import os
import sys

# Suppress HuggingFace hub symlink warning on Windows before importing AI libs
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"

import re
import json
import hashlib
import wave
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import List, Dict, Any, Optional

import numpy as np

import config
from utils.ffmpeg_utils import extract_audio_for_transcription


@dataclass
class WordTimestamp:
    word: str
    start: float
    end: float
    probability: float


@dataclass
class SubtitleSegment:
    start: float
    end: float
    text: str
    words: List[WordTimestamp]


def format_srt_time(seconds: float) -> str:
    """Format seconds into SRT timestamp: HH:MM:SS,mmm"""
    millis = int(round(seconds * 1000))
    s, ms = divmod(millis, 1000)
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def format_ass_time(seconds: float) -> str:
    """Format seconds into ASS timestamp: H:MM:SS.cc (centiseconds)"""
    centis = int(round(seconds * 100))
    s, cs = divmod(centis, 100)
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    return f"{h:01d}:{m:02d}:{s:02d}.{cs:02d}"


def compute_file_hash(file_path: Path) -> str:
    """Compute lightweight hash based on file size and partial content for fast caching."""
    hasher = hashlib.sha256()
    size = file_path.stat().st_size
    hasher.update(str(size).encode("utf-8"))
    with open(file_path, "rb") as f:
        # Read first 512KB and last 512KB
        hasher.update(f.read(512 * 1024))
        if size > 1024 * 1024:
            f.seek(-512 * 1024, os.SEEK_END)
            hasher.update(f.read(512 * 1024))
    return hasher.hexdigest()[:16]


def load_wav_as_numpy(wav_path: Path) -> np.ndarray:
    """
    Load a 16kHz mono WAV file directly into a float32 numpy array normalized to [-1.0, 1.0].
    Passing a numpy array directly to faster-whisper completely bypasses PyAV/av.open,
    avoiding any library incompatibilities or 'metadata_errors' keyword argument bugs.
    """
    with wave.open(str(wav_path), "rb") as wf:
        sampwidth = wf.getsampwidth()
        n_frames = wf.getnframes()
        audio_bytes = wf.readframes(n_frames)

    if sampwidth == 2:
        # 16-bit PCM
        audio = np.frombuffer(audio_bytes, dtype=np.int16).astype(np.float32) / 32768.0
    elif sampwidth == 4:
        # 32-bit PCM
        audio = np.frombuffer(audio_bytes, dtype=np.int32).astype(np.float32) / 2147483648.0
    else:
        # 8-bit unsigned
        audio = (np.frombuffer(audio_bytes, dtype=np.uint8).astype(np.float32) - 128.0) / 128.0

    return audio


EMPHASIS_KEYWORDS = {
    "ai", "python", "java", "code", "coding", "developer", "software", "job", "career",
    "salary", "money", "package", "growth", "income", "wealth", "focus", "habits",
    "routine", "discipline", "mindset", "skill", "skills", "learn", "learning",
    "future", "time", "hours", "tech", "cloud", "system", "engine", "scale", "cost",
    "foundation", "architecture", "database", "fast", "study", "decision", "life"
}


def is_emphasis_word(word: str) -> bool:
    """Checks if a spoken word qualifies for semantic visual emphasis (numbers, tech, career, core terms)."""
    clean = re.sub(r"[^\w]", "", word).lower()
    if not clean:
        return False
    if any(c.isdigit() for c in word) or "%" in word or "$" in word:
        return True
    return clean in EMPHASIS_KEYWORDS


TELUGU_COMMON_WORDS: Dict[str, str] = {
    # Pronouns & People (exact conversions requested by user: e.g. నేను -> Nenu, మనం -> Manam)
    "నేను": "Nenu",
    "మనం": "Manam",
    "మనము": "Manamu",
    "మీరు": "Meeru",
    "మీకు": "Meeku",
    "నీకు": "Neeku",
    "నీ": "Nee",
    "మీ": "Mee",
    "నాకు": "Naaku",
    "నా": "Naa",
    "మాకు": "Maaku",
    "మా": "Maa",
    "వాళ్ళు": "Vaallu",
    "వాళ్లు": "Vaallu",
    "వారు": "Vaaru",
    "అతను": "Atanu",
    "ఆమె": "Aame",
    "బ్రో": "Bro",

    # Tech & Career
    "సాఫ్ట్‌వేర్": "software",
    "సాఫ్ట్‌వేర్లో": "software lo",
    "సాఫ్ట్‌వేర్ లో": "software lo",
    "జాబ్": "job",
    "రాదు": "raadhu",
    "రావాలంటే": "raavalante",
    "రావాలి": "raavali",
    "చెయ్యాలి": "cheyyali",
    "చేయాలి": "cheyali",
    "నేర్చుకోవాలి": "nerchukovali",
    "భాష": "language",
    "ప్రోగ్రామింగ్": "programming",
    "స్కిల్స్": "skills",
    "సిస్టమ్": "system",
    "సిస్టం": "system",
    "డిజైన్": "design",
    "మరియు": "and",
    "తోపాటు": "thopatu",
    "తో పాటు": "thopatu",
    "తోపాటూ": "thopatu",
    "కదా": "kada",
    "కదా?": "kada?",
    "అర్థమైందా": "arthamainda",
    "బాగుంది": "bagundi",
    "చాలా": "chaala",
    "ఉంది": "undi",
    "లేదు": "ledu",
}

TELUGU_INDEPENDENT_VOWELS = {
    '\u0C05': 'a', '\u0C06': 'aa', '\u0C07': 'i', '\u0C08': 'ee',
    '\u0C09': 'u', '\u0C0A': 'oo', '\u0C0B': 'ru', '\u0C0E': 'e',
    '\u0C0F': 'e', '\u0C10': 'ai', '\u0C12': 'o', '\u0C13': 'o',
    '\u0C14': 'au'
}

TELUGU_CONSONANTS = {
    '\u0C15': 'k', '\u0C16': 'kh', '\u0C17': 'g', '\u0C18': 'gh', '\u0C19': 'ng',
    '\u0C1A': 'ch', '\u0C1B': 'chh', '\u0C1C': 'j', '\u0C1D': 'jh', '\u0C1E': 'ny',
    '\u0C1F': 't', '\u0C20': 'th', '\u0C21': 'd', '\u0C22': 'dh', '\u0C23': 'n',
    '\u0C24': 't', '\u0C25': 'th', '\u0C26': 'd', '\u0C27': 'dh', '\u0C28': 'n',
    '\u0C2A': 'p', '\u0C2B': 'ph', '\u0C2C': 'b', '\u0C2D': 'bh', '\u0C2E': 'm',
    '\u0C2F': 'y', '\u0C30': 'r', '\u0C31': 'r', '\u0C32': 'l', '\u0C33': 'l',
    '\u0C35': 'v', '\u0C36': 'sh', '\u0C37': 'sh', '\u0C38': 's', '\u0C39': 'h'
}

TELUGU_VOWEL_SIGNS = {
    '\u0C3E': 'aa', '\u0C3F': 'i', '\u0C40': 'ee', '\u0C41': 'u',
    '\u0C42': 'oo', '\u0C43': 'ru', '\u0C46': 'e', '\u0C47': 'e',
    '\u0C48': 'ai', '\u0C4A': 'o', '\u0C4B': 'o', '\u0C4C': 'au'
}

TELUGU_VIRAMA = '\u0C4D'    # ్
TELUGU_ANUSVARA = '\u0C02'  # ం
TELUGU_VISARGA = '\u0C03'   # ః


def transliterate_telugu_word(word: str) -> str:
    """Transliterates an individual Telugu word into natural English script / Tanglish."""
    # Match leading/trailing punctuation
    m = re.match(r"^([^\w\u0C00-\u0C7F]*)([\w\u0C00-\u0C7F]+)([^\w\u0C00-\u0C7F]*)$", word)
    if not m:
        lead, core, trail = "", word, ""
    else:
        lead, core, trail = m.group(1), m.group(2), m.group(3)

    if core in TELUGU_COMMON_WORDS:
        return f"{lead}{TELUGU_COMMON_WORDS[core]}{trail}"

    if not re.search(r"[\u0C00-\u0C7F]", core):
        return word

    out = []
    i = 0
    n = len(core)
    while i < n:
        ch = core[i]
        if ch in TELUGU_INDEPENDENT_VOWELS:
            out.append(TELUGU_INDEPENDENT_VOWELS[ch])
            i += 1
        elif ch in TELUGU_CONSONANTS:
            cons = TELUGU_CONSONANTS[ch]
            if i + 1 < n:
                next_ch = core[i + 1]
                if next_ch == TELUGU_VIRAMA:
                    out.append(cons)
                    i += 2
                elif next_ch in TELUGU_VOWEL_SIGNS:
                    out.append(cons + TELUGU_VOWEL_SIGNS[next_ch])
                    i += 2
                else:
                    # Inherent 'a'
                    out.append(cons + 'a')
                    i += 1
            else:
                out.append(cons + 'a')
                i += 1
        elif ch == TELUGU_ANUSVARA:
            out.append('m')
            i += 1
        elif ch == TELUGU_VISARGA:
            out.append('h')
            i += 1
        elif ch in TELUGU_VOWEL_SIGNS or ch == TELUGU_VIRAMA:
            i += 1
        else:
            out.append(ch)
            i += 1

    translit = "".join(out)
    return f"{lead}{translit}{trail}"


def transliterate_indic_to_latin(text: str) -> str:
    """
    Transliterates Telugu and Indic script into readable English/Latin phonetic text (Tanglish).
    Accurately handles inherent vowels (e.g. 'మనం' -> 'Manam', 'నేను' -> 'Nenu', 'మనము' -> 'Manamu').
    """
    if not text or not re.search(r"[\u0C00-\u0C7F\u0900-\u0D7F]", text):
        return text

    for k, v in TELUGU_COMMON_WORDS.items():
        if " " in k and k in text:
            text = text.replace(k, v)

    tokens = text.split(" ")
    res = [transliterate_telugu_word(t) for t in tokens]
    return " ".join(res)


class Transcriber:
    """Transcription engine powered by faster-whisper on CPU."""

    def __init__(self, cfg: Optional[config.TranscriptionConfig] = None):
        self.cfg = cfg or config.TranscriptionConfig()
        self.model = None

    def _get_model(self) -> Any:
        """Lazy load the Whisper model into memory only when needed, returning the active instance."""
        if self.model is None:
            try:
                from faster_whisper import WhisperModel
            except ImportError:
                raise RuntimeError(
                    "faster-whisper is not installed. Please run: py -m pip install -r requirements.txt"
                )

            print(f"Loading faster-whisper model '{self.cfg.model_size}' (device={self.cfg.device}, compute={self.cfg.compute_type})...")
            try:
                self.model = WhisperModel(
                    model_size_or_path=self.cfg.model_size,
                    device=self.cfg.device,
                    compute_type=self.cfg.compute_type,
                    cpu_threads=self.cfg.cpu_threads,
                    local_files_only=True
                )
            except Exception:
                try:
                    self.model = WhisperModel(
                        model_size_or_path=self.cfg.model_size,
                        device=self.cfg.device,
                        compute_type=self.cfg.compute_type,
                        cpu_threads=self.cfg.cpu_threads
                    )
                except Exception as e:
                    if self.cfg.model_size != "small":
                        print(f"⚠️ Could not load '{self.cfg.model_size}' ({e}). Falling back to 'small' model...")
                        self.cfg.model_size = "small"
                        self.model = WhisperModel(
                            model_size_or_path="small",
                            device=self.cfg.device,
                            compute_type=self.cfg.compute_type,
                            cpu_threads=self.cfg.cpu_threads,
                            local_files_only=True
                        )
                    else:
                        raise
            print("Model loaded successfully into memory.")
        return self.model

    def transcribe(self, input_media_path: Path, force_recompute: bool = False) -> List[SubtitleSegment]:
        """
        Transcribes speech from a video or audio file.
        Uses caching to avoid re-transcribing identical media.
        """
        input_media_path = Path(input_media_path).resolve()
        config.ensure_directories()

        # Step 1: Check cache (include task and language so switching translation never uses stale bad cache)
        file_hash = compute_file_hash(input_media_path)
        task_name = getattr(self.cfg, "task", "translate")
        lang_name = str(getattr(self.cfg, "language", "te") or "auto")
        cache_file = config.CACHE_DIR / f"{input_media_path.stem}_{file_hash}_{task_name}_{lang_name}.json"

        if cache_file.exists() and not force_recompute:
            try:
                with open(cache_file, "r", encoding="utf-8") as f:
                    cached_data = json.load(f)
            except Exception:
                cached_data = []

            if cached_data:
                print(f"Found cached transcription for '{input_media_path.name}'. Loading from cache...")
                loaded_segs = [
                    SubtitleSegment(
                        start=seg["start"],
                        end=seg["end"],
                        text=seg["text"],
                        words=[WordTimestamp(**w) for w in seg["words"]]
                    )
                    for seg in cached_data
                ]
                if getattr(self.cfg, "translate_to_english", True):
                    from core.tanglish import translate_tanglish_segments
                    return translate_tanglish_segments(loaded_segs)
                return loaded_segs
            else:
                print(f"Cache file for '{input_media_path.name}' is empty or invalid. Recomputing fresh transcription...")

        # Step 2: Extract audio as 16kHz mono WAV for Whisper
        temp_wav = config.TEMP_DIR / f"{input_media_path.stem}_16k.wav"
        print(f"Extracting 16kHz audio from '{input_media_path.name}'...")
        extract_audio_for_transcription(input_media_path, temp_wav)

        # Step 3: Load audio directly into NumPy array (avoids PyAV metadata_errors bug)
        audio_array = load_wav_as_numpy(temp_wav)

        # Clean up temporary 16k wav
        if temp_wav.exists():
            try:
                temp_wav.unlink()
            except Exception:
                pass

        # Step 4: Run inference
        model = self._get_model()
        task = getattr(self.cfg, "task", "translate")
        target_lang = self.cfg.language if self.cfg.language not in (None, "auto") else None
        init_prompt = getattr(self.cfg, "initial_prompt", "English subtitles only. Professional YouTube video captions in pure English script. No Telugu script.")

        print(f"Transcribing '{input_media_path.name}' (task={task}, language={target_lang or 'auto'}, model={self.cfg.model_size})...")

        total_audio_sec = len(audio_array) / 16000.0
        # For short clips (< 120s), VAD can aggressively clip tail speech or natural pauses.
        # Use VAD only on longer media, or with relaxed thresholds.
        use_vad = self.cfg.vad_filter if total_audio_sec > 120.0 else False
        vad_parameters = dict(
            min_silence_duration_ms=max(self.cfg.vad_min_silence_ms, 1500),
            speech_pad_ms=max(self.cfg.vad_speech_pad_ms, 500),
            threshold=0.30
        ) if use_vad else None

        segments_gen, info = model.transcribe(
            audio_array,
            beam_size=self.cfg.beam_size,
            word_timestamps=self.cfg.word_timestamps,
            vad_filter=use_vad,
            vad_parameters=vad_parameters,
            language=target_lang,
            task=task,
            initial_prompt=init_prompt,
            condition_on_previous_text=False,
            no_speech_threshold=None
        )

        detected_lang = info.language
        lang_prob = round(info.language_probability * 100, 1)
        print(f"Detected speech language: {detected_lang.upper()} ({lang_prob}% confidence) -> Output: English script")

        parsed_segments: List[SubtitleSegment] = []
        for segment in segments_gen:
            words = []
            if segment.words:
                for w in segment.words:
                    clean_w = re.sub(r"[【】「」\[\]]", "", w.word).strip()
                    # Transliterate Telugu/Indic script into Latin phonetic text instead of dropping it
                    if re.search(r"[\u0C00-\u0C7F\u0900-\u0D7F]", clean_w):
                        clean_w = transliterate_indic_to_latin(clean_w)
                    clean_w = re.sub(r"[\u0C00-\u0C7F\u0900-\u0D7F]+", "", clean_w).strip()
                    if clean_w:
                        words.append(WordTimestamp(
                            word=clean_w,
                            start=round(w.start, 2),
                            end=round(w.end, 2),
                            probability=round(w.probability, 2)
                        ))
            clean_text = re.sub(r"[【】「」\[\]]", "", segment.text).strip()
            if re.search(r"[\u0C00-\u0C7F\u0900-\u0D7F]", clean_text):
                clean_text = transliterate_indic_to_latin(clean_text)
            clean_text = re.sub(r"[\u0C00-\u0C7F\u0900-\u0D7F]+", "", clean_text).strip()
            clean_text = re.sub(r"\s+", " ", clean_text).strip(" :,-.")
            if clean_text and words:
                parsed_segments.append(SubtitleSegment(
                    start=round(segment.start, 2),
                    end=round(segment.end, 2),
                    text=clean_text,
                    words=words
                ))

        # Step 4.5: Optional Tanglish-to-English Semantic Translation
        # Skipped when translate_to_english=False so Telugu words stay in Romanized Tanglish
        if getattr(self.cfg, "translate_to_english", True):
            from core.tanglish import translate_tanglish_segments
            parsed_segments = translate_tanglish_segments(parsed_segments)

        # Step 5: Save cache (only if non-empty segments were generated)
        if parsed_segments:
            with open(cache_file, "w", encoding="utf-8") as f:
                json.dump([asdict(s) for s in parsed_segments], f, indent=2, ensure_ascii=False)

        print(f"Transcription complete: {len(parsed_segments)} segment(s) generated.")
        return parsed_segments

    def chunk_segments_for_subtitles(
        self,
        segments: List[SubtitleSegment],
        max_words: Optional[int] = None,
        max_chars: Optional[int] = None,
        max_duration: Optional[float] = None,
        is_shorts: bool = False
    ) -> List[SubtitleSegment]:
        """
        Splits long Whisper speech segments into short, punchy subtitle cards (5+ YOE editor style).
        Automatically adapts pacing:
        - Shorts (9:16): 3-5 words per card (max 1.8s) for high eye-tracking velocity.
        - Long-Form (16:9): 5-7 words per card (max 3.2s) for balanced editorial readability.
        """
        if is_shorts:
            effective_max_words = max_words if max_words is not None else 4
            effective_max_chars = max_chars if max_chars is not None else 24
            effective_max_duration = max_duration if max_duration is not None else 1.85
        else:
            effective_max_words = max_words if max_words is not None else 7
            effective_max_chars = max_chars if max_chars is not None else 36
            effective_max_duration = max_duration if max_duration is not None else 3.20

        chunked: List[SubtitleSegment] = []
        for seg in segments:
            if not seg.words or len(seg.words) <= effective_max_words:
                chunked.append(seg)
                continue

            curr_words: List[WordTimestamp] = []
            curr_chars = 0

            for w in seg.words:
                curr_words.append(w)
                curr_chars += len(w.word) + 1
                curr_duration = curr_words[-1].end - curr_words[0].start
                is_punct = w.word.endswith((".", "?", "!", ":", ";"))

                if is_punct or len(curr_words) >= effective_max_words or curr_chars >= effective_max_chars or curr_duration >= effective_max_duration:
                    chunk_text = " ".join([cw.word for cw in curr_words])
                    chunked.append(SubtitleSegment(
                        start=curr_words[0].start,
                        end=curr_words[-1].end,
                        text=chunk_text,
                        words=list(curr_words)
                    ))
                    curr_words = []
                    curr_chars = 0

            if curr_words:
                chunk_text = " ".join([cw.word for cw in curr_words])
                chunked.append(SubtitleSegment(
                    start=curr_words[0].start,
                    end=curr_words[-1].end,
                    text=chunk_text,
                    words=list(curr_words)
                ))

        return chunked

    def export_srt(self, segments: List[SubtitleSegment], output_srt_path: Path) -> Path:
        """Generates standard SRT subtitles with natural line wrapping."""
        output_srt_path = Path(output_srt_path).resolve()
        output_srt_path.parent.mkdir(parents=True, exist_ok=True)

        # Apply pro pacing chunker
        formatted_segments = self.chunk_segments_for_subtitles(segments)

        lines = []
        idx = 1
        for seg in formatted_segments:
            seg_text = transliterate_indic_to_latin(seg.text)
            clean_text = re.sub(r"[\u0C00-\u0C7F\u0900-\u0D7F]+", "", seg_text).strip()
            clean_text = re.sub(r"\s+", " ", clean_text).strip(" :,-.")
            if not clean_text:
                continue
            lines.append(str(idx))
            lines.append(f"{format_srt_time(seg.start)} --> {format_srt_time(seg.end)}")
            lines.append(clean_text)
            lines.append("")
            idx += 1

        with open(output_srt_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        print(f"SRT subtitles saved -> {output_srt_path}")
        return output_srt_path

    def export_ass(
        self,
        segments: List[SubtitleSegment],
        output_ass_path: Path,
        style_cfg: Optional[config.SubtitleConfig] = None
    ) -> Path:
        """
        Generates professional styled ASS subtitles with:
        - Montserrat / clean editorial typography with automated Google Fonts autoloader
        - Kinetic dual-layer spring pop animation on active spoken word
        - Semantic keyword emphasis intelligence (numbers, tech, career, core terms)
        - Safe bottom margin & responsive pacing for Shorts vs Long-Form
        """
        output_ass_path = Path(output_ass_path).resolve()
        output_ass_path.parent.mkdir(parents=True, exist_ok=True)
        s_cfg = style_cfg or config.SubtitleConfig()

        is_shorts = (getattr(s_cfg, "format", "landscape") == "shorts")

        # Resolve typography
        try:
            from utils.font_manager import resolve_font_family, ensure_font_assets
            ensure_font_assets()
            font_name = resolve_font_family(s_cfg.font_name)
        except Exception:
            font_name = s_cfg.font_name

        # Apply format-aware pacing chunker
        formatted_segments = self.chunk_segments_for_subtitles(segments, is_shorts=is_shorts)

        outline_w = getattr(s_cfg, "outline_width", 6 if is_shorts else 4)
        shadow_w = getattr(s_cfg, "shadow_width", 3 if is_shorts else 2)
        border_style = 3 if getattr(s_cfg, "background_box", False) else 1
        font_size = 62 if is_shorts and getattr(s_cfg, "font_size", 52) == 52 else getattr(s_cfg, "font_size", 52)
        margin_v = 390 if is_shorts and getattr(s_cfg, "margin_bottom", 68) <= 80 else getattr(s_cfg, "margin_bottom", 68)

        play_res_x = 1080 if is_shorts else 1920
        play_res_y = 1920 if is_shorts else 1080
        margin_lr = 60 if is_shorts else 40

        # Kinetic bounce & emphasis parameters
        kinetic_bounce = getattr(s_cfg, "kinetic_bounce_enabled", True)
        kinetic_scale = getattr(s_cfg, "kinetic_scale", 118)
        settle_scale = getattr(s_cfg, "settle_scale", 106)
        emphasis_enabled = getattr(s_cfg, "emphasis_enabled", True)

        header = f"""[Script Info]
Title: AI-Editor Professional Captions
ScriptType: v4.00+
WrapStyle: 0
ScaledBorderAndShadow: yes
PlayResX: {play_res_x}
PlayResY: {play_res_y}

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: ProCaptions,{font_name},{font_size},{s_cfg.primary_color},{s_cfg.secondary_color},{s_cfg.outline_color},&H80000000,-1,0,0,0,100,100,0,0,{border_style},{outline_w},{shadow_w},2,{margin_lr},{margin_lr},{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
        event_lines = []
        sec_color = s_cfg.secondary_color if s_cfg.secondary_color.endswith("&") else f"{s_cfg.secondary_color}&"

        for seg in formatted_segments:
            seg_text = transliterate_indic_to_latin(seg.text)
            clean_seg_text = re.sub(r"[\u0C00-\u0C7F\u0900-\u0D7F]+", "", seg_text).strip()
            clean_seg_text = re.sub(r"\s+", " ", clean_seg_text).strip(" :,-.")
            valid_words = []
            for w in (seg.words or []):
                w_str = transliterate_indic_to_latin(w.word)
                w_str = re.sub(r"[\u0C00-\u0C7F\u0900-\u0D7F]+", "", w_str).strip()
                if w_str:
                    valid_words.append(WordTimestamp(
                        word=w_str,
                        start=w.start,
                        end=w.end,
                        probability=w.probability
                    ))
            if not clean_seg_text or not valid_words:
                continue

            if kinetic_bounce:
                num_words = len(valid_words)
                for i, active_w in enumerate(valid_words):
                    w_start = active_w.start
                    if i + 1 < num_words:
                        next_w = valid_words[i + 1]
                        if next_w.start > w_start and (next_w.start - active_w.end) < 0.40:
                            w_end = next_w.start
                        else:
                            w_end = max(active_w.end, round(w_start + 0.12, 2))
                    else:
                        w_end = max(active_w.end, seg.end)

                    if w_end <= w_start:
                        w_end = round(w_start + 0.15, 2)

                    start_str = format_ass_time(w_start)
                    end_str = format_ass_time(w_end)

                    chunk_display = []
                    for j, w in enumerate(valid_words):
                        is_emp = emphasis_enabled and is_emphasis_word(w.word)
                        if j == i:
                            # Active popping word with spring scale, stroke contrast & vibrant color accent
                            active_scale = kinetic_scale + (4 if is_emp else 0)
                            active_settle = settle_scale + (2 if is_emp else 0)
                            active_bord = max(outline_w + 1, 4)
                            active_shad = max(shadow_w + 1, 3)

                            pop_word = (
                                f"{{\\c{sec_color}\\b1\\bord{active_bord}\\shad{active_shad}"
                                f"\\fscx{active_scale}\\fscy{active_scale}"
                                f"\\t(0,90,\\fscx{active_settle}\\fscy{active_settle})}}"
                                f"{w.word}{{\\r}}"
                            )
                            chunk_display.append(pop_word)
                        else:
                            if is_emp:
                                # Inactive keyword: high-contrast pure white bold emphasis
                                chunk_display.append(f"{{\\b1\\c&H00FFFFFF&}}{w.word}{{\\r}}")
                            else:
                                chunk_display.append(w.word)

                    line_text = " ".join(chunk_display)
                    event_lines.append(f"Dialogue: 0,{start_str},{end_str},ProCaptions,,0,0,0,,{line_text}")
            else:
                # Classic progressive karaoke timing (\kf tags)
                start_str = format_ass_time(seg.start)
                end_str = format_ass_time(seg.end)
                kf_parts = []
                for w in valid_words:
                    duration_cs = max(1, int(round((w.end - w.start) * 100)))
                    kf_parts.append(f"{{\\kf{duration_cs}}}{w.word}")
                dialogue_text = " ".join(kf_parts)
                event_lines.append(f"Dialogue: 0,{start_str},{end_str},ProCaptions,,0,0,0,,{dialogue_text}")

        with open(output_ass_path, "w", encoding="utf-8") as f:
            f.write(header + "\n".join(event_lines) + "\n")

        print(f"Styled ASS subtitles saved -> {output_ass_path}")
        return output_ass_path


def _parse_srt_timestamp(ts: str) -> float:
    """Parse HH:MM:SS,mmm into seconds."""
    ts = ts.strip().replace(",", ".")
    parts = ts.split(":")
    if len(parts) != 3:
        return 0.0
    h, m, s = parts
    return int(h) * 3600 + int(m) * 60 + float(s)


def load_srt_as_segments(srt_path: Path) -> List[SubtitleSegment]:
    """
    Loads an SRT file into SubtitleSegment objects with proportional word-level timestamps
    so verified/custom Tanglish SRTs can be rendered as kinetic spring-bounce ASS captions.
    """
    srt_path = Path(srt_path).resolve()
    if not srt_path.exists():
        raise FileNotFoundError(f"SRT file not found: {srt_path}")

    raw = srt_path.read_text(encoding="utf-8").strip()
    blocks = re.split(r"\r?\n\s*\r?\n", raw)
    segments: List[SubtitleSegment] = []

    for block in blocks:
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if len(lines) < 2:
            continue
        ts_idx = 1 if "-->" in lines[1] else 0
        if "-->" not in lines[ts_idx]:
            continue
        st_str, et_str = lines[ts_idx].split("-->", 1)
        st = round(_parse_srt_timestamp(st_str), 2)
        et = round(_parse_srt_timestamp(et_str), 2)
        text = " ".join(lines[ts_idx + 1:]).strip()
        words_raw = [w for w in text.split() if w]
        if not words_raw or et <= st:
            continue

        dur = max(0.15, et - st)
        total_chars = sum(max(2, len(w)) for w in words_raw)
        cur = st
        w_objs: List[WordTimestamp] = []
        for idx, w in enumerate(words_raw):
            share = dur * (max(2, len(w)) / total_chars)
            w_end = et if idx == len(words_raw) - 1 else round(cur + share, 2)
            if w_end <= cur:
                w_end = round(cur + 0.08, 2)
            w_objs.append(WordTimestamp(word=w, start=round(cur, 2), end=w_end, probability=0.99))
            cur = w_end

        segments.append(SubtitleSegment(start=st, end=et, text=text, words=w_objs))

    return segments
