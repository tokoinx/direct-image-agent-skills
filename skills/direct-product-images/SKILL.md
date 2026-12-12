---
name: direct-product-images
description: >-
  Produce e-commerce product image sets and ad variants using Google Nano Banana 3. 商品詳細画像12枚、広告10枚、コピーと価格の編集。
---

# direct-product-images

<!-- Direct v0.3: modified instructions. See NOTICE. -->
## 共通ルール
- 信頼できるローカルの設定と新規作業フォルダのみ使用。認証と費用の承認後に限り、そのコマンドだけ NB3_ALLOW_PAID=YES を設定。
- この Skill は Google 公式 Nano Banana 3 のみで画像を生成する。`GOOGLE_SETUP.md` を読む。他の画像モデルへの自動切替も禁止。
- インストール後の `scripts/` を使う。ソース素材、生成素材、成果物を別のフォルダに保存し、元ファイルは変更しない。作業フォルダはユーザーが指定したプロジェクト内に新設する。
- 画像を送信する前に、送信対象・予定呼出回数・課金見積（不明なら不明）を明示し、ユーザーの許可を得る。回数を増やす際も確認。既存の有効な素材を再利用し、エラー時に勝手に再生成しない。認証情報を出力しない。
- `references/` の画作り・QA・レンダリング手順は活用できるが、旧プロバイダーの接続方法・価格・課金ログ・インストール指示は無効。実行コマンドは現在のスクリプトの `--help` と本書を優先する。
- 透明素材はネイティブ RGBA PNG を要求し、透過領域が実在すること、画角・輪郭・再合成を確認。背景の補完は生成による推定であり元画像の隠れた部分の復元ではない。
- 完成品を実際に開き、表示崩れ・機能・成果物を検証する。未検証の結果を完成と報告しない。画像の生成に失敗しても別のモデルに置換しない。

## 実行手順
1. 商品名・素材・色・照明・背景・対象顧客・言語を定義。製品の形、ロゴ、ラベルを維持する。価格、性能、仕様は確認できないものを捏造しない。
2. `references/prompts.md` を参考に `jobs.json` を作成。各 stage を確認してから次を実行。主写真→背景／商品／小物のレイヤー→新背景／色違い／接写／生活シーン→影と照明込みの完成写真→白背景。
```bash
python3 "$S/nb3.py" jobs.json hero
python3 "$S/nb3.py" jobs.json
python3 "$S/nb3.py" cost
```
S は Skill の scripts の絶対パス。2番目のコマンドは全未生成ジョブを処理するため、許可済み件数と stage を確認する。必要に応じ ID を列挙して部分実行する。商品をコードで貼り付けて影を偽造せず、画像モデルで再照明する。
3. `references/kit.md` を参考に `kit.json` を作成。HTML で文字、価格、ボタンを編集可能な状態で保持する。
```bash
python3 "$S/build_set.py" kit.json
node "$S/render.mjs" out
```
事前に scripts で `npm ci --ignore-scripts` と `./node_modules/.bin/playwright install chromium`。商品詳細12枚、広告10枚（3:4 / 1:1 / 9:16）、overview と編集素材を制作。
4. 各画像の形状、文字の重なり、価格、広告表現、サイズ、見本値を確認。広告の効果は保証しない。HTML、画像、レイヤー、検査報告を納品。

## 配布前の確認
出力 HTML を開き、URL 末尾に `#direct-licenses` を付けてライセンス・帰属表示を確認する。納品時にこの表示方法を伝える。依存物や入力素材の利用条件は別途確認する。
