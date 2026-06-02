# DOOH テスト用 MP4 生成ツール

静止画（JPG / PNG）に経過時間オーバーレイを付けた MP4 を生成する DOOH テスト用ツールです。

**サービス URL:** https://dooh-mp4-generator.pier1.co.jp/

## 概要

DOOH（Digital Out-of-Home）広告の表示テスト用に、静止画から MP4 動画を生成します。生成された MP4 には左上に経過時間（秒）がオーバーレイ表示されるため、プレイヤーの再生精度や同期タイミングの確認に利用できます。

### 特徴

- JPG / PNG → MP4 変換（H.264 / yuv420p）
- 左上に経過時間オーバーレイ表示（例: `1.23s`）
- 動画の長さ・フレームレート・品質（CRF）を指定可能
- Web UI（Gradio）とコマンドラインの両方で利用可能
- Google Cloud Run にデプロイ済み（東京リージョン）

## Web UI での使い方

https://dooh-mp4-generator.pier1.co.jp/ にアクセスし、以下を設定して変換ボタンを押すだけです。

| パラメータ | デフォルト | 範囲 | 説明 |
|---|---|---|---|
| 画像 | — | JPG / PNG | アップロードする静止画 |
| 長さ（秒） | 3 | 1〜60 | 生成する動画の再生時間 |
| フレームレート（FPS） | 30 | 24〜60 | 動画のフレームレート |
| 品質（CRF） | 23 | 0〜51 | 低いほど高品質・大容量 |

## コマンドラインでの使い方

### 前提条件

- Python 3.11+
- ffmpeg

```bash
# macOS
brew install ffmpeg

# Ubuntu / Debian
sudo apt install ffmpeg
```

### セットアップ

```bash
git clone <repo-url>
cd dooh-mp4-generator
pip install -r requirements.txt
```

### 実行

```bash
# 基本的な使い方（デフォルト: 3秒 / 30fps / CRF 23）
python image_to_mp4.py input.jpg output.mp4

# オプション指定
python image_to_mp4.py input.png output.mp4 --duration 10 --fps 60 --crf 18
```

#### オプション一覧

| オプション | デフォルト | 説明 |
|---|---|---|
| `--duration` | 3.0 | 動画の長さ（秒） |
| `--fps` | 30 | フレームレート |
| `--crf` | 23 | 品質（0〜51、低いほど高品質） |

### Web UI をローカルで起動

```bash
python app.py
# → http://localhost:7860 でアクセス可能
```

## デプロイ

`main` ブランチへのプッシュで GitHub Actions が自動的に Google Cloud Run へデプロイします。

```
main ブランチへ push
  └─ GitHub Actions (deploy.yml)
       ├─ Docker イメージをビルド
       ├─ Artifact Registry へプッシュ
       │    asia-northeast1-docker.pkg.dev/<PROJECT_ID>/dooh-mp4-generator/app
       └─ Cloud Run へデプロイ (asia-northeast1)
            └─ https://dooh-mp4-generator.pier1.co.jp/
```

### 必要な GitHub Secrets

| Secret | 説明 |
|---|---|
| `GCP_PROJECT_ID` | Google Cloud プロジェクト ID |
| `GCP_SA_KEY` | サービスアカウントキー（JSON） |

### Cloud Run の設定

| 項目 | 値 |
|---|---|
| リージョン | `asia-northeast1`（東京） |
| メモリ | 1 GiB |
| タイムアウト | 120 秒 |
| 認証 | 不要（公開アクセス） |

## 技術スタック

| コンポーネント | 詳細 |
|---|---|
| Web UI | [Gradio](https://www.gradio.app/) 4.x |
| 動画変換 | ffmpeg（libx264 / H.264） |
| コンテナ | Python 3.11-slim + ffmpeg |
| ホスティング | Google Cloud Run |
| CI/CD | GitHub Actions |
| コンテナレジストリ | Google Artifact Registry |

## ライセンス

[LICENSE](LICENSE) を参照してください。
