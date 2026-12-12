# 実験版と正式版の検証手順

- [x] 許諾可能な新規部分には Apache-2.0 を採用。第三者の条件は維持。
- [x] 実験版の名称は Direct Image Agent Skills。第三者の通知と出典を保持し、素材と依存パッケージ本体は同梱しない。
- 実験版の公開条件は、ソースと履歴の検査、公開対象ログの確認、オフライン試験の合格、未検証範囲と費用の明示。正式版では次の導入・表示・実生成試験も行う。
- [ ] ソース ZIP を既存 Git 管理外の新しい専用場所で開く。親ディレクトリが既存リポジトリなら停止する。依存物を導入して README のテスト、ビルド、検査を実行。
- [ ] 比較用に固定版を取得する場合も新規フォルダを使う。通常の build.py はチェックアウトせず、対象 blob をハッシュ照合する。次は手元で検査する別手順。

```sh
git clone --no-checkout --filter=blob:none https://github.com/cheercheung/nano-banana-3-skills-for-production.git upstream
git -C upstream sparse-checkout set skills
git -C upstream checkout --detach 0f2d641b0188be1c31142d5c596a187621cd23d5
python3 -B build.py --source upstream --out built-skills
python3 -B tests/integration.py built-skills
python3 -B audit.py upstream built-skills
python3 -B release.py built-skills dist
(cd dist && shasum -a 256 -c SHA256SUMS.txt)
```

clone は別のコピーを作成し、sparse-checkout と checkout はそのコピーで対象の固定版を選択する。shasum -c は配布ファイルを検証し、正常なら OK と表示する。変更が検出されたら原本を再監査し、承認後にマニフェストを更新する。ZIP 展開時は新規の空ディレクトリ、通常ファイルのみを使用。

- [ ] 配布用のフォルダとは別にローカル検証用を作り依存物を導入。TEST_RESULTS.md の未検証項目を再試験。実生成時は送信データと総額・回数の承認が必須。
## 更新時の検査

GitHub Actions では、チェックアウトしたファイルと Git 履歴を固定版の Gitleaks で検査する。非公開から公開に切り替える場合は、過去の実行ログ、最新の検査ログ、成果物、ブランチ、タグ、Issue も確認する。疑わしい値が見つかった場合は公開を停止し、実際の秘密情報なら無効化・再発行し、履歴とログも対処する。

実験版のソース公開は正式リリースや課金試験の承認を意味しない。配布物の公開時は ZIP と SHA256SUMS.txt を照合し、未検証項目をリリースノートに残す。
