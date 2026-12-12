---
name: direct-relighting
description: >-
  Create interactive relighting pages from night scenes using Google Nano Banana 3. 照明のオンオフ、色、光源移動、反射、雨、霧。
---

# direct-relighting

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
1. 夜景写真、または文章から `src/base.png` を用意。3〜8個の独立した照明と位置を特定。日中写真は必要に応じて夜景に編集する。
2. `references/prompts.md` と `references/how-it-works.md` を参考に `scene.json` を作る。各照明の ID・表示名・位置・消灯状態の指示を記載。屋外/屋内も指定する。
```bash
python3 "$S/relight_build.py" prompts --task-dir TASK --ratio 16:9
python3 "$S/nb3_generate.py" batch --jobs TASK/prompts.json
python3 "$S/relight_build.py" extract --task-dir TASK
```
S は scripts の絶対パス。生成は照明1個ずつを消した画像と、色、法線、深度、粗さのマップ。各照明差分を抽出し、全点灯で元画像に近いことを確認。マップは推定なので物理的に正確な3D復元とは呼ばない。
3. `relight_build.py --help` とローカル参照資料を確認し、元の WebGL2 ビューアーをビルド。照明のクリック、調光、色変更、移動光源、雨、霧、反射、プリセットを実装した HTML を制作。
4. scripts 内で `npm ci --ignore-scripts` と `./node_modules/.bin/playwright install chromium` を実行し、`qa_capture.mjs` の help に従い 1080p デモを録画する（ffmpeg 必要）。`qa/extract_report.json`、レイヤーシート、ブラウザで確認。HTML、デモ MP4、マップ、検査報告を納品。

## 配布前の確認
出力 HTML を開き、URL 末尾に `#direct-licenses` を付けてライセンス・帰属表示を確認する。納品時にこの表示方法を伝える。依存物や入力素材の利用条件は別途確認する。
