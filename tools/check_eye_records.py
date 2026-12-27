"""Y比較の保存済みJSONから、観察欄と作画指示の表記差を報告する。"""

import argparse
import hashlib
import json
from pathlib import Path


def compare(records, instruction):
    """この比較の固定語彙だけを扱う。表記がない場合も削除や誤りとは断定しない。"""
    findings = []
    terms = {
        "見える目の数と位置": ("1個", "画面左", "画面右"),
        "虹彩の色と上下の明暗": ("茶色", "下部"),
    }
    for key, words in terms.items():
        for word in words:
            if any(word in row[key] for row in records) and word not in instruction:
                findings.append(f"作画指示に同表記なし（{word}）")
    if any("明るい" in row["虹彩の色と上下の明暗"] for row in records):
        if "明る" not in instruction:
            findings.append("作画指示に明るさの表記なし")
    brows = {row["眉の有無"] for row in records}
    if len(brows) > 1:
        findings.append("眉の有無が観察間で競合")
    if "あり" in brows and "眉" not in instruction:
        findings.append("作画指示に眉の表記なし")
    return findings


def inspect(data):
    req = data["req"]
    digest = hashlib.sha256(json.dumps(req).encode()).hexdigest()
    if data["hash"] != digest:
        raise ValueError("保存した依頼とハッシュが不一致")
    raw = data["raw"]
    if raw["done_reason"] != "stop" or json.loads(raw["message"]["content"]) != data["text"]:
        raise ValueError("回答未完了または原文と記録が不一致")
    prompt = req["messages"][0]["content"]
    # Y5の末尾には校正資料があるため、先頭の観察記録配列だけを取り出す。
    notes, _ = json.JSONDecoder().raw_decode(prompt, prompt.index("[["))
    records = [fields for name, box, fields in notes]
    instruction = data["text"]["作画指示"]
    if not records or not isinstance(instruction, str) or not instruction.strip():
        raise ValueError("観察または作画指示が空")
    return compare(records, instruction)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="front-Y1-*.json などを含むフォルダー")
    args = parser.parse_args()
    files = sorted(p for view in ("front", "side") for p in args.folder.glob(f"{view}-Y[1-5]-*.json"))
    if not files:
        parser.error("比較記録がありません。")
    flagged = 0
    for path in files:
        try:
            findings = inspect(json.loads(path.read_text(encoding="utf-8-sig")))
        except (OSError, ValueError, TypeError, KeyError, IndexError) as exc:
            parser.error(f"{path.name} を検査できません。{exc}")
        if findings:
            flagged += 1
            print(path.name, "、".join(findings))
    print(f"検査 {len(files)} 件、要確認 {flagged} 件")


if __name__ == "__main__":
    main()
