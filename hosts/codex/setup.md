# Codex で開始する

1. `codex --version` と `codex exec --help` で CLI と利用可能なオプションを確認する。
2. `init.sh <source> <spec-name> rebuild --host codex` で作った仕様リポジトリを、
   新しい Codex セッションで開く。初期化を行ったツール本体のセッションでは解析を始めない。
3. ルートの `HOST.md` と `spec-extraction/AGENTS.md` を読み、未記入の対象情報を埋めて
   Phase 0 を開始するよう指示する。サンプル固有のパスや件数はルートの規範に書かない。
4. 独立検証前に `HOST.md` §5 を読む。現状は prompt-isolated の縮退経路。
   機械的な読み取り隔離・全数検証・完走が済んだとは扱わない。

原典の実行環境や再構築アプリは仕様リポジトリとは別に用意する。
依存パッケージをインストールするときは、対象タグだけでなく依存の版も固定する。
Flaskr の `setup.cfg` にある `version=1.0.0` はサンプル自身の版で、
Flask リポジトリの取得タグとは別である。
