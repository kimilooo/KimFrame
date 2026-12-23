"""Agent host supplies execution location. No network or package installation."""
import argparse, json, os, shutil, subprocess, tempfile
from pathlib import Path

def run(args, cwd):
    try:
        return subprocess.run(args, cwd=cwd, capture_output=True, timeout=20, check=True).stdout
    except (OSError, subprocess.SubprocessError):
        return None

def route(host, cpp, video):
    if host == 'unknown':
        return 'plan_only'
    if cpp and video:
        return host + '_toolchain_ready'
    return 'try_managed_tools' if host == 'cloud' else 'report_missing_tools'

def choose_compiler():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        (p/'test.cpp').write_text('#include <cstdio>\nint main(){std::printf("ok");}', encoding='ascii')
        out = p/('test.exe' if os.name=='nt' else 'test')
        for name in ('g++','clang++','c++'):
            exe = shutil.which(name)
            if exe and run([exe,'-std=c++20','test.cpp','-o',str(out)],d) is not None and run([str(out)],d)==b'ok':
                return name
    return None

def probe(host):
    cpp = video = False
    compiler = ff = inspector = None
    decoded = False
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        if host != 'unknown':
            compiler = choose_compiler()
            cpp = bool(compiler)
            ff = shutil.which('ffmpeg')
            if ff:
                video = run([ff,'-nostdin','-v','error','-f','lavfi','-i','color=black:s=64x64:r=24','-frames:v','2','-c:v','libx264','tiny.mp4'],d) is not None and (p/'tiny.mp4').stat().st_size>0
            inspector = shutil.which("ffprobe")
            if inspector and video:
                decoded = (run([inspector, "-v", "error", "-count_frames", "-select_streams", "v:0",
                                "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0",
                                "tiny.mp4"], d) or b"").strip() == b"2"
    return dict(host=host, ffprobe_found=bool(inspector), decoded=decoded, compiler=compiler, ffmpeg_found=bool(ff), h264=video,
                tested=host!='unknown', next_step=route(host,cpp,video and decoded))

if __name__ == '__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--host', choices=['cloud','local','unknown'], default='unknown')
    host=ap.parse_args().host
    try:
        print(json.dumps(probe(host)))
    except OSError:
        print(json.dumps(dict(host=host, next_step='plan_only', error='workspace_io')))
