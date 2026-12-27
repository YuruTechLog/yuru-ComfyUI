# キャラクター制作テンプレートの評価

完成度の高いキャラクター画像を制作するため、基準画像から素材の選別、レイヤー編集、試験 LoRA の評価までを再現できるテンプレートを検討する。しおの あかりは最初の評価例であり、特定キャラクターの完成だけを目的にしない。基準は個性と比較の出発点であり、元絵との完全一致は目的ではない。意図した変化や改善を含め、画像の採否や見えない部分の設定は人が判断する。

最初に、正面画像１枚を顔・目・前髪などへ分解し、再合成の差分と重なりを確認する。変化を一律に欠点とせず、表情・個性・絵としての完成度への効果を評価する。See-through の導入・実行は `C:\AI` 配下の独立した実験環境で行う。実験結果と使用条件を記録し、既存の ComfyUI・Python 環境は変更しない。LoRA の学習は別の実験として扱う。

実行済みの操作と未検証の候補は [キャラクターテンプレート評価手順](character-template-evaluation.md) に分けて記録し、不要な操作を後から除きながら汎用手順へ整理する。

線抽出と部品合成の検証では、入力画像・線画・手描き領域マスクを外部ファイルとして渡す。再利用するスクリプトはリポジトリの `tools` に置き、入力、モデル、生成画像、マスクと測定結果は `C:\AI` 配下で管理する。[実行手順](parts-experiment.md)に部品の候補と背景の作り方、画素差分の意味を示し、見た目の採否は人が決める。

表情を変更した後に残る塗りや境界の補修について、[局所フィルターの試行手順](smile-skin-cleanup.md)をまとめる。保護する目・口と補修領域は画像ごとに確認し、同定や仕上がりは人が判定する。

画像・モデルのよく使う拡張子を `.gitignore` に追加し、コミット前にステージ済みの画像・モデルと 10 MiB 超のファイルを検出する。ローカルフックの設定と制約は [Git 管理の安全策](git-asset-guard.md) に記載する。

部品構成は、個別に位置・形・表示順を変える必要がある箇所だけを分ける。共通化可能な特徴と、向き・前後関係によって作り分ける画像を区別し、重なりは方向ごとに確認する。左右反転による共有は候補であり、完成した互換性として扱わない。

当面は LoRA 素材を安定して作る前準備として、正面・左・右・背面の最低４方向の基準画像を、部品の合成も使って揃える。採用した固定部品は原本と配置を記録し、生成・仕上げによる変更を許す領域と分け、部品の保持を検証する。自然さとキャラクターらしさは各方向と４枚の両方を人が確認する。４枚だけで LoRA の学習が成功するとは仮定しない。新たな LoRA 学習はユーザーの指示まで行わない。

髪は、頭を前後から挟むプラモデルの髪パーツのように、まずまとまりのある形と頭への接点を検討する。色・陰影・線は、漫画のトーンのようにその形に対して調整する案とする。必要な箇所だけ前後に分けて合成し、細い髪束の単純な貼り付けを前提にしない。これは２D の制作手順の仮説であり、３D モデルとして回転できることを意味しない。

### See-through の実験 API

`C:\AI\SeeThrough\run-comfy.py` を ComfyUI 同梱 Python で起動すると、実験用の API が `127.0.0.1:8191` で待ち受ける。ComfyUI 本体と追加依存の保存先は実験用に分けるが、Python と PyTorch、ComfyUI 用依存の一部は既存環境から読み取る。起動前にモデルとスケジューラーの実験用ローカルコピーが必要。取得元や検証結果は [ADR-0008](adr/0008-character-layer-decomposition.md) を参照する。

[API 用リクエスト](../workflows/see-through.api.json) は評価例として `C:\AI\SeeThrough\input\shioakari-front-733301.png` を参照する。別画像を使うときは入力フォルダーに置き、`prompt.1.inputs.image` を変更する。実行はローカル API への明示的な POST で行い、終了後は自分で起動した実験用サーバーを停止する。出力は `C:\AI\SeeThrough\output` に保存される。現行ノードは API 実行では透明 PNG と位置・順序を持つ JSON を出力し、PSD ファイルの生成は別途未確認。

```powershell
$python = 'C:\AI\ComfyUI-current-check\python_embeded\python.exe'
& $python C:\AI\SeeThrough\run-comfy.py
# 別の PowerShell から
$body = Get-Content -LiteralPath .\workflows\see-through.api.json -Raw
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8191/prompt -ContentType 'application/json' -Body ([System.Text.Encoding]::UTF8.GetBytes($body))
```

# ローカル環境

| 保存先 | 用途 |
| --- | --- |
| `C:\AI\ComfyUI-current-check` | 実験用 ComfyUI とコピーした Python |
| `C:\AI\ComfyUI-current-check\models` | 画像生成モデル |
| `C:\AI\ComfyUI-current-check\input` | 現行 API の入力素材 |
| `C:\AI\ComfyUI-current-check\output` | 旧環境から保全した生成画像 |
| `C:\AI\ComfyUI-current-output` | 現行 API の生成画像 |
| `C:\AI` 配下のアプリ別ディレクトリ | 必要になった追加アプリと、そのアプリが使う LLM の保存先 |
| このリポジトリ | ADR、手順、再利用するワークフロー JSON |

## 起動

### ComfyUI 更新の検証

2026-12-05、実験用 `C:\AI\ComfyUI-current-check` を公式タグ v0.47.3（`e99239bf30d448c613b640a05e352dfe41d3834f`）に更新した。起動スクリプトは新しい依存 `C:\AI\ComfyUI-v047-deps` を優先する。既存の Anima 補修ワークフローは旧出力と全画素一致し、参照とガイドを使うワークフローも分離環境で PNG 保存を確認した。See-through の更新後の再実行は未確認。詳細と改善計画は [Issue #6](https://github.com/YuruTechLog/yuru-ComfyUI/issues/6#issuecomment-7434166879)。

2026-11-30 の環境集約では Python・モデル・入出力を `C:\AI\ComfyUI-current-check` 側に複製し、主要な起動・生成経路の参照を移した。モデル・入力・出力の計294ファイルは SHA-256 一致、Anima の保存済みワークフロー、メニューからの PNG 保存、See-through の分解・再合成を確認した。旧ポータブル版の退避はアクセス権エラーで途中停止したが、その後ユーザーが旧版と途中退避先を削除した。削除後の確認範囲と結果は [Issue #6](https://github.com/YuruTechLog/yuru-ComfyUI/issues/6) に記録する。

2026-11-30、`C:\AI\ComfyUI-current-check` に公式 Git タグ v0.46.4（`4fcb66254e833ef1f22a81f8bcdd033b57579618`）を分離した。GitHub の latest release は v0.46.0 で、v0.46.4 は確認時の最新タグであり latest release とは区別する。追加依存は `C:\AI\ComfyUI-current-deps` に置き、Python とモデルは実験環境にコピーする。追加依存の一部は `C:\AI\LoRA\comfy-pose-deps` を参照する。

`C:\AI\ComfyUI-current-run.py` で API を `127.0.0.1:8192` に起動し、Ctrl+C で停止する。既存の Anima CharRef LLLite と Anima Ref Adapter は既存フォルダーへの接続で読み込む。2026-11-30、保存済み Anima-Base＋LLLite の１ワークフローを API 実行し、既存実験用環境での出力と全画素一致した。両カスタムノードは読み込みを確認したが、それぞれの生成ワークフローの動作は未検証。結果は [Issue #6](https://github.com/YuruTechLog/yuru-ComfyUI/issues/6) に記録する。

旧ポータブル版のパスは存在しない。過去の実験スクリプトは再利用時に参照先を直す（[ADR-0034](adr/0034-consolidate-comfyui-runtime.md)）。

PowerShell で以下を実行し、ComfyUI の起動後にブラウザーで <http://127.0.0.1:8188> を開く。停止するときは起動したコンソールで Ctrl+C を押す。

```powershell
$env:YURU_COMFY_PORT = '8188'
C:\AI\ComfyUI-current.cmd
```

静止画生成には、使うワークフローに対応する画像生成モデルが必要。単一ファイルのチェックポイントを読み込むワークフローでは、そのモデルを `ComfyUI\models\checkpoints` に配置し、画面で選ぶ。

## 最初のアニメ画像

[Counterfeit V3.0 の修正版 FP16](https://huggingface.co/gsdf/Counterfeit-V3.0/blob/d8ce63b3eb8e9102e54b3fcc07f9cb7a28ef30fc/Counterfeit-V3.0_fix_fp16.safetensors) を `ComfyUI\models\checkpoints` に配置する。ライセンスは CreativeML Open RAIL-M。

画面では [anime-first.json](../workflows/anime-first.json) をキャンバスにドラッグ＆ドロップし、実行ボタンを押す。モデルと 512 × 512、バッチ1、20ステップの設定は読み込み済みで、`Save Image` ノードが PNG を保存する。`Prompt has no outputs` が出る場合は、このファイルを読み込み直し、`VAE Decode` から `Save Image` への接続を確認する。

API から同じ設定とシードで再現するには、ComfyUI を起動し、リポジトリ直下で次を実行する。[API 用 JSON](../workflows/anime-first.api.json) の `2` 番ノードが画像の指示文。画面で開くファイルは `anime-first.json`。

```powershell
$workflow = Get-Content -LiteralPath .\workflows\anime-first.api.json -Raw | ConvertFrom-Json
$body = @{ prompt = $workflow } | ConvertTo-Json -Depth 20
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8188/prompt -ContentType 'application/json' -Body $body
```

出力先は `C:\AI\ComfyUI-current-output`。ファイル名は `yuru-anime-first_` で始まる。

## Anima v1.1

[CircleStone Labs の配布ファイル](https://huggingface.co/circlestone-labs/Anima/tree/6e0b2da2112573380abfb6a1435a60a994b254f2/split_files) を ComfyUI の `models` 配下に置く。

| ディレクトリ | ファイル |
| --- | --- |
| `diffusion_models` | `anima-turbo-v1.1.safetensors`、`anima-aesthetic-v1.1.safetensors` |
| `text_encoders` | `qwen_3_06b_base.safetensors` |
| `vae` | `qwen_image_vae.safetensors` |

画面に [Turbo](../workflows/anima-turbo.json) または [Aesthetic](../workflows/anima-aesthetic.json) をドラッグ＆ドロップして、実行ボタンを押す。どちらも窓辺の猫のプロンプト、シード 5060、768 × 768、バッチ1。Turbo は10ステップ・CFG 1、Aesthetic は30ステップ・CFG 4。生成物は ComfyUI の `output` にそれぞれ `yuru-anima-turbo_`、`yuru-anima-aesthetic_` で保存される。

## 画像生成の範囲

[ADR-0039](adr/0039-local-only-image-generation.md) に従い、試作を含めてローカルのモデルで画像を生成する。テキスト整理と生成画像の読み取り・考察は区別する。

## 部位別の多方向参照を準備する（実験）

[姿勢と深度の比較](flux2-klein-pose-depth.md) と [LLM の棚卸し](local-llm-20261226.md) を参照。

日本語の観察メモをローカル Ollama の Gemma 4（既定 E4B、比較用 12B）で頭と体に分けて英文化する。明示した場合だけ正面 PNG もローカル Gemma に渡す。方向・本人左右・参照画像の役割は [専用 CLI](../tools/flux_views.py) で指定し、[FLUX.2 klein 4B のワークフロー](../workflows/flux2-klein-4b-t2i.api.json) に参照経路を追加した API 用 JSON を書き出す。比較用の 9B は GGUF 版を選択できる。確認後に使えるよう、生成キューへの投入とは分ける。

頭と体を各 4 方向作る工程と、頭身を確認する全身 3 方向の工程を分ける。準備時に静止 PNG の読み込みと対応表のキーを検査し、同じファイル内容を複数方向に割り当てた部位は 3D 用の 4 方向が揃った扱いにしない。[手順と確認事項](flux-local-views.md) を参照。既存の Anima 用翻訳・生成経路はそのまま使える。

### 立体化への受け渡し（実験）

採用済みの頭部・身体の画像を部位ごとに分け、画像から GLB を作る工程向けの対応表を出力する。頭身確認用の全身画像は別扱いにする。GLB は構成を確認し、同じ大きさで各方向を投影して 2D の参照と比較する。衣装付きのモデルを Blender で調整する経路と、頭部を別の素体に合わせる経路を分ける。[ローカル 3D 工程](local-3d-handoff.md) に入出力と制約をまとめた。

Blender 公式の人型と Rigify を使う実験では、基準絵の頭身に合わせて骨格・顔の特徴点・深度を同一の正投影から取り出す。従来の素体との比較は [右45度の5条件](rigify-45.md) に記録する。

### 顔の観察と文章の校正（実験）

[手順の見直し](akari-workflow-review-20261227.md) から [頭部の三面比較](akari-head-three-20261227.md)、[参照の重み](akari-head-weight-20261227.md)、[部品検出](akari-sensors-20261227.md) を経て、[目の作画メモ](akari-eye-proofreading-20261227.md) と [観察・統合・校正の比較](akari-eye-comparison-20261227.md) を実施した。既定の生成経路には組み込んでいない。

保存済みのY比較を[検査ツール](../tools/check_eye_records.py)で読み、観察文の基本項目と作画指示の表記差を点検できる。報告だけを行い、原文の修正・画像の生成・採否の判定は行わない。

## 日本語から Anima-Turbo で生成する

### ローカル Web ページから使う

英文の確認欄では、背景・人物（アニメ調）・雰囲気の候補と、キャラクター固有の特徴を英文に追加できる。翻訳と必要な Gemma 補足を済ませてから、差し込みたい指定を選ぶ。操作例と LoRA 準備は [2D 画像とキャラクターの特徴](anima-2d-and-lora.md) を参照。

`C:\AI\AnimaPrompt\AnimaPrompt.cmd` をダブルクリックすると、`http://127.0.0.1:8189/` が既定のブラウザーで開く。日本語と任意の用語集を入力して翻訳し、英文を確認・編集する。描写を足したい場合だけ「Gemma で補足」を押す。「Anima-Turbo で生成」を押すと、その時点の英文とシードを ComfyUI に送り、保存した PNG を表示する。

Web ページの原文・用語集・編集した英文・シードは `C:\AI\AnimaPrompt\web-draft.json` に自動保存する。「下書きを保存しました」と表示された内容は、次にページを開くと復元される。原文か用語集を変えたときは再翻訳する。復元後も生成ボタンを押したときに画像を生成する。サーバーを止めるときは起動したコンソールで Ctrl+C を押す。

### Windows のメニューから使う

従来のメニューは `C:\AI\AnimaPrompt\AnimaPrompt.cmd --menu` で開く。リポジトリから直接使う場合は [tools/anima_prompt.cmd](../tools/anima_prompt.cmd) に同じ引数を渡す。日本語と用語集は `C:\AI\AnimaPrompt` のテキストファイルに保存する。

1. 「原文を編集」で日本語を書く。次に「PLaMo で翻訳」を選ぶ。
2. 配役や造語がずれていたら「用語集を編集」で `原語 => 訳語` を追加し、再翻訳する。
3. 描写が足りなければ「Gemma で補足」を選ぶ。「画像に渡す英文を編集」で最終確認する。
4. 「Anima-Turbo で生成」を選ぶと、確認済みの英文で生成し、保存先を表示する。翻訳だけなら表示された英文を使って終了できる。

再翻訳すると画像に渡す英文も新しい訳に更新される。「Gemma で補足」は翻訳結果を読み、画像に渡す英文だけを更新する。

Ollama と ComfyUI は必要になったときに起動する。すでに起動しているサーバーは再利用する。メニューで `0` を選ぶと、メニューが起動したサーバーを停止する。最初の翻訳にはモデルの取得が必要なため、未導入の場合は以下の取得手順を実行する。

### PowerShell から使う

Ollama の Windows ZIP 版を `C:\AI\Ollama` に展開する。PowerShell でモデルの保存先を指定してサーバーを起動する。

```powershell
$env:OLLAMA_MODELS = 'C:\AI\Ollama\models'
$env:OLLAMA_HOST = '127.0.0.1:11434'
$env:OLLAMA_NO_CLOUD = '1'
C:\AI\Ollama\ollama.exe serve
```

使うモデルを初回だけ別の PowerShell で取得する。入力ファイルと用語集は UTF-8 で保存する。[Mermaid のフロー図](anima-prompt-flow.mmd) に翻訳から画像生成までの流れを記録している。

```powershell
C:\AI\Ollama\ollama.exe pull 'hf.co/pfnet/plamo-3-translate-2b-GGUF:Q4_K_M'
C:\AI\Ollama\ollama.exe pull gemma4:e4b
```

### PLaMo で日英翻訳

リポジトリ直下で実行する。用語集を指定しない場合は原文のみで翻訳する。

```powershell
$python = 'C:\AI\ComfyUI-current-check\python_embeded\python.exe'
& $python .\tools\anima_prompt.py C:\AI\prompt.txt --mode translate
& $python .\tools\anima_prompt.py C:\AI\prompt.txt --mode translate --glossary C:\AI\glossary.txt
```

用語集は `原語 => 訳語` を1行ずつ書く。空行は無視する。

```text
あざらし => seal
さんまーへっどしゃーく => silver-blue hammerhead shark
```

### Gemma で画像向けに補足

PLaMo の訳文で配役や造語がずれたら、用語集を追加・修正して同じ原文を再翻訳する。訳が合っていて構図や見た目の描写が足りない場合は、英文をファイルに保存して Gemma に渡す。描写が足りていれば、確認済みの英文を ComfyUI の [Anima-Turbo ワークフロー](../workflows/anima-turbo.json) に貼る。モードを省略すると従来どおり Gemma が日本語または英語の指示を書き換える。

```powershell
& $python .\tools\anima_prompt.py C:\AI\translated.txt --mode enhance
& $python .\tools\anima_prompt.py C:\AI\prompt.txt
& $python .\tools\anima_prompt.py C:\AI\prompt.txt --generate --seed 5060
```

`--generate` を付ける場合は ComfyUI を起動する。キューが空のときにキャッシュ済みモデルの解放を要求し、Gemma のアンロードを確認してから生成する。出力 PNG には実行した英文とワークフローが入り、`yuru-anima-ja_` で始まる。

## しおの あかりの LoRA 実験

学習ツールは `C:\AI\LoRA\sd-scripts`、学習素材・実験設定・モデル・比較結果は `C:\AI\LoRA\shioakari` に置く。ComfyUI API で参照画像から候補を生成し、選別した画像で Anima-Base のキャラクター LoRA を学習する。比較には Base と Turbo v1.1 を使う。

## 3D 姿勢を用いた参照実験

互換性のある実験用 ComfyUI を `C:\AI\ComfyUI-pose-experiment` に置き、既存のモデル置き場を参照する。Anima Ref Adapter と Anima CharRef LLLite を使い、`C:\AI\LoRA\shioakari` にある3D姿勢画像と正面基準画像を ComfyUI API に渡す。実験用サーバーはポート8190で起動する。

## 研究外の素材: れきマンガの og:image 背景

研究とは別に、同じユーザーの別サイト「れきマンガ」の og:image 向けに、ローカル ComfyUI の FLUX.2 [klein] 4B（Apache-2.0）で背景候補を作成した。後続の判断でこの８枚は採用せず、実験記録として残す。ワークフローは [flux2-klein-4b-t2i.api.json](../workflows/flux2-klein-4b-t2i.api.json)、生成画像と実行スクリプトは `C:\AI\rekimanga-ogimage-20261211`、経緯は [れきマンガ og:image 背景の候補](rekimanga-ogimage-background.md)。
