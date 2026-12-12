# Google Cloud / 認証と費用

Use Google Cloud Application Default Credentials (ADC) only. No API key or intermediary. Network access required. Google receives your prompt and complete reference files, including embedded metadata. Confirm consent, rights, project, quota and billing before allowing a request. An agent must never grant approval to itself.

Google Cloud CLI は [公式手順](https://cloud.google.com/sdk/docs/install)で導入し、`gcloud version` でバージョンを記録する。今回 CLI は未導入で最低版は未確定。プロジェクト管理者が課金と Vertex AI API の有効化、必要な権限を確認する。利用者が承認した場合に限り実行する。

```sh
export GOOGLE_CLOUD_PROJECT='YOUR_PROJECT_ID'
gcloud auth application-default login
gcloud auth application-default set-quota-project "$GOOGLE_CLOUD_PROJECT"
gcloud services enable aiplatform.googleapis.com --project="$GOOGLE_CLOUD_PROJECT"
```

export は対象プロジェクトを現在のシェルに指定する。login は本人の認証を保存し、set-quota-project は ADC の割当先を設定する。services enable は指定プロジェクトの設定を変更する。鍵、トークン、認証ファイルは共有しない。

From the source root, run the first command for a local configuration check. In a built unit replace adapter/ with scripts/. The second and third commands send paid requests, one each. Obtain explicit approval for each. Use a fresh directory for outputs and inspect the first result before sending the second.

```sh
python3 adapter/google_nb3.py --dry-run --prompt 'orange disk' --out draft.png
printf '%s' 'An orange disk on paper' | NB3_ALLOW_PAID=YES python3 adapter/google_nb3.py --size 1K --ratio 1:1 --out disk.png
printf '%s' 'Isolate the disk with a transparent background' | NB3_ALLOW_PAID=YES python3 adapter/google_nb3.py --size 1K --ratio 1:1 --background transparent --ref disk.png --out cut.png
```

--dry-run は通信せず生成設定を表示。--size は解像度区分、--ratio は縦横比（幅対高さ）、--ref は送信する画像（最大14枚）、--out は新規 PNG。--thinking は minimal / medium / high。--background は auto / opaque / transparent。透過には透明画素と可視画素の両方が必要。既存ファイルの上書き不可。macOS でシンボリックリンクを含むパスは使わず実体のある新規ディレクトリを使う。

Each POST is preceded by a durable attempt record in google-nb3-tasks.jsonl. Match the final state by id. An attempt without a final state, or unknown, may be billable. An auth failure before dispatch has no attempt. Pre-dispatch network failures can overcount. No automatic retries. Reconcile in Cloud Billing before resubmission, including after local save errors. Actual USD remains null. NB3_EST_USD_PER_CALL is an optional user estimate. Live2D --budget multiplies attempts in its current ledger by that estimate, excluding other ledgers and concurrent processes. No hard cap. Prices, quota, taxes and failures vary. Never publish raw logs or project files.

[Model guide](https://docs.cloud.google.com/gemini/platform/models/guides/gemini-nano-banana-3) · [Dimensions](https://docs.cloud.google.com/gemini/platform/models/capabilities/image-generation)
