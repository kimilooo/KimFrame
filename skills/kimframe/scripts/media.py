"""Local media checks shared by preview, handoff and delivery."""
import hashlib
import json
import subprocess
from fractions import Fraction
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as src:
        for chunk in iter(lambda: src.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def probe(path):
    path = Path(path).resolve()
    require(path.is_file() and path.stat().st_size, f"Missing media: {path.name}")
    data = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-count_frames", "-show_streams", "-of", "json", str(path)
    ]))
    return data["streams"]


def verify(path, size, frames, fps, audio=None):
    streams = probe(path)
    video = [s for s in streams if s["codec_type"] == "video"]
    snd = [s for s in streams if s["codec_type"] == "audio"]
    require(len(video) == 1, "Expected a single video track")
    v = video[0]
    require([v["width"], v["height"]] == list(size), "Wrong video dimensions")
    require(int(v["nb_read_frames"]) == frames and Fraction(v["avg_frame_rate"]) == fps,
            "Timing mismatch")
    require(abs(float(v["duration"]) - frames / fps) < 0.5 / fps, "Duration mismatch")
    if audio is not None:
        require(len(snd) == int(audio), "Unexpected audio track count")
    if snd:
        require(abs(float(snd[0]["duration"]) - frames / fps) <= max(0.05, 1 / fps),
                "Audio duration mismatch")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i",
                    str(Path(path).resolve()), "-f", "null", "-"], check=True)
    return bool(snd)


def timeline(root):
    p = read(root / "film.json")
    rows = read(root / "timeline.json")
    require(len(rows) == len(p["shots"]) > 0, "Incomplete edit")
    start = 0
    for i, (row, shot) in enumerate(zip(rows, p["shots"]), 1):
        end = start + shot["frames"]
        require((row["shot"], row["start"], row["end"]) == (f"shot-{i:02}", start, end),
                f"Gap, overlap or reordered shot at {i}")
        start = end
    require(start == p["total_frames"], "Wrong total duration")
    return p, rows
