"""Windows のメニューから翻訳・補足・画像生成を実行する。"""

import os
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import URLError

# 同梱の Python はスクリプトのディレクトリを検索パスに追加しない。
sys.path.insert(0, str(Path(__file__).resolve().parent))
import anima_prompt as pipeline

AI = Path(r"C:\AI")
WORK = AI / "AnimaPrompt"
OLLAMA_DIR = AI / "Ollama"
PORTABLE = AI / "ComfyUI_windows_portable"
OUTPUT = PORTABLE / "ComfyUI" / "output"
SOURCE = WORK / "original.txt"
GLOSSARY = WORK / "glossary.txt"
TRANSLATED = WORK / "translated.txt"
IMAGE_PROMPT = WORK / "image-prompt.txt"

MENU = """
1  原文を編集
2  用語集を編集
3  PLaMo で翻訳（用語集を反映）
4  Gemma で訳文を画像向けに補足
5  画像に渡す英文を編集
6  Anima-Turbo で生成
7  出力フォルダーを開く
0  終了
"""


def start_server(base, health, args, cwd, log_name, children, env=None):
    try:
        pipeline.request(base, health, timeout=2)
        return
    except (URLError, TimeoutError):
        pass

    log_path = WORK / log_name
    with log_path.open("ab") as log:
        process = subprocess.Popen(
            args, cwd=cwd, env=env, stdout=log, stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
    children.append(process)
    print(f"起動中… {log_path}", flush=True)
    deadline = time.monotonic() + 90
    while process.poll() is None and time.monotonic() < deadline:
        try:
            pipeline.request(base, health, timeout=2)
            return
        except (URLError, TimeoutError):
            time.sleep(1)
    raise ValueError(f"サーバーを起動できませんでした。ログを確認してください。{log_path}")


def ensure_ollama(model, children):
    env = os.environ | {
        "OLLAMA_HOST": "127.0.0.1:11434",
        "OLLAMA_MODELS": str(OLLAMA_DIR / "models"),
        "OLLAMA_NO_CLOUD": "1",
    }
    start_server(pipeline.OLLAMA, "/api/version", [OLLAMA_DIR / "ollama.exe", "serve"],
                 OLLAMA_DIR, "ollama.log", children, env)
    models = pipeline.request(pipeline.OLLAMA, "/api/tags")["models"]
    if not any(item["name"].lower() == model.lower() for item in models):
        raise ValueError(f"モデルがありません。Ollama で pull してください。{model}")


def ensure_comfy(children):
    start_server(
        pipeline.COMFY, "/system_stats",
        [PORTABLE / "python_embeded" / "python.exe", "-s", r"ComfyUI\main.py",
         "--windows-standalone-build", "--listen", "127.0.0.1", "--port", "8188"],
        PORTABLE, "comfyui.log", children,
    )


def stop_servers(children):
    for process in reversed(children):
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


def edit(path):
    if not path.exists():
        path.touch()
    subprocess.Popen(["notepad.exe", str(path)])
    input("メモ帳で保存したら Enter を押してください。")


def read_text(path):
    if not path.is_file():
        raise ValueError(f"{path.name} がありません。先に原文の編集と翻訳を行ってください。")
    text = path.read_text(encoding="utf-8-sig")
    if not text.strip():
        raise ValueError(f"{path.name} が空です。")
    return text


def current_translation():
    text = read_text(TRANSLATED)
    if any(path.exists() and path.stat().st_mtime_ns > TRANSLATED.stat().st_mtime_ns
           for path in (SOURCE, GLOSSARY)):
        raise ValueError("原文か用語集が変わっています。先に PLaMo で翻訳してください。")
    return text


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    children = []
    print(f"作業フォルダー  {WORK}")
    try:
        while True:
            print(MENU)
            try:
                option = input("番号を入力 > ").strip()
                if option == "0":
                    return
                if option == "1":
                    edit(SOURCE)
                elif option == "2":
                    edit(GLOSSARY)
                elif option in ("3", "4"):
                    text = read_text(SOURCE) if option == "3" else current_translation()
                    model = pipeline.TRANSLATION_MODEL if option == "3" else pipeline.MODEL
                    ensure_ollama(model, children)
                    if option == "3":
                        glossary = GLOSSARY.read_text(encoding="utf-8-sig") if GLOSSARY.is_file() else ""
                        result = pipeline.translate(text, glossary, GLOSSARY)
                        TRANSLATED.write_text(result + "\n", encoding="utf-8")
                    else:
                        result = pipeline.rewrite(text.strip(), model)
                    IMAGE_PROMPT.write_text(result + "\n", encoding="utf-8")
                    print(f"\n{result}\n")
                elif option == "5":
                    current_translation()
                    edit(IMAGE_PROMPT)
                elif option == "6":
                    current_translation()
                    prompt = read_text(IMAGE_PROMPT).strip()
                    print(f"\n{prompt}\n")
                    if input("この英文で生成しますか？ [y/N] > ").strip().lower() != "y":
                        continue
                    seed = int(input("シード [5060] > ").strip() or "5060")
                    if not 0 <= seed <= 2**64 - 1:
                        raise ValueError("シードは 0 以上、2^64 未満で指定してください。")
                    ensure_comfy(children)
                    filename = pipeline.generate(prompt, seed)
                    print(f"保存しました  {OUTPUT / filename}")
                elif option == "7":
                    os.startfile(OUTPUT)
                else:
                    print("0〜7 の番号を入力してください。")
            except (OSError, ValueError, KeyError) as error:
                print(f"処理できませんでした。{error}")
    except (EOFError, KeyboardInterrupt):
        return
    finally:
        stop_servers(children)


if __name__ == "__main__":
    main()
