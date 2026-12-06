# alchemy-1115（GitHubプロフィールREADME）のローカルルール

## Git 運用

- **このリポジトリは main 直コミット・直 push 可（ブランチ・PR 不要）**。グローバルの「PR 経由必須」ルールはここでは適用しない。
- GitHub 側の Branch Protection で main への force push とブランチ削除を禁止している。
- push 前のユーザー確認は引き続き必要。

## 構成

- `README.md` — プロフィール本体（GitHub の profile README として表示される）。見た目は自己紹介ページ（ryotaroharada.com）に合わせている。文言・資格・登壇を更新したら、サイト側とずれていないか見比べる
- `assets/*-light.svg` / `assets/*-dark.svg` — 自前SVG素材（ヘッダー・リンク・資格カード）。README では `<picture>` で GitHub のライト／ダークに合わせて出し分ける。`assets/terminal.svg` だけは両テーマ共通
- `scripts/gen_svgs.py` — `assets/` の再生成スクリプト。文言や色を変えたら `uv run --with 'fonttools[woff]' python scripts/gen_svgs.py` で作り直す。フォント（M PLUS 2・Inter・M PLUS 1 Code）は実行のたびに Google Fonts の `text=` で使う文字だけ取り、SVG に埋め込む（ネット接続が必要）
- Top Languages カードは外部サービス参照。Stats は github-stats-extended（本家 github-readme-stats の organization メンテ後継 fork・完全互換）の公開インスタンスを使用。本家の公開インスタンスが混雑時 503 を頻発したため移行した（2026-08）
