import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / 'AGENTS.md').write_text('Shared instructions')

    def run_cli(self, *args):
        return subprocess.run([sys.executable, '-m', 'contextkit', *args],
                              cwd=REPO, capture_output=True, text=True)

    def contract(self, **updates):
        case = {'name': 'shared', 'agent': 'claude', 'cwd': '.',
                'require': ['AGENTS.md']}
        case.update(updates)
        doc = {'version': 1, 'cases': [case]}
        (self.root / 'contextkit.json').write_text(json.dumps(doc))
        return str(self.root / 'contextkit.json')

    def test_explain_json(self):
        run = self.run_cli('explain', '--root', str(self.root), '--agent', 'codex', '--json')
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(json.loads(run.stdout)['files'][0]['path'], 'AGENTS.md')

    def test_contract_pass_then_suppression_fails(self):
        manifest = self.contract()
        run = self.run_cli('check', manifest, '--json')
        self.assertEqual(run.returncode, 0, run.stderr)
        (self.root / 'CLAUDE.local.md').write_text('Personal notes')
        run = self.run_cli('check', manifest, '--json')
        self.assertEqual(run.returncode, 1, run.stderr)
        report = json.loads(run.stdout)
        self.assertEqual(report['cases'][0]['missing'], ['AGENTS.md'])
        self.assertIn('suppressed', report['cases'][0]['resolution']['excluded'][0]['reason'])

    def test_forbidden_file(self):
        run = self.run_cli('check', self.contract(require=[], forbid=['AGENTS.md']))
        self.assertEqual(run.returncode, 1)

    def test_unknown_key_rejected(self):
        run = self.run_cli('check', self.contract(requrie=['AGENTS.md']), '--json')
        self.assertEqual(run.returncode, 2)
        self.assertIn('error', json.loads(run.stdout))

    def test_empty_contract_rejected(self):
        manifest = self.contract()
        Path(manifest).write_text('{"version":1,"cases":[]}')
        self.assertEqual(self.run_cli('check', manifest).returncode, 2)

    def test_incomplete_analysis_never_passes(self):
        (self.root / 'CLAUDE.md').write_text('@missing.md')
        run = self.run_cli('check', self.contract(), '--json')
        self.assertEqual(run.returncode, 2)
        self.assertEqual(json.loads(run.stdout)['cases'][0]['status'], 'error')

    def test_malformed_json(self):
        manifest = self.contract()
        Path(manifest).write_text('{')
        run = self.run_cli('check', manifest, '--json')
        self.assertEqual(run.returncode, 2)
        self.assertNotIn('Traceback', run.stderr)

    def test_no_files_modified(self):
        manifest = self.contract()
        before = {p.name: p.read_bytes() for p in self.root.iterdir()}
        self.run_cli('check', manifest)
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.root.iterdir()})

    def test_invalid_types(self):
        for changes in ({'require': 'AGENTS.md'}, {'cwd': 1}, {'max_bytes': True},
                        {'agent': 'unknown'}, {'require': ['../AGENTS.md']},
                        {'require': [], 'forbid': []}):
            with self.subTest(changes=changes):
                self.assertEqual(self.run_cli('check', self.contract(**changes)).returncode, 2)

    def test_explain_rejects_options_for_other_agent(self):
        for agent, option, value in [('codex', '--mode', 'both'),
                                     ('claude', '--max-bytes', '10')]:
            with self.subTest(agent=agent):
                run = self.run_cli('explain', '--root', str(self.root),
                                   '--agent', agent, option, value, '--json')
                self.assertEqual(run.returncode, 2)
                self.assertIn('error', json.loads(run.stdout))
