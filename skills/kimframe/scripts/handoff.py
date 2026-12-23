"""Offline requests for review. No network, credentials, uploads or purchases."""
import argparse
import hashlib
import json
import re
import time
from decimal import Decimal
from pathlib import Path

import art
import kimframe
import intake
import motion
import routes
from media import read, require, sha, timeline, verify, probe


def amount(value):
    require(isinstance(value, str) and re.fullmatch(r"[0-9]{1,12}(?:[.][0-9]{1,6})?", value),
            "Expected a nonnegative decimal string")
    return Decimal(value)


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, allow_nan=False,
                                     separators=(",", ":")).encode()).hexdigest()


def review(root):
    p, rows = timeline(root)
    intake.check(p, intake.load_brief(root))
    kimframe.validate(p)
    design = art.compile_art(p)
    require(design, "Production requires art and stage data")
    bound = read(root / "render.json")
    expected = ["film.json", "timeline.json", "camera.json", "script.txt", "preview.mp4",
                "scene.cpp", "camera.py", "art.py", "preflight.py", "media.py", "intake.py", "brief.json"]
    for row in rows:
        expected.extend(row["shot"] + "/" + f for f in (
            "reference.mp4", "prompt.txt", "references.json", "first.png", "mid.png", "last.png"))
    sheets = list(design[0]) + ["board-%02d" % i for i in range(1, len(rows) + 1)]
    expected.extend("art/" + s + ".txt" for s in sheets)
    for name in expected:
        require(sha(root / name) == bound.get(name), "Rebuild modified render: " + name)
    verify(root / "preview.mp4", p["size"], p["total_frames"], p["fps"], False)
    images = {}
    missing = []
    for key in sheets:
        file = root / "art" / (key + ".png")
        if not file.is_file():
            missing.append(key)
            continue
        streams = probe(file)
        require(len(streams) == 1 and streams[0]["codec_name"] == "png"
                and int(streams[0]["nb_read_frames"]) == 1, "Invalid PNG: " + key)
        images[key] = sha(file)
    require(not missing, "Missing visual sheets: " + ", ".join(missing))
    require(len(set(images.values())) == len(images), "Duplicate visual sheets")
    return {"render": digest(bound), "art": images}


def prepare(root, request):
    p, rows = timeline(root)
    spec, model = request["settings"], request["capabilities"]
    art.fields(spec, "provider model resolution aspect_ratio text_language soundtrack unit batch")
    motion.identifier(spec["batch"])
    require(spec["provider"] == model["provider"] and spec["model"] == model["id"],
            "Provider or model mismatch")
    require(spec["aspect_ratio"] in model["ratios"], "Unsupported aspect ratio")
    a, b = map(int, spec["aspect_ratio"].split(":"))
    require(a > 0 and b > 0, "Invalid aspect")
    for key in ("source", "delivery"):
        w, h = spec[key]
        require(all(type(n) is int and 64 <= n <= 16384 and n % 2 == 0 for n in (w, h))
                and w*b == h*a, "Invalid dimensions: " + key)
    require(model["pixels"][spec["resolution"]][spec["aspect_ratio"]] == spec["source"],
            "Native resolution mismatch")
    require(p["size"][0]*b == p["size"][1]*a, "Wrong preview aspect")
    require(p.get("delivery", spec["delivery"]) == spec["delivery"], "Brief delivery mismatch")
    require(type(spec["takes"]) is int and 1 <= spec["takes"] <= model["max_takes"],
            "Unsupported take count")
    require(spec["soundtrack"] in ("none", "existing", "instrumental", "vocals"), "Soundtrack mode")
    if spec["soundtrack"] == "vocals":
        art.fields(spec, "vocal_language voice")
    require(type(request["expires"]) is int and request["expires"] > time.time(), "Expired quote")
    require(request["unit"] == spec["unit"] == model["unit"], "Mixed billing units")
    selected = spec.get("shots", [row["shot"] for row in rows])
    require(isinstance(selected, list) and selected and selected == [
        row["shot"] for row in rows if row["shot"] in selected], "Invalid shot selection")
    routes.validate(request, [(r["end"]-r["start"])/p["fps"] for r in rows if r["shot"] in selected])
    proof = review(root)
    jobs = motion.build(root, request["uploads"], model, spec["resolution"], spec["style"])
    costs = request["per_take"]
    jobs = [j for j in jobs if j["shot"] in selected]
    require(set(costs) == set(selected), "Quote exactly the selected shots")
    total = Decimal(0)
    for job in jobs:
        shot = job["shot"]
        require(job["duration"] in model["durations"], "Unsupported shot duration: " + shot)
        require(job["duration"]*len(job["medias"]) <= model["max_reference_seconds"],
                "Combined reference duration exceeded")
        job["prompt"] = (root / shot / "prompt.txt").read_text(encoding="utf8")
        if spec["style"]:
            job["prompt"] += " Follow video 1 for camera and blocking. Use video 2 for appearance."
        job["prompt"] += " No embedded titles. Silent video."
        job["cost"] = str(amount(costs[shot]) * spec["takes"])
        total += Decimal(job["cost"])
    require(total == amount(request["quoted_total"]), "Quote does not match sum of takes")
    require(total <= amount(spec["ceiling"]), "Over approved ceiling")
    return dict(settings=spec, jobs=jobs, evidence=proof, total=str(total),
                expires=min(request["expires"], model["valid_until"]), request_digest=digest(request))


def reserve(packet, approval, ledger):
    token = digest(packet)
    require(approval == token, "Review changed or missing approval")
    require(packet["expires"] > time.time(), "Quote expired")
    ledger.mkdir(mode=0o700, parents=True, exist_ok=True)
    target = ledger / ("batch-" + packet["settings"]["batch"] + ".json")
    try:
        with target.open("x", encoding="utf8") as out:
            json.dump(dict(state="reserved", digest=token, total=packet["total"],
                           timestamp=int(time.time())), out)
    except FileExistsError as error:
        raise ValueError("Batch already reserved. Check provider status before any retry.") from error


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("request", type=Path)
    cli.add_argument("--reserve", metavar="REVIEW_DIGEST")
    cli.add_argument("--ledger", type=Path)
    args = cli.parse_args()
    packet = prepare(args.root, read(args.request))
    if args.reserve is not None:
        if not args.ledger:
            cli.error("Choose the persistent project ledger")
        reserve(packet, args.reserve, args.ledger)
    print(json.dumps(dict(mode="reserved" if args.reserve is not None else "review",
                          digest=digest(packet), packet=packet), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (KeyError, ValueError, OSError, TypeError, IndexError) as error:
        raise SystemExit(f"Blocked: {error}") from error
