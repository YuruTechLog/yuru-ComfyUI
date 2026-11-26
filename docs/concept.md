# ローカル環境

| 保存先 | 用途 |
| --- | --- |
| `C:\AI\ComfyUI_windows_portable` | 既存の Windows Portable 版 ComfyUI と同梱 Python |
| `C:\AI\ComfyUI_windows_portable\ComfyUI\models` | 画像生成モデル。種類に応じて配下のフォルダーに置く |
| 同じ `ComfyUI` 配下の `input` と `output` | 入力素材と生成画像 |
| `C:\AI` 配下のアプリ別ディレクトリ | 必要になった追加アプリと、そのアプリが使う LLM の保存先 |
| このリポジトリ | ADR、手順、再利用するワークフロー JSON |

## 起動

PowerShell で以下を実行し、ComfyUI の起動後にブラウザーで <http://127.0.0.1:8188> を開く。停止するときは起動したコンソールで Ctrl+C を押す。

```powershell
Set-Location -LiteralPath C:\AI\ComfyUI_windows_portable
.\run_nvidia_gpu.bat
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

出力先は `C:\AI\ComfyUI_windows_portable\ComfyUI\output`。ファイル名は `yuru-anime-first_` で始まる。

## Anima v1.1

[CircleStone Labs の配布ファイル](https://huggingface.co/circlestone-labs/Anima/tree/6e0b2da2112573380abfb6a1435a60a994b254f2/split_files) を ComfyUI の `models` 配下に置く。

| ディレクトリ | ファイル |
| --- | --- |
| `diffusion_models` | `anima-turbo-v1.1.safetensors`、`anima-aesthetic-v1.1.safetensors` |
| `text_encoders` | `qwen_3_06b_base.safetensors` |
| `vae` | `qwen_image_vae.safetensors` |

画面に [Turbo](../workflows/anima-turbo.json) または [Aesthetic](../workflows/anima-aesthetic.json) をドラッグ＆ドロップして、実行ボタンを押す。どちらも窓辺の猫のプロンプト、シード 5060、768 × 768、バッチ1。Turbo は10ステップ・CFG 1、Aesthetic は30ステップ・CFG 4。生成物は ComfyUI の `output` にそれぞれ `yuru-anima-turbo_`、`yuru-anima-aesthetic_` で保存される。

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
$python = 'C:\AI\ComfyUI_windows_portable\python_embeded\python.exe'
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
