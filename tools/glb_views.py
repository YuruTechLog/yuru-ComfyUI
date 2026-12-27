"""ローカル GLB の構成と正面軸を確認し、同一縮尺の深度ガイドを作る。"""

import argparse
import hashlib
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, r"C:\AI\LoRA\mesh-deps")
import numpy as np
import trimesh
from PIL import Image, ImageDraw

AXES = {"+X": -90, "+Z": 0, "-X": 90, "-Z": 180}


def metadata(path):
    with path.open("rb") as stream:
        header = stream.read(20)
        if len(header) != 20:
            raise ValueError("GLB のヘッダーが途中で切れています。")
        magic, version, total, length, kind = struct.unpack("<4sIII4s", header)
        if (magic, version, kind) != (b"glTF", 2, b"JSON") or total != path.stat().st_size:
            raise ValueError("GLB 2.0 のヘッダーを確認してください。")
        if not 0 < length <= total - len(header):
            raise ValueError("GLB の JSON チャンク長を確認してください。")
        data = json.loads(stream.read(length))
    for resource in data.get("buffers", []) + data.get("images", []):
        if "uri" in resource and not resource["uri"].startswith("data:"):
            raise ValueError("外部参照のない GLB を使用してください。")
    return data


def inventory(data):
    textures = data.get("textures", [])
    materials = data.get("materials", [])
    result = []
    for mesh in data.get("meshes", []):
        name = mesh.get("name", "")
        parts = []
        for primitive in mesh["primitives"]:
            mat = materials[primitive["material"]] if "material" in primitive else {}
            tex = mat.get("pbrMetallicRoughness", {}).get("baseColorTexture")
            parts.append({"uv0": "TEXCOORD_0" in primitive["attributes"],
                          "color_image": textures[tex["index"]].get("source") if tex else None})
        result.append({"name": name, "numeric_suffix": bool(re.search(r"_\d+$", name)),
                       "primitives": parts})
    return {"meshes": result, "skins": len(data.get("skins", [])),
            "images": len(data.get("images", [])), "animations": len(data.get("animations", []))}


def project(vertices, faces, yaw, scale, radius, size):
    """Y 上、カメラは +Z。三角形ごとに画素中心の奥行きを補間する。"""
    c, s = np.cos(np.deg2rad(yaw)), np.sin(np.deg2rad(yaw))
    points = vertices @ np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])
    points[:, :2] = points[:, :2] * [scale, -scale] + size / 2
    depth = np.full((size, size), -np.inf)
    for tri in points[faces]:
        a, b, d = tri
        u, v = b - a, d - a
        det = u[0] * v[1] - u[1] * v[0]
        if abs(det) < 1e-9:
            continue
        x0, y0 = np.maximum(np.floor(tri[:, :2].min(axis=0)).astype(int), 0)
        x1, y1 = np.minimum(np.ceil(tri[:, :2].max(axis=0)).astype(int), size)
        y, x = np.ogrid[y0:y1, x0:x1]
        x, y = x + 0.5 - a[0], y + 0.5 - a[1]
        i = (x * v[1] - y * v[0]) / det
        j = (y * u[0] - x * u[1]) / det
        tile = depth[y0:y1, x0:x1]
        np.maximum(tile, a[2] + u[2]*i + v[2]*j, out=tile,
                   where=(i >= 0) & (j >= 0) & (i+j <= 1))
    image = np.where(np.isfinite(depth), 40 + 215*(depth + radius)/(2*radius), 0)
    return Image.fromarray(image.clip(0, 255).astype("uint8"))


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("glb", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--front", required=True, choices=AXES, help="Y 上向きの GLB の正面軸")
    # argparse が -X と -Z を別オプションと解釈しないようにする。
    argv = list(argv)
    for i in range(len(argv) - 2, -1, -1):
        if argv[i] == "--front" and argv[i + 1] in ("-X", "-Z"):
            argv[i:i+2] = ["--front=" + argv[i + 1]]
    return parser.parse_args(argv)


def main():
    args = parse_args(sys.argv[1:])
    report = inventory(metadata(args.glb))
    with args.glb.open("rb") as f:
        report["sha256"] = hashlib.file_digest(f, "sha256").hexdigest()
    scene = trimesh.load(args.glb, file_type="glb", force="scene", skip_materials=True)
    mesh = scene.to_geometry()
    if not isinstance(mesh, trimesh.Trimesh) or not len(mesh.faces):
        raise ValueError("深度の投影には三角形を持つメッシュが必要です。")
    vertices = np.asarray(mesh.vertices) - mesh.bounds.mean(axis=0)
    radius = np.linalg.norm(vertices[:, [0, 2]], axis=1).max()
    if radius <= 0 or not np.isfinite(vertices).all():
        raise ValueError("座標を確認してください。")
    size = 768
    scale = size * .9 / max(2 * radius, np.ptp(vertices[:, 1]))
    angles = [0, 15, 30, 45, 60, 90, 180, -90]
    report.update(front=args.front, angles=angles, scale=float(scale), triangles=len(mesh.faces))
    args.out.mkdir(parents=True, exist_ok=False)
    sheet = Image.new("RGB", (1024, 576), "#163344")
    draw = ImageDraw.Draw(sheet)
    for index, angle in enumerate(angles):
        im = project(vertices, mesh.faces, AXES[args.front] + angle, scale, radius, size)
        im.save(args.out / f"depth-{angle}.png")
        x, y = index % 4 * 256, index // 4 * 288
        sheet.paste(im.resize((256, 256)), (x, y + 32))
        draw.text((x + 10, y + 6), f"{angle:+d} deg", fill="white", font_size=16)
    sheet.save(args.out / "views.png")
    (args.out / "mesh.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
