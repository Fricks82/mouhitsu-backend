# mouhitsu-backend

FastAPI + PostgreSQL によるバックエンドAPI。

## 技術スタック

| 区分                 | 技術                                 |
| -------------------- | ------------------------------------ |
| フレームワーク       | FastAPI（Python 3.13）               |
| DB                   | PostgreSQL 17                        |
| ORM                  | SQLAlchemy 2.0                       |
| ローカル環境         | Docker Compose                       |
| ホスティング（予定） | API: Render（Docker） / DB: Supabase |

## 必要なもの

- Docker Desktop

## セットアップ・起動

```bash
docker compose up --build
```

| URL                             | 内容                                  |
| ------------------------------- | ------------------------------------- |
| http://localhost:8000           | API ルート                            |
| http://localhost:8000/docs      | Swagger UI（自動生成APIドキュメント） |
| http://localhost:8000/health    | ヘルスチェック                        |
| http://localhost:8000/health/db | DB接続込みヘルスチェック              |

- `app/` はコンテナにマウントされており、コードを保存すると自動リロードされる
- PostgreSQL へホストから接続する場合は `localhost:5433`（ホスト側の既存 PostgreSQL との競合を避けるため 5433 に変更している）
- DB データは名前付き volume `pgdata` に永続化される（削除は `docker compose down -v`）

## エディタ用のローカル環境（任意）

パッケージは Docker 内にインストールされるため、VSCode の補完・型チェック（Pylance）用に venv を用意する。

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
```

その後 `Cmd+Shift+P` → `Python: Select Interpreter` → `./.venv/bin/python` を選択。

`requirements.txt` を変更したら Docker の再ビルドに加えて venv 側も再インストールする。

```bash
docker compose up --build #(またはdocker compose build api)
```

## コード品質（Ruff）

lint・整形・import 整理はすべて [Ruff](https://docs.astral.sh/ruff/) で行う（JS の ESLint + Prettier に相当）。設定は [pyproject.toml](pyproject.toml)。

```bash
.venv/bin/ruff check app/ --fix   # lint（自動修正付き）
.venv/bin/ruff format app/        # 整形
```

- VSCode 拡張「Ruff」（charliermarsh.ruff）を入れると保存時に整形・自動修正が走る
- 整形スタイル: シングルクォート、行長 88
- FastAPI の依存性注入は `Annotated[Session, Depends(get_db)]` 記法で統一する（B008 対応・FastAPI 公式推奨）

## 環境変数

接続先は環境変数 `DATABASE_URL` で切り替える（[.env.example](.env.example) 参照）。

| 環境                       | 設定方法                                                                                 |
| -------------------------- | ---------------------------------------------------------------------------------------- |
| Docker（ローカル）         | `docker-compose.yml` が注入するため設定不要                                              |
| ホストの venv から直接実行 | `cp .env.example .env`                                                                   |
| Render（本番）             | ダッシュボードの Environment に Supabase の Session pooler（ポート5432）接続文字列を設定 |

## ディレクトリ構成

```
├── Dockerfile             # 本番（Render）用イメージ定義
├── docker-compose.yml     # ローカル開発環境（API + PostgreSQL）
├── requirements.txt       # Python 依存パッケージ（バージョン固定）
├── requirements-dev.txt   # 開発用ツール（Ruff など・本番イメージには含めない）
├── pyproject.toml         # Ruff の設定
└── app/
    ├── main.py          # FastAPI エントリポイント
    ├── config.py        # 環境変数の読み込み（pydantic-settings）
    └── database.py      # DB 接続（SQLAlchemy engine / session / get_db）
```

## デプロイ時の注意（無料プラン）

- Render へは Supabase の **Session pooler 経由**で接続する（Direct connection は IPv6 のみで Render から到達不可）
- Render の無料 Web サービスは 15 分アクセスがないとスリープする（復帰に 30 秒〜1 分）
- Supabase の無料プロジェクトは 1 週間アクセスがないと一時停止される
