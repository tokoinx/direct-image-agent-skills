# 公開判定と再現手順

- [x] 許諾可能な新規部分には Apache-2.0 を採用。第三者の条件は維持。
- [ ] 一般公開前に LICENSE_AUDIT.md の保留事項を確認し、名称を決定。原文通知、素材、ブランド、依存パッケージを再確認。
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
- [ ] GitHub 公開の承認がある場合だけ、専用のソースルートで以下を実行。gitleaks は公式配布を検証して導入する。結果があれば公開を停止し、資格情報を無効化・再発行する。

```sh
git init -b main
git add --pathspec-from-file=source-files.txt
git diff --cached --check
git diff --cached --stat
git diff --cached
git ls-files
gitleaks dir . --redact
git commit -m "Prepare v0.3 release candidate"
gitleaks git . --redact
git tag -a v0.3.0-rc.1 -m "Reviewed candidate"
```

init はローカル初期化、add は許可リストの登録、diff は変更確認、ls-files は追跡対象の表示、gitleaks は作業ツリーと履歴の検査、commit と tag は確認した版のローカル記録。上流原文の空白に関する警告は出典を照合し原文を保持する。新規リポジトリ作成、公開設定、push、Release は別々に承認を得る。ZIP と SHA256SUMS.txt を公開予定物として最終照合し、未検証項目をリリースノートに残す。
