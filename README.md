# yuru-ComfyUI

2D キャラクターを人が同定できる形で、再現できる手順として生成する方法の研究リポジトリ。Windows の ComfyUI をローカルで使う。決まりは [AGENTS.md](AGENTS.md)。

- [ローカル環境と起動手順](docs/concept.md)
- [決定の一覧](docs/decisions.md)
- [ADR の書き方](docs/adr/README.md)
- [公開準備とライセンスの確認](docs/public-release-review.md)

再利用するワークフローは、個人情報・ローカルパス・入力素材への参照を確認してから `workflows/` に保存する。

## ライセンス

このリポジトリの独自作成部分は [MIT License](LICENSE)。外部のアプリ・モデル・素材や第三者の権利は含まず、それぞれの利用条件に従う。外部由来のワークフロー・引用など、公開前に出典と権利を確認する対象は[公開準備の確認](docs/public-release-review.md)に記録する。
