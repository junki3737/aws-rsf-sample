#!/usr/bin/env python3
"""Run a fresh, prompt-isolated verifier; never certify isolation or update ledgers."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys


def within(path, parent):
    return path == parent or parent in path.parents


def fingerprint(root):
    def unreadable(error):
        raise error

    records = []
    for directory, dirs, files in os.walk(root, followlinks=False, onerror=unreadable):
        base = Path(directory)
        dirs[:] = sorted(d for d in dirs if d != '.git')
        for name in sorted(dirs + files):
            path = base / name
            relative = str(path.relative_to(root))
            if path.is_symlink():
                records.append((relative, 'link', os.readlink(path)))
            elif path.is_file():
                records.append((relative, 'file', hashlib.sha256(path.read_bytes()).hexdigest()))
            elif path.is_dir():
                records.append((relative, 'directory', ''))
    return hashlib.sha256(json.dumps(records, ensure_ascii=True).encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True, type=Path)
    parser.add_argument('--prompt', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    source, prompt_file, output = (p.resolve() for p in (args.source, args.prompt, args.output))
    if not source.is_dir() or source == Path(source.anchor):
        parser.error('source must be an existing directory other than filesystem root')
    if within(output, source) or within(source, output):
        parser.error('source and output must be separate, non-nested directories')
    if not prompt_file.is_file():
        parser.error('prompt must be a file')
    prompt = prompt_file.read_text(encoding='utf-8')
    if not prompt.strip():
        parser.error('prompt must not be empty')
    output.mkdir(parents=True, exist_ok=False)
    command = [os.environ.get('CODEX_BIN', 'codex'), 'exec', '--ephemeral',
               '--sandbox', 'read-only', '--cd', str(source), '--skip-git-repo-check',
               '--json', '--output-last-message', str(output / 'answer.txt'), '-']
    instruction = ('原典に対する独立した検証を行う。原典配下だけを読み、生成側の分析物や仕様を探しに行かない。'
                   '引用した原典を実際に読み、根拠がない場合は未検証とする。これは prompt-isolated の実行で、'
                   '読み取り隔離を保証しない。以下の依頼だけを検証する。\n\n' + prompt)
    before = fingerprint(source)
    record = {'isolation': 'prompt-isolated', 'verification': 'unverified',
              'command': command, 'prompt_sha256': hashlib.sha256(prompt.encode()).hexdigest(),
              'source_before': before, 'status': 'running'}
    record_path = output / 'run.json'
    record_path.write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
    with (output / 'events.jsonl').open('w') as events, (output / 'stderr.log').open('w') as errors:
        try:
            result = subprocess.run(command, cwd=source, input=instruction, text=True,
                                    stdout=events, stderr=errors, check=False)
            record['cli_returncode'] = result.returncode
        except OSError as error:
            record['error'] = str(error)
            record['cli_returncode'] = None
    after = fingerprint(source)
    record['source_after'] = after
    answer = output / 'answer.txt'
    if before != after:
        code, status = 4, 'source-changed'
    elif record['cli_returncode'] != 0:
        code, status = 5, 'cli-failed'
    elif not answer.is_file() or not answer.read_text(encoding='utf-8').strip():
        code, status = 6, 'empty-answer'
    else:
        code, status = 0, 'response-received'
    record.update(status=status, returncode=code)
    record_path.write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'status': status, 'record': str(record_path),
                      'isolation': 'prompt-isolated', 'verification': 'unverified'}))
    return code


if __name__ == '__main__':
    sys.exit(main())
