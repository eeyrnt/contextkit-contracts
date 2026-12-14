import tempfile
import unittest
from pathlib import Path
from contextkit.resolver import resolve, ResolutionError


class ResolverTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / 'app').mkdir()

    def put(self, name, text='rules'):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')

    def paths(self, agent='codex', cwd='.', **kw):
        return [x['path'] for x in resolve(self.root, cwd, agent, **kw)['files']]

    def test_codex_root_to_cwd_only(self):
        self.put('AGENTS.md')
        self.put('app/AGENTS.md')
        self.assertEqual(self.paths(cwd='app'), ['AGENTS.md', 'app/AGENTS.md'])
        self.assertEqual(self.paths(), ['AGENTS.md'])

    def test_override_replaces_same_directory_only(self):
        self.put('AGENTS.md')
        self.put('app/AGENTS.md')
        self.put('app/AGENTS.override.md')
        self.assertEqual(self.paths(cwd='app'), ['AGENTS.md', 'app/AGENTS.override.md'])

    def test_empty_override_shadows_regular_file(self):
        self.put('AGENTS.override.md', ' \n')
        self.put('AGENTS.md')
        self.assertEqual(self.paths(), [])
        result = resolve(self.root, '.', 'codex')
        self.assertEqual({x['path'] for x in result['excluded']},
                         {'AGENTS.override.md', 'AGENTS.md'})

    def test_claude_agents_fallback(self):
        self.put('AGENTS.md')
        self.put('.claude/AGENTS.md')
        self.assertEqual(self.paths('claude'), ['AGENTS.md', '.claude/AGENTS.md'])

    def test_local_file_suppresses_shared_chain(self):
        self.put('AGENTS.md')
        self.put('app/CLAUDE.local.md')
        result = resolve(self.root, 'app', 'claude')
        self.assertEqual([f['path'] for f in result['files']], ['app/CLAUDE.local.md'])
        self.assertIn('suppressed', result['excluded'][0]['reason'])

    def test_both_mode_keeps_shared(self):
        self.put('AGENTS.md')
        self.put('CLAUDE.md')
        self.assertEqual(self.paths('claude', mode='both'), ['CLAUDE.md', 'AGENTS.md'])

    def test_legacy_mode_excludes_agents(self):
        self.put('AGENTS.md')
        self.assertEqual(self.paths('claude', mode='claude-only'), [])

    def test_imports_relative_to_importer_and_deduplicated(self):
        self.put('CLAUDE.md', '@docs/shared.md\n@docs/shared.md')
        self.put('docs/shared.md', '@../AGENTS.md')
        self.put('AGENTS.md')
        self.assertEqual(self.paths('claude', mode='both'), ['CLAUDE.md', 'docs/shared.md', 'AGENTS.md'])

    def test_codex_does_not_expand_imports(self):
        self.put('AGENTS.md', '@missing.md')
        self.assertEqual(self.paths(), ['AGENTS.md'])

    def test_cycle_is_error(self):
        self.put('CLAUDE.md', '@a.md')
        self.put('a.md', '@CLAUDE.md')
        with self.assertRaises(ResolutionError):
            self.paths('claude')

    def test_missing_import_is_error(self):
        self.put('CLAUDE.md', '@missing.md')
        with self.assertRaises(ResolutionError):
            self.paths('claude')

    def test_external_import_is_rejected(self):
        self.put('CLAUDE.md', '@../outside.md')
        with self.assertRaises(ResolutionError):
            self.paths('claude')

    def test_symlink_escape_is_rejected(self):
        (self.root / 'AGENTS.md').symlink_to('/etc/hosts')
        with self.assertRaises(ResolutionError):
            self.paths()

    def test_budget_overflow_is_unknown_not_success(self):
        self.put('AGENTS.md', 'é' * 10)
        with self.assertRaises(ResolutionError):
            self.paths(max_bytes=10)

    def test_invalid_working_directory(self):
        for path in ('../', 'missing'):
            with self.subTest(path=path), self.assertRaises(ResolutionError):
                self.paths(cwd=path)

    def test_inline_import_not_silently_ignored(self):
        self.put('CLAUDE.md', 'See @instructions.md')
        with self.assertRaises(ResolutionError):
            self.paths('claude')

    def test_code_examples_do_not_import(self):
        self.put('CLAUDE.md', '```md\n@missing.md\n```\n`@missing.md`')
        self.assertEqual(self.paths('claude'), ['CLAUDE.md'])

    def test_rules_report_unsupported(self):
        self.put('.claude/rules/test.md')
        with self.assertRaises(ResolutionError):
            self.paths('claude')

    def test_later_import_removes_earlier_suppression(self):
        self.put('AGENTS.md')
        self.put('app/CLAUDE.md', '@../AGENTS.md')
        report = resolve(self.root, 'app', 'claude')
        self.assertEqual(report['excluded'], [])

    def test_depth_limit(self):
        self.put('CLAUDE.md', '@1.md')
        for index in range(1, 6):
            self.put(f'{index}.md', f'@{index+1}.md' if index < 5 else 'end')
        with self.assertRaises(ResolutionError):
            self.paths('claude')

    def test_comments_do_not_import(self):
        self.put('CLAUDE.md', '<!-- @missing.md -->\nhello')
        self.assertEqual(self.paths('claude'), ['CLAUDE.md'])

    def test_directory_is_not_instruction_file(self):
        (self.root / 'AGENTS.md').mkdir()
        with self.assertRaises(ResolutionError):
            self.paths()

    def test_import_file_count_is_bounded(self):
        self.put('CLAUDE.md', '\n'.join(f'@part{i}.md' for i in range(256)))
        for i in range(256):
            self.put(f'part{i}.md')
        with self.assertRaisesRegex(ResolutionError, '256 files'):
            self.paths('claude')

    def test_total_import_bytes_are_bounded(self):
        self.put('CLAUDE.md', '\n'.join(f'@part{i}.md' for i in range(9)))
        for i in range(9):
            self.put(f'part{i}.md', ('x' * 1023 + '\n') * 1024)
        with self.assertRaisesRegex(ResolutionError, '8 MiB'):
            self.paths('claude')

    def test_pathological_markdown_line_rejected(self):
        self.put('CLAUDE.md', '`' * 5000)
        with self.assertRaises(ResolutionError):
            self.paths('claude')

    def test_unclosed_comment_rejected(self):
        self.put('CLAUDE.md', '<!--' * 1000)
        with self.assertRaises(ResolutionError):
            self.paths('claude')
