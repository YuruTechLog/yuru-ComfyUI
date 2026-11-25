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
