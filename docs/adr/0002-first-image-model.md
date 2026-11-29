# ADR-0002 — 初回のアニメ画像生成に Counterfeit V3.0 を使う

- ステータス — Proposed
- 日付 — 2026-11-25
- 決めた人 — 未決定。ユーザーの依頼は「とりあえず軽そうな2D画像、アニメ系、テキスト系向けがよい」（U002）で、Counterfeit V3.0 はアシスタントが選んだ。次の発言「2026/11/25 時点でもっといいモデル、流行ってるモデルあるんちゃうの？」（U006）で Anima の比較（ADR-0003）に移った。[発言番号](sources/chat-history-20261129.md)

## 文脈

RTX 5060 Laptop（VRAM 8 GB）で、文章からアニメ調の静止画を生成する。

## 決定案

初回は [Counterfeit V3.0 の修正版 FP16](https://huggingface.co/gsdf/Counterfeit-V3.0/blob/d8ce63b3eb8e9102e54b3fcc07f9cb7a28ef30fc/Counterfeit-V3.0_fix_fp16.safetensors) を使い、512 × 512 px で1枚生成する。

## 理由

重みは約 2.13 GB の単一ファイルで、ComfyUI 標準ノードで試せる。

## 結果

モデルの配置先と再現手順は [ローカル環境](../concept.md) に記録する。

- 2026-11-25、配布元 API の SHA-256 と照合して配置した。ComfyUI 0.28.0 が RTX 5060 Laptop を CUDA で認識し、ワークフローで 512 × 512 px の PNG を1枚出力した。
