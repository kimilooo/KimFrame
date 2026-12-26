import copy
import time
import unittest
from pathlib import Path
from media import read
from routes import discover, menu, select, validate


class RoutingTests(unittest.TestCase):
    def setUp(self):
        self.req = read(Path(__file__).resolve().parents[1] / "references/request.example.json")
        self.choice = self.req["selection"]
        self.model = self.req["capabilities"]
        self.model.update(status="verified", valid_until=int(time.time())+600)

    def test_discovery_is_not_authentication(self):
        hints = discover(["a__models_get", {"name":"b__generate_video"}, "c__get_price"])
        self.assertEqual(hints["status"], "unverified")
        self.assertEqual(hints["hints"]["video"], ["b__generate_video"])

    def test_offline(self):
        for models in ([], [dict(self.model,status="installed")], [dict(self.model,valid_until=0)],
                       [dict(self.model,medias=[])], [{}]):
            self.assertEqual(menu(models,{})["next"], "offer_offline_or_connection")

    def test_two_sites_same_model(self):
        other = dict(self.model, provider="alt", connector="alt-mcp")
        choices = menu([self.model,other], {})["choices"]
        self.assertEqual([c["provider"] for c in choices], ["demo","alt"])
        self.assertEqual(len(menu([self.model,other], {"provider":"alt"})["choices"]), 1)
        with self.assertRaises(ValueError):
            select(other, {}, self.choice)

    def test_shot_constraints(self):
        for needs in ({"references":2,"shot_seconds":[5]}, {"resolution":"1080p"},
                      {"source":[1080,1920]}, {"aspect_ratio":"16:9"}, {"takes":2}):
            self.assertFalse(menu([self.model],needs)["choices"])
        self.assertEqual(len(menu([self.model],{"references":2,"shot_seconds":[4,4]})["choices"]),1)
        self.model["max_reference_seconds"]=6
        self.assertFalse(menu([self.model],{"references":2,"shot_seconds":[4]})["choices"])

    def test_no_silent_choice(self):
        self.assertEqual(select(self.model, {}, self.choice), self.choice)
        for key in self.choice.keys()-{"unit"}:
            missing = self.choice.copy()
            del missing[key]
            with self.assertRaises(ValueError):
                select(self.model, {}, missing)

    def test_selection_bound_to_request(self):
        self.assertEqual(validate(self.req,[4]), self.choice)
        for key in ("connector","tool","provider","model","resolution","delivery","source","unit"):
            changed = copy.deepcopy(self.req)
            changed["selection"][key]="different"
            with self.assertRaises(ValueError):
                validate(changed,[4])
        self.req.pop("selection")
        with self.assertRaises(ValueError):
            validate(self.req,[4])

    def test_export_aspect(self):
        self.assertFalse(menu([self.model], {"delivery":[1280,720]})["choices"])
        menu_item = menu([self.model], {"delivery":[1080,1920]})["choices"][0]
        self.assertEqual(menu_item["max_videos"], 2)
        self.assertEqual(menu_item["quote"], "pending")

    def test_native_independent_of_export(self):
        c = dict(self.choice, delivery=[1080,1920])
        self.assertEqual(select(self.model,{},c)["source"],[720,1280])
        with self.assertRaises(ValueError):
            select(self.model,{"delivery":[720,1280]},c)

    def test_mode_selection_and_drift(self):
        ref = dict(self.model, mode="reference")
        edit = dict(self.model, mode="edit", max_videos=1)
        self.assertEqual(len(menu([ref, edit], {})["choices"]), 2)
        self.assertFalse(menu([edit], {"mode":"reference"})["choices"])
        with self.assertRaises(ValueError):
            select(edit, {}, self.choice)
        choice = dict(self.choice, mode="edit")
        self.assertEqual(select(edit, {}, choice)["mode"], "edit")
        with self.assertRaises(ValueError):
            select(ref, {}, choice)
        with self.assertRaises(ValueError):
            select(self.model, {}, choice)
        self.assertFalse(menu([dict(self.model, max_total_media=0)], {})["choices"])

    def test_independent_ref_bounds_and_media_cap(self):
        model = dict(self.model, durations=[3,4,8.7,9,12],
                     min_reference_seconds=4, max_single_reference_seconds=8.7,
                     max_reference_seconds=30, max_images=20, max_total_media=20)
        for needs in ({"shot_seconds":[3]}, {"shot_seconds":[9]},
                      {"image_counts":[20]}, {"references":2, "image_counts":[19]}):
            self.assertFalse(menu([model], needs)["choices"])
        self.assertTrue(menu([model], {"shot_seconds":[4,8.7], "image_counts":[19,0]})["choices"])

    def test_source_inherited_resolution(self):
        model = dict(self.model, source_size_rule="inherits_input", mode="video_edit")
        self.assertFalse(menu([model], {})["choices"])
        self.assertFalse(menu([model], {"preview_size":[360,640]})["choices"])
        needs = {"preview_size":[720,1280]}
        self.assertTrue(menu([model], needs)["choices"])
        self.assertEqual(select(model, needs, dict(self.choice, mode="video_edit"))["source"], [720,1280])
