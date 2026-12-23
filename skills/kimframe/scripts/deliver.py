"""Check a finished edit, make a compact copy, ZIP and optional synced comparison offline."""
import argparse
import json
import shutil
import subprocess as sp
import tempfile
import zipfile
from pathlib import Path

from media import read, require, sha, timeline, verify


def indices(rows, segments):
    """Segments are [output_end_exclusive, first_preview_frame, last_preview_frame]."""
    start = 0
    source_count = rows[-1]["end"]
    for end, a, b in segments:
        require(all(type(x) is int for x in (end, a, b)) and start < end <= source_count
                and 0 <= min(a, b) <= max(a, b) < source_count, "Invalid retime segment")
        require(end - start > 1 or a == b, "Ambiguous single-frame range")
        for n in range(end - start):
            yield round(a + (b-a)*n/max(1, end-start-1))
        start = end
    require(start == source_count, "Retime map does not cover the edit")


def encode(source_args, options, dest):
    sp.run(["ffmpeg", "-v", "error", "-xerror", "-nostdin", "-n", *source_args,
            *options, "-c:v", "libx264", "-crf", "19", "-preset", "veryfast",
            "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", str(dest)], check=True)


def package(root, final, out, size, audio, compare=False, segments=None, compact=False, backup=False):
    p, rows = timeline(root)
    w, h = size
    x, y = p["size"]
    fps, count = p["fps"], p["total_frames"]
    require(w*y == h*x and w%2 == h%2 == 0 and min(w,h) > 0, "Wrong delivery aspect")
    verify(final, size, count, fps, audio)
    out.mkdir(parents=True, exist_ok=False)
    master = out / "master.mp4"
    shutil.copyfile(final, master)
    require(sha(master) == sha(final), "Master copy failed")
    files = [master]
    if compact:
        factor = min(1, 720/min(w,h), 1280/max(w,h))
        small = [2*round(q*factor/2) for q in size]
        dest = out / "compact.mp4"
        encode(["-i", str(master)], ["-vf", f"scale={small[0]}:{small[1]}:flags=lanczos,setsar=1",
               "-maxrate", "2200k", "-bufsize", "3600k"], dest)
        verify(dest, small, count, fps, audio)
        files.append(dest)
    if compare:
        preview = root / "preview.mp4"
        verify(preview, p["size"], count, fps, False)
        if segments is None:
            segments = [[count, 0, count-1]]
        order = list(indices(rows, segments))
        dest = out / "comparison.mp4"
        scale = min(1, 720/w, 1280/h)
        cw, ch = [2*round(q*scale/2) for q in size]
        with tempfile.TemporaryDirectory(dir=out) as tmp:
            raw = Path(tmp) / "source.yuv"
            remapped = Path(tmp) / "ordered.yuv"
            stride = x*y*3//2
            require(shutil.disk_usage(tmp).free > 2*stride*count, "Insufficient retime scratch space")
            sp.run(["ffmpeg", "-v", "error", "-i", str(preview), "-pix_fmt", "yuv420p",
                    "-f", "rawvideo", str(raw)], check=True)
            with raw.open("rb") as src, remapped.open("wb") as dst:
                for index in order:
                    src.seek(index*stride)
                    frame = src.read(stride)
                    require(len(frame) == stride, "Incomplete reference frame")
                    dst.write(frame)
            scale_filter = f"scale={cw}:{ch}:flags=lanczos,setsar=1"
            graph = (f"[0:v]{scale_filter}[l];[1:v]{scale_filter}[r];"
                     f"[l][r]hstack=inputs=2:shortest=1,drawbox=x={cw-2}:y=0:w=4:h=ih:"
                     "color=0x100b25:t=fill[v]")
            encode(["-f", "rawvideo", "-pixel_format", "yuv420p", "-video_size", f"{x}x{y}",
                    "-framerate", str(fps), "-i", str(remapped), "-i", str(master)],
                   ["-filter_complex", graph, "-map", "[v]", "-map", "1:a?"], dest)
        verify(dest, [2*cw, ch], count, fps, audio)
        files.append(dest)
        (out / "comparison-map.json").write_text(json.dumps(segments), encoding="utf8")
    if backup:
        dest = out / "master.zip"
        with zipfile.ZipFile(dest, "x", zipfile.ZIP_STORED, allowZip64=True) as z:
            z.write(master, master.name)
        with zipfile.ZipFile(dest) as z:
            require(z.testzip() is None, "Damaged backup")
        files.append(dest)
    report = {f.name: dict(bytes=f.stat().st_size, sha256=sha(f)) for f in files}
    (out / "delivery.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ["root", "final", "out"]:
        parser.add_argument(key, type=Path)
    parser.add_argument("--size", type=int, nargs=2, required=True)
    parser.add_argument("--audio", choices=["required", "silent"], required=True)
    parser.add_argument("--map", type=Path)
    for flag in ["compare", "compact", "backup"]:
        parser.add_argument("--"+flag, action="store_true")
    args = parser.parse_args()
    if args.map and not args.compare:
        parser.error("Use --compare with --map")
    print(json.dumps(package(args.root, args.final, args.out, args.size, args.audio == "required",
                             args.compare, read(args.map) if args.map else None,
                             args.compact, args.backup), indent=2))
