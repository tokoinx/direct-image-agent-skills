---
name: direct-motion-poster
description: >-
  Create layered 2.5D motion posters and parallax MP4 using Google Nano Banana 3. 画像から立体感のあるループ動画、文字が被写体の奥に回り込むポスター。
---

# direct-motion-poster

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
1. `uv`、`ffmpeg`、必要なら Node.js を用意。S は Skill の scripts の絶対パス。縦9:16を基本とし、被写体の位置を維持する。
```bash
python3 "$S/init_task.py" --image source.png --base-dir ./poster-tasks --ratio 9:16
```
2. 必要に応じて `hero.png` へ拡張。`references/layering.md` を参照。背景は欠けを補完、L2〜L5 は遠方から近方への透明レイヤー。深度マップは白を手前として作り、必要なら追加の前景。JSON の例：
```json
{"ratio":"9:16","size":"2K","layers":[{"id":"L1","out":"layers/L1.png","background":"opaque","ref":"hero.png","prompt":"被写体を除き背景を補完"},{"id":"L2","out":"layers/L2.png","background":"transparent","ref":"hero.png","prompt":"同じ画角で被写体だけを抽出"}]}
```
3. `python3 "$S/nb3_generate.py" batch --jobs TASK/prompts.json`。深度と残りのレイヤーも jobs に追加する。`python3 "$S/layers_qa.py" check --task-dir TASK` で再合成を検査。
4. `render_parallax.py` と `build_poster.py` の `--help` / 参考資料を読み、元レンダラーを使用。9:16、1080×1920、60fps、8秒ループを基本とし、希望に応じて文字あり版も生成。追加のツール取得・フォント取得には事前許可を得る。
5. ffprobe と目視で長さ、フレームレート、ループ継ぎ目、被写体切れを検査。MP4、レイヤー素材、深度、検査結果を納品。

文字付き版には別途、権利と入手元を確認した GSAP 3.14.2 の gsap.min.js を video-demo/index.html と同じ場所に置く。外部スクリプトやフォントは自動取得しない。利用条件が未確認なら文字付き版の公開は保留する。

## 配布前の確認
出力 HTML を開き、URL 末尾に `#direct-licenses` を付けてライセンス・帰属表示を確認する。納品時にこの表示方法を伝える。依存物や入力素材の利用条件は別途確認する。
