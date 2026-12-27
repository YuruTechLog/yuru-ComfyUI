# ローカルで部位別に多方向の画像を準備する

[Charakuru v2.0.0](https://github.com/nanocle/Charakuru/releases/tag/v2.0.0) の部位分けと確認順を参考にした独立した実験。キットや Tripo は使用しない。手元の Gemma が英語の特徴を整理し、[専用 CLI](../tools/flux_views.py) が向きと部位を指定した ComfyUI API 用の JSON を作る。画像生成の制限は [ADR-0039](adr/0039-local-only-image-generation.md) に従う。

## 手順

リポジトリのルートで実行する。観察メモは UTF-8。髪の分け目・装飾は本人の左右で書き、見えない側は推測で埋めない。以下の入出力は例。出力には毎回新しいフォルダーを指定する。

```powershell
$py = 'C:\AI\ComfyUI-current-check\python_embeded\python.exe'
$source = 'C:\AI\LoRA\shioakari\reference\shioakari-front.png'
$work = 'C:\AI\akari-local-views-20261226'
& $py -X utf8 tools/flux_views.py $source "$work\trial1" --notes "$work\notes.txt"
```

- 既定はローカルの Gemma 4 E4B に文章のみ渡す。`--read-source` を付けると正面 PNG も渡す。`--llm gemma4:12b` は比較用。Ollama は既存の AnimaPrompt の起動処理を利用する。
- `facts.json` の head と body を元絵と照合する。誤りを直したファイルを `--facts` で指定すると、LLM を再実行せずに使える。比較時は同じ英文とシードを両モデルに使う。
- `plan.json` の 11 件から、参照がある項目だけ `*.api.json` を書き出す。PNG は内容の SHA-256 を名前にして ComfyUI の input/local-views にコピーする。CLI はキューに投入しない。各 JSON はローカル ComfyUI の `/prompt` に送るリクエストの `prompt` 値。画面にドラッグする形式とは異なる。
- 初回は頭（髪と装飾を含む）と体（首から下、衣装込みの T ポーズ）の正面を各 1 件準備する。特に肩や襟、ケープの裏、隠れた髪の補完は候補として確認する。
- 人が採った正面だけを次の参照にする。本人右側面では画面右、本人左側面では画面左を向く。背面には正面にだけ見える要素を強制しない。頭と体をそれぞれ正面・本人右・本人左・背面の計 8 枚にする。
- 頭身用の全身は正面・本人右・背面。該当方向の頭・体の順で参照し、本人右・背面では 3 枚目に全身正面を使う。頭頂・顎・肩・裾・靴底の高さを確認する。全身を部位の基準へ自動で戻さない。

確認後の例。採用済み画像の対応表は UTF-8 の JSON で `{"head-front":"C:/AI/example/head.png"}` のように記入する。キーは `plan.json` の name。未指定の部位を勝手に補わない。

対応表の重複キー・予約名 `source`・未知の方向を拒否し、正面・採用済み画像・深度ガイドは Ollama の起動前に静止 PNG として読み込む。Pillow が必要。CLI は一時フォルダーに書き、準備完了時に指定の出力先を作る。途中で失敗しても同じ新規出力先で再試行できる。ComfyUI の input にコピー済みの参照は共有のため残る。既存の出力先は上書きしない。

```powershell
& $py -X utf8 tools/flux_views.py $source "$work\trial2" --facts "$work\trial1\facts.json" --approved "$work\approved.json" --seed 731601
```

部位別の入力一覧 `views-3d.json` と深度画像の `--guides` は [ローカル 3D 工程](local-3d-handoff.md) を参照。

## 比較条件

FLUX.2 klein 4B を既定とする。`--flux 9b` は [9B](https://huggingface.co/black-forest-labs/FLUX.2-klein-9B) の非商用研究用。ComfyUI-GGUF の UnetLoaderGGUF と CLIPLoaderGGUF に [FLUX 9B Q5_K_M](https://huggingface.co/unsloth/FLUX.2-klein-9B-GGUF) と [Qwen3 8B Q4_K_M](https://huggingface.co/unsloth/Qwen3-8B-GGUF) を指定する。4B は Qwen3 4B FP4。モデル規模と量子化、テキストエンコーダーが同時に異なるため、差をパラメーター数だけの影響とみなさない。VAE は共通。いずれも 768×768、4 ステップ、Euler、CFG 1。

## あかりの正面での試行

保存先は `C:\AI\akari-local-views-20261226`。Gemma は温度 0 で各条件 1 回。正面全身と既存の頭部切り出し（`issue6-role-split-20261130/reference.png`）には同じ観察依頼を使った。切り出しは顔の比較だけに使った。

| 入力 | E4B | [12B](https://ollama.com/library/gemma4:12b) |
| --- | --- | --- |
| 観察メモのみ | 本人左の三日月と前髪、右の琥珀色の目を保持 | 同じ左右と色を保持 |
| 正面全身のみと観察依頼 | 団子髪が 2 個、髪飾りなしと回答 | 髪にカール、髪飾りなしと回答 |
| 頭部のみと観察依頼 | 三日月を検出、本人右と誤記 | 三日月と隠れた目を左、琥珀色の目を右と記述。見える耳を左と誤記 |

12B の実行ログでは文章時に 49 層中 33 層、画像時に 32 層が GPU に載った。画像の観察は部位ごとに行い、方向の根拠は人が確認したメモに残す。モデルの既定値は維持する。

2026-12-26〜27 に RTX 5060 Laptop 8 GB で FLUX を実行。両方とも E4B の文章のみの結果を使い、同じ正面全身、シード 731601、深度なしで頭と体を各 1 枚、計 4 枚生成した。比較画像は作業先の `models.png`。入力グラフはモデル、テキストエンコーダー、保存名以外の一致を確認した。

| モデル | 頭 | 体 |
| --- | --- | --- |
| 4B | 約 26 秒。三日月の反対側に細いピンが加わった | 約 10 秒。前開きで裾の長い上着 |
| 9B | 約 67 秒。細いピンは見えず、眉や鼻の線が濃い | 約 62 秒。立ち襟、中央のファスナー状の線とポケットが現れた |

時間は投入から取得までの目安で、読み込みやオフロードを含む。どちらも頭に首が残る。ケープの下は元絵だけでは確定できない。正面の採否、他方向での同一性、3D 生成は未検証。
