# 2D 画像とキャラクターの特徴

## プロンプトの作り方

- 最初に誰が何をしているかを書く。自然文なら短い複数文に分け、複数の主体がいるときは特徴や動作を主体ごとに書く。Anima は自然文と Danbooru 形式のタグを扱える。 [Anima のモデルカード](https://huggingface.co/circlestone-labs/Anima#natural-language-prompting-tips)
- 背景、人物の線や陰影、雰囲気を切り替えるときは、同じモデル、シード、サイズで一項目ずつ変える。Anima-Turbo の公式目安は CFG 1、8〜12 ステップ。既存ワークフローの 768 × 768、バッチ1、10ステップを起点にする。 [Anima のモデルカード](https://huggingface.co/circlestone-labs/Anima#versions)
- Web 版の指定セットは確認欄の英文に追記される。背景や雰囲気の指定が元の英文と矛盾する場合は、生成前に英文を編集する。人物の候補は人物が登場する場面で選ぶ。

## コンセプト見本

最初の題材は灯台守をモチーフにしたオリジナルの成人キャラクター「しおの あかり」。**銅色の左右非対称なショートボブ、左のこめかみの白い三日月ピン、青緑の短いケープと襟元の四角い琥珀色の留め具**を識別点にする。背景や照明は変えてよい。

Web 版では「しおの あかりの特徴を入れる」で特徴欄に英文を入れられる。背景・人物・雰囲気の候補とは独立している。

2026-11-25、Anima-Turbo v1.1、768 × 768、シード 51129 で、無地の正面見本と夕暮れの港の見本を生成した。銅色のボブ・三日月ピン・ケープ・琥珀色の留め具は両方に現れた。留め具やピンの輪郭、髪の長さには差があった。

## 三面図で顔と衣装を揃える

- 正面の基準 PNG は `C:\AI\LoRA\shioakari\reference\shioakari-front.png`。実験では、正面を img2img に入れると正面に戻りやすく、横を入力すると元の横の顔立ちが残りやすかった。肌色を寄せても、目・鼻・顎・前髪で別人に見える候補が残った。
- 正面・斜め・真横の顔アップを先に比較する。頭頂・目の中心・顎の高さを揃え、鼻先から顎、首までの輪郭と、片目にかかる前髪の落ち方を確認する。肌の明部は基準正面の `#F2D4C6` を目安にする。全身では肩・腰・ケープの裾・ブーツの履き口・靴底にもガイドを引く。比較図の拡縮は縦横比を維持する。 [三面図の制作解説](https://binus.ac.id/bandung/dkv/2025/11/04/character-turnarounds-understanding-form-in-2d-space)
- Anima Ref Adapter v2 は正面の外見を参照し、角度や構図を別に指定する比較候補。作者は Anima-Base v1.0 を推奨し、フルモデルの Turbo は未検証と記載している。同リポジトリの SnapRef 経路は ComfyUI 0.29.0 以上が必要。手元で確認済みの 0.28.0 と RTX 5060 Laptop 8 GB でどの経路が使えるかは別途確認する。 [アダプターのガイド](https://github.com/ArcAnima/ComfyUI-Anima-Ref-Adapter/blob/main/docs/guide.en.md) · [互換性と実測](https://github.com/ArcAnima/ComfyUI-Anima-Ref-Adapter#speed-and-compatibility)

## Anima-Base と Turbo の比較

| モデル | 開発元の位置づけ | 作業での使い方 |
| --- | --- | --- |
| Anima-Base v1.0 | 事前学習済みベース。多様性とスタイルの指示に対する柔軟性を重視。生成目安は30〜50ステップ、CFG 4〜5 | 顔と角度の調整を試す。LoRA の学習ベースに使う案 |
| Anima-Turbo v1.1 | 少ないステップで生成できる蒸留版。既定の絵柄が強く、安定性が上がる一方で出力の多様性が減る。生成目安は8〜12ステップ、CFG 1 | 構図やプロンプトを素早く比較する |

違いは [Anima のモデルカード](https://huggingface.co/circlestone-labs/Anima#versions) に基づく。両方で共通の Qwen3 0.6B テキストエンコーダーを使う。あかりの角度・顔立ちは同一シードで一度比較したが、複数シードでの評価は未実施。比較手順は [ADR-0007](adr/0007-anima-base-turbo-evaluation.md) に記録した。

## 翻訳と画像モデルの違いを見分ける

- PLaMo は場面の日本語を翻訳する。造語や固定の訳語は用語集で揃える。Gemma で補足する場合は角度・背景・動作を渡し、顔や衣装の確定済み英文は補足の後に追加する。参照アダプターを使う場合は、作者のガイドに沿って場面・角度中心のプロンプトを別に作る。 [PLaMo の翻訳設定](https://huggingface.co/pfnet/plamo-3-translate-2b-GGUF) · [参照アダプターのガイド](https://github.com/ArcAnima/ComfyUI-Anima-Ref-Adapter/blob/main/docs/guide.en.md)
- プロンプトを比較するときはモデル・参照・画像サイズ・シード・生成設定を固定する。モデルを比較するときは最終英文・参照・画像サイズ・シードの集合を固定して、各版の推奨設定を使う。PNG のメタデータと元の日本語を照合し、翻訳・補足で条件が消えたか、英文に残っていても絵に反映されなかったかを見る。

## LoRA 用の素材準備

ローカル作業場所は `C:\AI\LoRA\shioakari`。生成見本は `candidates`、採用する画像と同名の `.txt` キャプションは `train`、学習に含めず比較に使う絵とプロンプトは `holdout` に置く。採用するキャプションは画像を見て確認する。

- 同じキャラクターを違う角度、ポーズ、背景で集める。ピンの位置やケープの形が違う絵、手足が崩れた絵、ほぼ同じ構図の重複は候補から外す。
- キャプションには共通トリガー `shioakari keeper` と、画ごとに変わる背景やポーズを書く。今回の固定したい特徴は画像側で揃える。見本の生成プロンプトは PNG メタデータから確認できる。
- 学習ベースの候補は Anima-Base。開発元の案内に沿って初回は LLM アダプターを学習対象に含めない。Anima 用の学習器として `sd-scripts` のガイドを参照する。RTX 5060 Laptop 8 GB で試験学習を実施した。結果と制約は ADR-0007 に記録した。 [モデル開発元の学習メモ](https://huggingface.co/circlestone-labs/Anima#finetuning-tips) · [sd-scripts の Anima ガイド](https://github.com/kohya-ss/sd-scripts/blob/main/docs/anima_train_network.md)
- 比較シートは選別に使い、学習に採用する絵は1枚に1人・1視点で用意する。評価用の場面では同じシードで LoRA あり・なしを比較する。公開の学習事例はコアの外見を揃える素材と表情・ポーズを増やす素材を区別している。 [Anima のキャラクター LoRA 実験記録](https://huggingface.co/BackGwa/Character-LoRA-Anima) · [sd-scripts のデータセット設定](https://github.com/kohya-ss/sd-scripts/blob/main/docs/config_README-en.md)

## しおの あかりの固定項目と検証

2026-11-26、ユーザーの整理を基準に、以下の3項目を別々に確認する。固定とは毎回の判定基準として維持することで、単一ノードが完全に拘束する意味ではない。

| 項目 | 基準と観察点 | 今回の方法と制約 |
| --- | --- | --- |
| ピン・ケープ・服装 | 正面基準の三日月ピンの形と位置、青緑のケープ丈、前の四角い留め具、紺のズボンと茶色のブーツの境目 | 全身基準・部位拡大で照合。背面に写らない仕様は未決定。部分修正はモデルに合うワークフローを確認する |
| 体型・ポーズ | 頭身、肩・腰・膝・靴底、手足の比率。設定画では立ち姿と縮尺を揃え、体と顔の向きを別に見る | 3D姿勢は体の制御画像として使う。顔・服が同じ向きを向く保証はなく、実際に前回は正面へ引っ張られた |
| 顔 | 目の形・色・位置、顔の輪郭、鼻と口、前髪と肌の明るさ | 正面顔の拡大と全身基準で照合。側面の隠れた形は正面1枚から確定できない |

正面基準から切り出した確認用画像は `C:\AI\LoRA\shioakari\reference\detail-crops`。この画像は見た目の確認用で、各部位を独立した条件としてモデルに与えて固定できることは未検証。ピンや留め具を部分修正する際は、境界と、修正範囲外を含めた全体の整合を確認する。 [ComfyUI の部分修正](https://docs.comfy.org/tutorials/basic/inpaint)

角度を揃える設定画の段階では背景・明るさ・立ち姿を固定する。素材学習ではポーズ、表情、距離や背景が異なる画像も選別して加え、学習から外したシード・画角・場面で評価する。特定の枚数やキャプション方法を成功の保証とは扱わず、画像ごとの内容と学習結果を見て調整する。 [Anima Ref Adapter の手法](https://github.com/ArcAnima/ComfyUI-Anima-Ref-Adapter/blob/main/docs/report.md) · [Anima 学習器のガイド](https://github.com/kohya-ss/sd-scripts/blob/main/docs/anima_train_network.md)

参照アダプターの作者は、外見は参照画像に任せて場面やポーズをプロンプトで指定する使い方を案内している。前回の20方向では外見の文章も付けたため、同じ参照・姿勢・シードで外見指定の有無を比較する。 [Anima Ref Adapter](https://github.com/ArcAnima/ComfyUI-Anima-Ref-Adapter) · [3D姿勢との併用例](https://github.com/quinteroac/ComfyUI-Anima-CharRef-LLLite)
