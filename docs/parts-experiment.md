# 顔部品の抽出・再合成実験

線画を手描きの部位領域で絞り、カラー部品と組み合わせ候補を作る検証用手順。画像やマスクは `C:\AI` に置く。部品の採否や自然さは人が判断する。LoRA 学習は行わない。

## 準備

- Python、Pillow、NumPy、OpenCV が必要。既存環境にインストール済みのものを使い、追加導入は別途判断する。
- 同じ画素サイズの元画像、Canny 線画像、アニメ向け線画像を用意する。どちらも白地に黒い線を想定する。このスクリプト自体は線画像を生成しない。
- `regions` に `eye-mask.png`、`brow-mask.png`、`nose-mask.png`、`mouth-mask.png`、`contour-mask.png` を置く。対象範囲が白、対象外が黒のグレースケール画像で、元画像と同サイズ。目など複数の部位を一つのマスクに含められる。手描き領域は正解の自動検出ではない。
- 輪郭に含めてよい範囲を白くした同サイズの `contour-allowed.png` を別に用意する。髪などの混入を抑えるためのもので、人による確認が必要。
- 各 `--output` は空または存在しないディレクトリにする。既存結果を上書きしない。

以下の `$python` は必要なライブラリを利用できる既存環境の Python に、各パスは手元のファイルに合わせる。

この PC の既存環境では、ComfyUI 付属 Python は追加の `C:\AI\LoRA\sd-deps` を自動では読み込まない。次のように起動するか、必要なライブラリが入った別の Python を指定する。

```powershell
$python = 'C:\AI\ComfyUI_windows_portable\python_embeded\python.exe'
$parts = 'import sys,runpy; sys.path.insert(0,r"C:\AI\LoRA\sd-deps"); runpy.run_path("tools/parts_experiment.py",run_name="__main__")'
& $python -c $parts --help
```

次はライブラリを通常どおり読み込める Python での実行例。この PC の上記環境を使う場合は `& $python .\tools\parts_experiment.py` の部分を `& $python -c $parts` に置き換える。

```powershell
$python = 'C:\AI\ComfyUI_windows_portable\python_embeded\python.exe'
& $python .\tools\parts_experiment.py separate --source C:\AI\experiment\source.png --canny C:\AI\experiment\canny.png --anime C:\AI\experiment\anime.png --regions C:\AI\experiment\regions --output C:\AI\experiment\lines
& $python .\tools\parts_experiment.py matrix --source C:\AI\experiment\source.png --lines C:\AI\experiment\lines --regions C:\AI\experiment\regions --contour-allowed C:\AI\experiment\contour-allowed.png --output C:\AI\experiment\matrix
```

`separate` は領域内の線マスクと元画像から拾った線のカラー画素を保存する。`matrix` は線を膨張し、目は凸包で塗り、部位領域と輪郭の許可領域で制限した候補を合成する。5部位について Canny とアニメ線の2方式、計32通りの PNG と測定値・入力ハッシュを保存する。

共通背景は候補マスクをインペイントした原画であり、原画の顔情報が残る。差分の小ささは部品の独立性や同一人物性、品質を証明しない。髪の混入、線の欠け、目と表情を元画像と並べて確認する。

## ComfyUI で同じマスクを一括適用

`comfy_mask_batch.py` は既存の ComfyUI API ワークフローを使い、指定フォルダー内の PNG を順番に処理する。マスクの白い部分を編集範囲とし、同じシードを用いる。API 形式の JSON にある LoadImage、SaveImage、KSampler のノード ID は既定でそれぞれ `10`、`9`、`7`。違う場合は `--image-node`、`--save-node`、`--sampler-node` で指定する。該当するワークフローとモデル・ノードが既に使える環境を前提とし、導入や起動は行わない。

```powershell
& $python .\tools\comfy_mask_batch.py --images C:\AI\experiment\candidates --mask C:\AI\experiment\edit-mask.png --workflow C:\AI\experiment\workflow-api.json --comfy-input C:\AI\ComfyUI_windows_portable\ComfyUI\input --output C:\AI\experiment\batch --api http://127.0.0.1:8190 --seed 731601
```

入力フォルダーの PNG はすべて対象になるため、候補以外の PNG を含む `matrix` の全体を指定する場合は事前に対象だけを別フォルダーへコピーする。ComfyUI の input とサーバー側 output にもファイルが残る。実行した各ワークフロー、入力名・ハッシュ、生成結果と所要秒数が保存される。途中失敗時は部分結果が残り、自動再開・自動再送はしない。新しい空の出力先で対象を確認して再実行する。

## 確認した範囲

2026-11-29、既存のあかり正面画像と手描きマスクで、整理前と整理後の32合成画像の SHA-256 および各測定値が一致した。既存の笑顔ワークフローを使った ComfyUI API 実行は同じシードの1枚で確認し、既存結果と RGB 画素が一致した。別画像・別ワークフローへの汎用性、32枚の新コードによる一括生成、見た目の採否は未確認。
