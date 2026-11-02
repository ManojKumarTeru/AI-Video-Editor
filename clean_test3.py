import os
from pathlib import Path
from utils.ffmpeg_utils import probe_media

v_path = Path("input/video/test3.mp4")
probe = probe_media(v_path)
v_stream = next((s for s in probe.get("streams", []) if s.get("codec_type") == "video"), {})
w = v_stream.get("width")
h = v_stream.get("height")
dur = probe.get("format", {}).get("duration")
print(f"File: {v_path.name}")
print(f"Resolution: {w}x{h}")
print(f"Duration: {dur}s")

# Clean stale test3 cache and temp files
for p in Path("workspace/cache").glob("*test3*"):
    print(f"Removing stale cache: {p.name}")
    try:
        p.unlink()
    except Exception as e:
        print(f"Error removing {p}: {e}")

for p in Path("workspace/temp").glob("*test3*"):
    print(f"Removing stale temp: {p.name}")
    try:
        p.unlink()
    except Exception as e:
        print(f"Error removing {p}: {e}")
