import copy
import json
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path


import deliver
import handoff
import kimframe as k
import media
import studio



def fixture():
    return media.read(k.ROOT.parent / "references/keeper.json")


class Checks(unittest.TestCase):
    def test_turn_and_arc(self):
        shot = fixture()["shots"][0]
        _, eye, _, light = k.pose(shot, .5)
        shot.update(turn=.4, arc=.2)
        _, eye2, _, light2 = k.pose(shot, .5)
        self.assertAlmostEqual(eye2[0]-eye[0], .4)
        self.assertAlmostEqual(light2[1]-light[1], .2)

    def test_retime(self):
        rows = [{"end": 6}]
        self.assertEqual(list(deliver.indices(rows, [[3, 0, 2], [6, 2, 0]])), [0,1,2,2,1,0])
        for invalid in ([], [[5,0,4]], [[6,0,6]], [[1,1,3],[6,2,5]]):
            with self.assertRaises(ValueError):
                list(deliver.indices(rows, invalid))

    def test_unsafe_cost(self):
        for cost in ("NaN","Infinity","-1",.5,True,"1e3"):
            with self.assertRaises(ValueError):
                handoff.amount(cost)

    def test_no_direct_spend(self):
        result = subprocess.run([sys.executable, "-B", str(k.ROOT/"higgsfield.py"), "--submit"],
                                capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b"retired", result.stderr)


class Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.base = Path(cls.tmp.name)
        cls.root = cls.base / "render"
        film = fixture()
        film["size"] = [72,128]
        film["production"] = dict(title="<Keeper>", logline="A light answers.", intention="Hold for relief.")
        for shot in film["shots"]:
            shot.update(heading="INT. STATION - NIGHT", screenplay=shot["action"], lighting="Lamp key")
        from test_intake import answered
        brief=answered(cls.base/"brief",film)
        k.build(film, cls.root,brief=brief)
        # Synthetic PNG placeholders exercise validation only. No real handoff.
        for i, path in enumerate((cls.root / "art").glob("*.txt")):
            subprocess.run(["ffmpeg","-loglevel","error","-f","lavfi","-i",
                            f"color=c=0x{i*987032:06x}:s=72x128","-frames:v","1",
                            str(path.with_suffix(".png"))],check=True)
        studio.publish(cls.root)
        studio.decide(cls.root, "yes", "Show video options")
        cls.req = media.read(k.ROOT.parent / "references/request.example.json")
        cls.req["expires"] = int(time.time()) + 1800
        cls.req["capabilities"].update(status="verified", valid_until=cls.req["expires"])
        for name, entry in cls.req["uploads"].items():
            entry["sha256"] = media.sha(cls.root/name/"reference.mp4")

    def setUp(self):
        self.r = copy.deepcopy(self.req)

    def test_studio_book(self):
        html = (self.root/studio.BOOK).read_text(encoding="utf8")
        self.assertIn("&lt;Keeper&gt;", html)
        self.assertNotIn("<Keeper>", html)
        self.assertIn("INT. STATION", (self.root/"screenplay.txt").read_text())
        self.assertEqual(media.read(self.root/"shotlist.json")[1]["end"], 192)
        import re
        for path in re.findall(r'(?:src|href)="([^"]+)"', html):
            self.assertTrue((self.root/path).is_file(), path)
        for name in ("cast-mina", "faces-mina", "board-01", "board-02", "shot-02/reference.mp4"):
            self.assertIn(name, html)

    def test_scene_data(self):
        scene = media.read(self.root/"scene.json")
        self.assertNotIn("answers", scene)
        self.assertNotIn("idea", scene)
        self.assertEqual(scene["world"], fixture()["world"])
        self.assertEqual(scene["shots"][0]["eye"], fixture()["shots"][0]["eye"])

    def test_studio_decision(self):
        other = self.base / "second"
        shutil.copytree(self.root, other)
        old = (other/studio.REPLY).read_bytes()
        studio.publish(other)
        with self.assertRaisesRegex(ValueError, "Wait"):
            handoff.prepare(other, {})
        (other/studio.REPLY).write_bytes(old)
        with self.assertRaisesRegex(ValueError, "not approved"):
            handoff.prepare(other, {})
        for choice in ("no", "revise"):
            studio.decide(other, choice, "Please stop")
            with self.assertRaisesRegex(ValueError, "not approved"):
                handoff.prepare(other, {})
            with self.assertRaisesRegex(ValueError, "fresh"):
                studio.decide(other, "yes", "Change")
        (other/studio.BOOK).write_text("changed")
        with self.assertRaisesRegex(ValueError, "Review changed"):
            handoff.prepare(other, {})

    def test_changed_sheet(self):
        other = self.base / "changed"
        shutil.copytree(self.root, other)
        a, b = [other/"art"/f"board-0{i}.png" for i in (1, 2)]
        a_bytes = a.read_bytes()
        a.write_bytes(b.read_bytes())
        b.write_bytes(a_bytes)
        with self.assertRaisesRegex(ValueError, "Stale review"):
            handoff.prepare(other, self.r)
        (other/studio.REPLY).unlink()
        with self.assertRaisesRegex(ValueError, "Stale review"):
            studio.decide(other, "yes", "Proceed")

    def test_valid_and_replay(self):
        packet = handoff.prepare(self.root, self.r)
        self.assertEqual(len(packet["jobs"]), 2)
        token = handoff.digest(packet)
        ledger = self.base/"ledger"
        for key, new in (("resolution","1080p"),("takes",2),("model","other"),("voice","new")):
            changed = copy.deepcopy(packet)
            changed["settings"][key] = new
            with self.assertRaises(ValueError):
                handoff.reserve(changed, token, ledger)
        handoff.reserve(packet, token, ledger)
        with self.assertRaisesRegex(ValueError, "already reserved"):
            handoff.reserve(packet, token, ledger)

    def test_one_shot(self):
        self.r["settings"]["shots"]=["shot-02"]
        self.r["per_take"].pop("shot-01")
        self.r["quoted_total"]="1.25"
        jobs=handoff.prepare(self.root,self.r)["jobs"]
        self.assertEqual([j["shot"] for j in jobs], ["shot-02"])

    def test_no_art(self):
        sheet = self.root/"art/cast-mina.png"
        data = sheet.read_bytes()
        try:
            sheet.unlink()
            with self.assertRaisesRegex(ValueError, "Missing visual"):
                handoff.prepare(self.root, self.r)
        finally:
            sheet.write_bytes(data)

    def test_reject(self):
        for key, value in (("source",[1080,1920]),("provider","other"),("model","other"),
                           ("style", True),("takes",3),("soundtrack","vocals"),
                           ("ceiling","0.001"),("resolution","1080p")):
            req = copy.deepcopy(self.r)
            req["settings"][key] = value
            with self.subTest(key=key), self.assertRaises((ValueError, KeyError)):
                handoff.prepare(self.root, req)

    def test_quote(self):
        for key, value in (("expires",0),("unit","other"),("quoted_total","3.7")):
            with self.assertRaises(ValueError):
                handoff.prepare(self.root, dict(self.r, **{key:value}))

    def test_bad_model(self):
        for key, value in (("medias",[]),("durations",[5]),("max_reference_seconds",1)):
            req = copy.deepcopy(self.r)
            req["capabilities"][key] = value
            with self.assertRaises(ValueError):
                handoff.prepare(self.root, req)

    def test_reference_integrity(self):
        for key, value in (("motion","https://invalid.test/file"),("motion","video-2"),
                           ("sha256","old")):
            req = copy.deepcopy(self.r)
            req["uploads"]["shot-01"][key] = value
            with self.assertRaises(ValueError):
                handoff.prepare(self.root, req)

    def test_dual_video(self):
        self.r["settings"]["style"] = self.r["selection"]["style"] = True
        for i in [1,2]:
            name = "shot-0"+str(i)
            style = self.root / name / "style.mp4"
            shutil.copyfile(self.root / ("shot-0"+str(3-i)) / "reference.mp4", style)
            self.r["uploads"][name].update(style="style-"+str(i),style_sha256=media.sha(style))
        self.assertEqual([m["role"] for m in handoff.prepare(self.root,self.r)["jobs"][0]["medias"]],
                         ["motion","style"])
        self.r["uploads"]["shot-01"]["style_sha256"] = "wrong"
        with self.assertRaises(ValueError):
            handoff.prepare(self.root, self.r)

    def test_reference_image_limits(self):
        self.r["capabilities"].update(max_images=1, max_total_media=2)
        with self.assertRaisesRegex(ValueError, "image_refs"):
            handoff.prepare(self.root, self.r)
        image = {"value": "image-1", "sha256": "a"*64}
        self.r["extra"] = {"image_refs": {"shot-01": [image], "shot-02": []}}
        self.assertEqual(len(handoff.prepare(self.root,self.r)["jobs"]), 2)
        self.r["extra"]["image_refs"]["shot-01"].append(dict(image, value="image-2"))
        with self.assertRaisesRegex(ValueError, "Too many reference images"):
            handoff.prepare(self.root, self.r)
        self.r["capabilities"]["max_images"] = 3
        with self.assertRaisesRegex(ValueError, "Combined media count"):
            handoff.prepare(self.root, self.r)

    def test_bad_timeline(self):
        path = self.root/"timeline.json"
        data = path.read_bytes()
        try:
            rows = media.read(path)
            rows[1]["start"] += 1
            path.write_text(json.dumps(rows))
            with self.assertRaises(ValueError):
                media.timeline(self.root)
        finally:
            path.write_bytes(data)

    def test_art_transfer(self):
        dest = self.base / "copy"
        p = media.read(self.root / "film.json")
        k.build(p, dest, plan=True, art_from=self.root, brief=media.read(self.root/'brief.json'))
        self.assertEqual(media.sha(self.root / "art/cast-mina.png"), media.sha(dest / "art/cast-mina.png"))

    def test_delivery(self):
        source = self.root/"preview.mp4"
        with self.assertRaises(ValueError):
            deliver.package(self.root, source, self.base/"bad", [72,128], True)
        report = deliver.package(self.root, source, self.base/"out", [72,128], False,
                                 True, [[96,95,0],[192,96,191]], True, True)
        self.assertEqual(len(report), 4)
