# Codex 実測記録

対応レベル: **placed-unverified**。実モデルによる仕様生成 Phase 0〜4 の完走は未実施。

| 項目 | 結果 | 回数・環境 |
|---|---|---|
| CLI バージョン | `codex-cli 0.174.0` | 1 回、2026-12-05、macOS |
| 非対話 CLI オプション | `exec --help` に `--ephemeral`、`--sandbox read-only`、`--json`、`--output-last-message`、`--cd` が存在 | 1 回、同環境。存在確認のみ |
| 初期化・再適用・起動ラッパーの異常系 | `python3 hosts/codex/test_adapter.py` の 11 テスト通過 | 1 回、2026-12-05、同環境。CLI はスタブ使用。4 種の原典変更と読取不能の拒否を含む |
| 公式フレームワークの回帰テスト | `bash selftest.sh`: PASS 2614 / FAIL 0、終了コード 0 | 2 回、同日・同環境。初回は README のホスト一覧とサンプル識別子登録の 2 件で失敗。文書・公開サンプルの登録を修正後、全件通過 |
| 実モデルの起動・原典読取 | 未実測 | 0 回 |
| スキル自動発火・規範自動読込 | 未実測 | 0 回。明示的に読む経路を使用 |
| 原典以外の読取拒否・設定由来のコンテキスト隔離 | 未確立 | 0 回。`read-only` では証明できない |
| Flaskr の仕様抽出・独立監査・再構築 | 未実施 | 0 回 |

## 参照

- https://developers.openai.com/codex/noninteractive/
- https://developers.openai.com/codex/skills/

ドキュメントの機能説明、ローカル CLI のオプション確認、実モデルでの実測は区別する。
