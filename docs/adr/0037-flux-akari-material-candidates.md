# ADR-0037 — あかりの素材候補生成を FLUX で進める

- ステータス — Accepted（2026-12-07、ユーザーの会話での指示）
- 日付 — 2026-12-07
- 決めた人 — ユーザー。原文「じゃああかりの基準画像とこれまでの実験結果を確認して、LoRA素材を揃える作業に戻ろう。現状と次に試す手順を整理して、Issue #6 と ADR にも反映してね。」「FLUXベースで作業しよう」（2026-12-07、会話）
- 関連 — [ADR-0007](0007-anima-base-turbo-evaluation.md)、[ADR-0013](0013-defer-lora-training.md)、[ADR-0028](0028-multiview-lora-template-goal.md)、[ADR-0036](0036-pause-comic-return-to-character-lora.md)、[Issue #6](https://github.com/YuruTechLog/yuru-ComfyUI/issues/6)

## 文脈

対象は四属性案ではなく、しおの あかり。元の全身正面と後の正面顔候補には役割の違いがあり、参照元を明示する。既存の [FLUX・Qwen の斜め比較](https://github.com/YuruTechLog/yuru-ComfyUI/issues/6#issuecomment-7434968191) は各３シードで横顔寄り、[少し右向きの比較](https://github.com/YuruTechLog/yuru-ComfyUI/issues/6#issuecomment-7435077217) は各２シードで FLUX の２枚が正面に近く、向きが明確でなかった。目・輪郭等の同一性も人の評価が必要で、正面から望む角度を保つ方法は未確立。モデル・入力経路・設定が異なり FLUX が他モデルより優れるとは結論できない。

## 決定

既存のローカル FLUX.2 klein 4B を使い、あかりの正面を参照した複数視点の素材候補を生成・比較する作業を進める。候補を学習素材へ移すかは人が判断する。

## 結果

具体的な基準、既存結果、次の比較と記録は Issue #6 に残す。まず正面の保持と小さな向きを切り分け、その後に斜め・横・背面へ広げる。生成に FLUX を使う指定であり、学習ベースを FLUX に変更する決定ではない。Anima-Base での学習方針は [ADR-0007](0007-anima-base-turbo-evaluation.md) に残り、今後の対象モデルと素材の適合性は学習前に確認する。新たな学習は [ADR-0013](0013-defer-lora-training.md) に従う。

## 確かめ方

入力画像・ワークフロー・シード・候補を保存し、向きと同一性を分けて人が確認する。評価用入力は学習候補と分け、隠れた箇所や生成で補った形を確定設定と扱わない。
