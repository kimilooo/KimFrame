"""Validate local rendered motion against a normalized provider capability snapshot."""
import argparse
import json
import re
from pathlib import Path
from media import read, require, sha, timeline, verify


def identifier(value):
    require(isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9_.:-]{1,180}", value),
            "Use an opaque media ID or local alias, never a signed URL")
    return value


def build(root, uploads, model, resolution, style=False):
    film, rows = timeline(root)
    roles = {role for m in model['medias'] for role in m['roles']}
    require('video_references' in roles, 'Model does not accept video references')
    require(any(p['name'] == 'resolution' and resolution in p.get('options', [])
                for p in model['parameters']), 'Unsupported source resolution')
    require(set(uploads) == {r["shot"] for r in rows}, "Missing or extra upload records")
    require(type(style) is bool, "Choose style explicitly")
    require(model.get('max_videos', 1) >= 1 + int(style), "Too many references for model")
    result, seen = [], set()
    for row in rows:
        key = row["shot"]
        binding = uploads[key]
        frames = row['end'] - row['start']
        duration = frames / film["fps"]
        require(set(binding) == ({"motion", "sha256", "style", "style_sha256"} if style
                                 else {"motion", "sha256"}), "Missing or unexpected role")
        files = []
        for role in (["motion", "style"] if style else ["motion"]):
            src = root / key / ("reference.mp4" if role == "motion" else "style.mp4")
            verify(src, film["size"], frames, film["fps"], False)
            digest = sha(src)
            require(digest == binding["sha256" if role == "motion" else "style_sha256"],
                    f"{key}: stale or swapped {role}")
            value = identifier(binding[role])
            require(value not in seen, "Reused video ID")
            seen.add(value)
            files.append(dict(role=role, value=value, sha256=digest))
        require(len({f["sha256"] for f in files}) == len(files), "Duplicate reference content")
        result.append(dict(shot=key, model=model['id'], resolution=resolution,
                           duration=duration, medias=files))
    return result


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ('root', 'uploads', 'model'):
        cli.add_argument(name, type=Path)
    cli.add_argument('--style', action='store_true')
    cli.add_argument('--resolution', required=True)
    args = cli.parse_args()
    print(json.dumps(build(args.root, read(args.uploads), read(args.model),
                           args.resolution, args.style), indent=2))
