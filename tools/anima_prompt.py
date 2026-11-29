"""ローカルで日英翻訳するか、画像向けに英文を補足する。"""

import argparse
import json
import sys
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

OLLAMA = "http://127.0.0.1:11434"
COMFY = "http://127.0.0.1:8188"
MODEL = "gemma4:e4b"
TRANSLATION_MODEL = "hf.co/pfnet/plamo-3-translate-2b-GGUF:Q4_K_M"
WORKFLOW = Path(__file__).resolve().parents[1] / "workflows" / "anima-turbo.json"
SYSTEM = """Rewrite the Japanese or English image brief as plain English for Anima-Turbo.
Preserve animal species, who performs each action, and each character's role and location.
Treat Japanese common nouns in hiragana as ordinary words.
Do not add clothing, character traits, or objects that the brief does not ask for.
Describe visible features of an invented creature if the Japanese wordplay is clear.
If the brief includes a definition in parentheses, use it when depicting the creature.
If the brief gives an English term in parentheses, copy that exact term for the subject.
Keep explicitly requested lettering verbatim. Never add lettering on your own.
Use two to four concrete sentences. Return only JSON with the English description."""
WIDGETS = {
    "UNETLoader": ("unet_name", "weight_dtype"),
    "CLIPLoader": ("clip_name", "type", "device"),
    "VAELoader": ("vae_name",),
    "CLIPTextEncode": ("text",),
    "EmptyLatentImage": ("width", "height", "batch_size"),
    "KSampler": ("seed", None, "steps", "cfg", "sampler_name", "scheduler", "denoise"),
    "VAEDecode": (),
    "SaveImage": ("filename_prefix",),
}


def request(base, path, body=None, timeout=15):
    data = None if body is None else json.dumps(body, ensure_ascii=False).encode("utf-8")
    req = Request(base + path, data=data, headers={"Content-Type": "application/json"})
    with urlopen(req, timeout=timeout) as response:
        content = response.read()
    return json.loads(content) if content else None


def rewrite(brief, model):
    result = request(OLLAMA, "/api/chat", {
        "model": model,
        "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": brief}],
        "stream": False,
        "think": False,
        "keep_alive": 0,
        "format": {
            "type": "object",
            "properties": {"prompt": {"type": "string"}},
            "required": ["prompt"],
            "additionalProperties": False,
        },
        "options": {"num_ctx": 2048, "num_predict": 320, "temperature": 0.2},
    }, timeout=180)
    if result.get("done_reason") == "length":
        raise ValueError("英文が出力上限に達しました。")
    prompt = json.loads(result["message"]["content"])["prompt"].strip()
    if not prompt:
        raise ValueError("LLM が空の英文を返しました。")
    return prompt


def translate(brief, glossary_text="", glossary_label="用語集"):
    settings = ["[plamo-translate]", "source_lang=ja", "target_lang=en"]
    for number, line in enumerate(glossary_text.splitlines(), 1):
        if not line.strip():
            continue
        source, separator, target = line.partition("=>")
        if not separator or not source.strip() or not target.strip() or "=>" in target:
            raise ValueError(f"{glossary_label}:{number} に「原語 => 訳語」を1組書いてください。")
        settings.append(f"glossary={source.strip()} => {target.strip()}")

    result = request(OLLAMA, "/api/chat", {
        "model": TRANSLATION_MODEL,
        "messages": [
            {"role": "system", "content": "\n".join(settings)},
            {"role": "user", "content": brief},
        ],
        "stream": False,
        "keep_alive": 0,
        "options": {
            "num_ctx": 2048,
            "num_predict": 512,
            "temperature": 0,
            "stop": ["<|plamo:tag|>", "<|plamo:bos|>"],
        },
    }, timeout=180)
    text = result["message"]["content"].strip()
    if not result.get("done") or result.get("done_reason") == "length" or not text:
        raise ValueError("PLaMo が完全な訳文を返しませんでした。")
    return text


def generate(text, seed):
    workflow = json.loads(WORKFLOW.read_text(encoding="utf-8"))
    nodes = {node["id"]: node for node in workflow["nodes"]}
    nodes[4]["widgets_values"][0] = text
    nodes[7]["widgets_values"][0] = seed
    nodes[9]["widgets_values"][0] = "yuru-anima-ja"
    links = {link[0]: link for link in workflow["links"]}
    prompt = {}
    for node_id, node in nodes.items():
        inputs = {
            key: value
            for key, value in zip(WIDGETS[node["type"]], node["widgets_values"], strict=True)
            if key is not None
        }
        for port in node["inputs"]:
            _, origin, slot, *_ = links[port["link"]]
            inputs[port["name"]] = [str(origin), slot]
        prompt[str(node_id)] = {"class_type": node["type"], "inputs": inputs}

    queued = request(COMFY, "/prompt", {
        "prompt": prompt,
        "extra_data": {"extra_pnginfo": {"workflow": workflow}},
    })
    job_id = queued["prompt_id"]
    deadline = time.monotonic() + 180
    while time.monotonic() < deadline:
        job = request(COMFY, f"/history/{job_id}").get(job_id)
        if job:
            if not job["status"]["completed"]:
                raise ValueError(f"ComfyUI の生成に失敗しました。ジョブ {job_id}")
            return job["outputs"]["9"]["images"][0]["filename"]
        time.sleep(1)
    raise ValueError(f"生成の完了待ちが時間切れになりました。ジョブ {job_id}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brief", type=Path, help="UTF-8 の画像指示ファイル")
    parser.add_argument("--mode", choices=("translate", "enhance"), default="enhance",
                        help="日英翻訳（translate）または画像向け補足（enhance、既定）")
    parser.add_argument("--glossary", type=Path, help="翻訳用の UTF-8 用語集（1行に原語 => 訳語）")
    parser.add_argument("--generate", action="store_true", help="書き換えに続けて PNG を生成する")
    parser.add_argument("--model", choices=(MODEL, "qwen3.5:4b"), help="画像向け補足のモデル")
    parser.add_argument("--seed", type=int, default=5060)
    args = parser.parse_args()
    if args.mode == "translate" and (args.generate or args.model is not None):
        parser.error("翻訳モードでは --generate と --model は使えません。")
    if args.mode == "enhance" and args.glossary is not None:
        parser.error("--glossary は翻訳モード専用です。")
    try:
        brief = args.brief.read_text(encoding="utf-8-sig")
        if not brief.strip():
            raise ValueError("画像指示を入力してください。")
        if args.mode == "translate":
            if args.glossary is None:
                print(translate(brief))
            else:
                glossary = args.glossary.read_text(encoding="utf-8-sig")
                print(translate(brief, glossary, args.glossary))
            return
        model = args.model or MODEL
        if not 0 <= args.seed <= 2**64 - 1:
            raise ValueError("シードは 0 以上、2^64 未満で指定してください。")
        if args.generate:
            queue = request(COMFY, "/queue")
            if queue["queue_running"] or queue["queue_pending"]:
                raise ValueError("ComfyUI のキューが空いてから実行してください。")
            request(COMFY, "/free", {"unload_models": True, "free_memory": True})
        text = rewrite(brief.strip(), model)
        print(text, flush=True)
        if args.generate:
            deadline = time.monotonic() + 15
            while any(item["name"] == model for item in request(OLLAMA, "/api/ps")["models"]):
                if time.monotonic() >= deadline:
                    raise ValueError("Ollama がモデルをアンロードできませんでした。")
                time.sleep(0.25)
            print(generate(text, args.seed))
    except (OSError, URLError, KeyError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
