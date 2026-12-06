# Codex ホストアダプタ

## 1. 規範の読ませ方

仕様リポジトリを作業ディレクトリにして新しい Codex セッションを開く。
ルートの `AGENTS.md`、この `HOST.md`、`spec-extraction/AGENTS.md`、
`spec-extraction/pipeline-procedure.md` を明示的に読む。仕様を消費するときは
`specs/AGENTS.md` を読む。入れ子の規範の自動読込には依存しない。

## 2. ツール名対応表

| 役割 | Codex での操作 |
|---|---|
| ファイルを読む | シェルの `cat` / `sed` |
| ファイルを検索する | シェルの `rg` / `rg --files`。原典の絶対パスを指定 |
| シェルを実行する | 利用中の Codex が公開するシェルツール（この環境では `exec_command`） |
| ファイルを編集する | `apply_patch` |
| 独立した検証を起動する | §5 の `codex-verify.py`。ホストのサブエージェント機能は未実測 |

密度の検証時は `.agents/skills/density-verify/SKILL.md`、敵対的監査時は
`.agents/skills/spec-adversarial-audit/SKILL.md` を開いて従う。
配置後のスキルの自動発火は未実測のため、明示的に読む縮退経路を使う。

## 3. このホスト固有の禁止・制約

- `read-only` は書き込みの制限であり、原典以外の読み取りを制限した証拠にしない。
- 会話の fork / resume は独立検証に使わない。新しいセッションを使う。
- 検証官の「隔離できた」という自己申告や CLI の終了コードだけで `verified` にしない。
- ゲート、purpose、密度、HOLD 条件は共通規範に従う。ホスト対応のために緩和しない。

## 4. 既知の制約

Python 3 と Codex CLI が必要。モデル・認証は利用者の Codex 設定を使う。
ユーザー／プロジェクトの設定・規範・MCP・スキルは検証官にも入りうる。
ネットワーク・認証が使えない環境では実モデルの検証は実行できない。
CLI のオプション確認、配置テスト、実モデルによる完走は別々に記録する。

## 5. 検証官の隔離

**原典配下だけへの読み取りを機械で強制する手段は無い（未確立）。**

`codex-verify.py` は解析対象を作業ディレクトリにして、新しい
`codex exec --ephemeral --sandbox read-only` セッションを起動する。
指示には対象の主張・原典パス・出力形式だけを入れ、作成者の会話や分析物を加えない。
仕様リポジトリの場所は指示に含めない。これは **prompt-isolated の縮退経路**であり、
原典以外を読めないことは保証しない。

```bash
python3 spec-extraction/03-audit/codex-verify.py \
  --source /absolute/path/to/source \
  --prompt /absolute/path/to/block-prompt.txt \
  --output /absolute/path/to/spec-extraction/03-audit/verify-run-001
```

`--output` は未使用のパスを指定する。`events.jsonl`、`stderr.log`、`answer.txt`、
`run.json` を保存する。原典のファイル内容・シンボリックリンク・追加／削除を前後比較する
（`.git` ディレクトリのみ除く）。変更、CLI 異常終了、空の応答は失敗として扱う。
終了コード 0 は「変更を検出せず応答を取得した」の意味で、仕様が正しいことの合格ではない。

**隔離の確かめ方:** 現状は機械で確かめる手段がない。ログは実行記録であって隔離の証明ではない。
`run.json` は `isolation=prompt-isolated` と `verification=unverified` を固定する。
スクリプトは密度台帳やゲート結果を更新しない。

**縮退:** density-verify の GP-16 ルール8に従う。台帳の `verifier` は `prompt-isolated` とし、
実行記録への参照は `notes` に残して隔離の未確立を明記する。結果を別コンテキストで再検証し、
必要な人間サインオフを受けるまでは機械的に隔離された検証として扱わない。
原典を実際に読んだかはイベントと根拠を照合し、読めていない項目を未検証として残す。

**件数の検算官・仕様を読むレンズ反証者:** 役割に必要な資料を明示して別コンテキストで起動する。
仕様を読む役割は原典だけを読む検証官とは区別し、検証範囲を記録する。
