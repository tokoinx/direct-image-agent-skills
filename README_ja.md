# Direct Image Agent Skills v0.3.0-alpha.1

[English](README.md) · [検証記録](docs/TEST_RESULTS.md) · [セキュリティ](SECURITY.md)

スクロール演出、Web アバター、動画ポスター、商品ページ、照明調整を作る5種類の実験用スキルです。Google、EvoLink、Live2D Inc.、OpenAI、Anthropic 各社との提携・認定のない非公式プロジェクトです。第三者の権利表示を保持しています。

> [!WARNING]
> **実験版です。Google Cloud での画像生成とブラウザー上での動作は未検証です。** 手元の試験には合成素材を使用しました。商用・本番環境での動作保証はありません。
>
> **実生成では料金が発生し、プロンプトと画像全体（メタデータを含む）が Google に送信されます。** タイムアウトでも課金される場合があります。送信内容、回数、予算を承認するまで `NB3_ALLOW_PAID` は設定せず、[通信しない設定確認](GOOGLE_SETUP.md)から始めてください。

Codex または Claude Code → Skill → 共通 Python アダプター（必要時は Node.js 経由）→ Google Cloud 公式 API → gemini-nano-banana-3。別の画像モデルへの自動切替はありません。画像生成にはネット接続が必要です。

| Skill 名 | 目的 | 合成素材で確認した範囲 |
|---|---|---|
| direct-parallax | スクロール連動サイト | 4K WebP 2層、HTML |
| direct-web-avatar | 視線、まばたき、口、髪を動かす Web アバター | リグと HTML。Cubism 形式は対象外 |
| direct-motion-poster | 60 fps ループと文字付き動画 | 1秒の MP4、文字付き HTML プロジェクト |
| direct-product-images | 価格とコピーを編集できる商品詳細12枚と広告10枚 | HTML 22ページ。PNG は未確認 |
| direct-relighting | 点灯・消灯、位置・色、影・反射・雨・霧とデモ動画 | 合成マップの処理、検査、HTML |

## 導入

対象は macOS Sonoma、Apple Silicon。Homebrew がある場合は `brew install python@3.12 node@24 git ffmpeg` で必要なプログラムを導入し、node と npm が使用できることを確認します。目標は Git 2.43 以上、Node 24、FFmpeg 8。uv は任意です。文字付き動画には別途 GSAP 3.14.2 と HyperFrames 0.10.33 の入手元・利用許諾確認が必要です。

ソース ZIP を新しい場所に展開してルートで実行します。

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python3 -m pip install --only-binary=:all: -r requirements.txt
python3 -B -m unittest discover -s tests
python3 -B build.py --out built-skills
python3 -B tests/integration.py built-skills
python3 -B release.py built-skills dist
```

venv は専用環境を作り、source はそれを有効化します。pip は指定版のバイナリ配布を導入します。unittest は tests 内のテストを実行します。-B は Python キャッシュを作りません。build.py は固定コミットから対象ファイルを読み、--out の新規フォルダに5種類を構築します。手元に元ソースがあれば --source upstream を追加できます。integration.py は一時導入と送信拒否を確認し、release.py は検査後に2つの ZIP と SHA-256 を dist に出力します。

ビルド済み ZIP を利用する場合は、skills 内の希望するフォルダを丸ごと Codex の ~/.agents/skills または Claude Code の ~/.claude/skills に配置します。同名があれば停止してください。ソース版の skills は差し替え用です。新規ビルド時に --install codex または --install claude を指定すると、同名を拒否して一括導入できます。導入後は各 scripts 内で package.json があれば `npm ci --ignore-scripts` でロックに従い導入し、`./node_modules/.bin/playwright install chromium` でブラウザーを取得します。配布前のフォルダには依存物を入れません。

[Google 認証・費用](GOOGLE_SETUP.md)を確認してください。依頼例「direct-parallax で、手持ちの写真からスクロール連動サイトを設計して。画像を送る前に、対象と回数、費用見積を提示して」。実生成、ブラウザー操作、依存物の新規一括導入は未確認です。

新規部分には、許諾権限がある範囲で Apache-2.0 を適用します。開発元 cheercheung 由来の4種類は Apache-2.0 表示、direct-motion-poster は MIT 表示です。作例集の画像やモデルは含みません。[帰属](THIRD_PARTY_NOTICES.md)・[監査](docs/LICENSE_AUDIT.md)・[検証](docs/TEST_RESULTS.md)・[公開手順](docs/RELEASE_CHECKLIST.md)を参照してください。


## v0.2 からの移行

上表の5名称を使用します。旧版は上書きせず、新規フォルダで作業します。アバターは avatar_pipeline.mjs を使用します。照明は確認済みの scene.json から新しく prompts.json を作ってください。以前の指示文や独自の map_hints は自動で置換されません。生成 HTML の URL の末尾に #direct-licenses を付けると通知を表示できます。外部素材の権利は別途確認してください。
