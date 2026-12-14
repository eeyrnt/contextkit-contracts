"""A deliberately bounded model, not an agent runtime emulator."""
from pathlib import Path
import re
import stat

PROFILE = 'repo-startup-2026-12-03'
FILE_LIMIT = 1024 * 1024


class ResolutionError(ValueError):
    """Invalid input or unsupported resolution: never treat this as a pass."""


def confined(root, path):
    try:
        result = path.resolve()
        result.relative_to(root)
    except (ValueError, RuntimeError) as exc:
        raise ResolutionError('Path leaves repository or has a symlink loop') from exc
    return result


def read(root, path):
    safe = confined(root, path)
    if not safe.exists():
        raise ResolutionError(f'Missing file: {path.relative_to(root)}')
    if not stat.S_ISREG(safe.stat().st_mode):
        raise ResolutionError(f'Not a regular file: {path.relative_to(root)}')
    with safe.open('rb') as stream:
        data = stream.read(FILE_LIMIT + 1)
    if len(data) > FILE_LIMIT:
        raise ResolutionError('Instruction file exceeds 1 MiB safety limit')
    return data.decode('utf-8')


def imports(text):
    """Support standalone unquoted imports; refuse ambiguous inline syntax."""
    # Linear comment scanning avoids repeated regex retries on unclosed comments.
    parts = []
    cursor = 0
    while True:
        start = text.find('<!--', cursor)
        if start < 0:
            parts.append(text[cursor:])
            break
        parts.append(text[cursor:start])
        end = text.find('-->', start + 4)
        if end < 0:
            raise ResolutionError('Unclosed HTML comment is unsupported')
        cursor = end + 3
    text = ''.join(parts)
    fence = None
    for line in text.splitlines():
        if len(line) > 4096 or re.search(r'`{17}', line):
            raise ResolutionError('Markdown line exceeds supported parsing limits')
        stripped = line.strip()
        marker = re.match(r'^(`{3,}|~{3,})', stripped)
        if marker:
            token = marker[1]
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = None
            continue
        if fence:
            continue
        stripped = re.sub(r'(`+).*?\1', '', stripped)
        if '@' not in stripped:
            continue
        if not re.fullmatch(r'@[^\s`"\'\\]+', stripped):
            raise ResolutionError('Unsupported @ syntax; use a standalone @relative/path import')
        yield stripped[1:]


def resolve(root, cwd, agent, *, mode='default', max_bytes=32768):
    root = Path(root).resolve()
    if not root.is_dir():
        raise ResolutionError('Root must be an existing directory')
    working = confined(root, root / cwd)
    if not working.is_dir():
        raise ResolutionError('Working directory must exist inside root')
    if agent not in ('codex', 'claude') or mode not in ('default', 'both', 'claude-only'):
        raise ResolutionError('Unknown agent or Claude mode')
    if type(max_bytes) is not int or max_bytes <= 0:
        raise ResolutionError('max_bytes must be a positive integer')
    chain = [root]
    for part in working.relative_to(root).parts:
        chain.append(chain[-1] / part)
    result = {'profile': PROFILE, 'scope': 'repository startup only',
              'agent': agent, 'cwd': working.relative_to(root).as_posix(),
              'files': [], 'excluded': []}
    seen = set()
    active = set()
    total = 0

    def present(path):
        # Include broken links so they cannot masquerade as absent files.
        return path.exists() or path.is_symlink()

    def add(path, reason, depth=0):
        nonlocal total
        canonical = confined(root, path)
        if canonical in active:
            raise ResolutionError('Import cycle detected')
        if canonical in seen:
            return
        if depth > 4:
            raise ResolutionError('Import depth exceeds supported four hops')
        content = read(root, path)
        total += len(content.encode('utf-8'))
        if agent == 'codex' and total > max_bytes:
            raise ResolutionError('Codex byte budget exceeded; partial files are not modeled')
        if len(seen) >= 256 or total > 8 * FILE_LIMIT:
            raise ResolutionError('Analysis exceeds 256 files or 8 MiB total content')
        seen.add(canonical)
        result['files'].append({'path': path.relative_to(root).as_posix(), 'reason': reason})
        if agent == 'claude':
            active.add(canonical)
            for target in imports(content):
                if target.startswith(('~', '/')):
                    raise ResolutionError('Only repository-relative imports are supported')
                imported = path.parent / target
                # Normalize .. while keeping symlink aliases in displayed paths.
                imported = confined(root, imported)
                add(imported, f'imported by {path.relative_to(root).as_posix()}', depth + 1)
            active.remove(canonical)

    claude_names = ('CLAUDE.md', '.claude/CLAUDE.md', 'CLAUDE.local.md')
    has_claude = any(present(d / n) for d in chain for n in claude_names)
    for directory in chain:
        if agent == 'codex':
            candidates = [directory / n for n in ('AGENTS.override.md', 'AGENTS.md')]
            chosen = None
            for path in candidates:
                if present(path):
                    if chosen is not None:
                        result['excluded'].append({'path': path.relative_to(root).as_posix(),
                                                   'reason': 'shadowed by AGENTS.override.md'})
                    else:
                        chosen = path
                        if read(root, path).strip():
                            add(path, 'first existing candidate in directory')
                        else:
                            result['excluded'].append({
                                'path': path.relative_to(root).as_posix(),
                                'reason': 'empty selected file; lower-priority files remain shadowed'})
            continue
        if present(directory / '.claude/rules'):
            raise ResolutionError('.claude/rules is outside this startup-file profile')
        for name in claude_names:
            if present(directory / name):
                add(directory / name, 'Claude project/local startup file')
        for name in ('AGENTS.md', '.claude/AGENTS.md'):
            path = directory / name
            if not present(path):
                continue
            if mode == 'both' or (mode == 'default' and not has_claude):
                add(path, 'Claude AGENTS discovery')
            elif confined(root, path) not in seen:
                result['excluded'].append({'path': path.relative_to(root).as_posix(),
                                           'reason': 'suppressed by Claude files or claude-only mode'})
    result['excluded'] = [item for item in result['excluded']
                          if confined(root, root / item['path']) not in seen]
    return result
