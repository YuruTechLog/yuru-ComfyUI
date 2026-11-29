"""ステージ済みの画像・モデル・大きなファイルを検出する。"""

import argparse
import os
import subprocess
import sys


MAX_BYTES = 10 * 1024 * 1024
BLOCKED_SUFFIXES = {
    ".safetensors", ".ckpt", ".gguf", ".pt", ".pth", ".onnx", ".bin", ".pkl", ".pickle",
    ".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".tif", ".tiff",
    ".psd", ".psb", ".kra", ".ora",
}


def git(*args, input_data=None):
    return subprocess.run(
        ["git", *args], input=input_data, stdout=subprocess.PIPE, check=True
    ).stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--staged", action="store_true", required=True, help="ステージ済みの変更を検査")
    parser.parse_args()
    changed = set(git("diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z").split(b"\0"))
    entries = []
    for record in git("ls-files", "--stage", "-z").split(b"\0"):
        if not record:
            continue
        metadata, name = record.split(b"\t", 1)
        mode, oid, stage = metadata.split()
        if name in changed and stage == b"0" and mode != b"160000":
            entries.append((name, oid))
    if not entries:
        return 0
    objects = git("cat-file", "--batch-check=%(objecttype) %(objectsize)",
                  input_data=b"".join(oid + b"\n" for _, oid in entries)).splitlines()
    if len(objects) != len(entries):
        raise RuntimeError("Git オブジェクトの検査結果が不足しています")
    problems = []
    for (name, _), info in zip(entries, objects, strict=True):
        kind, size = info.split()
        if kind != b"blob":
            raise RuntimeError("Git オブジェクトがファイルではありません")
        decoded = os.fsdecode(name)
        suffix = os.path.splitext(decoded)[1].lower()
        if suffix in BLOCKED_SUFFIXES:
            problems.append(f"画像またはモデル形式: {decoded}")
        if int(size) > MAX_BYTES:
            problems.append(f"10 MiB 超 ({int(size)} bytes): {decoded}")
    if problems:
        print("コミットを中止しました。モデル・画像・大きな生成物は C:\\AI に保存してください。", file=sys.stderr)
        for problem in problems:
            print(f"  {problem}", file=sys.stderr)
        print("ステージ解除: git restore --staged -- <ファイル>", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
