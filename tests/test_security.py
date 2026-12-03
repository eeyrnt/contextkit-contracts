import unittest
from contextkit.cli import render, validate
from contextkit.resolver import ResolutionError


class SecurityTests(unittest.TestCase):
    def test_terminal_control_characters_are_escaped(self):
        output = render({'error': '\x1b[2Jspoof\rhidden'})
        self.assertNotIn('\x1b', output)
        self.assertNotIn('\r', output)

    def test_contract_case_limit(self):
        cases = [{'name': str(i), 'agent': 'codex', 'cwd': '.',
                  'require': ['AGENTS.md']} for i in range(101)]
        with self.assertRaises(ResolutionError):
            validate({'version': 1, 'cases': cases})
