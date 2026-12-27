"""ローカルモデルを起動せずに参照先と生成条件を検査する。"""

import json
import sys
import tempfile
import unittest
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
        self.src.write_bytes(b"source")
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
        for name, _, _ in views.plan(self.facts):
            paths[name] = self.root / (name + ".png")
            paths[name].write_bytes(name.encode())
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


if __name__ == "__main__":
    unittest.main()
