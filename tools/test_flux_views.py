"""ローカルモデルを起動せずに参照先と生成条件を検査する。"""

import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import flux_views as views


class ViewTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.src = self.root / "source.png"
        views.Image.new("RGB", (8, 8), "white").save(self.src)
        self.facts = {"head": "hair", "body": "cape"}

    def prepare(self, refs, model="4b"):
        with patch.object(views.menu, "COMFY", self.root):
            views.prepare(self.root, self.facts, refs, 731601, model)
        return json.loads((self.root / "plan.json").read_text(encoding="utf8"))

    def test_front_only(self):
        plan = self.prepare({"source": self.src})
        self.assertEqual(len(plan["views"]), 11)
        self.assertEqual({p.name for p in self.root.glob("*.api.json")},
                         {"head-front.api.json", "body-front.api.json"})
        self.assertEqual(sum(not row["missing"] for row in plan["views"]), 2)
        self.assertNotIn("cape", plan["views"][0]["prompt"])
        self.assertFalse(views.handoff(plan["images"])["parts"]["head"]["single_view_available"])

    def test_handoff(self):
        data = views.handoff({"head-front": "h", "head-right": "r", "body-left": "l",
                              "scale-front": "s", "source": "original"})
        self.assertEqual(data["parts"]["head"]["files"], {"image": "h", "image_right": "r"})
        self.assertFalse(data["parts"]["body"]["single_view_available"])
        self.assertFalse(data["parts"]["head"]["four_views_available"])
        self.assertEqual(data["scale_only"], {"scale-front": "s"})

    def test_approved_references(self):
        paths = {"source": self.src}
        for i, (name, _, _) in enumerate(views.plan(self.facts)):
            paths[name] = self.root / (name + ".png")
            views.Image.new("RGB", (8, 8), (i, 0, 0)).save(paths[name])
        plan = self.prepare(paths, "9b")
        self.assertEqual(len(list(self.root.glob("*.api.json"))), 11)
        for name, refs in (("body-left", ["body-front"]), ("head-right", ["head-front"]),
                           ("scale-right", ["head-right", "body-right", "scale-front"])):
            g = json.loads((self.root / f"{name}.api.json").read_text())
            self.assertEqual(g["1"]["class_type"], "UnetLoaderGGUF")
            self.assertEqual(g["19"]["inputs"]["noise_seed"], 731601)
            link = g["16"]["inputs"]["positive"]
            for ref in reversed(refs):
                inputs = g[link[0]]["inputs"]
                load = g[inputs["latent"][0]]["inputs"]["pixels"][0]
                self.assertEqual(g[load]["inputs"]["image"], plan["images"][ref])
                link = inputs["conditioning"]
            self.assertEqual(link, ["4", 0])
        self.assertIn("screen right", (self.root / "head-right.api.json").read_text())
        self.assertIn("screen left", (self.root / "body-left.api.json").read_text())
        self.assertTrue(views.handoff(plan["images"])["parts"]["head"]["four_views_available"])

    def test_identical_content_is_flagged_across_directions(self):
        refs = {"source": self.src}
        for name in views.VIEWS:
            p = self.root / (name + ".png")
            p.write_bytes(self.src.read_bytes())
            refs["head-" + name] = p
        part = views.handoff(self.prepare(refs)["images"])["parts"]["head"]
        self.assertEqual(len(part["duplicate_fields"]), 4)
        self.assertEqual(part["missing"], [])
        self.assertFalse(part["four_views_available"])

    def test_bad_guide_leaves_no_input_or_workflow(self):
        bad = self.root / "depth.png"
        for payload in (b"not a PNG", self.src.read_bytes()[:45]):
            bad.write_bytes(payload)
            with patch.object(views.menu, "COMFY", self.root), self.assertRaises(ValueError):
                views.prepare(self.root, self.facts, {"source": self.src}, 1, "4b", {"head-front": bad})
            self.assertFalse((self.root / "input").exists())
            self.assertFalse(list(self.root.glob("*.api.json")))

    def test_bad_mapping_stops_before_ollama(self):
        path = self.root / "approved.json"
        out = self.root / "out"
        argv = ["flux_views", str(self.src), str(out), "--approved", str(path), "--notes", str(path)]
        for body in ('{"source":"a.png"}', '{"head-right":"a.png","head-right":"b.png"}',
                     '{"wrong":"a.png"}'):
            path.write_text(body, encoding="utf8")
            with patch.object(sys, "argv", argv), patch.object(views.menu, "ensure_ollama") as start, \
                    redirect_stderr(StringIO()), self.assertRaises(SystemExit) as stop:
                views.main()
            self.assertEqual(stop.exception.code, 2)
            start.assert_not_called()
            self.assertFalse(out.exists())

    def test_depth_is_never_an_approval(self):
        with patch.object(views.menu, "COMFY", self.root):
            views.prepare(self.root, self.facts, {"source": self.src}, 1, "4b",
                          {"head-front": self.src, "head-right": self.src})
        graph = json.loads((self.root / "head-front.api.json").read_text())
        self.assertIn("Image 2 is a depth guide", graph["4"]["inputs"]["text"])
        self.assertEqual(graph["35"]["inputs"]["conditioning"], ["32", 0])
        self.assertFalse((self.root / "head-right.api.json").exists())
        data = json.loads((self.root / "views-3d.json").read_text(encoding="utf8"))
        self.assertEqual(data["parts"]["head"]["files"], {})

    def test_incomplete_response(self):
        with patch.object(views.api, "request", return_value={"done": True, "done_reason": "length"}):
            with self.assertRaises(ValueError):
                views.describe("観察", "gemma4:e4b")
        with self.assertRaises(ValueError):
            views.validate({"head": "", "body": "cape"})

    def test_retry_same_output_after_failure(self):
        path = self.root / "facts.json"
        out = self.root / "out"
        argv = ["flux_views", str(self.src), str(out), "--facts", str(path)]
        with patch.object(sys, "argv", argv), patch.object(views.menu, "COMFY", self.root), \
                redirect_stderr(StringIO()):
            path.write_text("{}", encoding="utf8")
            with self.assertRaises(SystemExit):
                views.main()
            self.assertFalse(out.exists())
            path.write_text(json.dumps(self.facts), encoding="utf8")
            with patch.object(views, "workflow", side_effect=ValueError("試験用の中断")), \
                    self.assertRaises(ValueError):
                views.main()
            self.assertFalse(out.exists())
            views.main()
            self.assertTrue((out / "plan.json").is_file())
            with self.assertRaises(SystemExit):
                views.main()

    def test_reject_animated_png(self):
        first = views.Image.new("RGB", (8, 8), "red")
        second = views.Image.new("RGB", (8, 8), "blue")
        first.save(self.src, save_all=True, append_images=[second])
        with self.assertRaisesRegex(ValueError, "静止"):
            self.prepare({"source": self.src})


if __name__ == "__main__":
    unittest.main()
