"""ComfyUI API へ同じマスク・ワークフローで複数画像を順番に送る。"""

import argparse
import copy
import hashlib
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image, ImageChops


def request(url, payload=None):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--images", type=Path, required=True, help="入力PNGのディレクトリ")
    parser.add_argument("--mask", type=Path, required=True, help="白が編集範囲のマスク")
    parser.add_argument("--workflow", type=Path, required=True, help="ComfyUI API形式JSON")
    parser.add_argument("--comfy-input", type=Path, required=True, help="ComfyUIのinputディレクトリ")
    parser.add_argument("--output", type=Path, required=True, help="実験結果の保存先")
    parser.add_argument("--api", default="http://127.0.0.1:8190")
    parser.add_argument("--seed", type=int, default=731601)
    parser.add_argument("--image-node", default="10")
    parser.add_argument("--save-node", default="9")
    parser.add_argument("--sampler-node", default="7")
    parser.add_argument("--timeout", type=int, default=900, help="1画像ごとの待機上限秒数")
    args = parser.parse_args()

    paths = sorted(args.images.glob("*.png"))
    if not paths:
        parser.error("入力PNGがありません")
    if args.timeout <= 0:
        parser.error("timeout は正の秒数を指定してください")
    output = args.output.resolve()
    input_dir = (args.comfy_input / "parts-batch").resolve()
    if output == args.images.resolve() or input_dir == args.images.resolve():
        parser.error("出力先は入力ディレクトリと分けてください")
    if output.exists() and any(output.iterdir()):
        parser.error("出力先は空のディレクトリを指定してください")
    with Image.open(args.mask) as source_mask:
        mask = source_mask.convert("L")
    workflow = json.loads(args.workflow.read_text(encoding="utf-8-sig"))
    # ComfyUI inputは共有されるため、既存の異なるファイルを上書きしない。
    output.mkdir(parents=True, exist_ok=True)
    input_dir.mkdir(parents=True, exist_ok=True)
    results = []
    for index, path in enumerate(paths):
        with Image.open(path) as image:
            rgb = image.convert("RGB")
        if rgb.size != mask.size:
            raise ValueError(f"画像とマスクのサイズが一致しません: {path}")
        rgba = rgb.convert("RGBA")
        rgba.putalpha(ImageChops.invert(mask))
        input_name = f"{hashlib.sha256(path.read_bytes()).hexdigest()}-{hashlib.sha256(args.mask.read_bytes()).hexdigest()}.png"
        target = input_dir / input_name
        if not target.exists():
            rgba.save(target)
        graph = copy.deepcopy(workflow)
        graph[args.image_node]["inputs"]["image"] = f"parts-batch/{input_name}"
        graph[args.save_node]["inputs"]["filename_prefix"] = f"parts-batch/{index:04}"
        graph[args.sampler_node]["inputs"]["seed"] = args.seed
        (output / f"{index:04}-workflow.json").write_text(
            json.dumps(graph, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        start = time.monotonic()
        prompt_id = request(f"{args.api}/prompt", {"prompt": graph})["prompt_id"]
        print(f"{index + 1}/{len(paths)} {path.name} {prompt_id}", flush=True)
        while True:
            if time.monotonic() - start > args.timeout:
                raise TimeoutError(f"ComfyUI の完了待ちが時間切れです: {prompt_id}")
            time.sleep(2)
            history = request(f"{args.api}/history/{prompt_id}")
            if prompt_id not in history:
                continue
            item = history[prompt_id]
            if item.get("status", {}).get("status_str") == "error":
                raise RuntimeError(f"ComfyUI 実行エラー: {prompt_id} {item['status']}")
            saved = item.get("outputs", {}).get(args.save_node, {}).get("images", [])
            if len(saved) != 1:
                raise RuntimeError(f"出力画像が1枚ではありません: {prompt_id}")
            with urllib.request.urlopen(f"{args.api}/view?{urllib.parse.urlencode(saved[0])}", timeout=30) as response:
                (output / f"{index:04}.png").write_bytes(response.read())
            results.append({
                "input": path.name,
                "input_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "prompt_id": prompt_id,
                "seconds": round(time.monotonic() - start, 2),
                "output": f"{index:04}.png",
            })
            (output / "results.json").write_text(
                json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            break


if __name__ == "__main__":
    main()
