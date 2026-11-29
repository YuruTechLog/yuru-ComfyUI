"""ADR のファイルと決定の一覧（docs/decisions.md）の整合を確かめる。

使い方: python tools/check_adr.py
問題があれば NG 行を出して終了コード 1 を返す。
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ADR_DIR = ROOT / "docs" / "adr"
DECISIONS = ROOT / "docs" / "decisions.md"

ADR_NAME = re.compile(r"^(\d{4})-[a-z0-9-]+\.md$")
STATUS_LINE = re.compile(r"^- ステータス — (.+)$", re.MULTILINE)
VALID_STATUS = re.compile(
    r"^(Proposed|Accepted|Rejected|Deprecated|Superseded by ADR-(\d{4}))(（.*）)?$"
)
TABLE_LINK = re.compile(r"\[(\d{4})\]\(adr/([^)]+)\)")


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    adrs: dict[str, Path] = {}
    for path in sorted(ADR_DIR.glob("*.md")):
        if path.name in ("README.md", "template.md"):
            continue
        match = ADR_NAME.match(path.name)
        if not match:
            errors.append(f"{path.name}: ファイル名が NNNN-slug.md の形ではない")
            continue
        number = match.group(1)
        if number in adrs:
            errors.append(f"{path.name}: 番号 {number} が {adrs[number].name} と重複")
        adrs[number] = path

    statuses: dict[str, str] = {}
    for number, path in adrs.items():
        text = path.read_text(encoding="utf-8")
        if not text.startswith(f"# ADR-{number} — "):
            errors.append(f"{path.name}: 1行目が「# ADR-{number} — 」で始まらない")
        found = STATUS_LINE.search(text)
        if not found:
            errors.append(f"{path.name}: 「- ステータス — 」の行が無い")
            continue
        status = found.group(1).strip()
        valid = VALID_STATUS.match(status)
        if not valid:
            errors.append(f"{path.name}: ステータス「{status}」は README の一覧に無い")
            continue
        statuses[number] = valid.group(1)
        target = valid.group(2)
        if target and target not in adrs:
            errors.append(f"{path.name}: 置き換え先 ADR-{target} のファイルが無い")
        if valid.group(1) == "Accepted" and "ユーザー" not in status and "決めた人 — ユーザー" not in text:
            warnings.append(f"{path.name}: Accepted だがユーザーの判断の記録が無い")

    listed: dict[str, tuple[str, str]] = {}
    for line in DECISIONS.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        link = TABLE_LINK.search(line)
        if not link:
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        listed[link.group(1)] = (link.group(2), cells[-1] if cells else "")

    for number, path in adrs.items():
        if number not in listed:
            errors.append(f"decisions.md: ADR-{number} が一覧に無い")
            continue
        file_name, table_status = listed[number]
        if file_name != path.name:
            errors.append(f"decisions.md: ADR-{number} のリンク先 {file_name} が実在のファイル名 {path.name} と違う")
        if number in statuses and not table_status.startswith(statuses[number]):
            errors.append(
                f"decisions.md: ADR-{number} のステータス「{table_status}」が ADR の「{statuses[number]}」と違う"
            )
    for number in listed:
        if number not in adrs:
            errors.append(f"decisions.md: ADR-{number} のファイルが無い")

    for warning in warnings:
        print(f"注意 {warning}")
    for error in errors:
        print(f"NG {error}")
    if errors:
        return 1
    print(f"OK ADR {len(adrs)} 本と決定の一覧が一致")
    return 0


if __name__ == "__main__":
    sys.exit(main())
