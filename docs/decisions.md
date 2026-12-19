# 決定の一覧

全 ADR を状態にかかわらず載せる。運用は [ADR の運用](adr/README.md)。`python tools/check_adr.py` でこの表と ADR のファイルの食い違いを確かめる。

| ADR | 項目 | 決定 | ステータス |
| --- | --- | --- | --- |
| [0001](adr/0001-local-ai-storage.md) | ローカル環境と Git の境界 | ComfyUI と追加アプリ・モデルは `C:\AI` 配下で管理し、設計文書と再利用するワークフローをプライベートリポジトリに記録する | Accepted |
| [0002](adr/0002-first-image-model.md) | 初回のアニメ画像生成 | Counterfeit V3.0 の修正版 FP16 で 512 × 512 を1枚生成する | Proposed |
| [0003](adr/0003-anima-models.md) | アニメ静止画の比較 | Anima-Turbo v1.1 と Aesthetic v1.1 を追加し、テキストエンコーダーと VAE を共有する | Accepted |
| [0004](adr/0004-local-prompt-rewriting.md) | 日本語の画像指示の書き換え | Gemma 4 E4B を Ollama のローカル API で使う。翻訳と補足の役割分担は 0005 で決めた | Accepted |
| [0005](adr/0005-japanese-translation-and-image-prompts.md) | 日英翻訳と画像向けの補足 | 日英翻訳は PLaMo 3 Translate 2B Q4_K_M を使う。任意の用語集を渡し、必要に応じて Gemma 4 E4B で画像向けに補足する | Accepted |
| [0006](adr/0006-anima-character-reference.md) | 2D の描写とキャラクター固有の特徴 | Web ページで背景・描き方・固有の特徴を英文へ追加し、確認してから生成する。最初のキャラクターは「しおの あかり」 | Proposed |
| [0007](adr/0007-anima-base-turbo-evaluation.md) | Anima-Base と Turbo の役割 | Turbo を構図の試行、Base を設定画の比較と LoRA の学習ベースの候補にする | Accepted |
| [0008](adr/0008-character-layer-decomposition.md) | キャラクター制作テンプレートとレイヤー編集 | 基準画像・候補・選別理由・設定・評価を分けて記録し、部品を分解・固定・合成して4方向の基準画像を揃える | Proposed |
| [0009](adr/0009-adr-collection-rules.md) | ADR の拾い漏れを防ぐ運用 | ADR にするきっかけ、実験記録との分離、決定の出どころ、拾い漏れの点検、一覧の機械チェックを決める | Proposed |
| [0010](adr/0010-fixed-parts-as-guideline.md) | 固定部品の扱い | 固定部品はガイドラインとし、部品ごとに描き変えの幅を決めて ComfyUI で清書する（Collage Diffusion の考え方）。その実務テンプレートを検証する | Accepted |
| [0011](adr/0011-research-goal-identity.md) | 研究の目的を、同定可能なキャラクターを再現できる手順で作る方法とする | このリポジトリの目的は、人が見て同じキャラクターだと同定できる2Dキャラクターを、再現できる手順で作る方法を研究することとする。 | Accepted |
| [0012](adr/0012-evaluation-axes.md) | 評価の軸を、あかりらしさ・角度の自然さ・手直し時間とし、同定は人が判定する | 比較の軸は、あかりらしさ（同じキャラクターに見えるか）、角度の自然さ、手直し時間とする。配置の手直しと、輪郭・遮蔽の手直しの時間は分けて測る（U110）。 | Accepted |
| [0013](adr/0013-defer-lora-training.md) | 新たな LoRA 学習・追加購入・新モデル導入はユーザーの指示まで行わない | 新たな LoRA 学習、追加購入、新しいモデルの導入は、ユーザーの指示があるまで行わない。 | Accepted |
| [0014](adr/0014-four-views-done.md) | 4方向の基準画像を揃えることを今回の完了条件とする | 正面・左・右・背面の4方向で、それぞれ自然で、並べて同じキャラクターと分かる基準画像を揃えることを今回の完了条件とする。 | Accepted |
| [0015](adr/0015-inferred-is-not-truth.md) | 見えない部位の補完と生成された形を、正解として扱わない | 元の画像で見えない部位の補完、生成された形は推測であり、正解として扱わない。採るときは新しい設定として記録し、人が採否を決める。 | Proposed |
| [0016](adr/0016-hair-as-wig-parts.md) | 髪は頭を前後から挟むかつらのパーツとして作り、色や影はトーンのように載せる | 髪は、細い髪束を貼り足すのではなく、頭を前後から挟むかつら（プラモデルのパーツ）のようなまとまりとして作る。 | Accepted |
| [0017](adr/0017-declare-fixed-before-work.md) | 作業の前に、何を固定し何を変えてよいかを明示し、固定の単位を Step に分ける | 作業の前に、触る部品・向き・ガイドにする部品・部品ごとの描き変えの幅を記録する。 | Accepted |
| [0018](adr/0018-local-pc-resources.md) | 検証は今の PC でできる範囲に限り、ComfyUI は検証を保てるなら最新に合わせる | 手法の調査と検証は、今の PC（RTX 5060 Laptop 8GB）で確かめられるものに限る。追加の購入はしない。 | Accepted |
| [0019](adr/0019-order-identity-first.md) | 人物の同定を先にし、小物・衣装・3D は別の段階・Issue に分ける | 人物（顔・頭・髪・首）の同定を先にする。小物（三日月バレッタ・耳飾り）は同定が通ってから #4 で扱う。 | Accepted |
| [0020](adr/0020-lora-material-ledger.md) | 人物 LoRA の素材ごとに衣装・小物の有無を記録し、学習後に混入を評価する | 人物 LoRA の素材ごとに、衣装・小物の有無を記録する。 | Proposed |
| [0021](adr/0021-lora-not-layered.md) | LoRA は部品を独立したレイヤーとして学習するものとみなさない | LoRA は画像の各部品を独立したレイヤーとして学習するものとはみなさない。 | Proposed |
| [0022](adr/0022-no-color-threshold.md) | 髪・衣装の色寄せに色しきい値による抽出を使わない | 髪・衣装の色寄せでは、色しきい値による抽出を使わず、部品のマスクを使う。 | Proposed |
| [0023](adr/0023-front-by-part.md) | 正面は部位ごとに採用元を決め、候補を原案に自動で昇格させない | 正面は、頭・顎、目と眉、鼻と口、前髪、肌色ごとに、原案と候補のどちらを採るかを記録する。 | Proposed |
| [0024](adr/0024-compare-same-scale.md) | 比較画像は同じ縮尺に揃えてから判断する | 比較画像は、目〜顎や頭頂〜靴底などの基準で同じ縮尺に揃えてから並べ、判断する。 | Accepted |
| [0025](adr/0025-comfyui-only-generation.md) | 画像は ComfyUI で作り、それ以外で生成した画像は比較とチェックにだけ使う | 研究の成果物になる画像は、ローカルの ComfyUI で作る。 | Accepted |
| [0026](adr/0026-issue-first-workflow.md) | 作業は Issue のチェックリストで進め、変更は作業より先に Issue に書く | 検証作業は Issue にし、Step ごとのチェックリストで進める。Step は細かい確認点に分ける。 | Accepted |
| [0027](adr/0027-comfyui-via-api.md) | ComfyUI は細かい調整を除き、画面を開かず API で使う | ComfyUI は、細かい調整を詰めるとき以外は画面を開かず、ローカルの API で実行する。 | Accepted |
| [0028](adr/0028-multiview-lora-template-goal.md) | 正面画像から複数視点の LoRA を作る手順 | 複数候補を人が確認・選択して素材を整え、複数視点向け LoRA を作成・評価できる手順を目指す | Accepted |
| [0029](adr/0029-head-construction-order.md) | 頭部の大枠から段階的に顔を組み立てる | 正面のガイドを基に角度別の頭部の外枠を先に確認し、顔の部品を段階的に配置する | Accepted |
| [0030](adr/0030-fix-structure-before-harmonizing.md) | 構造を先に揃え自然な清書を後段で検証する | 大枠と配置を保って部品を順に揃え、人間らしい構成ができた段階で清書を試す | Accepted |
| [0031](adr/0031-line-extraction-for-parts.md) | 線抽出を顔部品の切り出し補助に使う案 | 線画やエッジを抽出し、部品の候補を選ぶ補助情報として検証する | Proposed |
| [0032](adr/0032-layered-replacement-boundaries.md) | 表情変更の前に保存範囲と置換範囲を分ける案 | 表情変更前に元画像の保存範囲と新部品の置換範囲を明示して確認する案 | Proposed |
| [0033](adr/0033-expression-input-branches.md) | 表情変更の準備を入力素材で分ける案 | 一枚絵では必要に応じ目なしの下地を作り、利用可能な目のない顔部品があれば目の消去を省く案 | Proposed |
| [0034](adr/0034-consolidate-comfyui-runtime.md) | ComfyUI の実行環境と資産を集約する | Python・モデルと現行参照を実験環境へ移し、検証後に不要な旧ポータブル版を削除する | Accepted |
| [0035](adr/0035-separate-appearance-and-angle.md) | キャラクターの特徴と向きの参照を分ける案 | 正面参照と角度ガイドの役割を定め、同時適用と中間画像を残す段階方式を比較する | Proposed |
| [0036](adr/0036-pause-comic-return-to-character-lora.md) | 漫画制作を保留し固定キャラの LoRA 素材づくりに戻る | 漫画は一旦置き、同一キャラクターを安定して出力するための素材づくりに焦点を戻す | Accepted |
| [0037](adr/0037-flux-akari-material-candidates.md) | あかりの素材候補生成を FLUX で進める | 正面参照から複数視点の候補をローカル FLUX で生成・比較し、採否は人が決める | Accepted |
| [0038](adr/0038-view-specific-feature-prompt-comparison.md) | 向きに応じた顔の指示の比較 | 向きに応じた部位の指示を、同じ入力・シードの対照と比較して検証する案 | Proposed |

## 起票待ち

会話・Issue・実験記録で決まった、または前提として使われているが、独立した ADR が無いもの。起票したら行を消し、上の表に移す。**ユーザーの判断として確かめていないものは「要確認」と書く。** 会話の原文と発言番号は [会話履歴から拾った決定の材料](adr/sources/chat-history-20261129.md) にある。

2026-11-29 に、それまでの起票待ち17行を ADR-0011〜0027 にした（起票待ち7 の固定の強さは ADR-0010、残りは ADR-0017）。

| # | 決定の候補 | ユーザー原文（抜粋） | 出典 | 状態 |
| --- | --- | --- | --- | --- |
| 18 | 正面参照のみ、頭部ガイドのみ、併用の順で右45度を比較する。中間生成物は効果を評価して使う | 「中間生成物を挟んでも　いいと思うのよ、　精度が上がるなら」「正面参照だけ・頭部ガイドだけ・両方の3条件を、既存のローカルComfyUIで同じ2シードずつ回して並べて」 | 2026-11-29 会話、[Issue #6](https://github.com/YuruTechLog/yuru-ComfyUI/issues/6#issuecomment-7251090658)、[敵対レビュー](character-head-guide-hypothesis-review.md) | 比較順を確認済み。中間生成物の効果と共通頭部LoRAの追加価値は要検証 |
| 19 | 再利用できる検証コードを Git 管理し、実験画像・モデルは C:\AI に残す | 「C:\AI にある検証コードを整理して、再利用できるものはリポジトリでGit管理しよう。実験画像やモデルは C:\AI に残して、PR #2 に反映してね。」 | 2026-11-29 会話、[PR #2](https://github.com/YuruTechLog/yuru-ComfyUI/pull/2) | ユーザー指示済み。既存の置き場所ルールとの整理は ADR 起票待ち。公開リポジトリ化は検討中で決定していない |
| 20 | 公開準備としてユーザー名入りのフルパスをベースからの表記にし、公開設定の変更は保留する | 「C:\Users\[ユーザー名]　の [ユーザー名] はいや　gitdir の fullpath は baseからに書き換えてほしい」「公開設定の変更はまだしないでね。」（引用中のユーザー名は公開準備のため伏せた） | 2026-11-29 会話、[公開準備の確認](public-release-review.md) | ブランチ履歴を書き換え済み。旧 SHA の残存と公開指示の変遷は公開前の再確認を参照 |
| 21 | リポジトリのライセンスに MIT を採用する | 「ライセンスはMITでいいよ。」 | 2026-11-29 会話、[PR #2](https://github.com/YuruTechLog/yuru-ComfyUI/pull/2) | ユーザー判断済み、ADR 起票待ち。第三者の権利・依存モデルの条件は別途確認 |
| 22 | 履歴中のユーザー名入りパスと個人メールの削除に向け、PR への影響と安全な手順を整理する | 「履歴に残っているユーザー名入りパスと個人メールを消す方向で、PRへの影響と安全な手順を整理して。」「公開設定の変更はまだしないでね。」 | 2026-11-29 会話、[履歴書き換えの手順案](public-release-review.md#履歴に残る情報への対応) | 手順の整理を指示済み。履歴書き換えや強制 push は未実施 |
| 23 | モデルと実験画像は C:\AI に置き、再利用するコード・文書を Git 管理する。大容量ファイルの誤コミットを防ぐ | 「モデルと実験画像は今までどおり C:\AI に置いて、再利用するコードとドキュメントだけ Git 管理でいこう。間違って大きなファイルをコミットしないようにできる？」 | 2026-11-29 会話、[Git 管理の安全策](git-asset-guard.md) | ユーザー指示済み。既存の起票待ち #19 と置き場所の重複は ADR 整理時に統合する |
| 24 | あかりの今回の正面画像について笑顔化の完成度を了承し、別キャラで手順を試す | 「この完成度なら、正面絵の笑顔化　できたでいいと思う」「この手順が他のキャラにも使えるか、既存の別キャラの正面画像でも目を閉じた笑顔を作って試してみよう。」 | 2026-11-29 会話、[笑顔の補修手順](smile-skin-cleanup.md) | 今回のあかりの正面の評価。汎用性や別画像の完成を承認したものではない。ADR 起票待ち |
| 25 | LaMa・MAT をローカルの隔離実験環境で試し、同じ３マスクの Telea と比較する | 「じゃあ LaMa と MAT も C:\AI に用意して、同じ３種類のマスクでそれぞれ試そう。」 | 2026-11-29 会話、[Issue #6 の比較](https://github.com/YuruTechLog/yuru-ComfyUI/issues/6#issuecomment-7257576202) | 比較を実行。継続採用・品質・汎用性は未決定。環境とモデルの記録を ADR 起票待ち |
| 26 | AnimaYume・FLUX.2 klein 4B・Qwen-Image-Edit-2511 をローカルで試す | 「とりあえず、SSDあいてるから　３つとも遊んでみよう」 | 2026-12-05 会話、[Issue #6 の実行記録](https://github.com/YuruTechLog/yuru-ComfyUI/issues/6#issuecomment-7434879162) | ３モデル各１枚を実行。量子化版・GGUF ノードの導入を含む。恒久採用は未決定。環境とモデルの記録を ADR 起票待ち |
| 27 | れきマンガの og:image 背景の候補は FLUX.2 klein 4B（Apache-2.0）だけで作り、非商用ライセンスのモデルを使わない。人物・文字・漫画の絵柄を描かせない | 依頼文「モデルは FLUX.2 klein 4B だけ（Apache-2.0）。9B・FLUX.1 [dev]・Anima は非商用ライセンスなので使わない」（れきマンガ側のセッションからの依頼。ユーザー本人の原文は要確認） | 2026-12-11 別セッションからの依頼、[og:image 背景の候補](rekimanga-ogimage-background.md)、[PR #11 のコメント](https://github.com/YuruTechLog/yuru-ComfyUI/pull/11) | 候補８枚は採用せず、記録として残す。今後の恒久的な扱いは未決定 |

