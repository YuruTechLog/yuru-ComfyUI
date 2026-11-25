"""Ollama と ComfyUI を操作するループバック専用の Web ページ。"""

import json
import os
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import anima_prompt as pipeline
from anima_prompt_menu import OUTPUT, WORK, ensure_comfy, ensure_ollama, stop_servers

HOST = "127.0.0.1"
PORT = 8189
AUTHORITY = f"{HOST}:{PORT}"
ORIGIN = f"http://{AUTHORITY}"
STATIC = Path(__file__).with_name("anima_web")
ASSETS = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
}
ACTIONS = {"/api/translate", "/api/enhance", "/api/generate"}
DRAFT = WORK / "web-draft.json"
DRAFT_FIELDS = ("source", "glossary", "english", "seed")


class LocalServer(ThreadingHTTPServer):
    daemon_threads = False

    def __init__(self):
        super().__init__((HOST, PORT), Handler)
        self.children = []
        self.generated = set()
        self.operation = Lock()
        self.draft_lock = Lock()


def read_draft():
    try:
        return json.loads(DRAFT.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None


def save_draft(data):
    revision = data.get("revision")
    fields = data.get("fields")
    translated = data.get("translatedInput")
    if (type(revision) is not int or not 0 < revision < 2**53
            or not isinstance(fields, dict)
            or any(not isinstance(fields.get(key), str) for key in DRAFT_FIELDS)
            or not isinstance(fields.get("features", ""), str)
            or (translated is not None and (
                not isinstance(translated, dict)
                or any(not isinstance(translated.get(key), str) for key in ("source", "glossary"))
            ))):
        raise ValueError("下書きの形式を確認してください。")
    current = read_draft()
    if current is not None and current["revision"] >= revision:
        return current["revision"]
    temp = DRAFT.with_suffix(".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False) + "\n", encoding="utf-8")
    temp.replace(DRAFT)
    return revision


class Handler(BaseHTTPRequestHandler):
    def send_bytes(self, status, data, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(data)

    def send_json(self, status, response):
        self.send_bytes(status, json.dumps(response, ensure_ascii=False).encode("utf-8"),
                        "application/json; charset=utf-8")

    def do_GET(self):
        if self.headers.get("Host") != AUTHORITY:
            self.send_error(403)
            return
        if self.path in ASSETS:
            name, content_type = ASSETS[self.path]
            self.send_bytes(200, (STATIC / name).read_bytes(), content_type)
            return
        if self.path == "/api/draft":
            try:
                with self.server.draft_lock:
                    draft = read_draft()
            except (OSError, ValueError) as error:
                self.send_json(500, {"error": f"下書きを読み込めませんでした。{error}"})
            else:
                self.send_json(200, {"draft": draft})
            return
        name = self.path.removeprefix("/images/")
        if self.path.startswith("/images/") and name in self.server.generated:
            self.send_bytes(200, (OUTPUT / name).read_bytes(), "image/png")
            return
        self.send_error(404)

    def do_POST(self):
        if self.headers.get("Host") != AUTHORITY or self.headers.get("Origin") != ORIGIN:
            self.send_json(403, {"error": "ローカル操作ページから実行してください。"})
            return
        if self.path not in ACTIONS and self.path != "/api/draft":
            self.send_json(404, {"error": "操作が見つかりません。"})
            return
        if self.headers.get_content_type() != "application/json":
            self.send_json(415, {"error": "JSON が必要です。"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 65536:
                raise ValueError("入力が空か大きすぎます。")
            self.connection.settimeout(5)
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError("入力形式を確認してください。")
        except (OSError, ValueError) as error:
            self.send_json(400, {"error": str(error)})
            return

        if self.path == "/api/draft":
            try:
                with self.server.draft_lock:
                    revision = save_draft(data)
            except (OSError, ValueError, KeyError) as error:
                self.send_json(400, {"error": str(error)})
            else:
                try:
                    self.send_json(200, {"revision": revision})
                except (BrokenPipeError, ConnectionResetError):
                    # タブを閉じた後も保存結果はディスクに残る。
                    pass
            return

        if not self.server.operation.acquire(blocking=False):
            self.send_json(409, {"error": "実行中の処理が終わるまでお待ちください。"})
            return
        try:
            response = self.run_action(data)
        except (OSError, ValueError, KeyError) as error:
            status, response = 400, {"error": str(error)}
        else:
            status = 200
        finally:
            self.server.operation.release()
        self.send_json(status, response)

    def run_action(self, data):
        text = data.get("text")
        if not isinstance(text, str) or not text.strip():
            raise ValueError("テキストを入力してください。")

        if self.path == "/api/translate":
            glossary = data.get("glossary", "")
            if not isinstance(glossary, str):
                raise ValueError("用語集を確認してください。")
            ensure_ollama(pipeline.TRANSLATION_MODEL, self.server.children)
            return {"text": pipeline.translate(text, glossary)}

        if self.path == "/api/enhance":
            ensure_ollama(pipeline.MODEL, self.server.children)
            return {"text": pipeline.rewrite(text.strip(), pipeline.MODEL)}

        seed = data.get("seed", "5060")
        if not isinstance(seed, str) or not re.fullmatch(r"[0-9]{1,20}", seed):
            raise ValueError("シードは 0 以上、2^64 未満の整数で指定してください。")
        if int(seed) >= 2**64:
            raise ValueError("シードは 0 以上、2^64 未満の整数で指定してください。")
        ensure_comfy(self.server.children)
        filename = pipeline.generate(text, int(seed))
        if not re.fullmatch(r"yuru-anima-ja_[0-9]+_\.png", filename) or not (OUTPUT / filename).is_file():
            raise ValueError("保存された PNG を確認できませんでした。")
        self.server.generated.add(filename)
        return {"url": f"/images/{filename}", "path": str(OUTPUT / filename)}


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    try:
        server = LocalServer()
    except OSError as error:
        print(f"Web ページを起動できませんでした。{error}")
        return 1
    try:
        with server:
            print(f"{ORIGIN}/  終了するには Ctrl+C", flush=True)
            os.startfile(ORIGIN + "/")
            server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        stop_servers(server.children)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
