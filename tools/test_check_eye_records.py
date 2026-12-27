"""観察と作画指示の差分検査。画像やモデルは不要。"""

import hashlib
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_eye_records as audit


class EyeRecordTests(unittest.TestCase):
    row = {"見える目の数と位置": "1個・画面右", "虹彩の色と上下の明暗": "茶色で下部が明るい", "眉の有無": "あり"}
    instruction = "画面右に目を1個。眉があり、茶色の虹彩は下部を明るくする。"

    def test_matching_terms(self):
        self.assertEqual(audit.compare([self.row], self.instruction), [])

    def test_disagreement_even_if_instruction_mentions_brow(self):
        other = {**self.row, "眉の有無": "なし"}
        self.assertEqual(audit.compare([self.row, other], self.instruction), ["眉の有無が観察間で競合"])

    def test_review_tail_and_summary_fields_do_not_hide_omission(self):
        notes = [["L", [0, 0, 352, 352], self.row]]
        prompt = "統合。" + json.dumps(notes) + "校正資料 " + self.instruction
        req = {"messages": [{"content": prompt}]}
        text = {**self.row, "作画指示": "眉下端と上まぶたの隙間は37.5px。"}
        data = {"req": req, "hash": hashlib.sha256(json.dumps(req).encode()).hexdigest(),
                "text": text, "raw": {"done_reason": "stop", "message": {"content": json.dumps(text)}}}
        findings = audit.inspect(data)
        for term in ("1個", "画面右", "茶色", "下部", "明るさ"):
            self.assertIn(term, " ".join(findings))
        data["text"]["作画指示"] = self.instruction
        with self.assertRaisesRegex(ValueError, "原文"):
            audit.inspect(data)
        req["messages"][0]["content"] = "変更"
        with self.assertRaisesRegex(ValueError, "ハッシュ"):
            audit.inspect(data)


if __name__ == "__main__":
    unittest.main()
