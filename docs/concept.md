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
