"""線画と手描き領域を使った部品候補・再合成の実験。"""

import argparse
import hashlib
import itertools
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageChops, ImageFilter


PARTS = ("eye", "brow", "nose", "mouth", "contour")
METHODS = ("canny", "anime")


def load_image(path, mode, size=None):
    with Image.open(path) as image:
        result = image.convert(mode)
    if size is not None and result.size != size:
        raise ValueError(f"画像サイズが一致しません: {path} {result.size} != {size}")
    return result


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def prepare_output(path):
    if path.exists() and any(path.iterdir()):
        raise ValueError(f"出力先は空のディレクトリを指定してください: {path}")
    path.mkdir(parents=True, exist_ok=True)


def separate(args):
    original = load_image(args.source, "RGB")
    prepare_output(args.output)
    line_images = {
        "canny": load_image(args.canny, "L", original.size),
        "anime": load_image(args.anime, "L", original.size),
    }
    thresholds = {"canny": args.canny_threshold, "anime": args.anime_threshold}
    measurements = {}
    for part in PARTS:
        region_path = args.regions / f"{part}-mask.png"
        region = np.asarray(load_image(region_path, "L", original.size)) > 0
        measurements[part] = {"region_sha256": digest(region_path)}
        for method in METHODS:
            line = np.asarray(line_images[method]) < thresholds[method]
            mask = Image.fromarray(((line & region) * 255).astype(np.uint8))
            mask.save(args.output / f"{method}-{part}-mask.png")
            layer = original.convert("RGBA")
            layer.putalpha(mask)
            layer.save(args.output / f"{method}-{part}-pixels.png")
            measurements[part][method] = int(np.count_nonzero(line & region))
    manifest = {
        "source_sha256": digest(args.source),
        "canny_sha256": digest(args.canny),
        "anime_sha256": digest(args.anime),
        "thresholds": thresholds,
        "parts": measurements,
        "note": "手描き領域で制限した線画。部品全体の自動分割ではない。",
    }
    (args.output / "measurements.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def matrix(args):
    original = load_image(args.source, "RGB")
    rgb = np.asarray(original)
    prepare_output(args.output)
    allowed = load_image(args.contour_allowed, "L", original.size)
    masks = {}
    union = Image.new("L", original.size)
    for part in PARTS:
        region = load_image(args.regions / f"{part}-mask.png", "L", original.size)
        for method in METHODS:
            mask = load_image(args.lines / f"{method}-{part}-mask.png", "L", original.size)
            if part == "contour":
                mask = ImageChops.darker(mask, allowed)
            mask = ImageChops.darker(mask.filter(ImageFilter.MaxFilter(7)), region)
            if part == "eye":
                y, x = np.nonzero(np.asarray(mask))
                if len(x):
                    hull = cv2.convexHull(np.column_stack((x, y)).astype("int32"))
                    filled = np.zeros((original.height, original.width), dtype="uint8")
                    cv2.fillConvexPoly(filled, hull, 255)
                    mask = ImageChops.darker(Image.fromarray(filled), region)
            if part == "contour":
                mask = ImageChops.darker(mask, allowed)
            masks[(part, method)] = mask
            union = ImageChops.lighter(union, mask)
            mask.save(args.output / f"{part}-{method}-mask.png")
            layer = original.convert("RGBA")
            layer.putalpha(mask)
            layer.save(args.output / f"{part}-{method}.png")
    union.save(args.output / "all-candidate-mask.png")
    background_bgr = cv2.inpaint(
        cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), np.asarray(union), 3, cv2.INPAINT_TELEA
    )
    background = Image.fromarray(cv2.cvtColor(background_bgr, cv2.COLOR_BGR2RGB)).convert("RGBA")
    background.save(args.output / "background.png")
    results = []
    for index, choices in enumerate(itertools.product(METHODS, repeat=len(PARTS))):
        composite = background.copy()
        for part, method in zip(PARTS, choices):
            layer = original.convert("RGBA")
            layer.putalpha(masks[(part, method)])
            composite.alpha_composite(layer)
        composite = composite.convert("RGB")
        composite.save(args.output / f"combo-{index:02}.png")
        difference = np.asarray(composite).astype(np.int16) - rgb.astype(np.int16)
        results.append({
            "id": index,
            "methods": dict(zip(PARTS, choices)),
            "changed_pixels": int(np.any(difference != 0, axis=2).sum()),
            "mean_absolute_rgb": round(float(np.abs(difference).mean()), 4),
        })
    manifest = {
        "source_sha256": digest(args.source),
        "contour_allowed_sha256": digest(args.contour_allowed),
        "region_sha256": {part: digest(args.regions / f"{part}-mask.png") for part in PARTS},
        "line_sha256": {
            f"{method}-{part}": digest(args.lines / f"{method}-{part}-mask.png")
            for part in PARTS for method in METHODS
        },
        "note": "共通背景には原画の情報が残る。差分は部品の独立性や品質の証明ではない。",
        "results": results,
    }
    (args.output / "matrix.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    select = commands.add_parser("separate", help="部位ごとに線を取り出す")
    select.add_argument("--source", type=Path, required=True)
    select.add_argument("--canny", type=Path, required=True)
    select.add_argument("--anime", type=Path, required=True)
    select.add_argument("--regions", type=Path, required=True)
    select.add_argument("--output", type=Path, required=True)
    select.add_argument("--canny-threshold", type=int, default=128)
    select.add_argument("--anime-threshold", type=int, default=235)
    select.set_defaults(run=separate)
    combinations = commands.add_parser("matrix", help="全部位の方式の組み合わせを合成する")
    combinations.add_argument("--source", type=Path, required=True)
    combinations.add_argument("--lines", type=Path, required=True)
    combinations.add_argument("--regions", type=Path, required=True)
    combinations.add_argument("--contour-allowed", type=Path, required=True)
    combinations.add_argument("--output", type=Path, required=True)
    combinations.set_defaults(run=matrix)
    args = parser.parse_args()
    args.run(args)


if __name__ == "__main__":
    main()
