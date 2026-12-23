"""Project-scoped interview state. This checks records, not human identity."""
import hashlib
import json
import re
import uuid
from pathlib import Path

from media import read, require

DEMO_IDS = {
    "b7b49b3b00729ba43ffe04cfac0a0f37bb1789fb83414a3963195bc046deffa0",
    "ee140625b275124d15cc3b2fc053b681e7440f757bcaa15dcdcb067e55edcb38",
}
BLOCKED = ("Interview required. Run kimframe.py start NEW_DIR --idea IDEA, "
           "ask all ten questions and wait for a new user reply.")


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(",", ":"),
                                     allow_nan=False).encode()).hexdigest()


def write_new(path, data):
    with path.open("x", encoding="utf-8") as out:
        json.dump(data, out, ensure_ascii=False, indent=2)
        out.write("\n")


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def questions():
    guide = Path(__file__).resolve().parents[1] / "references" / "direction.md"
    section = guide.read_text(encoding="utf8").split("## Interview gate")[1].split("Stop here.")[0]
    items = re.findall(r"^(\d+)\. (.+)$", section, re.M)
    require([n for n, _ in items] == list(map(str, range(1, 11))), "Invalid interview guide")
    return [q for _, q in items]


def start(folder, idea, language="auto"):
    require(nonempty(idea) and nonempty(language), "Supply the user's idea and language")
    prompts = questions()
    project = {"project_id": uuid.uuid4().hex, "idea": idea.strip(), "language": language}
    folder.mkdir(parents=True, exist_ok=False)
    write_new(folder/"interview.json", dict(project, questions=prompts))
    write_new(folder/"reply.json", {"project_id": project["project_id"],
                                    "reply": "", "slots": [None]*10})
    return prompts


def complete(folder):
    session = read(folder/"interview.json")
    reply = read(folder/"reply.json")
    require(reply.get("project_id") == session["project_id"], "Reply belongs to another project")
    require(nonempty(reply.get("reply")) and reply["reply"].strip() != session["idea"].strip(),
            "Wait for the user's reply after asking the ten questions")
    slots = reply.get("slots")
    require(isinstance(slots, list) and len(slots) == 10, "Expected ten numbered slots")
    answers, origins, missing = [], [], []
    for n, slot in enumerate(slots, 1):
        if not isinstance(slot, dict) or set(slot) not in ({"user"}, {"delegated"}):
            missing.append(n)
            continue
        kind, value = next(iter(slot.items()))
        if not nonempty(value) or value.strip().lower() in {"?", "-", "...", "todo", "tbd"}:
            missing.append(n)
            continue
        if kind == "user":
            require(value.strip() in reply["reply"] or value.strip() in session["idea"],
                    f"Slot {n} must quote the idea or the user's reply")
        if kind == "delegated":
            require(value.strip() in reply["reply"], f"Slot {n} needs an explicit delegation quote")
        answers.append(value.strip())
        origins.append(kind)
    require(not missing, "Missing answers for slots " + ", ".join(map(str, missing)))
    require(any(a in reply["reply"] for a in answers), "No answer comes from the new reply")
    project = {key: session[key] for key in ("project_id", "idea", "language")}
    film = dict(project, answers=answers)
    record = dict(project, status="answered", answer_digest=digest(answers),
                  origins=origins, reply_digest=digest(reply["reply"].strip()))
    check(film, record)
    require(not (folder/"film.json").exists() and not (folder/"brief.json").exists(),
            "Already completed. Preserve the existing project.")
    write_new(folder/"brief.json", record)
    write_new(folder/"film.json", film)
    return film


def check(film, brief=None, demo=False):
    if demo:
        require(digest(film) in DEMO_IDS, "Demo mode only accepts an unchanged bundled example")
        return
    require(isinstance(brief, dict) and brief.get("status") == "answered", BLOCKED)
    require(re.fullmatch(r"[a-f0-9]{32}", str(brief.get("project_id", "")))
            and all(nonempty(brief.get(k)) and film.get(k) == brief[k]
                    for k in ("project_id", "idea", "language")), "Wrong project or idea")
    answers, origins = film.get("answers"), brief.get("origins")
    require(isinstance(answers, list) and len(answers) == 10 and all(map(nonempty, answers))
            and digest(answers) == brief.get("answer_digest"), "Answers differ from the interview")
    require(isinstance(origins, list) and len(origins) == 10
            and all(item in ("user", "delegated") for item in origins)
            and re.fullmatch(r"[a-f0-9]{64}", str(brief.get("reply_digest", ""))), BLOCKED)


def load_brief(folder):
    path = folder/"brief.json"
    require(path.is_file(), BLOCKED)
    return read(path)
