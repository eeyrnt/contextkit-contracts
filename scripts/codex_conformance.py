"""Opt-in local Codex prompt inspection. Never submits a model turn.

Run from checkout: python -m scripts.codex_conformance --codex /path/to/codex
Uses your installed Codex configuration; only synthetic marker presence is
reported. Raw prompt input and stderr are never printed or persisted.
"""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import platform
import subprocess
import tempfile
import uuid

from contextkit.resolver import PROFILE, resolve

CASES = (
    ('shared', '.', {'AGENTS.md': 'marker'}),
    ('override', '.', {'AGENTS.md': 'marker', 'AGENTS.override.md': 'marker'}),
    ('empty-override', '.', {'AGENTS.md': 'marker', 'AGENTS.override.md': ''}),
    ('whitespace-override', '.', {'AGENTS.md': 'marker', 'AGENTS.override.md': ' \n'}),
    ('nested-launch', 'app', {'AGENTS.md': 'marker', 'app/AGENTS.md': 'marker'}),
    ('descendant-not-startup', '.', {'AGENTS.md': 'marker', 'app/AGENTS.md': 'marker'}),
    ('nested-override', 'app', {'AGENTS.md': 'marker', 'app/AGENTS.md': 'marker',
                                'app/AGENTS.override.md': 'marker'}),
)


def prompt_text(value):
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return '\n'.join(prompt_text(item) for item in value.values())
    if isinstance(value, list):
        return '\n'.join(prompt_text(item) for item in value)
    return ''


def compare(prompt, markers, predicted):
    text = prompt_text(prompt)
    observed = sorted(path for path, marker in markers.items() if marker in text)
    missing = sorted(set(predicted) - set(observed))
    unexpected = sorted(set(observed) - set(predicted))
    return {'status': 'mismatch' if missing or unexpected else 'match',
            'predicted': sorted(predicted), 'observed': observed,
            'missing': missing, 'unexpected': unexpected}


def inspect_case(binary, name, cwd, files, timeout):
    with tempfile.TemporaryDirectory(prefix='contextkit-probe-') as directory:
        root = Path(directory)
        subprocess.run(['git', 'init', '-q', str(root)], check=True,
                       capture_output=True, timeout=timeout)
        markers = {}
        for path, content in files.items():
            if content == 'marker':
                content = 'CONTEXTKIT_' + uuid.uuid4().hex
                markers[path] = content
            target = root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding='utf-8')
        predicted = [item['path'] for item in resolve(root, cwd, 'codex')['files']]
        process = subprocess.run([binary, 'debug', 'prompt-input'], cwd=root / cwd,
                                 capture_output=True, text=True, timeout=timeout)
        if process.returncode:
            return {'name': name, 'status': 'error', 'exit_code': process.returncode,
                    'error': 'Codex prompt inspection failed; raw output withheld'}
        try:
            prompt = json.loads(process.stdout)
        except json.JSONDecodeError:
            return {'name': name, 'status': 'error', 'error': 'Codex returned non-JSON output'}
        return {'name': name, **compare(prompt, markers, predicted)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--codex', required=True, help='Installed Codex executable')
    parser.add_argument('--timeout', type=int, default=30, help='Seconds per command')
    args = parser.parse_args()
    if args.timeout <= 0:
        parser.error('--timeout must be positive')
    report = {'profile': PROFILE, 'checked_at': datetime.now(timezone.utc).isoformat(),
              'platform': platform.system(), 'method': 'codex debug prompt-input',
              'configuration': 'installed user configuration; temporary git repositories',
              'scope': 'synthetic project-file marker presence only', 'cases': []}
    try:
        version = subprocess.run([args.codex, '--version'], capture_output=True,
                                 text=True, check=True, timeout=args.timeout)
        report['runtime'] = version.stdout.strip()
        for name, cwd, files in CASES:
            try:
                report['cases'].append(inspect_case(args.codex, name, cwd, files, args.timeout))
            except (OSError, subprocess.SubprocessError, ValueError):
                report['cases'].append({'name': name, 'status': 'error',
                                        'error': 'Probe failed or timed out; raw output withheld'})
    except (OSError, subprocess.SubprocessError):
        report['error'] = 'Could not obtain Codex version; raw output withheld'
    print(json.dumps(report, indent=2))
    if 'error' in report or any(c['status'] == 'error' for c in report['cases']):
        return 2
    return int(any(c['status'] != 'match' for c in report['cases']))


if __name__ == '__main__':
    raise SystemExit(main())
