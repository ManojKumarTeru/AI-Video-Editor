from pathlib import Path
from utils.ffmpeg_utils import extract_audio_for_transcription
from core.transcriber import Transcriber, load_wav_as_numpy
import config

transcriber = Transcriber(config.TranscriptionConfig(
    model_size="large-v3-turbo",
    language="te",
    task="translate"
))
model = transcriber._get_model()

temp_wav = Path("test3_diag_16k.wav")
extract_audio_for_transcription(Path("input/video/test3.mp4"), temp_wav)
arr = load_wav_as_numpy(temp_wav)

print(f"Total audio duration: {len(arr) / 16000:.2f}s")

# Test 1: Exactly as currently configured
segments_gen, info = model.transcribe(
    arr,
    beam_size=5,
    word_timestamps=True,
    vad_filter=True,
    vad_parameters=dict(
        min_silence_duration_ms=400,
        speech_pad_ms=250
    ),
    language="te",
    task="translate",
    condition_on_previous_text=False,
    no_speech_threshold=0.6
)

print(f"\n--- RAW SEGMENTS (vad_filter=True) ---")
seg_list = list(segments_gen)
print(f"Total raw segments returned: {len(seg_list)}")
for i, s in enumerate(seg_list):
    print(f"[{i}] {s.start:.2f}s -> {s.end:.2f}s | text: '{s.text}' | words count: {len(s.words) if s.words else 0}")
    if s.words:
        for w in s.words[-5:]:
            print(f"    w: '{w.word}' ({w.start:.2f}-{w.end:.2f})")

# Test 2: With vad_filter=False
print(f"\n--- RAW SEGMENTS (vad_filter=False) ---")
segments_gen2, info2 = model.transcribe(
    arr,
    beam_size=5,
    word_timestamps=True,
    vad_filter=False,
    language="te",
    task="translate",
    condition_on_previous_text=False
)
seg_list2 = list(segments_gen2)
print(f"Total raw segments (vad=False): {len(seg_list2)}")
for i, s in enumerate(seg_list2):
    print(f"[{i}] {s.start:.2f}s -> {s.end:.2f}s | text: '{s.text}' | words count: {len(s.words) if s.words else 0}")

if temp_wav.exists():
    temp_wav.unlink()
