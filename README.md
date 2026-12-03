# ContextKit Contracts

**Local alpha.** Test whether required instruction files are reachable under an explicit, repository-scoped startup model for Claude Code and Codex.

A repository has shared `AGENTS.md` guidance. Someone adds `CLAUDE.local.md`. The files still look valid, but Claude's default discovery can stop selecting the shared file. ContextKit lets the repository say “this file must remain reachable” and catches that change.

This is a model-based regression check, **not a live agent trace or proof that an agent follows instructions**. No network, AI calls, file rewriting, or runtime dependencies. Package name is provisional and has not been registered.

## Try it

Python 3.11 or newer; run these commands from this repository:

```sh
python3 -m contextkit check examples/shared/contextkit.json
python3 -m contextkit explain --root examples/shared --agent claude --json
python3 -m unittest discover -s tests -v
```

Optional installation in a virtual environment:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install .
.venv/bin/contextkit --help
```

Installation may download build tooling; using `python3 -m contextkit` needs no installation or network. The `contextkit` command and module entry point have identical behavior.

## Write a contract

Save `contextkit.json` at the repository root. Each case specifies an agent, an existing launch directory relative to that root, and required and/or forbidden file paths:

```json
{
  "version": 1,
  "cases": [
    {
      "name": "shared guidance reaches Claude",
      "agent": "claude",
      "cwd": ".",
      "require": ["AGENTS.md"]
    }
  ]
}
```

Run `contextkit check /path/to/repository/contextkit.json --json` from anywhere. The manifest's parent is the analysis boundary. A required path absent from the modeled file set fails. A forbidden path present in that set fails. Extra files are permitted. These assertions do not compare prose or enforce ordering. Paths use forward slashes, are case-sensitive, and must be normalized relative paths without `..`.

| Exit | Meaning |
| --- | --- |
| 0 | All assertions pass under the declared model |
| 1 | At least one required/forbidden assertion fails |
| 2 | Invalid input, read error, or unsupported analysis; never a pass |

All cases are evaluated after schema validation. An analysis error takes precedence over assertion failures. JSON stdout is available for valid CLI invocations; argument-parser errors use stderr. Human output includes suppression reasons; JSON also includes selected-file provenance. Reports contain paths and reasons, not instruction contents.

Optional case fields: Claude `mode` is `default`, `both`, or `claude-only`; Codex `max_bytes` is a positive integer (default 32768). Unknown fields and empty contracts are rejected. `explain` accepts equivalent `--mode` and `--max-bytes` flags; use each only for its relevant agent.

## Scope and limitations

The named profile `repo-startup-2026-12-03` assumes the supplied root is the project root and that no outside configuration changes discovery. It deliberately does not inspect your home directory or infer your installed agent's settings/version.

- Codex: root-to-launch-directory selection, override selection (even an empty override shadows AGENTS.md), default filenames, and conservative byte-limit refusal. No custom fallback filenames, global files, or partial truncation simulation.
- Claude: project/local startup filenames, AGENTS fallback and explicit modes, deduplication, and standalone relative `@file` imports through four hops. Inline/escaped/quoted imports are unsupported and rejected when detected; the simplified Markdown parser is not a full CommonMark parser.
- `.claude/rules` on the launch chain is rejected. Managed policy, user files, ancestors above root, settings/exclusions, hooks, plugins, auto memory, additional directories, and lazy descendant loading are outside the model. They are not automatically detected; a pass makes no claim about them.
- Imports outside root are refused. For imports inside root but outside the launch directory, the model assumes runtime approval has already been granted. Symlink targets must remain inside root; aliases are deduplicated, and imported paths use resolved names. Symlink behavior is not claimed to match either runtime exactly.
- UTF-8 regular files only, at most 1 MiB each. No protection against a hostile process changing files during analysis; run on a stable checkout. No semantic contradiction detection, stale-command checks, or generated configurations.

**Do not use a green result as a security or policy-enforcement guarantee.** Confirm the actual session's loaded context before depending on these assumptions. Seven Codex startup cases have been checked against the installed runtime; Claude conformance and broader runtime coverage remain release gates. See [compatibility evidence](docs/CONFORMANCE.md).

## Development and decisions

- [Research and competitive positioning](docs/RESEARCH.md)
- [MVP and release gates](docs/MVP.md)
- [December roadmap](docs/ROADMAP.md)
- [Contributing](CONTRIBUTING.md)

The resolver performs bounded reads and emits a file set with reasons. The CLI validates contracts, evaluates assertions, and renders text/JSON. Both use the standard library. Tests use temporary real directories and subprocesses, including the pass → suppress → fail user journey.
