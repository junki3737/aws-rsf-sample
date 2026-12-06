# Codex で RSF を使う

このアダプタは開発中。対応範囲と実測の正本は [MEASURED.md](MEASURED.md)、
実行時の制約は [entry.md](entry.md)（生成先では `HOST.md`）。

## 初期化

```bash
bash sample-reverse-spec-flow/init.sh ./source sample rebuild --host codex
```

`source-spec/` が独立した Git リポジトリとしてできる。
生成された `HOST-SETUP.md` を読み、新しいセッションをそのディレクトリで開始する。

## Flaskr の試行

Flask リポジトリのタグ `2.2.2`、コミット
`a1c478bc93d3dc018a6e7a1ba3cf5409553c9df3` の `examples/tutorial/` を対象にする。
Flaskr 自身のパッケージ版 `1.0.0` と、取得した Flask リポジトリのタグは別の値である。

```bash
bash sample-reverse-spec-flow/init.sh ./flask flaskr rebuild --host codex
```

参照する原典リポジトリは `flask/`、**仕様化する範囲は `examples/tutorial/` のみ**。
原典のルートを指定することで、仕様リポジトリ `flask-spec/` を原典の外に作る。
チュートリアルのパスを直接 init に渡すと、その隣の `tutorial-spec/` が
Flask リポジトリの中に作られるため、この例では採用しない。

初期化後、`flask-spec/` を開いた新しい Codex セッションに渡す指示:

```text
AGENTS.md、HOST.md、spec-extraction/AGENTS.md と
spec-extraction/pipeline-procedure.md を読み、未記入の対象情報を埋めて Phase 0 を開始してください。
目的は rebuild。原典は隣の flask/（参照専用）、対象コミットは
a1c478bc93d3dc018a6e7a1ba3cf5409553c9df3（タグ 2.2.2）です。
仕様化の範囲は examples/tutorial/ 全体です。アプリ、テンプレート、静的ファイル、
SQL、設定、既存テストを含めます。Flask 本体や他の examples は範囲外と記録してください。
再構築先は TypeScript を候補としますが、本質仕様は移行先の技術に依存させないでください。
Phase 0 の記録と参考情報インベントリを用意し、公式の HOLD-8 に従ってレビュー材料を提示してください。
検証の機械的隔離は未確立です。HOST.md の縮退手順を守り、未検証を合格扱いしないでください。
```

以後は範囲の確定、コードグラフ、分析、仕様化、独立監査の順で進める。
再構築はその後の別作業で、仕様と受け入れ条件を主入力とする。
本アダプタの配置テスト通過を、Flaskr の仕様抽出・再構築完了とは扱わない。

## テスト

```bash
python3 sample-reverse-spec-flow/hosts/codex/test_adapter.py
bash sample-reverse-spec-flow/selftest.sh
```

前者はスタブ CLI を使うオフライン統合テスト。実モデルの起動や隔離を実証するテストではない。
後者は既存ホストも含む公式フレームワークの回帰テスト。
