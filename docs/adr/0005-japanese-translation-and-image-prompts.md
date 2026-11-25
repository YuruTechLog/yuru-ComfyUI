# ADR-0005 — 日英翻訳と画像向けの補足を分ける

- ステータス — Accepted（2026-11-25、ユーザーが採用）
- 日付 — 2026-11-25

## 文脈

[ADR-0004](0004-local-prompt-rewriting.md) で Gemma 4 E4B に日本語から英語の画像指示への書き換えを任せた。アザラシがビーチバレーをし、造語の「さんまーへっどしゃーく」が観戦する題材では、翻訳段階で配役が崩れると、同じ Anima-Turbo でも絵が変わった。

## 決定

- 日英翻訳には [PLaMo 3 Translate 2B Q4_K_M](https://huggingface.co/pfnet/plamo-3-translate-2b-GGUF) を採用する。訳文を確認し、構図や見た目の描写を補うときは Gemma 4 E4B を使う。Gemma に原文から直接画像向けの英文を書かせる既存の使い方も維持する。
- 翻訳先を英語に固定し、繰り返し使う動物名・固有名・造語は用語集に置く。原文と用語集は別のメッセージに渡す。
- 生成前に英文で主体・行動・観客の位置を確認できるようにする。訳文を直した場合は、その訳を比較対象に残す。
- 2026-11-25、配役や造語が訳文でずれたら用語集を追加・修正し、同じ原文を PLaMo で再翻訳する。訳が合っていて、絵に必要な描写が足りないときは Gemma に渡す。
- 2026-11-25、Codex を使わずにこの手順を進められる Windows 用のメニューを用意した。日本語・用語集・訳文・画像向けの英文は `C:\AI\AnimaPrompt` に置き、画像の生成は英文を表示して利用者が確認した後に行う。

[Mermaid のフロー図](../anima-prompt-flow.mmd) と [実行手順](../concept.md#日本語から-anima-turbo-で生成する) を参照。

## 実験から分かったこと

- 同じ英文・シード・解像度では、Anima-Turbo はアザラシが選手でサメが観客という配役を描いた。Counterfeit は人間を選手に描いた。各モデルの生成設定は異なる。
- 英語の補足なしの同じ日本語に対し、Gemma はアザラシを `seal` と訳したが、観客は `sanma-head-shake` と音写に近い表現になった。Bonsai 2.5 27B Q2_0 はアザラシを `azara` という技として解釈した。どちらも一題材の結果。
- 2026-11-25、PLaMo 2B は用語集なしでも `seal` と観戦の関係を残し、造語を `Sanma Headshark` と訳した。用語集に `あざらし => seal` と `さんまーへっどしゃーく => silver-blue hammerhead shark` を加えると、観客の訳が指定どおりになった。原文の「画像作って」も訳出された。今回は訳文の比較までで、PLaMo の訳文による画像生成は実施していない。
- 画像モデルに体の形を具体的に指定するとアザラシの背中や後ろびれは改善したが、手前の後ろびれは重なり、サメの頭の形も安定しなかった。訳文の忠実さと、画像での形状の忠実さは別々に確認する。

## 実行環境

Ollama のモデル保存先は `C:\AI\Ollama\models`。日本語は `user` メッセージにそのまま置き、先頭の `system` メッセージに `[plamo-translate]`、`source_lang=ja`、`target_lang=en` を指定する。用語集は `glossary=原語 => 訳語` を1行ずつ追加する。詳細は [PFN のモデルカード](https://huggingface.co/pfnet/plamo-3-translate-2b-GGUF)。

- 2026-11-25、Ollama 0.40.18 の既存ランタイムが RTX 5060 Laptop の CUDA に全25レイヤーを載せて翻訳した。コンテキスト上限は 2048、temperature は 0。Ollama が報告したモデルの VRAM 割り当ては約1.70 GiB。
- 2026-11-25、`anima_prompt.py --mode translate` の用語集あり・なしで上記の訳文を再現した。用語集ありの訳を `--mode enhance` に渡すと、Gemma の英文にも `silver-blue hammerhead shark` と観戦の役割が残った。
- 先行事例では、小規模な英日比較で 2B と 8B が同じ俗語を誤訳した。Windows でのゲーム翻訳では、文脈が必要な訳は手直しして保持している。サイズを上げる前に、訳先・用語・文脈を明示した条件で評価する。 [英日比較](https://note.com/hacklog_stealth/n/na916f05f8f64) · [ゲーム翻訳の実装記録](https://zenn.dev/marvelousu/articles/plamo-local-translation)

## 今後の評価

別の題材でも、配役・固有名・数が維持されるかを見る。用語集なしの訳も保存して、用語集によって変わった箇所を確認する。
