#!/usr/bin/env python3
"""Offline integration tests. No model calls or user configuration changes."""
import json
import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

HOST = Path(__file__).resolve().parent
FRAMEWORK = HOST.parent.parent


class AdapterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='rsf codex ')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.source = self.root / 'source with spaces'
        self.source.mkdir()
        (self.source / 'app.py').write_text('print("source")\n')
        self.prompt = self.root / 'prompt.txt'
        self.prompt.write_text('Inspect app.py:1 and report what it does.\n')
        self.output = self.root / 'run'
        self.env = dict(os.environ, GIT_AUTHOR_NAME='RSF Test', GIT_AUTHOR_EMAIL='test@example.invalid',
                        GIT_COMMITTER_NAME='RSF Test', GIT_COMMITTER_EMAIL='test@example.invalid',
                        PYTHONDONTWRITEBYTECODE='1')
        self.stub = self.root / 'codex-stub'
        self.stub.write_text('#!' + sys.executable + r'''
import json, os, pathlib, sys
args = sys.argv[1:]
assert args[0] == 'exec'
assert '--ephemeral' in args and '--json' in args and args[-1] == '-'
assert args[args.index('--sandbox') + 1] == 'read-only'
assert args[args.index('--cd') + 1] == str(pathlib.Path.cwd())
assert 'resume' not in args and 'fork' not in args
assert '--dangerously-bypass-approvals-and-sandbox' not in args
assert 'Inspect app.py:1' in sys.stdin.read()
mode = os.environ.get('STUB_MODE', 'ok')
if mode == 'fail': sys.exit(42)
if mode == 'change': pathlib.Path('app.py').write_text('changed')
if mode == 'delete': pathlib.Path('app.py').unlink()
if mode == 'add': pathlib.Path('extra.txt').write_text('added')
if mode == 'symlink': pathlib.Path('link').symlink_to('app.py')
if mode == 'git':
    pathlib.Path('.git').mkdir()
    pathlib.Path('.git/index').write_text('git metadata')
if mode != 'empty':
    pathlib.Path(args[args.index('--output-last-message') + 1]).write_text('A verifier response.\n')
print(json.dumps({'type': 'thread.started', 'thread_id': 'stub-only'}))
''')
        self.stub.chmod(0o755)
        self.env['CODEX_BIN'] = str(self.stub)

    def verify(self, mode='ok', output=None):
        return subprocess.run([sys.executable, str(HOST / 'codex-verify.py'),
                               '--source', str(self.source), '--prompt', str(self.prompt),
                               '--output', str(output or self.output)],
                              env=dict(self.env, STUB_MODE=mode), capture_output=True, text=True)

    def record(self):
        return json.loads((self.output / 'run.json').read_text())

    def test_response_stays_unverified(self):
        result = self.verify()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.record()['verification'], 'unverified')
        self.assertEqual(self.record()['isolation'], 'prompt-isolated')
        self.assertEqual(self.record()['status'], 'response-received')
        self.assertTrue((self.output / 'events.jsonl').is_file())

    def test_unreadable_tree_is_not_silently_skipped(self):
        spec = importlib.util.spec_from_file_location('codex_verify', HOST / 'codex-verify.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        def denied_walk(root, *, followlinks, onerror):
            onerror(PermissionError('unreadable source subtree'))
            return iter(())

        with patch.object(module.os, 'walk', denied_walk):
            with self.assertRaises(PermissionError):
                module.fingerprint(self.source)

    def test_cli_failure_is_not_success(self):
        self.assertEqual(self.verify('fail').returncode, 5)
        self.assertEqual(self.record()['cli_returncode'], 42)

    def test_missing_cli_is_recorded(self):
        self.env['CODEX_BIN'] = str(self.root / 'missing-codex')
        self.assertEqual(self.verify().returncode, 5)
        self.assertEqual(self.record()['status'], 'cli-failed')

    def test_empty_answer_is_not_success(self):
        self.assertEqual(self.verify('empty').returncode, 6)

    def test_detects_source_changes(self):
        for mode in ('change', 'delete', 'add', 'symlink'):
            with self.subTest(mode=mode):
                result = self.verify(mode, self.root / mode)
                self.assertEqual(result.returncode, 4, result.stderr)
                # Restore the test fixture before checking another mutation.
                (self.source / 'app.py').write_text('print("source")\n')
                for name in ('extra.txt', 'link'):
                    (self.source / name).unlink(missing_ok=True)

    def test_git_metadata_is_ignored(self):
        self.assertEqual(self.verify('git').returncode, 0)

    def test_output_cannot_be_inside_source(self):
        result = self.verify(output=self.source / 'run')
        self.assertEqual(result.returncode, 2)
        self.assertFalse((self.source / 'run').exists())

    def test_output_cannot_overwrite_prior_run(self):
        self.assertEqual(self.verify().returncode, 0)
        before = (self.output / 'run.json').read_bytes()
        self.assertNotEqual(self.verify().returncode, 0)
        self.assertEqual((self.output / 'run.json').read_bytes(), before)

    def test_empty_prompt_is_rejected(self):
        self.prompt.write_text(' \n')
        self.assertEqual(self.verify().returncode, 2)
        self.assertFalse(self.output.exists())

    def test_init_and_reapply_preserve_artifacts(self):
        before = (self.source / 'app.py').read_bytes()
        result = subprocess.run(['bash', str(FRAMEWORK / 'init.sh'), str(self.source),
                                 'codex-smoke', 'rebuild', '--host', 'codex'],
                                env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        spec = self.source.with_name(self.source.name + '-spec')
        expected = ['HOST.md', 'HOST-SETUP.md', 'AGENTS.md',
                    '.agents/skills/density-verify/SKILL.md',
                    '.agents/skills/spec-adversarial-audit/SKILL.md',
                    'spec-extraction/03-audit/codex-verify.py']
        tracked = subprocess.check_output(['git', '-C', str(spec), 'ls-files'], text=True).splitlines()
        for name in expected:
            self.assertIn(name, tracked)
        self.assertFalse((spec / '.claude').exists())
        original = {str(p.relative_to(spec)): p.read_bytes()
                    for folder in ('specs', 'spec-extraction/00-ingestion')
                    for p in (spec / folder).rglob('*') if p.is_file()}
        result = subprocess.run(['bash', str(FRAMEWORK / 'apply-host.sh'), str(spec), 'codex'],
                                env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for name, content in original.items():
            self.assertEqual((spec / name).read_bytes(), content)
        self.assertEqual((self.source / 'app.py').read_bytes(), before)


if __name__ == '__main__':
    unittest.main(verbosity=2)
