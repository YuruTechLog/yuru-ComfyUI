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
    def test_front_axis_argument_and_rotation(self):
        for axis, point in {"+X": [1, 0, 0], "-X": [-1, 0, 0],
                            "+Z": [0, 0, 1], "-Z": [0, 0, -1]}.items():
            for flags in (["--front", axis], ["--front=" + axis]):
                args = views.parse_args(["source.glb", "out", *flags])
                self.assertEqual(args.front, axis)
                angle = np.deg2rad(views.AXES[args.front])
                self.assertAlmostEqual(point[2] * np.cos(angle) - point[0] * np.sin(angle), 1)

    def test_truncated_glb(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "short.glb"
            for payload in (b"glTF", struct.pack("<4sIII4s", b"glTF", 2, 22, 64, b"JSON") + b"{}"):
                path.write_bytes(payload)
                with self.assertRaises(ValueError):
                    views.metadata(path)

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
