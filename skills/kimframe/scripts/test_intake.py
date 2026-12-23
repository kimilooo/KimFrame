import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import intake
import kimframe
from media import read

SCRIPTS = Path(__file__).resolve().parent
EXAMPLE = SCRIPTS.parent / "references/keeper.json"


def answered(folder, film):
    intake.start(folder, "Test film")
    data = read(folder / "reply.json")
    data.update(reply="\n".join(film["answers"]), slots=[{"user": x} for x in film["answers"]])
    (folder/"reply.json").write_text(json.dumps(data), encoding="utf8")
    film.update(intake.complete(folder))
    return intake.load_brief(folder)


class Interview(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.project = self.root / "project"
        self.idea = "ye baghboon roye mah gol mikare"

    def cli(self, *args):
        return subprocess.run([sys.executable, "-B", str(SCRIPTS/"kimframe.py"), *args],
                              capture_output=True, text=True)

    def test_first_turn_stops(self):
        proc = self.cli("start", self.project, "--idea", self.idea, "--language", "fa")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("WAITING_FOR_USER", proc.stdout)
        self.assertEqual(proc.stdout.count("?"), 10)
        self.assertNotRegex(proc.stdout.lower(), r"mcp|provider|model|quality|resolution|spending")
        self.assertIn("prop", intake.questions()[7])
        self.assertEqual({x.name for x in self.project.iterdir()}, {"interview.json","reply.json"})
        self.assertNotEqual(self.cli("answer", self.project).returncode, 0)
        self.assertFalse((self.project/"film.json").exists())

    def test_copied_answers_blocked(self):
        for mode in ("plan","previs"):
            proc = self.cli(mode, EXAMPLE, self.root/mode)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("Interview required", proc.stderr)
            self.assertFalse((self.root/mode).exists())

    def test_demo_cannot_be_repurposed(self):
        film = read(EXAMPLE)
        film["shots"][0]["action"] = self.idea
        with self.assertRaisesRegex(ValueError, "unchanged"):
            kimframe.build(film, self.root/"wrong", True, demo=True)
        self.assertFalse((self.root/"wrong").exists())

    def test_demo_has_no_handoff(self):
        import handoff
        path = self.root/"smoke"
        kimframe.build(read(EXAMPLE), path, True, demo=True)
        with self.assertRaisesRegex(ValueError,"Interview required"):
            handoff.review(path)

    def test_partial_and_delegation(self):
        intake.start(self.project,self.idea)
        path = self.project/"reply.json"
        data = read(path)
        data["reply"] = "vertical, choose the rest"
        data["slots"][2] = {"user":"vertical"}
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError,"Missing answers"):
            intake.complete(self.project)
        self.assertFalse((self.project/"brief.json").exists())
        data["slots"] = [x or {"delegated":"choose the rest"} for x in data["slots"]]
        path.write_text(json.dumps(data))
        proc = self.cli("answer",self.project)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        draft = read(self.project/"film.json")
        self.assertEqual(draft["answers"][2],"vertical")
        self.assertNotIn("shots", draft)
        self.assertNotEqual(self.cli("answer",self.project).returncode, 0)

    def test_no_made_up_answers(self):
        intake.start(self.project, self.idea)
        path = self.project/"reply.json"
        data = read(path)
        for source in ("delegated","user"):
            data.update(reply="ten seconds", slots=[{source:"not supplied"}]*10)
            path.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                intake.complete(self.project)

    def test_other_project(self):
        film = read(EXAMPLE)
        brief = answered(self.project, film)
        for key in ("idea","project_id","language","answers"):
            with self.assertRaises(ValueError):
                intake.check(dict(film, **{key:"changed"}),brief)
        other = self.root/"new"
        intake.start(other, self.idea)
        (other/"reply.json").write_bytes((self.project/"reply.json").read_bytes())
        with self.assertRaisesRegex(ValueError, "another project"):
            intake.complete(other)

class RuntimeTests(unittest.TestCase):
    def test_unavailable_renderer_preserves_target(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"new project"
            with patch("kimframe.compile_renderer",return_value=(None,None)):
                with self.assertRaisesRegex(ValueError,"C[+][+] renderer"):
                    kimframe.build(read(EXAMPLE), path, demo=True)
            self.assertFalse(path.exists())
            kimframe.build(read(EXAMPLE), path, plan=True, demo=True)
            with self.assertRaisesRegex(ValueError,"already exists"):
                kimframe.build(read(EXAMPLE), path, plan=True, demo=True)

    def test_windows_bom(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"test file.json"
            path.write_text('{"value":"ok"}',encoding="utf-8-sig")
            self.assertEqual(read(path)["value"],"ok")

    def test_real_probe(self):
        from preflight import probe
        self.assertEqual(probe("local")["next_step"],"local_toolchain_ready")

    def test_short_binary_stream_rejected(self):
        from unittest.mock import patch
        from preflight import compile_renderer
        with patch("preflight.run", return_value=b"ok"), patch("preflight.shutil.which", return_value="fake"):
            self.assertEqual(compile_renderer(Path("test")), (None, None))
