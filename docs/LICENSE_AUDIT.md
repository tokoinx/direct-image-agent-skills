# v0.3 権利監査と実装記録　2026-12-13

**v0.3.0-alpha.1 は検証用のソース公開版。新規部分には許諾できる範囲で Apache-2.0 を採用。** 法的な権利の保証ではない。旧版からの変更を下記に記す。

## 入手元と照合

旧 [作例集](https://github.com/EvoLinkAI/Awesome-Nano-Banana-3-usecases-library/tree/195c93a310841ab673252569cbbe9e82cbb13666/skills) は README の CC BY 表示と LICENSE の記載が一致せず、Apache 標準文との差異もあった。PR 19、21、29 と履歴から [開発元](https://github.com/cheercheung/nano-banana-3-skills-for-production/tree/0f2d641b0188be1c31142d5c596a187621cd23d5/skills) を特定。旧版63ファイルのうち58件は Git blob が一致し、残る5件は SKILL.md の homepage だけが異なった。v0.3 では取得元を開発元の固定コミットに変更した。旧版の取得先・歴史的な通知は帰属記録に限定した。

- upstream.tsv は使用する51件の Git blob ID とパス。inputs.json は各入力の SHA-256。対象はスクリプト22件、参考資料11件、テンプレート等7件、差し替える SKILL.md 5件、個別とルートの権利文書6件。不要なギャラリー目録、作例画像、SNS 原文、旧 .env.example、第三者配布バイナリは同梱しない。
- 開発元の [LICENSE](https://github.com/cheercheung/nano-banana-3-skills-for-production/blob/0f2d641b0188be1c31142d5c596a187621cd23d5/LICENSE) と [NOTICE](https://github.com/cheercheung/nano-banana-3-skills-for-production/blob/0f2d641b0188be1c31142d5c596a187621cd23d5/NOTICE) は licenses/cheercheung.* に原文保存。Apache-2.0 の4種類と、個別 MIT 表示の direct-motion-poster を区別。各配布単位には両方の履歴を保持する。MIT 由来の2スクリプト内の参照先を ../licenses/25d-poster/LICENSE に修正した。Google LLC、maobao-ai、cheercheung、EvoLink の帰属は NOTICE、THIRD_PARTY_NOTICES.md、licenses/ を参照。
- docs/inventory.tsv は配布物162ファイルの対応表。元パス、適用範囲、変更状態、SHA-256 を記録。licenses/ 内は原文保持。識別子・改変通知と実行手順を混同しない。依存物の実体は別途取得するため、再配布時には各依存物も確認する。
- v0.1 はこのプロジェクト用に AI で作成された経緯がある。独立したライセンス文は付属しなかった。第三者からの寄稿、適用契約、人の創作的寄与は個別判断を要する。新規部分は許諾権限がある範囲で Apache-2.0 を適用する。今回の改修で権利者に代わる許諾や承認を行っていない。

## 照明用の文面と出力

開発元の references/how-it-works.md と prompts.md が言及していた第三者投稿について、投稿者による改変・再配布の個別許諾は未確認。このため照明の4種のマップ生成と消灯の計5種類を adapter/lighting.json に新規記述し、ビルド時に上流の定義を丸ごと交換する。参考資料中の引用を削除し、技法の出典は維持した。元の文面は取得する上流の入力には存在する。audit.py は既定文の完全一致残存を検査する。これは類似性の法的判断ではない。過去の出力、ユーザー独自の補足、入力画像は別途精査する。

生成した HTML は #direct-licenses で、収録するコードに関係する通知をオフラインで表示する設計。単体ファイル内に本文を埋め込み、通常の描画や広告キャプチャには重ねない。ハッシュ部分を独自に管理する埋め込み先では通知の表示とアクセス方法を改めて検証する。GSAP、入力画像、フォント等を追加添付する場合はそれぞれ別に確認する。映像・画像の権利を一括して許諾する表示ではない。

## 公開範囲と残る確認事項

- 対象はソース、テスト、帰属資料とビルド手順。生成物や依存パッケージを配布する場合は、対象ごとに権利を再確認する。
- 公開用の5つの名前からサービス名を外した。対象モデル ID、互換性の説明、原著作者帰属、既存ランタイムの内部インターフェースは必要な範囲で残している。各国の商標調査やメーカーの認定は行っていない。
- HTML の通知画面、生成結果の外観、実 API への接続を検証してから、確認した範囲だけを案内する。実 API の送信・課金と外部公開は別々の承認が必要。

## 参照資料

[Apache §4・§6](https://www.apache.org/licenses/LICENSE-2.0) ・ [MIT](https://opensource.org/license/mit) ・ [CC BY §3](https://creativecommons.org/licenses/by/4.0/legalcode) ・ [OpenAI 規約](https://openai.com/policies/terms-of-use/) ・ [文化庁](https://www.bunka.go.jp/seisaku/chosakuken/aiandcopyright.html) ・ [Google](https://about.google/brand-resource-center/guidance/) ・ [Live2D 社](https://www.live2d.jp/brand/) ・ [GSAP](https://gsap.com/community/standard-license/)
