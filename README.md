# Nogi Media System

乃木坂46ファン向けのオウンドメディアを運営し、WordPressへ投稿可能な記事ドラフトを自動生成するためのプロジェクトです。週次ニュース、コラム、グッズ紹介、ノウハウ記事を「Nogi Navi」名義で量産し、SNS動線を組み込むことを目的としています。

## セットアップ
- Python 3.11 を想定しています。
- 仮想環境を作成後、依存パッケージをインストールしてください。
  ```bash
  python -m venv .venv
  .venv\\Scripts\\activate
  pip install -r requirements.txt
  ```
- 必要に応じて `config/settings.yaml` を編集し、スクレイピング対象URLやWordPress APIの接続情報を設定します。
- WordPressの接続情報は `.env` に `WORDPRESS_BASE_URL` / `WORDPRESS_USER` / `WORDPRESS_APP_PASSWORD` を定義すると安全に読み込まれます（`.env.example` をコピーして編集）。

## ディレクトリ構成
- `src/` : 自動生成ロジックとユーティリティ群
- `data/` : スクレイピングデータや文体学習用コーパス
- `output/` : 生成された記事ドラフトの格納先
- `config/` : 設定ファイル
- `notebooks/` : 文体適応や検証用ノートブック
- `tests/` : pytest による最小限のテスト

## 使い方
1. `data/raw/` にダミーまたは実際のニュース記事を配置し、必要に応じて前処理を実行します。
2. CLI を用いて記事を生成します。
   ```bash
   python src/main.py --type weekly_news --week 2024-05-01
   ```
   出力は `output/drafts/` にMarkdownとWordPress投稿JSONで保存されます。

## テスト
- 最低限のテンプレート適用テストを用意しています。
  ```bash
  pytest
  ```

## 今後の改善案
- transformers などを用いたスタイル転写モデルの導入
- WordPress API への自動投稿機能
- 生成記事の品質評価フレームワークの追加
- デプロイ用CI/CDパイプラインの構築


## Web API
- FastAPI ベースの API で生成機能を公開しました。
- `uvicorn web.app:app --reload` で開発用サーバーを起動できます。
- `POST /weekly-news` に週ラベル・ニュース項目・SNS リンクを渡すと、CLI と同じドラフトと WordPress ペイロードを返します。
- `auto_scrape` を true にするとスクレイパーでニュースを取得します。`export` を true にすると `output/drafts/` に Markdown と JSON を保存します。
- リクエスト例:
  ```json
  {
    "week_label": "2025-10-16",
    "items": [
      {
        "title": "乃木坂46、新曲リリース決定",
        "url": "https://example.com/news1",
        "content": "乃木坂46 の新曲が来月リリースされることが発表された。"
      }
    ],
    "sns_links": {
      "X (Twitter)": "https://twitter.com/nogizaka46"
    }
  }
  ```
