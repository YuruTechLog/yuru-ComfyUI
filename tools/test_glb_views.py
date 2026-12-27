"""深度の前後関係、回転方向と GLB の入力境界を確認する。"""

import json
import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glb_views as views

np = views.np


class ProjectionTests(unittest.TestCase):
    def test_nearest_surface_in_either_order(self):
        points = np.array([[-1, -1, 0], [1, -1, 0], [0, 1, 0]])
        vertices = np.vstack([points, points + [0, 0, 1]])
        faces = np.arange(6).reshape(2, 3)
        for order in (faces, faces[::-1]):
            image = views.project(vertices, order, 0, 4, 1, 10)
            self.assertEqual(image.getpixel((5, 5)), 255)
            self.assertEqual(image.getpixel((0, 0)), 0)

    def test_positive_turn_points_to_screen_right(self):
        vertices = np.array([[0, -1, .5], [0, -1, 1], [0, 1, .75]])
        for angle in (90, -90):
            image = views.project(vertices, np.array([[0, 1, 2]]), angle, 8, 1, 20)
            x = np.nonzero(np.asarray(image))[1]
            self.assertGreater(len(x), 0)
            self.assertTrue(np.all(x >= 10) if angle > 0 else np.all(x < 10))

    def test_external_resource(self):
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / "external.glb"
            body = json.dumps({"images": [{"uri": "../image.png"}]}).encode()
            p.write_bytes(struct.pack("<4sIII4s", b"glTF", 2, 20+len(body), len(body), b"JSON") + body)
            with self.assertRaisesRegex(ValueError, "外部参照"):
                views.metadata(p)


if __name__ == "__main__":
    unittest.main()
