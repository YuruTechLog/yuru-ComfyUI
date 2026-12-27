# 部位別の画像からローカル 3D 工程へ

[部位別の画像制作](flux-local-views.md) で人が確認した頭と衣装付きの体を分けて扱う。3D 化で補った後頭部・襟裏・ケープの裏などは仮説として元絵と区別する。画像、メッシュ、プロンプトを外部サービスに送らない。

## 4 資料から取り入れる範囲

| 資料 | 工程 | 制約 |
| --- | --- | --- |
| [image-3d](https://github.com/animede/image-3d) | 部位ごとに正面と側面・背面を対応付け、GLB を出す候補 | 既定の mock による出力は検証に数えない。生成とリグは別工程 |
| [head2vrm](https://github.com/uemegu/head2vrm) | 頭部 GLB から、まばたき・口形と VRM 1.0 を試す分岐 | MPFB の体と衣装を使う。あかりの衣装を引き継ぐ経路から分離する |
| [Qiita の TRELLIS とリグの手順](https://qiita.com/ryuhat/items/57db2059ce675bef90fc) | 形状、表面、骨の順に確認する。リグは手元の Blender で扱う | 単眼からの補完を要確認。外部へのアップロードは行わない |
| [Zenn の Blender MCP 手順](https://zenn.dev/takna/articles/mcp-server-tutorial-12-blender) | Blender で部位、座標、正投影カメラ、姿勢、照明を反復調整する候補 | アドオン経由のコード実行を伴うため自動接続しない。外部生成機能は使わない |

## 画像の受け渡し

`flux_views.py` の出力 `views-3d.json` は [image-3d の API](https://github.com/animede/image-3d/blob/master/server/main.py) の multipart フィールドに合わせたローカルの対応表。送信処理はない。部位ごとに `base` と `parts.head.files` または `parts.body.files` の各相対パスを結合する。正面が `image`、本人の右側面（画面右向き）が `image_right`、左側面が `image_left`、背面が `image_back`。受け側の左右は非対称の髪飾りで再確認する。全身の `scale_only` は頭身の照合用。元絵・深度ガイド・未採用の出力は部位の入力に含めない。

- `missing` で不足を確認する。正面のみの試行と 4 方向の試行を区別する。頭と体は別ジョブとし、首の接続位置と比率は全身図で合わせる。分割体のまま全身用の自動リグへ渡さない。
- [Hunyuan3D の実装](https://github.com/animede/image-3d/blob/master/server/generators/hunyuan3d.py) は複数方向を形状に渡せる。[TRELLIS.2 の実装](https://github.com/animede/image-3d/blob/master/server/generators/trellis2.py) では形状は単眼で、補助画像はテクスチャ補正向け。4 枚渡しても同じ効果にはならない。
- RTX 5060 Laptop 8 GB での形状生成は未確認。[TRELLIS](https://github.com/microsoft/TRELLIS)の公式要件は Linux・16 GB 以上、[TRELLIS.2](https://github.com/microsoft/TRELLIS.2) は Linux・24 GB 以上。省メモリ実装の報告はこの PC での動作保証にならない。
- 頭部の VRM 試験では正面・開眼・閉口、顔検出、頭と髪のメッシュ分離、名前末尾の `_0` や `_1`、UV と先頭材質の画像を確認する。片目を覆う前髪、別メッシュの三日月飾りの欠落に注意する。作者の確認環境は macOS。Windows での Blender、MPFB、VRM Add-on、MediaPipe の組み合わせは未検証。

同一部位でファイル内容の SHA-256 が重なる方向は `duplicate_fields` に列挙し、`four_views_available` を false にする。4方向が異なるファイルでも、実際の向きと採否は人が確認する。メタデータだけ違う同一画素の画像はこの検査で分からない。

## GLB を深度ガイドに戻す

ローカルの `C:\AI\akari-local-views-20261226\compare.html` で、今回の素体の深度を基準絵や過去の角度実験に重ねて確認できる。右 15〜90 度の 5 方向、陰影・深度・骨格、2 シードの計 30 枚を読み込む。角度は入力値で、生成結果の実測値ではない。比較画面は既存の実験フォルダーを相対パスで参照する。

外部参照のない静的な GLB 2.0 を使う。Y が上の座標系にそろえる。Z が上のモデルは先に軸を変換する。`--front` はモデルの顔が向いている軸を明示する。アニメーションやスキニングの評価はしないため、必要なポーズを焼き込む。髪の透過やテクスチャは投影しない。

```powershell
$py = 'C:\AI\ComfyUI-current-check\python_embeded\python.exe'
$work = 'C:\AI\akari-local-views-20261226'
& $py -X utf8 tools/glb_views.py C:\AI\LoRA\supine-human-model\assets\human_posed.glb "$work\glb" --front +X
```

正面軸は `+X`、`+Z`、`-X`、`-Z` から選ぶ。負の軸でも `--front -X` と `--front=-X` の両方を使える。

既存の NumPy、Pillow、trimesh を使う。新規フォルダーに構成とハッシュの `mesh.json`、一覧の `views.png`、近い面が明るい 768 四方の深度 PNG を出す。正面、右 15・30・45・60・90 度、背面、左 90 度を同一縮尺の正投影で確認する。実測した既存素体は 1 メッシュ、1,578 三角形、UV あり、画像・スキン・アニメーションは各 0。腕を下ろした全身なので、衣装付き T ポーズや頭部のガイドには流用しない。

対象部位と姿勢が一致する場合に限り、例として `{"head-right":"C:/AI/example/head/depth-90.png"}` を `--guides` に指定する。深度は最後の ReferenceLatent で、向きの英文は維持する。これは補助参照で、角度の一致を保証しない。採用済み正面の要件は変えない。ガイド有無を同じシードで比べ、輪郭・視線・飾り・衣装の重なりを人が確認する。
