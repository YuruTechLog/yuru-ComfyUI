# yuru-ComfyUI

2D キャラクターを「人が見て同じキャラクターだと同定できる」形で、再現できる手順として生成する方法の研究リポジトリ。しおの あかりは最初の評価例で、特定キャラクターの完成は目的ではない（[研究計画](docs/character-identity-research.md)、[ADR-0008](docs/adr/0008-character-layer-decomposition.md)）。

`CLAUDE.md` はこのファイルを読み込むだけ。決まりはここに置く。

## 不変ルール

1. **応答・文書・コミットは日本語で書く。**
2. **docs が仕様の正。** 構成の変更は [docs/concept.md](docs/concept.md) を先に直してから実装する。
3. **設計判断は ADR に1決定1ファイルで残す。** 既存 ADR の決定は書き換えず、覆すときは新しい ADR を立てて古い方を `Superseded by ADR-NNNN` にする。何を ADR にするか、書式、拾い漏れの点検は [docs/adr/README.md](docs/adr/README.md)。
4. **決めるのはユーザー。** アシスタントは提案し、記録する。ユーザーの指示は原文と日付で残し、自分の言い換えで置き換えない。Accepted にできるのはユーザーの判断だけ。
5. **実験結果を推測で埋めない。** 試行数（シード・枚数）、未検証の範囲、比較条件の違いを書く。見えない部位の補完や生成された形は推測であり、正解として扱わない。
6. **機械が判定してよいのは保持だけ。** 画素・ハッシュ・座標・マスクの一致は機械で確かめる。同定・自然さ・完成度・採否は人が決める。候補を基準画像や `train` に自動で移さない。固定部品はガイドラインで、差分０を合格の条件にしない（[ADR-0010](docs/adr/0010-fixed-parts-as-guideline.md)）。
7. **ユーザーの明示指示まで行わないこと。** 新たな LoRA 学習、追加購入、新しいモデル・ノードの導入（[ADR-0013](docs/adr/0013-defer-lora-training.md)）。検証は今の PC でできる範囲に限り、ComfyUI は検証を保てるなら最新に合わせてよい（[ADR-0018](docs/adr/0018-local-pc-resources.md)）。実験は `C:\AI` 配下の別環境で行う。
8. **置き場所を分ける。** アプリ、モデル、素材、生成物は `C:\AI` 配下。Git には文書と再利用するワークフローを置く。初回セットアップ以降の変更はブランチと PR で扱う。

## 作業の終わりに決定を拾う

コミット・PR の前と、会話を閉じる前に、[docs/adr/README.md](docs/adr/README.md) の「拾い漏れの点検」を回す。会話・Issue コメント・実験記録の中で決まったことは、ADR に起票するか、[決定の一覧](docs/decisions.md) の「起票待ち」に出典付きで1行足す。**どちらにも無い決定は、決まっていないのと同じに扱われる。**

## 作業前に読むもの

| 作業 | 読む |
| --- | --- |
| 設計判断・方針の変更、ADR を書く | [docs/adr/README.md](docs/adr/README.md) → [決定の一覧](docs/decisions.md) |
| キャラクターの同定・部品・4方向の作業 | [研究計画](docs/character-identity-research.md)、[テンプレート評価手順](docs/character-template-evaluation.md)、[同定チェックリスト](docs/character-identity-checklist.md) |
| しおの あかりの画像を扱う | [基準の観察メモ](docs/shio-no-akari-identity-reference.md)、最新のレビュー（`docs/shio-no-akari-review-*.md`）、GitHub の作業中 Issue |
| ComfyUI・翻訳・LoRA の環境を触る | [docs/concept.md](docs/concept.md)、[2D 画像と LoRA](docs/anima-2d-and-lora.md) |
| Issue の作業を進める | その Issue の本文とコメント全部。完了条件や順序が変わっていれば「拾い漏れの点検」の対象 |

## 役割の分け方

| 仕事 | 担当 |
| --- | --- |
| 研究の問い・評価基準・ADR・採否の提案 | 上位モデル（Claude は Fable / Opus、Codex は上位の設定）。採否はユーザー |
| 決まった条件での実験の実行、スクリプト、出典に当てる調査 | 中位モデル |
| 棚卸し・まとめ・候補集め | 下位モデル。結果は上位が1件は抜き取って確かめる |

下位の報告の断定（「〜は無かった」「〜は一致した」）を確かめずに ADR へ写さない。
