---
name: direct-web-avatar
description: >-
  Create WebGL interactive web avatars from a character image using Google Nano Banana 3. まばたき、視線追従、口の動き、髪の揺れ。
---

# direct-web-avatar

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
1. 正面、目が開いている、顔を手や髪が過度に隠さないマスター画像を準備する。入力が文章のみなら生成する。Live2D Cubism SDK は使用せず、.moc3 は出力しない。
2. `scripts/` 内で `npm ci --ignore-scripts` と `./node_modules/.bin/playwright install chromium`。S は scripts の絶対パス、P は `$S/avatar_pipeline.mjs`。作業フォルダで実行する。
```bash
node "$P" generate --out master.png --background opaque --prompt "正面のキャラクター、両目開き、単色背景"
node "$P" prepare --input input.png --out input/prepared.png
```
3. `references/layer-prompts.md` に従い `profile.json`（faceBox、名前、追加パーツ等）を作り、顔の切り出し範囲を確認する。standard / lite は許可済み呼出回数に合わせて選択。
```bash
node "$P" plan --profile profile.json --out plan.json
node "$P" layers --plan plan.json --concurrency 1
node "$P" clean --plan plan.json
node "$P" lock --plan plan.json
node "$P" calibrate --plan plan.json --profile profile.json
node "$P" audit --dir .
node "$P" sheet --plan plan.json
```
`--budget` を使う場合は `NB3_EST_USD_PER_CALL` に保守的な見積値を設定。API 実請求とは異なる。顔、白目、虹彩、閉眼、眉、口、前後の髪、胴体をチェックし、FATAL は解消する。出力画素サイズやアライメントは元コードの想定との一致を確認する。
4. `node "$P" build --dir .` で `dist/index.html` を制作。視線・まばたき・口・表情・物理挙動をブラウザで検証。`scripts/qa_capture.mjs` の help と参考手順を確認。素材、HTML、検査レポートを納品。

## 配布前の確認
出力 HTML を開き、URL 末尾に `#direct-licenses` を付けてライセンス・帰属表示を確認する。納品時にこの表示方法を伝える。依存物や入力素材の利用条件は別途確認する。
