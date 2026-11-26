"""ComfyUI API で参照素材と同一シード比較をまとめて生成する。"""
import argparse
import json
import shutil
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from anima_prompt import COMFY, WIDGETS, WORKFLOW, request

VIEWS = {
    "front": "strict front view, facing the camera, symmetrical standing pose",
    "left": "strict side profile, facing left in the image, one eye visible, no three-quarter view",
    "back": "strict rear view, facing directly away, back of head and cape visible, no face visible",
}
EXTRA_VIEWS = {
    "quarter": "three-quarter front view, gentle smile",
    "portrait": "waist-up portrait, three-quarter front view, neutral expression",
    "harbor": "full body, three-quarter front view, standing on a quiet harbor promenade",
}
FEATURES = (
    "short chestnut bob, long side-swept fringe covering her left eye, "
    "one silver crescent moon hairpin at her left temple when visible, fair peach skin, "
    "dark teal hooded cape ending at the hips, small square brass clasp when visible, "
    "cream shirt, fitted navy trousers tucked into brown mid-calf boots"
)


def graph():
    workflow = json.loads(WORKFLOW.read_text(encoding="utf-8"))
    links = {link[0]: link for link in workflow["links"]}
    prompt = {}
    for node in workflow["nodes"]:
        inputs = {
            key: value
            for key, value in zip(WIDGETS[node["type"]], node["widgets_values"], strict=True)
            if key is not None
        }
        for port in node["inputs"]:
            _, origin, slot, *_ = links[port["link"]]
            inputs[port["name"]] = [str(origin), slot]
        prompt[str(node["id"])] = {"class_type": node["type"], "inputs": inputs}
    return prompt


def build(model, view, seed, prefix, lora):
    prompt = graph()
    inputs = lambda node: prompt[node]["inputs"]
    inputs("1")["unet_name"] = f"anima-{model}.safetensors"
    inputs("4")["text"] = (
        f"1girl, solo, {'shioakari keeper, ' if lora else ''}{FEATURES}, "
        f"{view}, clean anime cel shading, diffuse neutral light, uncluttered background, "
        "exactly one character, centered, ample space around the subject"
    )
    inputs("5")["text"] = "multiple views, duplicate person, different outfit, extra accessories, long hair, extra limbs, text, watermark"
    inputs("6").update(width=576, height=768)
    turbo = model.startswith("turbo")
    inputs("7").update(seed=seed, steps=10 if turbo else 30, cfg=1.0 if turbo else 4.0,
                       sampler_name="euler", scheduler="simple", denoise=1.0)
    inputs("9")["filename_prefix"] = prefix
    if lora:
        prompt["10"] = {"class_type": "LoraLoaderModelOnly",
                        "inputs": {"model": ["1", 0], "lora_name": lora, "strength_model": 1.0}}
    else:
        prompt["11"] = {"class_type": "LoadImage", "inputs": {"image": "shioakari-lora-front.png"}}
        prompt["10"] = {"class_type": "AnimaRefAdapter", "inputs": {
            "model": ["1", 0], "vae": ["3", 0], "image": ["11", 0],
            "lora_name": "anima_ref_adapter_v2_r64.safetensors", "ref_guidance": 3.5,
            "correction": "apg", "ref_end": 0.65, "ref_megapixels": 0.3,
        }}
    inputs("7")["model"] = ["10", 0]
    return prompt


def sheet(items, path, columns):
    width, height = 224, 296
    board = Image.new("RGB", (width * columns, height * ((len(items) + columns - 1) // columns)), "white")
    draw = ImageDraw.Draw(board)
    for i, (label, file) in enumerate(items):
        x, y = i % columns * width, i // columns * height
        with Image.open(file) as original:
            image = original.convert("RGB")
        image.thumbnail((width - 8, height - 25))
        board.paste(image, (x + (width - image.width) // 2, y + 21))
        draw.text((x + 4, y + 3), label, fill="black")
    board.save(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, default=Path(r"C:\AI\LoRA\shioakari"))
    parser.add_argument("--comfy-output", type=Path,
                        default=Path(r"C:\AI\ComfyUI_windows_portable\ComfyUI\output"))
    parser.add_argument("--lora")
    parser.add_argument("--seeds", nargs="+", type=int, required=True)
    parser.add_argument("--views", nargs="+", choices=[*VIEWS, *EXTRA_VIEWS])
    args = parser.parse_args()
    if args.lora and args.views and any(view not in VIEWS for view in args.views):
        parser.error("--lora の比較では front、left、back を指定してください")
    run = time.strftime("%Y%m%d-%H%M%S")
    output = args.workspace / ("evaluation" if args.lora else "candidates") / run
    output.mkdir(parents=True)
    jobs = []
    angles = VIEWS if args.lora else VIEWS | EXTRA_VIEWS
    models = ("base-v1.0", "turbo-v1.1") if args.lora else ("base-v1.0",)
    for seed in args.seeds:
        for model in models:
            for angle in args.views or angles:
                view = angles[angle]
                if angle not in ("portrait", "harbor"):
                    view += ", full body from head to boots, standing on flat ground"
                label = f"{model}-{angle}-{seed}"
                prompt = build(model, view, seed, f"shioakari/{run}/{label}", args.lora)
                queued = request(COMFY, "/prompt", {"prompt": prompt})
                jobs.append((label, queued["prompt_id"]))
    (output / "jobs.json").write_text(json.dumps(jobs, indent=2), encoding="utf-8")
    items = []
    for label, job_id in jobs:
        deadline = time.monotonic() + 1800
        while time.monotonic() < deadline:
            job = request(COMFY, f"/history/{job_id}").get(job_id)
            if job:
                break
            time.sleep(2)
        else:
            raise RuntimeError(f"ComfyUI の待機が時間切れです。{job_id}")
        if not job["status"]["completed"]:
            error = next((data["exception_message"] for event, data in job["status"]["messages"]
                          if event == "execution_error"), job["status"]["status_str"])
            raise RuntimeError(f"{label}: {error}")
        saved = job["outputs"]["9"]["images"][0]
        file = output / f"{label}.png"
        shutil.copy2(args.comfy_output / saved["subfolder"] / saved["filename"], file)
        items.append((label, file))
        print(file, flush=True)
    sheet(items, output / "sheet.png", 3)


if __name__ == "__main__":
    main()
