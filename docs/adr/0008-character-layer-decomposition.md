# ADR-0008 — キャラクター制作テンプレートの評価とレイヤー編集

- ステータス — Proposed
- 日付 — 2026-11-28
- 関連 — [ADR-0007](0007-anima-base-turbo-evaluation.md)、[小物の検討 Issue #4](https://github.com/YuruTechLog/yuru-ComfyUI/issues/4)

## 文脈

このプロジェクトの上位目的は、完成度の高いキャラクター画像を制作するため、基準画像の管理、素材の作成・選別、レイヤー編集、試験 LoRA と比較を繰り返せるテンプレートを評価することである。しおの あかりは最初の評価例として扱い、特定のキャラクターの完成をプロジェクト全体の目的にはしない。基準画像は個性と比較の出発点であり、完全一致を目的としない。

しおの あかりの正面候補を参照し、Anima-Base と参照アダプター、3D 姿勢制御を使って左右の顔を試作した。正面から目・眉・鼻・口・輪郭と髪の見え方を維持した横顔は得られていない。部分修正では、目を保護できた一方、髪の境界が四角くなったり、鼻や口の変更で表情が変わったりした。

現在の実験用正面候補は `C:\AI\LoRA\shioakari\eye-match-20261128\733301-skin.png`。左右の頭髪を調整した試行と正面・修正前後の比較は `C:\AI\LoRA\shioakari\head-foundation-20261128\front-before-after.png` に保存した。目の保護範囲は画素単位で維持したが、髪の継ぎ目が残るため、修正後の左右画像を学習素材として採用していない。

顔、目、前髪をそれぞれ保護・編集できれば、既に気に入った箇所を保ったまま前後関係を調整できる可能性がある。小物の仕様は顔・頭の検討から分け、Issue #4 で扱う。

## 決定案

- キャラクターごとの基準画像、素材候補、選別理由、実行設定、評価結果を区別し、人が確認する箇所を含む再利用可能な手順として整理する。自動採用や LoRA の量産は前提にしない。
- 正面候補を原本として保存し、顔・目と眉・前髪・後ろ髪などを分けて編集し、重ね合わせる実験を行う。前髪は目の前に置き、目が見える・隠れる状態を比較する。
- [See-through](https://github.com/shitagaki-lab/see-through) と [ComfyUI-See-through](https://github.com/jtydhr88/ComfyUI-See-through) を候補として、まず正面１枚を分解し、目、前髪、顔のレイヤーと再合成画像を人が確認する。下記のとおり初回の動作を確認した。元絵との差には改善候補もあるため、完成度と意図を評価して採否を決める。
- 導入する場合は `C:\AI` 配下の実験環境で依存関係とモデルを管理し、既存 ComfyUI 環境への影響を避ける。取得元・バージョン・ライセンス・保存場所を確認する。再利用するワークフローと設計文書は Git に置き、生成画像・モデルは Git に入れない。
- 正面の分解・再合成を確認してから、左右それぞれの画像で目の角度、眉、鼻、口、耳、輪郭、前髪を評価する。正面の目を横顔にそのまま貼らない。見えない部分の補完は生成された推測であり、正解として扱わない。
- 学習素材は、レイヤーを自然に合成し、向き・顔・色・継ぎ目・重複を人が確認した画像から選ぶ。既存の未採用候補や自動補完を無条件に `train` に移さない。
- LoRA は画像の各部品を独立したレイヤーとして学習するものとはみなさない。目を含まない学習損失のマスクは少数素材で検証する候補とし、マスクが目への影響を完全に防ぐとは仮定しない。新たな LoRA 学習は、この ADR の記録や分解実験だけでは実行しない。

## 理由

- [Live2D の公式手順](https://docs.live2d.com/en/cubism-editor-manual/divide-the-material/) は、まつ毛、眼球、輪郭などを素材として分ける。レイヤーを使った制作自体は Live2D の用途で確立した作業である。
- [See-through の論文](https://arxiv.org/abs/2602.03749) はアニメ画像から意味を持つレイヤーと重なり順を推定し、隠れた部分を補完する。自動分解は作業の出発点になり得るが、Live2D 制作全体やキャラクター LoRA 素材作成での利用率は確認できない。
- [ComfyUI 公式の Qwen-Image-Layered](https://docs.comfy.org/tutorials/image/qwen/qwen-image-layered) も画像を透明レイヤーへ分解する別候補。アニメの顔・前髪・目の分解精度や、当環境の VRAM での動作は未比較。
- [sd-scripts のマスク損失](https://github.com/kohya-ss/sd-scripts/blob/main/docs/masked_loss_README.md) は損失を画像の一部に限定できる。手元の `anima_train_network.py` は共通の `NetworkTrainer` を継承し、同共通処理にマスク損失があることを静的に確認した。Anima での実行と効果は未確認。

## 検証と結果

初回は正面候補１枚に限定し、以下を記録する。

1. 原本と再合成画像を並べ、目の輪郭・色、前髪の境界、肌色、髪色の差を確認する。差を機械的に欠点とせず、キャラクターらしさ、表情、完成度と照らして人が採否を判断する。
2. 目と前髪を別々に表示し、前髪の前後関係、隠れた領域の補完、レイヤーの重なり順を確認する。
3. RTX 5060 Laptop 8GB で完了するか、所要時間、VRAM、解像度、使用モデルと設定、失敗・制約を記録する。動作を事前に保証しない。
4. 良好な結果でも人の確認を経て候補とし、左右の安定性や LoRA の再現性が得られたとは扱わない。

### 2026-11-28 正面１枚の分解実験

- 実験環境は `C:\AI\SeeThrough`。既存の実験用 ComfyUI と同じコミット `8b0f107157b58f9ec79a19fb3182e78cb30f0a23` の別コピー、ComfyUI-See-through `98d754bf04f668647919ab750eccb0e0640faa81`、別ディレクトリに置いた追加依存を使用。Python と CUDA 対応 PyTorch、ComfyUI 用依存の一部は既存のものを読み取り専用で利用し、完全に独立した Python 環境ではない。`diffusers` は実験用の 0.37.1。
- LayerDiff 3D は [Hugging Face の公開版](https://huggingface.co/layerdifforg/seethroughv0.0.2_layerdiff3d/tree/4477e6ce529bc6a141732e1a55a4932176db3b89)、Marigold は [公開版](https://huggingface.co/layerdifforg/seethroughv0.0.1_marigold/tree/4f4ffc46050b6feb764b628859968a26e76e6b6a) を使用。両モデルの `LICENSE` と `NOTICE` は各モデルディレクトリに保存。重みには元モデル由来の条件も適用される。
- 本体は `C:\AI\SeeThrough\ComfyUI`、追加依存は `C:\AI\SeeThrough\deps`、モデルは `C:\AI\SeeThrough\ComfyUI\models\SeeThrough`、入力と出力はそれぞれ `C:\AI\SeeThrough\input`、`C:\AI\SeeThrough\output`。実験用起動スクリプトは `C:\AI\SeeThrough\run-comfy.py`。
- LayerDiff が追加で参照する `frankjoshua/juggernautXL_version6Rundiffusion` のスケジューラー設定をリビジョン `aadab4c7cb252b83a0e2d6f3386b8c837af23932` から取得し、実験用コピーのみでローカル参照に変更した。元設定の SHA-256 は `371a4e5ffe7196ed9dd7a7578371b904da989aebe41a10ad8449f837584a1f56`。
- CUDA、RTX 5060 Laptop 8GB、RAM 16GB、生成解像度 768、深度解像度 512、30 ステップ、seed 20261128、group offload 有効、LaMa 無効の ComfyUI API 実行が完了。ComfyUI の記録は 476.03 秒。LayerDiff の完了時ログは reserved 5.84 GiB で、厳密な実行全体のピーク計測ではない。
- 24 種の生成レイヤーから前後推定と後処理を行い、最終的に顔、前髪、後ろ髪、虹彩、まつ毛、白目、眉など 17 レイヤーと座標・順序メタデータを PNG / JSON で保存した。API のノード出力は PSD ファイル自体ではない。
- 原本を正方形に余白追加・縮小し、保存レイヤーをメタデータ順に白背景へ再合成した比較は `C:\AI\SeeThrough\output\comparison-original-recomposed.png`。個別レイヤー一覧は `C:\AI\SeeThrough\output\key-layers.png`、API ワークフローは同ディレクトリの `workflow-request.json`。見える側の目はおおむね残り、隠れていた側の目が前髪から少しのぞいた。三日月飾りは消え、首元と口も変わった。変化は個別に評価し、目がのぞくこと自体は表情や魅力の改善候補とする。採用は人の確認待ち。
- 初回実行はスケジューラーの外部参照を解決できず失敗した。別のスクリプト作成・起動コマンドは自動審査で拒否され、既存の ComfyUI API に直接投入する方法で実行した。

目を除外した LoRA 学習、Base・Turbo での再評価は未実施。See-through の結果は１画像・１設定の試行であり、他のキャラクターへの一般化や品質の優劣は未確認。

### 2026-11-28 顔・目・前髪の編集試作

前述の分解結果から顔、目・眉、前髪と後ろ髪を別画像として保存し、顔レイヤーに残った前髪の影を ComfyUI のマスク合成で薄くした。前髪レイヤー全体を画面右へ 0・8・16・24 ピクセル動かし、目を含むほかのレイヤーと再合成した。目・眉の８個のレイヤーは分解結果のファイルとハッシュが一致する。これは元絵の目と分解後の目が完全一致するという意味ではない。

元絵、前髪を外した下地、8 ピクセル動かした結果の比較は `C:\AI\SeeThrough\output\face-layer-study-20261128\comparison-original-face-moved.png`、全移動幅の比較は同じフォルダーの `hair-variants.png`。顔の下地から髪の影を除けた一方、肌の陰影が平坦になった。隠れていた側の目は See-through による補完であり、元画像の実際の目ではない。前髪全体の平行移動は生え際・外形にずれが生じ、分解時に三日月飾りと首元も変化している。意図した表情として採用できるかは人が確認する。LoRA 学習は行っていない。

続いて前髪の根元を固定し毛先側へ徐々に最大 8 ピクセル移動させ、額へ弱い陰影を追加した。両目周辺は修正前の保護領域を最終合成へ戻し、画素一致を確認。比較は `C:\AI\SeeThrough\output\face-layer-refinement-20261128\before-after.png`。効果は微小で、髪の継ぎ目や肌の自然さは引き続き人による評価が必要。実行済みの操作と汎用化に向けた限界は [キャラクターテンプレート評価手順](../character-template-evaluation.md) に整理した。
