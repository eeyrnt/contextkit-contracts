"""Harness checks use synthetic prompt output, not a real Codex process."""
import unittest
from scripts.codex_conformance import compare, prompt_text


class ConformanceHarnessTests(unittest.TestCase):
    def test_extracts_values_not_json_keys(self):
        self.assertEqual(prompt_text({'hidden-marker': [{'text': 'visible'}]}), 'visible')

    def test_reports_mismatch_and_no_prompt_contents(self):
        report = compare({'content': 'marker_a private text'},
                         {'a.md': 'marker_a', 'b.md': 'marker_b'}, ['b.md'])
        self.assertEqual(report['status'], 'mismatch')
        self.assertEqual(report['unexpected'], ['a.md'])
        self.assertEqual(report['missing'], ['b.md'])
        self.assertNotIn('private', str(report))

    def test_exact_agreement(self):
        report = compare(['marker_a'], {'a.md': 'marker_a'}, ['a.md'])
        self.assertEqual(report['status'], 'match')

    def test_empty_result_is_not_positive_control(self):
        report = compare([], {'a.md': 'marker_a'}, ['a.md'])
        self.assertEqual(report['status'], 'mismatch')
