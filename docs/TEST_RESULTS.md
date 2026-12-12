# v0.3 検証記録　2026-12-13

macOS Sonoma 14.8.3 arm64、Python 3.14.3 と 3.10.14、Node 24.9.0、FFmpeg 8.0。描画は Python 3.10、Pillow 10.2.0、NumPy 1.26.4、OpenCV 4.9、Sharp 0.35.6 の既存環境を使用した。推奨版での新規インストールは未試験。

| 試験 | 結果 |
|---|---|
| unittest | 29件すべて合格。Python 2環境で同じ29件を実行 |
| ビルド | 開発元の固定版51入力を Git blob ID で照合。新規出力2組の全162ファイルが一致 |
| 権利表示 | 開発元と個別ライセンスの照合、MIT 参照先、原文5件の残存、改変通知と配布ハッシュを検査 |
| 一時導入 | 2組の全ファイル一致、同名拒否、5種類の課金無効時の拒否、ロックの対応を確認 |
| ローカル描画 | 5種類すべて合格。4K 2層、10パーツのアバター、180×320 60 fps の1秒 MP4 と文字付きプロジェクト、商品12と広告10ページ、照明2灯 |
| HTML 本文 | 上記26ファイルを HTMLParser で解析し、それぞれに通知1件と必要な本文を確認。商品一覧用 JS の通知挿入関数は別途実行 |
| 照明 | 2灯と4マップの計6ジョブで新規文面と一致。実生成の品質は未確認 |

**非公開版の再作成時の判定**　課金を伴わない検証に限定。実生成と目視が必要な項目は未確認のまま記録し、一般公開の判断は別途行う。

**制限**　実 API、ブラウザー上の表示・操作、商品 PNG、照明デモ動画、GSAP を使った文字付き動画は未確認。ローカル HTTP 待受とブラウザーの file URL が制限され、画面試験は行えなかった。HTML 本文検証とは別に各出力の URL 末尾に #direct-licenses を付けて表示、スクロール、閉じる操作を確認する。生成済みの旧版ファイルは自動移行しない。

ネットワーク制限下で GitHub の固定 blob と照合した手元の入力を --source に指定した。自動 git fetch 経路と実アプリへの導入は未試験。権利や安全性の保証はしない。

## 再現コマンド

以下はソース候補のルートで実行する。upstream は固定した読み取り専用の入力、verify と repeat は存在しない出力名。環境に合わせて python3.10 を依存物導入済みの Python に変更できる。

```sh
python3 -B -m unittest discover -s tests
python3.10 -B -m unittest discover -s tests
python3 -B build.py --source upstream --out verify
python3 -B build.py --source upstream --out repeat
diff -qr verify repeat
python3 -B tests/integration.py verify
python3 -B audit.py upstream verify
python3 -B release.py verify dist
```

diff -qr で差がなければ出力なし。次は別のコピーに依存物を導入して実行。local.py は独自のテスト画像を作る。描画スクリプトが利用する Node モジュールは対応する scripts から解決できる必要がある。

```sh
cp -R verify render-test
for d in render-test/*/scripts; do
  if test -f "$d/package.json"; then
    (cd "$d" && npm ci --ignore-scripts && ./node_modules/.bin/playwright install chromium) || exit 1
  fi
done
python3 -B tests/local.py render-test smoke
node render-test/direct-product-images/scripts/render.mjs smoke/ecom/out
node render-test/direct-web-avatar/scripts/qa_capture.mjs --html smoke/live/dist/index.html --out smoke/live/qa
node render-test/direct-relighting/scripts/qa_capture.mjs shots --task-dir smoke/relight
node render-test/direct-relighting/scripts/qa_capture.mjs video --task-dir smoke/relight --fps 30
```

cp -R は検証用複製、npm ci は依存物の固定導入、playwright install は Chromium の取得。最後の4コマンドは未実施。商品 PNG 22枚、視線・瞬き・口・髪、照明と雨霧・デモを確認する。smoke/scroll/index.html はブラウザーでスクロールと動き軽減を確認。文字付き版は GSAP を別途配置後に HyperFrames で出力する。通常解像度の8秒ループと継ぎ目も検査する。Google 実接続は GOOGLE_SETUP.md の承認済み2リクエストから始め、その後各 SKILL.md に沿って個別の素材・上限・件数を承認して実施する。
