---
name: direct-parallax
description: >-
  Build 4K scroll-driven multi-plane parallax websites from a brief or image using Google Nano Banana 3. 2.5D Webサイト、スクロール連動、奥行き演出。
---

# direct-parallax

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
1. 5〜6シーンを計画（表紙、3つ以上の中間シーン、終幕）。前景・中景・背景、文字の余白、移動方向を決める。1枚だけの場合はユーザーの希望に合わせて減らす。
2. `scripts/` 内で `npm ci --ignore-scripts` と `./node_modules/.bin/playwright install chromium`。作業フォルダから以下を実行する（S は Skill の scripts の絶対パス）。
```bash
node "$S/layer_pipeline.mjs" generate --prompt "背景、手前の対象を除去して補完" --out bg.png --ratio 16:9 --size 4K --background opaque
node "$S/layer_pipeline.mjs" generate --prompt "中景だけを同じ画角で抽出" --ref source.png --out mid.png --ratio 16:9 --size 4K --background transparent
```
上は呼出形式の例。source.png は元画像。レイヤー抽出の参照には中景が写っている元画像を用いる（背景から消したものを参照しない）。前景も同様に生成。`export-base`、`clean-rgba` 等で素材整形（引数は `--help` で確認）。
3. HTML/CSS/JavaScript で各シーンを同一座標系で重ね、スクロール位置に応じた異なる移動速度を適用。奥行きのあるタイトル、リサイズ、モバイル表示、キーボード操作、`prefers-reduced-motion` 対応を実装する。
4. `scripts/qa_capture.mjs` と `layer_pipeline.mjs` の検査機能でブラウザ表示・文字コントラスト・透明レイヤーの欠けを確認。ローカルで再検査する。
5. `dist/`、素材、QA レポートを納品。Web サイトがオフラインで閲覧可能かも検証する。

背景と前景を export-base / clean-rgba で 3840×2160 WebP にした後、作業フォルダから `python3 "$S/site.py" index.html bg.webp mid.webp` でスクロール連動の確認用ページを作成。手前の層ほど後ろに引数として追加する。

## 配布前の確認
出力 HTML を開き、URL 末尾に `#direct-licenses` を付けてライセンス・帰属表示を確認する。納品時にこの表示方法を伝える。依存物や入力素材の利用条件は別途確認する。
