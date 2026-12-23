"""Probe the actual CPU renderer and video pipeline. No downloads or package changes."""
import argparse
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# Two tiny frames cover the same stream format as a real production.
SCENE = b"64 64\n" + (b"0 0 3 0 0 0 45 1 1 2 1 1 1 5 1\n"
                        b"0 0 0 0 .5 .5 .5 1 .3 .2 0\n") * 2


def run(args, cwd, payload=b""):
    try:
        return subprocess.run(args, cwd=cwd, input=payload, capture_output=True,
                              timeout=60, check=True,
                              env={**os.environ, "OMP_NUM_THREADS": "2"}).stdout
    except (OSError, subprocess.SubprocessError):
        return None


def route(host, cpp, video):
    if host == "unknown":
        return "plan_only"
    if cpp and video:
        return host + "_toolchain_ready"
    return "try_managed_tools" if host == "cloud" else "report_missing_tools"


def compile_renderer(out):
    """Select the first binary that produces a complete RGB stream, including on Windows."""
    seen = set()
    for name in (os.environ.get("CXX"), "g++", "clang++", "c++"):
        exe = shutil.which(name) if name else None
        if not exe or exe in seen:
            continue
        seen.add(exe)
        for flags in (["-fopenmp"], []):
            cmd = [exe, "-std=c++20", "-O3", *flags, str(ROOT/"scene.cpp"), "-o", str(out)]
            if run(cmd, out.parent) is None:
                continue
            rgb = run([str(out)], out.parent, SCENE)
            if rgb and len(rgb) == 64*64*3*2:
                return Path(exe).name, rgb
    return None, None


def probe(host):
    result = dict(host=host, compiler=None, ffprobe_found=False, ffmpeg_found=False,
                  h264=False, decoded=False, tested=False, next_step="plan_only")
    if host == "unknown":
        return result
    ff, inspector = shutil.which("ffmpeg"), shutil.which("ffprobe")
    result.update(ffmpeg_found=bool(ff), ffprobe_found=bool(inspector), tested=True)
    try:
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)/("test.exe" if os.name == "nt" else "test")
            compiler, pixels = compile_renderer(out)
            result["compiler"] = compiler
            if ff:
                # Test FFmpeg independently when compilation fails.
                video = run([ff, "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", "64x64", "-r", "24", "-i", "pipe:0", "-frames:v", "2",
                             "-c:v", "libx264", "-pix_fmt", "yuv420p", "tiny.mp4"],
                            d, pixels or bytes(64*64*3*2))
                result["h264"] = video is not None and (Path(d)/"tiny.mp4").is_file()
            if inspector and result["h264"]:
                frames = run([inspector, "-v", "error", "-count_frames", "-select_streams", "v:0",
                              "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0",
                              "tiny.mp4"], d)
                result["decoded"] = bool(frames and frames.strip() == b"2")
    except OSError:
        result.update(error="workspace_io")
        return result
    result["next_step"] = route(host, bool(compiler), result["h264"] and result["decoded"])
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", choices=["cloud", "local", "unknown"], default="unknown")
    print(json.dumps(probe(parser.parse_args().host)))
