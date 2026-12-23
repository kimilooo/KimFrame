"""Assemble a local production book and record the later decision about video options."""
import argparse
import subprocess
import uuid
from html import escape
from pathlib import Path

import art
import intake
import kimframe
from media import read, require, sha, timeline, verify, probe

BOOK = "review.html"
STATE = "review.json"
REPLY = "video-decision.json"


def review(root):
    p, rows = timeline(root)
    intake.check(p, intake.load_brief(root))
    kimframe.validate(p)
    design = art.compile_art(p)
    require(design, "Production requires art and stage data")
    require("production" in p, "Write the screenplay and direction before review")
    bound = read(root / "render.json")
    expected = ["screenplay.txt", "shotlist.json", "scene.json", "film.json", "timeline.json", "camera.json", "script.txt", "preview.mp4",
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
    return {"render": intake.digest(bound), "art": images}


def book(root):
    film, rows = timeline(root)
    production = film["production"]
    title = escape(production["title"])
    fps = film["fps"]
    parts = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>KimFrame · """ + title + """</title><style>
*{box-sizing:border-box}body{max-width:1240px;margin:auto;padding:4vw;background:#11121a;color:#f3eee6;font:16px/1.55 system-ui}
h1{font:clamp(36px,6vw,80px)/1.1 Georgia;margin:.4em 0}h2{border-top:1px solid #514958;padding-top:1em;margin:2em 0 1em}
h3,small,a,b{color:#dfc1ff}a{margin-right:1em}a:focus,a:hover{color:white}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(310px,100%),1fr));gap:1.5em}
article,figure,pre{background:#20212c;margin:0;padding:1em;break-inside:avoid}
img,video{width:100%;max-height:56vh;object-fit:contain;display:block;background:#0b0b10}
pre{white-space:pre-wrap;overflow-wrap:anywhere;font:16px/1.6 monospace;break-inside:auto}
p{overflow-wrap:anywhere}figure a{margin:0}figcaption{padding-top:.6em}
.frames{display:flex;gap:2px}.frames img{width:33%}
@media print{body,article,figure,pre{background:white;color:black}video,nav{display:none}h3,small,a,b{color:#444}h2{break-after:avoid}}
</style><body><small>KIMFRAME &nbsp; / &nbsp; PREPRODUCTION</small>""",
             f'<h1 dir="auto">{title}</h1><p dir="auto">{escape(production["logline"])}</p>',
             f'<p dir="auto">{escape(production["intention"])}</p>',
             f'<p>{len(rows)} shots · {fps} fps · {film["total_frames"]/fps:.3f} s</p>',
             '<nav><a href="screenplay.txt">Screenplay</a><a href="shotlist.json">Shot list</a>'
             '<a href="script.txt">Cue sheet</a><a href="camera.json">Camera path</a>'
             '<a href="scene.json">Scene data</a><a href="scene.cpp">C++ source</a><a href="preview.mp4">Preview</a></nav>',
             '<h2>01 &nbsp; Screenplay</h2><pre dir="auto">',
             escape((root/"screenplay.txt").read_text(encoding="utf8")), '</pre>']
    sheets, _ = art.compile_art(film)
    for label, keys in (("02 &nbsp; Cast, expression &amp; wardrobe", ("cast-", "faces-", "look-")),
                        ("03 &nbsp; Look &amp; locations", ("style", "set-"))):
        group = [name for name in sheets if name.startswith(keys)]
        if group:
            parts.append(f"<h2>{label}</h2><section>")
            for name in group:
                path = "art/" + name + ".png"
                parts.append(f'<figure><a href="{path}"><img src="{path}" alt="{name}"></a>'
                             f'<figcaption>{name}</figcaption></figure>')
            parts.append("</section>")
    parts.append("<h2>04 &nbsp; Storyboard &amp; shot direction</h2><section>")
    for i, (row, shot) in enumerate(zip(rows, film["shots"]), 1):
        key = row["shot"]
        parts.append(f'<article><small>{key} · {row["start"]/fps:.3f} – {row["end"]/fps:.3f} s</small>'
                     f'<h3 dir="auto">{escape(shot["heading"])}</h3>'
                     f'<img src="art/board-{i:02}.png" alt="Storyboard {i}">')
        for field in ("purpose", "action", "camera", "lighting", "sound", "cut"):
            parts.append(f'<p><b>{field.title()}</b> &nbsp; <bdi>{escape(shot[field])}</bdi></p>')
        parts.append(f'<p>{shot["vfov"]}° vertical field of view · {row["end"]-row["start"]} frames</p>')
        parts.append('<div class="frames">' + ''.join(
            f'<img src="{key}/{pose}.png" alt="{pose}">' for pose in ("first","mid","last")) + '</div>')
        parts.append(f'<a href="{key}/reference.mp4">Motion</a><a href="{key}/prompt.txt">Prompt</a></article>')
    parts.append('</section><h2>05 &nbsp; Silent 3D blocking</h2>'
                 '<video controls preload="metadata" src="preview.mp4"></video></body></html>')
    return ''.join(parts)


def publish(root):
    evidence = review(root)
    html = book(root)
    # Every new presentation supersedes the earlier response, even on identical files.
    (root/REPLY).unlink(missing_ok=True)
    (root/STATE).unlink(missing_ok=True)
    (root/BOOK).write_text(html, encoding="utf8")
    intake.write_new(root/STATE, {"edition": uuid.uuid4().hex, "book": sha(root/BOOK),
                                  "evidence": intake.digest(evidence)})


def current(root):
    require((root/STATE).is_file() and (root/BOOK).is_file(), "Present the studio review first")
    state = read(root/STATE)
    require(state["book"] == sha(root/BOOK), "Review changed. Present it again.")
    return state


def match(root, proof, decision):
    state = current(root)
    require(state["evidence"] == intake.digest(proof) and
            decision["review"] == intake.digest(state), "Stale review. Present it again.")
    require(read(root/REPLY) == decision, "Decision changed. Stop.")


def permission(root):
    state = current(root)
    require((root/REPLY).is_file(), "Wait for the user's video decision")
    reply = read(root/REPLY)
    require(reply.get("choice") == "yes" and reply.get("review") == intake.digest(state)
            and intake.nonempty(reply.get("reply_digest")), "Video options were not approved")
    return reply


def decide(root, choice, reply):
    require(choice in ("yes","no","revise") and intake.nonempty(reply), "Record the actual later reply")
    # Withdrawal must also work when source media has already changed.
    if choice != "yes":
        (root/REPLY).unlink(missing_ok=True)
    state = current(root)
    if choice == "yes":
        require(not (root/REPLY).exists(), "Present a fresh review before changing this decision")
        require(intake.digest(review(root)) == state["evidence"], "Stale review. Present it again.")
    intake.write_new(root/REPLY, {"review": intake.digest(state), "choice": choice,
                                  "reply_digest": intake.digest(reply.strip())})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("review").add_argument("root", type=Path)
    vote = commands.add_parser("decide")
    vote.add_argument("root", type=Path)
    vote.add_argument("choice", choices=["yes","no","revise"])
    vote.add_argument("--reply", required=True)
    args = parser.parse_args()
    try:
        if args.action == "review":
            publish(args.root)
            print("WAITING_FOR_USER — Show review.html, the sheets and preview. Ask whether to explore MCP video, keep the package or revise.")
        else:
            decide(args.root, args.choice, args.reply)
            print({"yes":"VIDEO_OPTIONS_ONLY — No transfer or spending authorized.",
                   "no":"OFFLINE — Keep the reviewed package.",
                   "revise":"REVISE — Make a new edition and present it again."}[args.choice])
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
