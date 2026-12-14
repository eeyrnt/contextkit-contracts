"""Read-only command line interface and explicit contract validation."""
import argparse
import json
from pathlib import Path, PurePosixPath
from .resolver import PROFILE, ResolutionError, read, resolve


def validate(document):
    if (not isinstance(document, dict) or set(document) != {'version', 'cases'}
            or type(document['version']) is not int or document['version'] != 1):
        raise ResolutionError('Contract must contain version: 1 and cases only')
    cases = document['cases']
    if not isinstance(cases, list) or not cases:
        raise ResolutionError('cases must be a non-empty list')
    if len(cases) > 100:
        raise ResolutionError('Contract exceeds 100-case limit')
    names = set()
    allowed = {'name', 'agent', 'cwd', 'require', 'forbid', 'mode', 'max_bytes'}
    for case in cases:
        if not isinstance(case, dict) or set(case) - allowed:
            raise ResolutionError('Unknown case field or invalid case')
        for key in ('name', 'agent', 'cwd'):
            if not isinstance(case.get(key), str) or not case[key]:
                raise ResolutionError(f'{key} must be a non-empty string')
        if case['name'] in names:
            raise ResolutionError('Case names must be unique')
        names.add(case['name'])
        if case['agent'] not in ('codex', 'claude'):
            raise ResolutionError('agent must be codex or claude')
        if case.get('mode', 'default') not in ('default', 'both', 'claude-only'):
            raise ResolutionError('Invalid mode')
        if case['agent'] == 'codex' and 'mode' in case:
            raise ResolutionError('mode applies only to Claude')
        if case['agent'] == 'claude' and 'max_bytes' in case:
            raise ResolutionError('max_bytes applies only to Codex')
        budget = case.get('max_bytes', 32768)
        if type(budget) is not int or budget <= 0:
            raise ResolutionError('max_bytes must be a positive integer')
        for key in ('require', 'forbid'):
            paths = case.get(key, [])
            if not isinstance(paths, list):
                raise ResolutionError(f'{key} must be a list')
            for path in paths:
                if (not isinstance(path, str) or not path or '\\' in path
                        or PurePosixPath(path).is_absolute() or '..' in PurePosixPath(path).parts
                        or PurePosixPath(path).as_posix() != path or path == '.'):
                    raise ResolutionError('Assertion paths must be normalized relative POSIX paths')
        if not case.get('require') and not case.get('forbid'):
            raise ResolutionError('Every case needs at least one assertion')
        if set(case.get('require', [])) & set(case.get('forbid', [])):
            raise ResolutionError('A path cannot be both required and forbidden')
    return cases


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ResolutionError(f'Duplicate JSON field: {key}')
        result[key] = value
    return result


def initialize(root, cwd='.', agent='both', write=False):
    root = Path(root).resolve()
    cases = []
    for target in (('codex', 'claude') if agent == 'both' else (agent,)):
        result = resolve(root, cwd, target)
        paths = [item['path'] for item in result['files']]
        if not paths:
            raise ResolutionError(f'No modeled instructions for {target}; add instructions or choose another agent')
        cases.append({'name': f'{target} startup in {cwd}', 'agent': target,
                      'cwd': cwd, 'require': paths})
    document = {'version': 1, 'cases': cases}
    validate(document)
    if write:
        # Exclusive creation also refuses existing symlinks; no force option.
        with (root / 'contextkit.json').open('x', encoding='utf-8') as stream:
            stream.write(json.dumps(document, indent=2) + '\n')
    return {'contract': document, 'written': write,
            'notice': 'Review the baseline: current discovery is not proof of intended behavior.'}


def check(manifest):
    supplied = Path(manifest).absolute()
    # Preserve the requested parent as the boundary; never rebase via a file symlink.
    manifest = supplied.parent.resolve() / supplied.name
    cases = validate(json.loads(read(manifest.parent, manifest), object_pairs_hook=unique_fields))
    report = {'profile': PROFILE, 'scope': 'repository startup only', 'cases': []}
    exit_code = 0
    for case in cases:
        row = {'name': case['name']}
        try:
            resolution = resolve(manifest.parent, case['cwd'], case['agent'],
                                 mode=case.get('mode', 'default'),
                                 max_bytes=case.get('max_bytes', 32768))
            paths = {f['path'] for f in resolution['files']}
            row.update(resolution=resolution,
                       missing=sorted(set(case.get('require', [])) - paths),
                       forbidden=sorted(set(case.get('forbid', [])) & paths))
            failed = bool(row['missing'] or row['forbidden'])
            row['status'] = 'fail' if failed else 'pass'
            exit_code = max(exit_code, int(failed))
        except (ResolutionError, OSError, UnicodeError) as exc:
            row.update(status='error', error=str(exc))
            exit_code = 2
        report['cases'].append(row)
    return report, exit_code


def render(report):
    # Escape terminal controls in untrusted names, paths and error strings.
    def safe(value):
        if isinstance(value, str):
            return ''.join(c if c.isprintable() else f'\\u{ord(c):04x}' for c in value)
        if isinstance(value, list):
            return [safe(item) for item in value]
        if isinstance(value, dict):
            return {key: safe(item) for key, item in value.items()}
        return value
    return _render(safe(report))


def _render(report):
    if 'contract' in report:
        return ('Created contextkit.json' if report['written'] else 'Preview; use --write to create contextkit.json') + '\n' + report['notice'] + '\n' + json.dumps(report['contract'], indent=2, ensure_ascii=True)
    if 'error' in report:
        return f"ERROR: {report['error']}"
    lines = [f"{report['profile']} — repository startup model (not a live agent trace)"]
    if 'cases' in report:
        for case in report['cases']:
            lines.append(f"{case['status'].upper()}: {case['name']}")
            if 'error' in case:
                lines.append(f"  {case['error']}")
                continue
            for path in case['missing']:
                lines.append(f'  required but absent: {path}')
            for path in case['forbidden']:
                lines.append(f'  forbidden but present: {path}')
            for excluded in case['resolution']['excluded']:
                lines.append(f"  excluded {excluded['path']}: {excluded['reason']}")
    else:
        for item in report['files']:
            lines.append(f"  + {item['path']} ({item['reason']})")
        for item in report['excluded']:
            lines.append(f"  - {item['path']} ({item['reason']})")
    return '\n'.join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description='Test repository instruction reachability contracts')
    parser.add_argument('--version', action='version', version='ContextKit 1.0.0rc1')
    commands = parser.add_subparsers(dest='command', required=True)
    explain = commands.add_parser('explain', help='Explain modeled startup discovery')
    explain.add_argument('--root', required=True, type=Path)
    explain.add_argument('--cwd', default='.', help='Directory relative to root')
    explain.add_argument('--agent', required=True, choices=['codex', 'claude'])
    explain.add_argument('--mode', default=None, choices=['default', 'both', 'claude-only'])
    explain.add_argument('--max-bytes', type=int, default=None)
    contract = commands.add_parser('check', help='Check a JSON contract; its parent is the root')
    contract.add_argument('manifest', type=Path, nargs='?', default=Path('contextkit.json'))
    setup = commands.add_parser('init', help='Preview or create a contract from modeled discovery')
    setup.add_argument('--root', type=Path, default=Path('.'))
    setup.add_argument('--cwd', default='.')
    setup.add_argument('--agent', choices=['codex', 'claude', 'both'], default='both')
    setup.add_argument('--write', action='store_true', help='Create contextkit.json without overwriting')
    for command in (explain, contract, setup):
        command.add_argument('--json', action='store_true', help='Print machine-readable results')
    args = parser.parse_args(argv)
    try:
        if args.command == 'init':
            report, code = initialize(args.root, args.cwd, args.agent, args.write), 0
        elif args.command == 'check':
            report, code = check(args.manifest)
        else:
            if args.agent == 'codex' and args.mode is not None:
                raise ResolutionError('--mode applies only to Claude')
            if args.agent == 'claude' and args.max_bytes is not None:
                raise ResolutionError('--max-bytes applies only to Codex')
            report = resolve(args.root, args.cwd, args.agent,
                             mode=args.mode or 'default',
                             max_bytes=32768 if args.max_bytes is None else args.max_bytes)
            code = 0
    except (ResolutionError, OSError, UnicodeError, json.JSONDecodeError, RecursionError) as exc:
        report, code = {'error': str(exc)}, 2
    print(json.dumps(report, indent=2, ensure_ascii=True) if args.json else render(report))
    return code
