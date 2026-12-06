# alchemy-1115（GitHubプロフィールREADME）のローカルルール

## Git 運用

- **このリポジトリは main 直コミット・直 push 可（ブランチ・PR 不要）**。グローバルの「PR 経由必須」ルールはここでは適用しない。
- GitHub 側の Branch Protection で main への force push とブランチ削除を禁止している。
- push 前のユーザー確認は引き続き必要。

## 構成

- `README.md` — プロフィール本体（GitHub の profile README として表示される）。自己紹介文は自己紹介ページ（ryotaroharada.com）と同じ。サイト側を直したらこちらも合わせる
- `header.svg` / `footer.svg` / `badges/*.svg` — 自前SVG素材。フォントはサブセットを埋め込んでいる（ヘッダーの名前は Space Grotesk、「あるけみー」は Zen Kaku Gothic New、バッジは Noto Sans JP）
- `scripts/gen_svgs.py` — ヘッダー・バッジの再生成スクリプト。文言や色を変えたらこれを実行する
- `scripts/fonts/*.b64` — サブセットフォント（base64）。**収録グリフ限定**なので、新しい文字を使う場合は Google Fonts CSS API の `text=` パラメータで再取得が必要
- SNS バッジ（shields.io。LinkedIn は simple-icons から消えたため、ロゴを base64 で埋め込んでいる）と Top Languages カードは外部サービス参照。Stats は github-stats-extended（本家 github-readme-stats の organization メンテ後継 fork・完全互換）の公開インスタンスを使用。本家の公開インスタンスが混雑時 503 を頻発したため移行した（2026-08）
