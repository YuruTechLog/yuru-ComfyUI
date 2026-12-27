"""観察メモをローカルで整理し、FLUX 用の部位別ワークフローを準備する。"""

import argparse
import base64
import hashlib
import json
import sys
import tempfile
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import anima_prompt_menu as menu

api = menu.pipeline
TEMPLATE = Path(__file__).resolve().parents[1] / "workflows/flux2-klein-4b-t2i.api.json"
MODELS = (api.MODEL, "gemma4:12b")
VIEWS = {
    "front": "Straight front view, facing the camera, centered and upright.",
    "right": "Exact right profile of the subject. The subject faces screen right.",
    "left": "Exact left profile of the subject. The subject faces screen left.",
    "back": "Direct rear view, facing away. Do not show a face or front-only details.",
}
PARTS = {
    "head": "One isolated complete head including all hair and head ornaments. No neck, shoulders or torso. Neutral expression.",
    "body": "One clothed body from neck to soles, without head or hair. Horizontal T-pose, straight elbows, feet hip-width apart.",
    "scale": "One complete clothed character from crown to soles, in the same T-pose. Preserve relative heights of chin, waist, knees and soles.",
}
SYSTEM = """Organize the supplied character notes as concise English design facts in JSON.
head: face, hair, eyes and head accessories. body: clothing, shoes and figure.
Keep colors, shape, anatomical left/right (the wearer's own side), and asymmetry exact.
Only use stated details. Omit unknowns. No camera, pose, background, added design or instructions."""


def describe(notes, model, image=None):
    schema = {"type": "object", "properties": {k: {"type": "string"} for k in ("head", "body")},
              "required": ["head", "body"], "additionalProperties": False}
    message = {"role": "user", "content": notes}
    if image is not None:
        message["images"] = [base64.b64encode(image.read_bytes()).decode("ascii")]
    system = SYSTEM
    if image:
        system = SYSTEM.replace("Only use stated details.", "Use the notes and visible evidence only. Do not infer hidden details.")
    result = api.request(api.OLLAMA, "/api/chat", {
        "model": model, "stream": False, "keep_alive": 0, "think": False,
        "format": schema, "options": {"temperature": 0, "num_ctx": 4096 if image else 2048, "num_predict": 480},
        "messages": [{"role": "system", "content": system}, message],
    }, timeout=420)
    if not result.get("done") or result.get("done_reason") != "stop":
        raise ValueError("特徴の整理が完了しませんでした。")
    return validate(json.loads(result["message"]["content"]))


def validate(facts):
    if not isinstance(facts, dict) or set(facts) != {"head", "body"} or not all(
        isinstance(v, str) and v.strip() for v in facts.values()
    ):
        raise ValueError("head と body の英文を確認してください。")
    return facts


def plan(facts):
    for part, subject in PARTS.items():
        for view, direction in VIEWS.items():
            if part == "scale" and view == "left":
                continue
            if part == "scale":
                refs = [f"head-{view}", f"body-{view}"]
                if view != "front":
                    refs.append("scale-front")
                role = "Image 1 defines the head, image 2 the body."
                if len(refs) == 3:
                    role += " Use image 3 only for scale."
                description = " ".join(facts[k] for k in ("head", "body"))
            else:
                refs = ["source" if view == "front" else f"{part}-front"]
                role = "Use image 1 for design, proportions, colors and drawing style."
                description = facts[part]
            text = " ".join((subject, direction, role, "Design facts, only where visible:",
                             description.strip().rstrip(".") + ".", "Respect occlusion. Never mirror asymmetric details.",
                             "White background, even lighting, no labels or additional panels."))
            yield f"{part}-{view}", refs, text


def workflow(name, text, images, seed, model):
    graph = json.loads(TEMPLATE.read_text(encoding="utf8"))
    if model == "9b":
        graph["1"] = {"class_type": "UnetLoaderGGUF", "inputs": {"unet_name": "flux-2-klein-9b-Q5_K_M.gguf"}}
        graph["2"] = {"class_type": "CLIPLoaderGGUF", "inputs": {"clip_name": "Qwen3-8B-Q4_K_M.gguf", "type": "flux2"}}
    graph["4"]["inputs"]["text"] = text
    graph["19"]["inputs"]["noise_seed"] = seed
    graph["9"]["inputs"]["filename_prefix"] = f"views/{model}-{name}-{seed}"
    for node in ("15", "18"):
        graph[node]["inputs"].update(width=768, height=768)
    cond = ["4", 0]
    for i, image in enumerate(images):
        load, encode, ref = [str(30 + 3*i + n) for n in range(3)]
        graph[load] = {"class_type": "LoadImage", "inputs": {"image": image}}
        graph[encode] = {"class_type": "VAEEncode", "inputs": {"pixels": [load, 0], "vae": ["3", 0]}}
        graph[ref] = {"class_type": "ReferenceLatent", "inputs": {"conditioning": cond, "latent": [encode, 0]}}
        cond = [ref, 0]
    graph["16"]["inputs"]["positive"] = cond
    return graph


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


def handoff(names):
    """利用者が指定した画像だけを部位別に列挙する。通信はしない。"""
    parts = {}
    for part in ("head", "body"):
        files = {}
        for view in VIEWS:
            key = f"{part}-{view}"
            if key in names:
                field = "image" if view == "front" else f"image_{view}"
                files[field] = names[key]
        duplicates = [key for key, path in files.items() if list(files.values()).count(path) > 1]
        parts[part] = {
            "files": files,
            "duplicate_fields": duplicates,
            "missing": [v for v in VIEWS if f"{part}-{v}" not in names],
            "single_view_available": "image" in files,
            "four_views_available": len(files) == 4 and not duplicates,
        }
    return {
        "base": str(menu.COMFY / "input"),
        "sides": "本人基準。本人右側面は画面右向き。受け側の左右と照合する。",
        "parts": parts,
        "scale_only": {k: v for k, v in names.items() if k.startswith("scale-")},
    }


def check_inputs(paths, guides):
    keys = {n for n, _, _ in plan({"head": "", "body": ""})}
    if "source" not in paths or set(guides) - keys or set(paths) - keys - {"source"}:
        raise ValueError("正面画像と計画にある部位・方向の参照名を確認してください。")
    for src in {Path(p) for p in (*paths.values(), *guides.values())}:
        if src.suffix.lower() != ".png" or not src.is_file():
            raise ValueError(f"参照 PNG を確認してください。{src}")
        try:
            with Image.open(src, formats=["PNG"]) as image:
                if image.is_animated:
                    raise ValueError(f"静止 PNG を指定してください。{src}")
                image.verify()
            with Image.open(src, formats=["PNG"]) as image:
                image.load()
        except (OSError, SyntaxError) as exc:
            raise ValueError(f"参照 PNG を読み込めません。{src}") from exc


def prepare(out, facts, paths, seed, model, guides=None):
    guides = guides or {}
    check_inputs(paths, guides)
    write_plan(out, facts, paths, seed, model, guides)


def write_plan(out, facts, paths, seed, model, guides):
    names = {}
    for key, path in {**paths, **{f"depth-{k}": p for k, p in guides.items()}}.items():
        src = Path(path)
        content = src.read_bytes()
        digest = hashlib.sha256(content).hexdigest()
        names[key] = f"local-views/{digest}.png"
        dest = menu.COMFY / "input" / names[key]
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists():
            # 中断したコピーが同じハッシュの再試行を妨げないよう、完成後に配置する。
            with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
                staged = Path(tmp) / dest.name
                staged.write_bytes(content)
                if not dest.exists():
                    staged.rename(dest)
        if hashlib.sha256(dest.read_bytes()).hexdigest() != digest:
            raise ValueError("参照画像のコピーを確認してください。")
    rows = []
    for name, refs, text in plan(facts):
        if name in guides:
            refs.append(f"depth-{name}")
            text += f" Image {len(refs)} is a depth guide for pose and silhouette only. Ignore its colors and shading."
        missing = [key for key in refs if key not in names]
        rows.append(dict(name=name, references=refs, missing=missing, prompt=text))
        if not missing:
            g = workflow(name, text, [names[key] for key in refs], seed, model)
            write_json(out / f"{name}.api.json", g)
    write_json(out / "plan.json", dict(model=model, seed=seed, images=names, views=rows))
    write_json(out / "views-3d.json", handoff(names))


def mapping(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"対応表のキーが重複しています。{key}")
        result[key] = value
    return result


def read_map(path):
    if not path:
        return {}
    data = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=mapping)
    if not isinstance(data, dict) or "source" in data or not all(isinstance(v, str) for v in data.values()):
        raise ValueError(f"部位・方向と PNG パスの対応表を指定してください。source は予約名です。{path}")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("out", type=Path)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--notes", type=Path, help="日本語の観察メモ")
    group.add_argument("--facts", type=Path, help="確認した英文 JSON を再利用")
    parser.add_argument("--llm", choices=MODELS, default=api.MODEL)
    parser.add_argument("--read-source", action="store_true", help="観察メモと一緒に正面 PNG をローカル Gemma に渡す")
    parser.add_argument("--flux", choices=("4b", "9b"), default="4b")
    parser.add_argument("--approved", type=Path, help="採用済みの参照名から PNG パスへの JSON")
    parser.add_argument("--guides", type=Path, help="部位と方向ごとの深度 PNG 対応表")
    parser.add_argument("--seed", type=int, default=731601)
    args = parser.parse_args()
    if not 0 <= args.seed < 2**64:
        parser.error("シードは 0 以上 2^64 未満です。")
    if args.read_source and args.facts:
        parser.error("--read-source は --notes と一緒に指定してください。")
    if args.source.suffix.lower() != ".png" or not args.source.is_file():
        parser.error("正面 PNG を指定してください。")
    if args.out.exists():
        parser.error("新規の出力先を指定してください。")
    try:
        paths = read_map(args.approved)
        guides = read_map(args.guides)
        paths["source"] = args.source
        check_inputs(paths, guides)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    if args.notes:
        notes = args.notes.read_text(encoding="utf-8-sig").strip()
        if not notes:
            parser.error("観察メモが空です。")
        children = []
        try:
            menu.ensure_ollama(args.llm, children)
            facts = describe(notes, args.llm, args.source if args.read_source else None)
        finally:
            menu.stop_servers(children)
    else:
        try:
            facts = validate(json.loads(args.facts.read_text(encoding="utf-8-sig"), object_pairs_hook=mapping))
        except (ValueError, OSError) as exc:
            parser.error(str(exc))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.out.parent) as temp:
        staged = Path(temp) / "plan"
        staged.mkdir()
        if args.notes:
            write_json(staged / "input.json", dict(model=args.llm, notes=notes, read_source=args.read_source))
        write_json(staged / "facts.json", facts)
        write_plan(staged, facts, paths, args.seed, args.flux, guides)
        if args.out.exists():
            parser.error("出力先が既に存在します。")
        staged.rename(args.out)
    print(f"準備完了（未投入） {args.out}")


if __name__ == "__main__":
    main()
