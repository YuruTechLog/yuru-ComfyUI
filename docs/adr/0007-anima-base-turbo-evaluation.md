# ADR-0007 — 顔の調整で Anima-Base と Turbo を比較する

- ステータス — Accepted（ユーザーが Base で LoRA を学習する方針を確かめて指示）
- 日付 — 2026-11-25
- 決めた人 — ユーザー「自分の理解だと BaseでLoRAつくって、安定したら Turboで量産でOK?」（U044）、「Anima-Baseで学習。同じLoRAをTurbo v1.1にも載せて」（U046）。[発言番号](sources/chat-history-20261129.md)

## 文脈

しおの あかりの正面と横顔を Turbo の img2img で揃えるとき、衣装の色が近くても目・鼻・顎・前髪が変わった。構図の速い試行と、顔・小物・衣装の指定に忠実な生成には、異なる設定が適する可能性がある。

## 決定案

- Anima-Turbo v1.1 を発想・構図の試行に使い、Anima-Base v1.0 を人物の設定画の比較候補にする。
- しおの あかりの LoRA を試す場合は、開発元の案内に沿って Anima-Base を使い、内部の LLM アダプターを初回の学習対象から外す。
- 比較は元の日本語から再翻訳せず、確認済みの英文を固定する。画角ごとの英文、参照画像、解像度、シードの集合を揃え、版ごとの推奨設定で描く。見る項目は向き、目・鼻・顎、前髪、肌の明部、ピンの形と位置、ケープの丈、生成時間。参照アダプターを評価する場合は、同じベースでアダプターあり・なしを別に比較する。

## 理由

Base は開発元が柔軟性と多様性を重視する版と説明している。Turbo は少ステップで安定しやすく、既定の絵柄が強い。両版が使うテキストエンコーダーは共通で、Base が文を解釈する能力で一律に上回るとは判断できない。 [開発元のモデル比較と学習メモ](https://huggingface.co/circlestone-labs/Anima#versions)

## 結果

[三面図・翻訳・学習素材の調査記録](../anima-2d-and-lora.md) に根拠と手順をまとめた。Base と Turbo の同条件比較、参照アダプターの導入、LoRA 学習は未実施。

## 2026-11-25 しおの あかりの試験学習

[Anima のモデルカード](https://huggingface.co/circlestone-labs/Anima#versions) と [sd-scripts の学習ガイド](https://github.com/kohya-ss/sd-scripts/blob/88ff6b5391e89822d0463df8769591273d0d28b1/docs/anima_train_network.md) に沿って Base v1.0 で学習し、同じ重みを Turbo v1.1 に読み込む。[キャラクター LoRA の公開比較](https://lilting.ch/en/articles/anima-turbo-aesthetic-v1-1-lora-compare) ではモデルごとの推奨設定で比較し、小物の色変化も確認されている。

1. 基準は `C:\AI\LoRA\shioakari\reference\shioakari-front.png`。正面、横、後ろ、斜め、上半身、港の候補を [一括生成スクリプト](../../tools/shioakari_batch.py) で生成する。参照画像には [Anima Ref Adapter v2](https://huggingface.co/ElectronGirl/anima-ref-adapter) を使う。
2. 画角、顔、前髪、三日月ピン、ケープ丈、靴と裾の境界を見て選別し、`train` に置く。キャプションは `shioakari keeper` と画ごとに変わる要素を記す。
3. `C:\AI\LoRA\shioakari\train.ps1` で学習する。512 の解像度バケット、バッチ1、BF16、rank 16、alpha 8、学習率 5e-5、AdamW、勾配チェックポイント、18 ブロックの CPU 退避を使用する。内部の LLM アダプターを固定する。
4. 同じ LoRA、英文、シード、576 × 768 で正面、横、後ろを比較する。Base は30ステップ・CFG 4、Turbo は10ステップ・CFG 1。以下のコマンドは ComfyUI の画面を開かずに実行できる。

```powershell
$python = 'C:\AI\ComfyUI_windows_portable\python_embeded\python.exe'
& $python tools/shioakari_batch.py --seeds 731101 731102
& $python tools/shioakari_batch.py --lora shioakari-anima-r16-v01.safetensors --seeds 731201 731202
```

### 2026-11-26 試験結果

基準 PNG から参照アダプターで角度指定20枚を生成した。数値による細かな回転はほぼ反映されず、正面・横・背面付近に集中した。重複に加えて背面の手や髪飾りにも不整合があった。 `C:\AI\LoRA\shioakari\turn-20\sheet.png` に全結果を保存。

基準1枚と候補4枚を選び、5枚・240ステップで試験学習した。実行環境は RTX 5060 Laptop 8GB、sd-scripts のコミット `88ff6b5391e89822d0463df8769591273d0d28b1`。LoRA は `C:\AI\LoRA\shioakari\models\shioakari-anima-r16-v01.safetensors`。学習時間は約4分43秒。素材は少なく、側面や背面の整合に問題が残るため試験扱い。

同じ LoRA とシード 731201 で生成した6枚は `C:\AI\LoRA\shioakari\evaluation\20261126-222322\sheet.png`。Base の背面では留め具と前の衣装が残り、Turbo は背面指定でも正面を向いた。頭頂の欠けもあり、量産向けの安定性は未達。Base と Turbo は推奨ステップと CFG をそれぞれ使った。比較は1シードのみ。

角度の数値が描画に反映されなかった原因は未確定。向きの単語と画像の対応や、画像生成モデルによる幾何的な解釈が影響した可能性がある。姿勢制御の候補として [Anima CharRef LLLite](https://github.com/quinteroac/ComfyUI-Anima-CharRef-LLLite) を取得した。参照画像と3D姿勢の併用を案内しているが、今回の環境での実行と精度は未検証。

### 2026-11-26 3D 姿勢の20方向実験

[Anima CharRef LLLite](https://github.com/quinteroac/ComfyUI-Anima-CharRef-LLLite) の `cce21bbfb804aacaa1a374e4c6f0ea52bc3bddbe` と Anima Ref Adapter v2、[toyxyz の3D姿勢モデル](https://huggingface.co/toyxyz/Anima_ControlNet-LLLite) `anima_3dpose_6200.safetensors` を使用。既存の ComfyUI には LLLite がないため、コミット `8b0f107157b58f9ec79a19fb3182e78cb30f0a23` の実験用 ComfyUI を別ディレクトリに導入した。CUDA、VRAM 8GB、Anima-Base v1.0、576×768、30ステップ、CFG 4、シード 731601。

[CC0 人体メッシュ](https://github.com/UMRAM-Bilkent/supine-human-model/tree/728f23ab5eb9d6cb2c8fb39acb3440bd81db0d3e) `human_posed.glb` を固定姿勢のまま水平に18度ずつ回し、黒背景の20枚を制御画像に使った。正面基準 PNG を全画像で参照。最初は共通プロンプト、制御強度1.0で20枚生成。顔・ケープは多くが正面に残り、目の形も変動した。姿勢入力を見直した結果、番号15が正面、05が背面だった。過去のバッチでは番号と英文で指定した一部の向きが一致していなかった。制御画像は `C:\AI\ComfyUI_windows_portable\ComfyUI\input\shioakari-pose20`、生成一覧は `C:\AI\LoRA\shioakari\pose20-experiment\sheet.png`。

補足比較として、横顔・背面を英文に明記し、制御強度を1.5に変更した5枚を別バッチで生成。横顔2枚と背面1枚が得られたが、背面に基準にない金色の留め具が現れた。横顔2枚を `C:\AI\LoRA\shioakari\pose20-selected` に修正前提の候補として保存。ピンやケープ丈、顔立ちに差があり、学習用 `train` には追加していない。補足比較は `C:\AI\LoRA\shioakari\pose20-views\sheet.png`。生成時のAPIワークフローとスクリプトは各実験フォルダーと `C:\AI\LoRA\shioakari` に保存。

同じシードと解像度での探索結果であり、プラグインの一般的な精度や各要素の寄与を測る比較ではない。正面参照から横・背面の顔や衣装が揃うことは確認できなかった。

### 2026-11-26 固定項目の整理と参照プロンプト比較

ユーザーの分類を「ピン・ケープ・服装」「体型・ポーズ」「顔」に分け、見た目の基準・確認項目・未確定部分を [固定項目と検証](../anima-2d-and-lora.md#しおの-あかりの固定項目と検証) に記録した。基準正面から顔・ピン・ケープ・服とブーツの確認用切り出しを作成した。参照画像として個別に固定できることは未検証。

Anima Ref Adapter v2 と LLLite、Base、シード731601、576×768、30ステップ、CFG4、姿勢制御1.0を揃え、正面・横・後ろの姿勢ごとに外見の英文あり・なしを比較した。どちらも角度、立ち姿、背景、光は英文で指定。結果は `C:\AI\LoRA\shioakari\reference-prompt-ab\sheet.png`、実行したAPIワークフローも同じフォルダーに保存。

- 外見の英文なしでは背面の余計な留め具は見えなかったが、正面の服がスカート風に変わり、ケープも緑寄りになった。
- 外見の英文ありでは正面のズボンとケープ色が比較的近かったが、背面に留め具が現れた。左右の見た目も参照正面と完全には一致しない。
- 1シード・各角度1枚の探索なので、どちらが一般に優れるかは判断できない。背面には正面基準に写っていない仕様があるため、基準を決める必要がある。今回の6枚は学習素材へ追加していない。

### 2026-11-26 目と小物の部分修正

正面と左右の目の見え方を2シードで比較し、正面の目・ピン・留め具と左右の前髪を部分修正した。虹彩のみの修正は色を寄せられたが、左右の目が見える／隠れる状態と基準の顔・小物を揃える条件は未達。後続の背面修正は未実施。設定、結果、PNG とワークフローの場所は [目・小物・姿勢の実験記録](../shio-no-akari-experiments.md) に記録した。
