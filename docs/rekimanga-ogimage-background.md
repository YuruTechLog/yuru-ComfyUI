# れきマンガ og:image 背景の候補（2026-12-11）

れきマンガ（歴史漫画の横断ガイド、<https://rekimanga.yuruteku.com>）の og:image に使う**背景の絵**の候補を、ローカル ComfyUI と FLUX.2 [klein] 4B で8枚作った。キャラクター同定の研究とは別の用途。文字・ロゴの重ね、og:image のタグ、採否はれきマンガ側で扱う。どの候補を使うかは人が決める。ここには勧めを書かない。

後続の判断として、この８枚は採用せず、生成手順などの記録として残す。れきマンガ側では、背景画像を生成せず年の帯をコードで描く方針が決まったと [PR #11 のコメント](https://github.com/YuruTechLog/yuru-ComfyUI/pull/11) に記録されている。

## 依頼と条件

2026-12-11、れきマンガ側のセッションからの依頼（ユーザー本人の発言の原文ではない）。依頼文によれば、og:image を付けること、形を「サイト共通の1枚。背景の絵を FLUX で作り、文字とロゴはスクリプトで重ねる」とすること、ページごとの画像を作らないこと、実在の人物の顔を AI に描かせないこと、漫画の絵柄にしないことは、れきマンガ側で人が決めた。

この作業で守った条件:

- モデルは FLUX.2 klein **4B** だけ（Apache-2.0）。9B・FLUX.1 [dev]・Anima は非商用ライセンスなので使わない。
- 人物の顔・人の姿を描かない。漫画の絵柄にしない。文字を描かせない。左寄りか中央に文字を重ねる余白を残す。
- 最終 1200×630。色はれきマンガの見本の色（`apps/web/mock/theme.mjs` の COLORS.A）に寄せる。あちらのリポジトリには書いていない。

## ライセンスと利用方針の確認（2026-12-11 閲覧）

| 資料 | 確かめたこと |
| --- | --- |
| [モデルカード](https://huggingface.co/black-forest-labs/FLUX.2-klein-4B)（リビジョン `e7b7dc27f91deacad38e78976d1f2b499d76a294`） | ライセンス `apache-2.0`、ゲートなし。Responsible AI の項は、商用の open-weight 利用者には Developer Terms、Self-Hosted Commercial License Terms、Usage Policy が及ぶと書く。公式の推論コードが画素層の透かしの例を実装し、API の出力には C2PA を付けると書く |
| [Self-Hosted Commercial License Terms](https://bfl.ai/legal/self-hosted-commercial-license-terms)（2026-08-04 改訂） | 対象は開発者プラットフォームで自前ホスト用に提供される「Licensed FLUX [dev] Models」。Apache-2.0 で配られている klein 4B はこの条項の対象として書かれていない。参考: この条項の 4 節は、対象モデルの利用者に内容フィルタか出力の人による確認、来歴表示に関する法令の順守を求める |
| [How does FLUX licensing work?](https://help.bfl.ai/articles/9272590838-self-serve-dev-license-overview-pricing) | klein 4B は「Apache 2.0: free commercial use, no license needed」。9B・FLUX.2 [dev]・FLUX.1 [dev] は非商用で、商用には有償ライセンスが要る |
| [Usage Policy](https://bfl.ai/legal/usage-policy)（2026-08-04 改訂） | 「FLUX AI Models を使う者は同意する」と書く。禁止は違法・欺瞞・実在人物の悪用・権利侵害など。**広告のあるサイトでの商用利用を禁じる項は無い。** 関係する項: 出力に付いた C2PA・電子透かしを除去・改変しないこと、事実を偽る内容を開示なしに作らないこと、第三者の権利を侵害しないこと、出力の適否を人が確かめること |

結論: 生成の前に止める条件は見つからなかった。法的な助言ではなく、文面の確認である。背景は抽象的な紙・線・模様で、実在の人物・事件を描いていない。

## 使ったモデル

Hugging Face の LFS SHA-256 と、ローカルのファイルの SHA-256 を 2026-12-11 に照合した。3つとも [Comfy-Org/Flux-2-Klein-4B](https://huggingface.co/Comfy-Org/flux2-klein-4B)（`apache-2.0`、リビジョン `5b3abca5c0dc1ecd4eaf3340868d09063fc1c965`）の `split_files/` と一致した。

| 役割 | ファイル | バイト | SHA-256 |
| --- | --- | --- | --- |
| 本体（蒸留版 4B。base 版ではない） | `flux-2-klein-4b.safetensors` | 7,751,105,712 | `ec3d4e733a771f61c052fb4856c48b336c55eaf2c65487c2a1faeb9bbda7a343` |
| テキストエンコーダ | `qwen_3_4b_fp4_flux2.safetensors` | 3,848,213,998 | `3eab03a77adb0ee5304a4e677d5c10ac22f9049c1d7c894adca4f8bb39206ca8` |
| VAE | `flux2-vae.safetensors` | 336,211,292 | `868fe7b343cc8f3a19dbcfcafbc3d5f888802be3f89bd81b65b3621a066ce8f3` |

ComfyUI v0.47.3（`e99239bf`）、`C:\AI\ComfyUI-current-run.py` の API（127.0.0.1:8192、`--lowvram`）。RTX 5060 Laptop 8GB。

## 生成の条件

- ワークフロー: [workflows/flux2-klein-4b-t2i.api.json](../workflows/flux2-klein-4b-t2i.api.json)。`4` 番ノードに英文、`19` 番に seed を入れる。
- 1200×640（16 の倍数）、4 steps、CFG 1、Euler / Flux2Scheduler、ネガティブは ConditioningZeroOut。生成後に上下 5px ずつ切って 1200×630 にした（拡大縮小なし）。
- 各候補1シード・1枚。1枚あたり約8秒（初回はモデルの読み込みを含む）。
- 英文は候補ごとの本文に、共通の末尾を足した。共通の末尾:

  > Flat wide web banner background, calm and quiet, soft even lighting, no people, no human figures, no faces, completely blank with no writing, no letters, no numbers, no calligraphy, no logo, no stamp seal marks. Not manga, not anime, not illustration of characters.

- 色はプロンプトに見本の16進値を書いた（地 `#faf7de`、主 `#f84a40`、強調 `#2d4a9c`、帯 `#efe9c4`・`#e3dcb0`、目盛り `#857d5a`）。出力の色が値どおりかは測っていない。

| 候補 | seed | 本文の要旨 | 1200×630 の SHA-256 |
| --- | --- | --- | --- |
| c1-washi-timeline | 1211001 | 和紙の地、右3分の1に年表の細線と点 | `7973fd20b74212b6bc7c9b512293b48f12bcdd051b83dadc6ae6eb0b1e0befef` |
| c2-scroll | 1211002 | 右側に白紙の巻物、赤い紐 | `98f7c057bb5af18b3b244c57cbdcce83c8ab348d9eaca7c696205b951cded700` |
| c3-old-map | 1211003 | 古地図の等高線・海岸線・経緯線を右側に | `ad21a7059b4963ba801c291b8bb163a4e3f80246c3a573c736de752e3c2fa799` |
| c4-wave-band | 1211004 | 下端と右端に青海波の帯、赤い線 | `92c7b9a0bb1da4a0e13ab1746a8495287bc06dd2258d3aa13f6c19e45303dd7f` |
| c5-chronology-bars | 1211005 | 年表の棒を右側に積む平面図形 | `5fe4c4f3df67990a72674f8a675acddf4568ab8e02e33d0f5015fc886b70e284` |
| c6-paper-sheets | 1211006 | 右側に重ねた白紙、赤い紐 | `9622d389516d8dd53861e7713ef1ba44ef252c0ed8898070ed8a7c135d26156a` |
| c7-gold-clouds | 1211007 | 屏風のすやり霞風の帯、赤・藍の菱 | `a64d8614532e68eb4c386b77d0f3cd3b7d2c54a029f0411f5d70dce885369649` |
| c8-map-threads | 1211008 | 地図の地紋に赤・藍のピンと赤い糸 | `1dd1be91a7be45b843ca65ccaa6930f0eea360956c7e2515a2f3575460485421` |

各候補の全文、API JSON、履歴、生成元 PNG と切り出し後 PNG の SHA-256 は `C:\AI\rekimanga-ogimage-20261211` の `prompts.json`、`<id>-workflow.json`、`<id>-history.json`、`results.json` にある。

## 出力

切り出し後（人が見て選ぶもの）:

- `C:\AI\rekimanga-ogimage-20261211\c1-washi-timeline-1200x630.png`
- `C:\AI\rekimanga-ogimage-20261211\c2-scroll-1200x630.png`
- `C:\AI\rekimanga-ogimage-20261211\c3-old-map-1200x630.png`
- `C:\AI\rekimanga-ogimage-20261211\c4-wave-band-1200x630.png`
- `C:\AI\rekimanga-ogimage-20261211\c5-chronology-bars-1200x630.png`
- `C:\AI\rekimanga-ogimage-20261211\c6-paper-sheets-1200x630.png`
- `C:\AI\rekimanga-ogimage-20261211\c7-gold-clouds-1200x630.png`
- `C:\AI\rekimanga-ogimage-20261211\c8-map-threads-1200x630.png`
- 一覧: `C:\AI\rekimanga-ogimage-20261211\contact-sheet.png`（2列×4段、半分に縮小）

生成元（1200×640）は `C:\AI\ComfyUI-current-output\rekimanga-ogimage-20261211`。

## 見た所見（採否ではない）

縮小一覧を全部と、c3 の右側を等倍で見た。他の候補の等倍の点検はしていない。

- 8枚とも人の姿・顔は見当たらない。モチーフは右側に寄り、左半分は無地に近い。
- **c3 は地図の線の脇に、読めない文字のような小さな描き込みがある**（等倍で確認）。文字を描かせない条件に反する可能性がある。
- c2 は右4分の1ほどの地の色が左と違い、境目が縦に見える。
- c7 は右上・右下に用途の分からない小さな形が切れて見える。
- c2・c6 は写真風、c1・c4・c5・c8 は平面図形風。漫画の絵柄かどうかの判断は人がする。

## 透かし

**ComfyUI の経路では、目に見えない透かしは入らないと静的に確かめた。** 復号による実測はしていない。

- 公式の推論コード [black-forest-labs/flux2](https://github.com/black-forest-labs/flux2)（`50fe5162777813d869182b139e83b10743caef15`）の `src/flux2/watermark.py` は `imwatermark` の `dwtDct` で 48 ビットの固定値を埋める例を持つ。ただし `scripts/cli.py` では import と `embed_watermark(x)` の呼び出しがコメントアウトされている。
- ComfyUI v0.47.3 の `comfy`、`comfy_extras`、`comfy_api`、`nodes.py` などに画像の透かし・C2PA の処理は無い（`watermark` の語は VRAM 管理の別の意味だけ）。同梱 Python に `imwatermark`（invisible-watermark）・C2PA の包みは入っていない。使ったカスタムノードは無い。
- ComfyUI が保存した生成元 PNG には、API 実行の `prompt`（ワークフローの JSON）が tEXt で入る。C2PA ではない。切り出し後の PNG にはテキストのチャンクが無い（PIL で確認）。
- 透かしや C2PA が無いので、Usage Policy の「除去・改変しない」に当たる操作はしていない。

## 確かめていないこと

- 各1シード・1枚。同じ英文の別シードでの出方は未確認。
- 色の値の一致、OGP として縮小表示したときの見え方、文字を重ねたときの読みやすさ。
- 透かしの復号による実測（invisible-watermark を入れていないため）。
- 候補が既存の作品・素材に似ていないか（Usage Policy は出力が既存の内容と似うると書き、公開の前に権利の確認を利用者に求める）。
