"""Turn agent-supplied MCP observations into explicit choices. No tools are invoked."""
import argparse
import json
import math
import re
import time

from media import read, require


def discover(tools):
    """Accept host tool names or MCP tools/list objects. Return hints, never auth claims."""
    grouped = {}
    for tool in tools:
        name = tool.get("name") if isinstance(tool, dict) else tool
        if not isinstance(name, str) or not re.fullmatch(r"[\w.:-]+", name):
            continue
        tail = name.split("__")[-1]
        group = "other"
        for kind, pattern in (
            ("pricing", r"quote|estimate|price|pricing"),
            ("catalog", r"models?_(list|get|search)|list_models|get_model_schema|model_info"),
            ("auth_check", r"whoami|get_profile|account_status|balance"),
            ("video", r"video|animate|animation"),
            ("audio", r"audio|music|voice"),
            ("image", r"image|picture"),
        ):
            if re.search(pattern, tail, re.I):
                group = kind
                break
        if group != "other":
            grouped.setdefault(group, []).append(name)
    return {"status": "unverified", "hints": grouped}


def pixels(pair, ratio):
    a, b = map(int, ratio.split(":"))
    w, h = pair
    require(min(a, b) > 0 and all(type(x) is int and 64 <= x <= 16384 and x % 2 == 0
                                 for x in pair) and w*b == h*a, "Invalid dimensions or aspect")


def reference_lengths(model, refs):
    """Filter exact reviewed source lengths; the host supplies live endpoint limits."""
    minimum = model.get("min_reference_seconds", 0)
    maximum = model.get("max_single_reference_seconds", model["max_reference_seconds"])
    require(all(type(x) in (int, float) and math.isfinite(x) for x in (minimum, maximum))
            and 0 <= minimum <= maximum, "Invalid source duration bounds")
    return [s for s in model["durations"] if type(s) in (int, float) and math.isfinite(s)
            and 0 < s and minimum <= s <= maximum and refs*s <= model["max_reference_seconds"]]


def media_limits(model, refs, image_counts):
    """Enforce observed mode/transport limits, not a hardcoded provider catalog."""
    require(isinstance(image_counts, list) and all(type(n) is int and n >= 0 for n in image_counts),
            "Invalid image counts")
    for key in ("max_images", "max_total_media"):
        if key not in model:
            continue
        limit = model[key]
        require(type(limit) is int and limit >= 0, "Invalid " + key)
        require(key != "max_total_media" or refs <= limit, "Combined media count exceeded")
        require(all(n + (refs if key == "max_total_media" else 0) <= limit for n in image_counts),
                "Too many reference images" if key == "max_images" else "Combined media count exceeded")


def combinations(model, needs):
    require(model.get("status") == "verified", "Connection or account access unverified")
    require(type(model["valid_until"]) is int and model["valid_until"] > time.time(),
            "Refresh the connector and model")
    for key in ("connector", "tool", "provider", "id", "unit"):
        s = model[key]
        require(isinstance(s, str) and s.strip() and "://" not in s, "Missing or unsafe " + key)
    for key in ("provider", "connector", "id", "mode"):
        require(key not in needs or needs[key] == model.get(key), "Different " + key)
    if "mode" in model:
        require(isinstance(model["mode"], str) and bool(model["mode"].strip()), "Invalid mode")
    rule = model.get("source_size_rule", "selectable")
    require(rule in ("selectable", "inherits_input"), "Unsupported source size rule")
    require(any("video_references" in m["roles"] for m in model["medias"]),
            "Motion video unsupported")
    refs = needs.get("references", 1)
    takes = needs.get("takes", 1)
    require(type(refs) is int and refs in (1, 2) and refs <= model["max_videos"],
            "Unsupported number of videos")
    require(type(takes) is int and 1 <= takes <= model["max_takes"], "Unsupported take count")
    durations = reference_lengths(model, refs)
    if "image_counts" in needs and "shot_seconds" in needs and needs["image_counts"]:
        require(len(needs["image_counts"]) == len(needs["shot_seconds"]), "Image counts must match shots")
    media_limits(model, refs, needs.get("image_counts", []))
    if rule == "inherits_input":
        require("preview_size" in needs, "Verify input-derived native size from the rendered preview")
    require(durations and all(t in durations for t in needs.get("shot_seconds", [])),
            "Unsupported shot or combined reference duration")
    aspect_filter = needs.get("aspect_ratio")
    if "delivery" in needs and aspect_filter:
        pixels(needs["delivery"], aspect_filter)
    choices = []
    for parameter in model["parameters"]:
        if parameter["name"] != "resolution":
            continue
        for quality in parameter["options"]:
            if "resolution" in needs and needs["resolution"] != quality:
                continue
            for aspect in model["ratios"]:
                if "aspect_ratio" in needs and needs["aspect_ratio"] != aspect:
                    continue
                size = model["pixels"].get(quality, {}).get(aspect)
                if size is None or ("source" in needs and size != needs["source"]):
                    continue
                pixels(size, aspect)
                if rule == "inherits_input" and size != needs["preview_size"]:
                    continue
                if "delivery" in needs:
                    w, h = needs["delivery"]
                    if w*size[1] != h*size[0]:
                        continue
                    pixels(needs["delivery"], aspect)
                row = dict(connector=model["connector"], tool=model["tool"],
                           provider=model["provider"], model=model["id"],
                           resolution=quality, source=size, aspect_ratio=aspect,
                           references=refs, takes=takes, shot_options=durations, unit=model["unit"],
                           max_videos=model["max_videos"], max_takes=model["max_takes"],
                           max_reference_seconds=model["max_reference_seconds"], quote="pending")
                if "mode" in model:
                    row["mode"] = model["mode"]
                row["source_size_rule"] = rule
                if row not in choices:
                    choices.append(row)
    require(choices, "No verified native size at this quality and aspect")
    return choices


def menu(models, needs):
    options, skipped = [], []
    for m in models:
        try:
            options.extend(combinations(m, needs))
        except (ValueError, TypeError, KeyError, AttributeError) as exc:
            skipped.append({"model": m.get("id", "unknown") if isinstance(m, dict) else "unknown",
                            "reason": str(exc)})
    return {"choices": options, "skipped": skipped, "fallback": "offline-preview",
            "next": "ask_user" if options else "offer_offline_or_connection"}


FIELDS = ("connector", "tool", "provider", "model", "resolution", "source",
          "aspect_ratio", "delivery", "style", "takes", "unit")


def select(model, needs, choice):
    """Use exact selection fields rather than menu numbers that can change on refresh."""
    required = ("connector", "tool", "provider", "model", "resolution", "source",
                "aspect_ratio", "delivery", "style", "takes")
    if "mode" in model:
        required += ("mode",)
    require(all(k in choice for k in required), "Incomplete selection")
    require(choice.get("mode") == model.get("mode"), "Different mode")
    require(type(choice["style"]) is bool and type(choice["takes"]) is int, "Check style and takes")
    pixels(choice["delivery"], choice["aspect_ratio"])
    require("delivery" not in needs or needs["delivery"] == choice["delivery"],
            "Delivery changed")
    constraints = dict(needs)
    for key, value in (("references", 1 + int(choice["style"])), ("takes", choice["takes"])):
        require(key not in needs or needs[key] == value, "Changed " + key)
        constraints[key] = value
    require(any(all(row[k] == choice[k] for k in required if k not in ("style","delivery"))
                for row in combinations(model, constraints)), "Unavailable selection")
    fields = FIELDS + (("mode",) if "mode" in model else ())
    return {k: model["unit"] if k == "unit" else choice[k] for k in fields}


def validate(request, seconds, preview_size=None, image_counts=None):
    spec = request["settings"]
    chosen = request.get("selection")
    require(isinstance(chosen, dict), "Choose site, connector, model and quality first")
    needs = {"shot_seconds": seconds}
    if preview_size is not None:
        needs["preview_size"] = preview_size
    if image_counts is not None:
        needs["image_counts"] = image_counts
    current = select(request["capabilities"], needs, spec)
    require(chosen == current, "Selected route changed. Ask the user to choose again.")
    return current


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=["discover", "menu", "select"])
    cli.add_argument("snapshot")
    cli.add_argument("--choice")
    args = cli.parse_args()
    data = read(args.snapshot)
    if args.action == "discover":
        result = discover(data["tools"])
    elif args.action == "menu":
        result = menu(data["models"], data.get("needs", {}))
    else:
        require(args.choice, "Provide the user's exact selection with --choice")
        choice = read(args.choice)
        matches = [m for m in data["models"] if
                   (m.get("connector"), m.get("tool"), m.get("provider"), m.get("id")) ==
                   tuple(choice[k] for k in ("connector", "tool", "provider", "model"))
                   and m.get("mode") == choice.get("mode")]
        require(len(matches) == 1, "Missing or ambiguous model route")
        result = select(matches[0], data.get("needs", {}), choice)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (TypeError, ValueError, KeyError, OSError) as exc:
        raise SystemExit(f"Blocked: {exc}") from exc
