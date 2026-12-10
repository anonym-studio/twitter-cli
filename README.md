# twitter-cli

[![CI](https://github.com/jackwener/twitter-cli/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/jackwener/twitter-cli/actions/workflows/ci.yml)
[![PyPI version](https://badge.fury.io/py/twitter-cli.svg)](https://pypi.org/project/twitter-cli/)
[![Python](https://img.shields.io/badge/python-%3E%3D3.10-blue.svg)](https://pypi.org/project/twitter-cli/)

Twitter/X 向けのターミナルファーストな CLI。API キーなしでタイムライン、ブックマーク、ユーザープロフィールなどを読み取れます。

> このリポジトリは [jackwener/twitter-cli](https://github.com/jackwener/twitter-cli) のフォークです。本家には英語・中国語のドキュメントがあります。本 README はフォーク側で日本語化したものです。

## このフォークについて

このフォーク（by [agenda23](https://github.com/agenda23)）の追加機能は、**`twitter trends` コマンド**です。

- REST v1.1 の `trends/place.json` + WOEID（Where On Earth ID）方式で、指定した地域のトレンドを取得します
- デフォルトは **日本（WOEID 23424856）**
- `--location` で地名から WOEID を解決（英語名に加え、「東京」「日本」などの日本語エイリアスにも対応）
- `--woeid`、`--max`、`--json` / `--yaml` に対応

本家 twitter-cli や他の Cookie 認証方式のツールでは、日本のトレンド一覧を取得する手段がありませんでした（取得できるのは Explore > News のパーソナライズされた英語ニュース見出しまで）。このフォークはその不足を補うためのものです。実装は `feature/trends` ブランチに入っています。

### 堅牢化の改修（2026-12-10）

自動化用途で安全に使うための改修を main に取り込んでいます。

- **読み取り側のフェイルクローズド**（PR #3）：本家では書き込み（POST）のみだった `x-client-transaction-id` 署名なしリクエストの拒否を、GraphQL の読み取りにも拡張しました。ClientTransaction の初期化に失敗した状態でリクエストを送り続けることを防ぎます。REST v1.1 系のエンドポイントは対象外で、`TWITTER_ALLOW_UNSIGNED=1` で従来動作に戻せます
- **アカウントロックアウトのサーキットブレーカー**（PR #3）：X から一時ロック（エラーコード 326）の応答を受けたら `~/.twitter-cli/lockout.json` に記録し、クールダウン（`TWITTER_LOCKOUT_COOLDOWN_SECONDS`、デフォルト 6 時間）の間は API 呼び出しをローカルで拒否します。ロック中のアカウントでリトライを重ねることを防ぎ、成功した応答でマーカーは自動的に消去されます。専用の例外 `AccountLockedError`（`error_code: account_locked`）で呼び出し側が判別できます
- **ペルソナ一致**（PR #4）：生成されるヘッダがホスト OS や最新の偽装ターゲットではなく、Cookie を発行したブラウザに揃うようにしました。`TWITTER_USER_AGENT`（UA をそのまま使用し、sec-ch-ua と偽装ターゲットもそれに合わせて選択）、`TWITTER_IMPERSONATE`（偽装ターゲットの明示指定）、`TWITTER_ACCEPT_LANGUAGE`（言語ヘッダの指定）が使えます。ペルソナの実値はリポジトリに含めず、環境変数で供給します

## その他のツール

- [xiaohongshu-cli](https://github.com/jackwener/xiaohongshu-cli) — Xiaohongshu（小红书）のノートとアカウントワークフロー向け CLI
- [bilibili-cli](https://github.com/jackwener/bilibili-cli) — Bilibili の動画、ユーザー、検索、フィード向け CLI
- [discord-cli](https://github.com/jackwener/discord-cli) — Discord のローカルファーストな同期、検索、エクスポート向け CLI
- [tg-cli](https://github.com/jackwener/tg-cli) — Telegram のローカルファーストな同期、検索、エクスポート向け CLI

## 機能

**読み取り:**
- タイムライン: `for-you` と `following` のフィードを取得
- ブックマーク: 保存したツイートの一覧（`--cursor` によるページネーションとブックマークフォルダに対応）
- Explore News: Explore > News からパーソナライズされたストーリーを取得（`twitter news`）
- トレンド（**フォーク追加機能**）: 地域別のトレンドを取得（`twitter trends`、デフォルトは日本）。詳細は[使い方](#使い方)の trends の項を参照
- 検索: キーワードでツイートを検索。Top / Latest / Photos / Videos タブと高度なフィルタに対応
- ツイート詳細: ツイートとその返信を表示（`--cursor` によるページネーション対応）。`show <N>` で直前のリスト出力の N 番目のツイートを開けます
- Article: Draft.js 形式のリッチなフォーマット（Markdown ブロック、リンク、インラインスタイル、埋め込みツイート）を保持した Twitter Article を取得し、Markdown としてエクスポート
- リストタイムライン: Twitter リストのツイートを取得
- ユーザー検索: ユーザープロフィール（`@handle` または数値のユーザー ID で指定）、ツイート、いいね、フォロワー、フォロー中を取得
- 表示制御: 切り捨てなしのテーブル表示には `--full-text`、タイムスタンプには `--time relative|absolute|iso`、シェル補完には `completion bash|zsh|fish`、診断には `doctor [--refresh]`
- 構造化出力: あらゆるデータを YAML や JSON でエクスポートでき、スクリプトや AI エージェントとの連携に使えます
- オプションのスコアリングフィルタ: エンゲージメントの重み付けでツイートをランキング
- Python ライブラリ API: `twitter_cli` から `TwitterClient`、`get_cookies`、モデル、シリアライザを直接インポート可能
- 構造化出力の仕様: [SCHEMA.md](./SCHEMA.md)

> **AI エージェント向けのヒント:** 厳密な JSON パーサが必要な場合を除き、構造化出力には `--yaml` を優先してください。標準出力が TTY でない場合、デフォルトで YAML が自動選択されます。結果件数の制限には `--max` を使ってください。

**書き込み:**
- 投稿: 新規ツイートと返信を作成。画像（最大4枚）または動画（`--video` / `-V`、MP4/MOV/WebM、最大512 MB）にも対応
- 長文投稿: 280 weighted characters を超えるツイートは自動的に `CreateNoteTweet` にルーティングされます（X Premium が必要）
- Article 公開: Markdown から X Article を直接公開（または下書き保存）（`twitter article-publish`）
- 引用: 画像や動画付きで引用ツイート
- 削除: 自分のツイートを削除
- いいね / いいね取り消し: ツイートのいいねを管理
- リツイート / リツイート取り消し: リツイートを管理
- ブックマーク: ブックマークの追加・解除（互換エイリアスとして `favorite/unfavorite` も残されています）
- 書き込み系コマンドも明示的な `--json` / `--yaml` 出力に対応しました

**認証と検出回避:**
- Cookie 認証: ブラウザの Cookie（Arc、Chrome、Edge、Firefox、Brave、Vivaldi、Zen、カスタム Chromium ディレクトリ）または環境変数（`TWITTER_COOKIE_STRING`、もしくは `TWITTER_AUTH_TOKEN` + `TWITTER_CT0`）
- フル Cookie 転送: ブラウザの全 Cookie を抽出し、より豊かなブラウザコンテキストを再現
- TLS フィンガープリント偽装: `curl_cffi` による動的な Chrome バージョン一致
- `x-client-transaction-id` ヘッダの生成。署名されていない `POST` ミューテーションに対してはフェイルクローズドで保護
- 自己修復する GraphQL `queryId` 解決（24時間のローカルキャッシュと `TWITTER_QID_<OP>` による上書き）
- リクエストタイミングのジッタと書き込み遅延（1.5〜4秒のランダム）でレート制限を緩和
- `TWITTER_PROXY` 環境変数によるプロキシサポート

## インストール

### このフォークから（ソースインストール）

`trends` コマンドはフォーク側の機能のため、このフォークを使う場合はリポジトリを clone してソースからインストールしてください。

```bash
git clone https://github.com/agenda23/twitter-cli.git
cd twitter-cli
git checkout feature/trends
uv sync
```

### 本家（upstream）のインストール方法

以下は本家 jackwener/twitter-cli の配布方法です（PyPI 版には `trends` コマンドは含まれません）。

```bash
# Recommended: uv tool (fast, isolated)
uv tool install twitter-cli

# Alternative: pipx
pipx install twitter-cli
```

最新版へのアップグレード:

```bash
uv tool upgrade twitter-cli
# Or: pipx upgrade twitter-cli
```

> **ヒント:** API の扱いの変化による予期しないエラーを避けるため、定期的にアップグレードしてください。

本家のソースからインストールする場合:

```bash
git clone git@github.com:jackwener/twitter-cli.git
cd twitter-cli
uv sync
```

## クイックスタート

```bash
# Fetch home timeline (For You)
twitter feed

# Fetch Following timeline
twitter feed -t following

# Enable ranking filter explicitly
twitter feed --filter
```

## 使い方

```bash
# Feed
twitter feed --max 50
twitter feed --cursor "<next-cursor-from-previous-response>"
twitter feed --full-text
twitter feed --output tweets.json
twitter feed --input tweets.json
twitter feed --json                    # Structured stdout for scripts/agents

# Bookmarks
twitter bookmarks
twitter bookmarks --cursor "<next-cursor-from-previous-response>"
twitter bookmarks --full-text
twitter bookmarks --max 30 --yaml

# Explore News
twitter news --max 20
twitter news --json

# Search
twitter search "Claude Code"
twitter search "AI agent" -t Latest --max 50
twitter search "AI agent" --full-text
twitter search "机器学习" --yaml
twitter search "python" --from elonmusk --lang en --since 2026-01-01
twitter search --from bbc --exclude retweets --has links
twitter search "topic" -o results.json         # Save to file
twitter search "trending" --filter              # Apply ranking filter

# Tweet detail (view tweet + replies)
twitter tweet 1234567890
twitter tweet 1234567890 --cursor "<next-cursor>"
twitter tweet 1234567890 --full-text
twitter tweet https://x.com/user/status/1234567890

# Open tweet by index from last list output
twitter show 2                         # Open tweet #2 from last feed/search
twitter show 2 --full-text             # Full text in reply table
twitter show 2 --json                  # Structured output

# Twitter Article (read & publish)
twitter article 1234567890
twitter article https://x.com/user/article/1234567890 --json
twitter article 1234567890 --markdown
twitter article 1234567890 --output article.md
twitter article-publish post.md --title "My Article"          # Publish X Article
twitter article-publish post.md --title "My Draft" --draft    # Save as draft

# List timeline
twitter list 1539453138322673664
twitter list 1539453138322673664 --cursor "<next-cursor-from-previous-response>"
twitter list 1539453138322673664 --full-text

# User (accepts @handle or numeric user ID)
twitter user elonmusk
twitter user 44196397
twitter user-posts elonmusk --max 20
twitter user-posts elonmusk --full-text
twitter user-posts elonmusk -o tweets.json
twitter likes elonmusk --max 30          # ⚠️ own likes only (private since Jun 2024)
twitter likes elonmusk --full-text
twitter likes elonmusk -o likes.json
twitter followers elonmusk --max 50
twitter following elonmusk --max 50

# Write operations
twitter post "Hello from twitter-cli!"
twitter post "Hello!" --image photo.jpg            # Post with image
twitter post "Gallery" -i a.png -i b.jpg -i c.webp  # Up to 4 images
twitter post "Demo clip" --video clip.mp4          # Post with video (up to 512 MB)
twitter post "reply text" --reply-to 1234567890
twitter reply 1234567890 "Nice!" -i screenshot.png  # Reply with image
twitter quote 1234567890 "Look" -i chart.png        # Quote with image
twitter post "Hello from twitter-cli!" --json
twitter delete 1234567890
twitter like 1234567890
twitter like 1234567890 --yaml
twitter unlike 1234567890
twitter retweet 1234567890
twitter unretweet 1234567890
twitter bookmark 1234567890
twitter unbookmark 1234567890
twitter follow elonmusk --json

# Display, completion & diagnostics
twitter --time relative feed           # relative | absolute | iso
twitter completion zsh                 # bash | zsh | fish
twitter doctor                         # Check deps, config, auth presence, caches
twitter doctor --refresh               # Refresh cached GraphQL query IDs
```

### トレンド（フォーク追加機能）

`twitter news`（Explore > News のパーソナライズされたニュース見出し）とは別物で、こちらは地域別のトレンド一覧そのものを取得します。

```bash
# 日本のトレンド（デフォルト）
twitter trends

# 地名で指定（英語・日本語のエイリアス対応）
twitter trends --location Tokyo --max 10
twitter trends --location 東京 --max 10

# WOEID で直接指定（1 = 全世界）
twitter trends --woeid 1

# 構造化出力
twitter trends --json
twitter trends --yaml
```

- `--woeid <int>`: 取得する地域の WOEID。デフォルトは 23424856（日本）
- `--location <name>`: 地名を WOEID に解決します。`trends/available.json` の地点一覧（7日間キャッシュ）を使い、英語名の大文字小文字を区別しません。「日本」「東京」「大阪」「全世界」などの日本語エイリアスにも対応します。`--woeid` より優先されます
- `-n, --max <int>`: 取得する最大件数（デフォルト 20）

## Python ライブラリとしての利用

```python
from twitter_cli import TwitterClient, get_cookies

cookies = get_cookies()
client = TwitterClient(
    cookies["auth_token"],
    cookies["ct0"],
    cookie_string=cookies.get("cookie_string"),
)
tweets = client.fetch_home_timeline(count=20)
for tweet in tweets:
    print(f"@{tweet.author.screen_name}: {tweet.text[:80]}")
```

## 認証

twitter-cli の認証は次の優先順位で行われます。

1. **フル Cookie 文字列**: `TWITTER_COOKIE_STRING`（`Cookie:` ヘッダ全体。`auth_token` + `ct0` を自動抽出しつつ全セッション Cookie を保持します。リモートサーバー、SigCLI、Windows Chrome >=127 に最適）
2. **環境変数**: `TWITTER_AUTH_TOKEN` + `TWITTER_CT0`
3. **ブラウザ Cookie**（ローカルでは推奨）: Arc、Chrome、Edge、Firefox、Brave、Vivaldi、Zen から自動抽出

ローカルではブラウザ抽出が推奨です。全ての Twitter Cookie（`auth_token` + `ct0` だけでなく）を転送し、リクエストヘッダもローカルの実行環境に揃えるため、最小限の Cookie 認証よりも通常のブラウザトラフィックに近くなります。

**Chrome のマルチプロファイル**: 全ての Chrome プロファイルが自動的にスキャンされます。プロファイルを指定するには:

```bash
TWITTER_CHROME_PROFILE="Profile 2" twitter feed
```

**カスタム Chromium ディレクトリ:** Chromium、Opera、Brave/Chrome のカスタムデータディレクトリ、ポータブルビルド向け:

```bash
TWITTER_CHROMIUM_USER_DATA_DIR="/path/to/User Data" twitter feed
```

**ブラウザの優先順位:** 複数のブラウザがある場合は、`TWITTER_BROWSER` で最初に試すブラウザを指定できます:

```bash
TWITTER_BROWSER=chrome twitter feed    # Supported: arc, chrome, edge, firefox, brave, vivaldi, zen
```

Cookie の読み込み後、CLI は軽量な検証を行います。アカウントアクセスが必要なコマンドは、明確な認証エラー（`401/403`）の場合に早期に失敗します。

**GraphQL とトランザクション関連の高度な環境変数:**
- `TWITTER_QID_<OPERATION>=<queryId>` — 特定の GraphQL queryId を上書きします（例: `TWITTER_QID_HomeTimeline=...`）
- `TWITTER_ALLOW_UNSIGNED=1` — `x-client-transaction-id` が生成できない場合のオプトインなバイパスです（デフォルトは 226 のアンチボットフラグを防ぐため、書き込み（`POST`）と GraphQL 読み取りの両方でフェイルクローズド。REST v1.1 系のエンドポイントは対象外）

- `TWITTER_LOCKOUT_COOLDOWN_SECONDS` — アカウントの一時ロック（エラーコード 326）を検知した際に記録されるロックアウトのクールダウン秒数です（デフォルト 21600 = 6時間）。クールダウン中は API 呼び出しをローカルで拒否し、成功した応答でマーカー（`~/.twitter-cli/lockout.json`）は自動的に消去されます

- `TWITTER_USER_AGENT` — Cookie を発行したブラウザの UA をそのまま指定するペルソナ指定です。指定すると User-Agent、sec-ch-ua（バージョン・プラットフォーム・アーキテクチャ）がそのブラウザに合わせて生成され、TLS 偽装ターゲットも最も近い Chrome バージョンが選ばれます。未指定時はホスト OS と最新ターゲットから生成されます

- `TWITTER_IMPERSONATE` — curl_cffi の偽装ターゲットを明示指定します（例: `chrome136`）。UA のバージョンより優先されます

- `TWITTER_ACCEPT_LANGUAGE` — Accept-Language ヘッダとクライアント言語をそのまま指定します（例: `ja,en-US;q=0.9,en;q=0.8`）

## プロキシサポート

`TWITTER_PROXY` を設定すると、全てのリクエストがプロキシ経由になります。

```bash
# HTTP proxy
export TWITTER_PROXY=http://127.0.0.1:7890

# SOCKS5 proxy
export TWITTER_PROXY=socks5://127.0.0.1:1080
```

プロキシを使うことで、IP ベースのレート制限リスクを下げられる場合があります。

## 設定

作業ディレクトリに `config.yaml` を作るか、`~/.twitter-cli/config.yaml` に置きます（探索順序: 明示パス → `./config.yaml` → `~/.twitter-cli/config.yaml` → 組み込みデフォルト）。

```yaml
fetch:
  count: 50

display:
  time: "relative"      # "relative" | "absolute" | "iso"

filter:
  mode: "topN"          # "topN" | "score" | "all"
  topN: 20
  minScore: 50
  lang: []
  excludeRetweets: false
  weights:
    likes: 1.0
    retweets: 3.0
    replies: 2.0
    bookmarks: 5.0
    views_log: 0.5

rateLimit:
  requestDelay: 2.5     # base delay between requests (randomized ×0.7–1.5)
  maxRetries: 3          # retry count on rate limit (429)
  retryBaseDelay: 5.0    # base delay for exponential backoff
  maxCount: 200          # default pagination cap (explicit --max can exceed up to 10,000)
```

取得まわりの挙動:

- `fetch.count` は、`--max` を省略した読み取りコマンドのデフォルト件数です
- rich テーブルの出力はデフォルトで長いツイート本文を切り捨てます。リスト表示で全文を見るには `--full-text` を使ってください

フィルタの挙動:

- デフォルトの挙動: `--filter` を渡さない限りランキングフィルタはかかりません
- `--filter` を渡した場合: ツイートは `config.filter` を使ってスコア付けとソートが行われます

スコアリング式:

```text
score = likes_w * likes
      + retweets_w * retweets
      + replies_w * replies
      + bookmarks_w * bookmarks
      + views_log_w * log10(max(views, 1))
```

モードの挙動:

- `mode: "topN"` はスコア上位 `topN` 件を保持します
- `mode: "score"` は `score >= minScore` のツイートを保持します
- `mode: "all"` はスコア順にソートした全ツイートを返します

## ベストプラクティス（凍結回避）

- **プロキシを使う** — `TWITTER_PROXY` を設定し、直接の IP 露出を避ける
- **リクエスト量を少なく保つ** — `--max 500` ではなく `--max 20` を使う
- **頻繁に実行しない** — 起動のたびに、検出回避ヘッダ初期化のため x.com へアクセスします
- **ブラウザ Cookie 抽出を使う** — 完全な Cookie フィンガープリントが得られます
- **データセンター IP を避ける** — 住宅用プロキシの方がはるかに安全です

## 出力モード

- 対話的な閲覧にはデフォルトの rich テーブルを使う
- ターミナルのテーブルで長文を読むときは `--full-text` を使う
- スクリプトやエージェントのパイプラインには `--yaml` か `--json` を使う
- 完全さよりもトークン効率が重要な場合は `-c` / `--compact` を使う

## トラブルシューティング

- `No Twitter cookies found`
  - 対応ブラウザ（Arc/Chrome/Edge/Firefox/Brave/Vivaldi/Zen）で `x.com` にログインしていることを確認するか、`TWITTER_CHROMIUM_USER_DATA_DIR` でカスタムディレクトリを指定してください。
  - あるいは `TWITTER_COOKIE_STRING`（ヘッドレス環境や Windows Chrome >=127 では推奨）か、`TWITTER_AUTH_TOKEN` + `TWITTER_CT0` を手動で設定してください。
  - `-v` を付けて実行するか `twitter doctor` を実行すると診断情報が見られます。

- `Cookie expired or invalid (HTTP 401/403)`
  - `x.com` に再ログインしてから再試行してください。

- `Unable to get key for cookie decryption`（macOS のキーチェーン）
  - **SSH セッション**: キーチェーンは SSH 経由ではデフォルトでロックされています。次を実行してください:
    ```bash
    security unlock-keychain ~/Library/Keychains/login.keychain-db
    ```
  - **ローカルターミナル**: **キーチェーンアクセス** を開く → **"\<Browser\> Safe Storage"** を検索 → **アクセス制御** → ターミナルアプリを追加 → **変更を保存**。
  - あるいは、キーチェーンの許可ポップアップが出たら **"常に許可"** をクリックしてください。

- `Twitter API error 404`
  - 本家の GraphQL query ID がローテーションした場合に起こることがあります。
  - コマンドを再試行してください。クライアントはライブな queryId フォールバックを試みます。

- `Invalid tweet JSON file`
  - `twitter feed --json > tweets.json` で入力ファイルを再生成してください。

- **Windows: パイプやサブプロセスで出力が取得できない**（AI エージェント連携）
  - これは **ConPTY** の問題であり、twitter-cli のバグではありません。Windows Terminal の ConPTY 疑似ターミナルが、ネットワーク遅延のあるコマンドのパイプ出力を横取りすることがあります。
  - **対処法**: ターミナルシェルに **Git Bash** を使い、ターミナル設定で `"windowsEnableConpty": false` を設定してください。
  - ConPTY を無効化した状態で PowerShell を使うと、絵文字の出力で `UnicodeEncodeError: 'gbk'` が出ることがあります。Git Bash は UTF-8 をネイティブに扱えます。
  - 標準の `subprocess.run(capture_output=True)` やファイルリダイレクト（`> file 2>&1`）は ConPTY の影響を受けず正しく動作します。

よく使われる構造化エラーコードには `not_authenticated`、`not_found`、`invalid_input`、`rate_limited`、`network_error`、`query_id_error`、`media_upload_error`、`api_error` があります。

## 開発

```bash
# Install dev dependencies
uv sync --extra dev

# Lint + tests
uv run ruff check .
uv run pytest -q
```

現在の CI は Python 3.10、3.11、3.12、3.13 でプロジェクトを検証しています。

## プロジェクト構成

```text
twitter_cli/
├── __init__.py      # Public Python library exports
├── article.py       # Markdown -> Draft.js content_state builder for X Articles
├── auth.py          # Browser cookie extraction & env auth
├── cache.py         # Owner-only local cache helpers
├── cli.py           # Click CLI commands
├── client.py        # HTTP/GraphQL/media client & ClientTransaction bootstrap
├── config.py        # YAML configuration loader
├── constants.py
├── exceptions.py
├── filter.py
├── formatter.py
├── graphql.py       # GraphQL query IDs, disk cache, live JS bundle scanning
├── models.py
├── output.py
├── parser.py        # Tweet, User, Media, Article Draft.js parsing
├── search.py        # Advanced search query builder
├── serialization.py
├── text.py          # twitter-text v3 weighted character length
└── timeutil.py
```

## AI エージェントスキルとして使う

twitter-cli には [`SKILL.md`](./SKILL.md) が同梱されており、AI エージェントがよくある X/Twitter のワークフローを実行できます。

### [Skills CLI](https://github.com/vercel-labs/skills)（推奨）

```bash
npx skills add jackwener/twitter-cli
```

| フラグ | 説明 |
| --- | --- |
| `-g` | グローバルにインストール（ユーザーレベル、全プロジェクトで共有） |
| `-a claude-code` | 特定のエージェントを対象にする |
| `-y` | 非対話モード |

### 手動インストール

```bash
mkdir -p .agents/skills
git clone git@github.com:jackwener/twitter-cli.git .agents/skills/twitter-cli
```

### ~~OpenClaw / ClawHub~~（廃止）

> ⚠️ ClawHub でのインストール方法は廃止され、サポートされていません。上記の Skills CLI か手動インストールを使ってください。
