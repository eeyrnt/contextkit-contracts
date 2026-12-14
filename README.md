# ContextKit Contracts

**v1 release candidate (1.0.0rc1).** Test whether required instruction files are reachable under an explicit, repository-scoped startup model for Claude Code and Codex.

A repository has shared `AGENTS.md` guidance. Someone adds `CLAUDE.local.md`. The files still look valid, but Claude's default discovery can stop selecting the shared file. ContextKit lets the repository say “this file must remain reachable” and catches that change.

This is a model-based regression check, **not a live agent trace or proof that an agent follows instructions**. No network, AI calls, file rewriting, or runtime dependencies. Package name is provisional and has not been registered.

## Start a project contract

From a checkout of this release candidate, install into a virtual environment with `python3 -m pip install .` (activate your environment first). In the repository you want to check:

```sh
contextkit init                  # preview a proposed contract for both agents
contextkit init --write          # create contextkit.json; never overwrite
contextkit check                 # check ./contextkit.json
contextkit check --json          # machine-readable report and CI exit code
contextkit --version
```

For a single agent, use `contextkit init --agent codex --write`. For a nested launch directory, use `--cwd packages/api`. `--root /path/to/repo` controls the repository boundary. The generated contract is a starting point: review its required files against your intended behavior. A baseline of a broken configuration is still broken. Initialization refuses unsupported analysis and agents with no modeled instruction files instead of writing a vacuous passing contract.

Only `init --write` writes a file. `init` without that flag, `check` and `explain` are read-only. No agent instruction files are generated or modified. Re-running `init --write` fails if the contract exists; edit the existing contract deliberately.

## Add the check to CI

Install a reviewed, pinned ContextKit revision in your CI environment, then run:

```sh
contextkit check contextkit.json --json
```

The command exits nonzero for assertion failures or incomplete analysis, so ordinary CI runners fail the step. Do not append `|| true`. No API keys or agent subscriptions are needed. This project's own workflow demonstrates tests and installed-wheel verification across operating systems; a package-registry release has not yet been published.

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

## What this tool is—and how to use it well

ContextKit is a Python command-line tool, not an installed Claude/Codex skill. You can ask an agent to run it, but no SKILL.md, prompt installation, or model subscription is required for ordinary checks.

An instruction **contract** is a small JSON test describing which files you expect an agent to receive at startup. ContextKit computes a bounded model of file discovery and compares it with those expectations. It does not judge whether the instructions are good, whether two sentences contradict each other, or whether the agent obeys them.

### A complete review workflow

1. Put shared guidance in `AGENTS.md`. If your Claude setup requires an explicit import, place `@AGENTS.md` on its own line in `CLAUDE.md`.
2. Create a contract at the repository root. Add a case for each agent and launch directory you actually use. For a monorepo, `cwd` might be `packages/api`; the directory must already exist.
3. Run `contextkit explain --root . --cwd packages/api --agent codex` to inspect discovery before choosing assertions.
4. Run `contextkit check contextkit.json`. A required file missing from the modeled set fails the contract. Use `forbid` when a particular file must not be selected.
5. Keep the contract in version control. Run it after instruction-file changes and in your project's CI alongside its ordinary tests.
6. Investigate a failure before changing the expectation. Removing a required path just to make CI green defeats the purpose.

For example, adding an empty `AGENTS.override.md` beside `AGENTS.md` causes Codex to select the override and discard its empty content. It does not fall back to the shared file. A contract requiring `AGENTS.md` catches that regression. Fix the unintended override or deliberately change the contract when the behavior is intended.

### Reading the result

`PASS` means the specified assertions match this profile under its documented assumptions. `FAIL` means the model completed but an expectation was violated. `ERROR` means ContextKit could not make a supported determination; resolve the error instead of treating it as an ordinary mismatch.

For automation, use `--json` and the process exit code. Do not parse the human output. The report lists selected paths, exclusion reasons and assertion failures. Keep reports private when repository names or paths are sensitive.

### Choosing another tool

Use Ruler or Rulesync when you need to generate or synchronize configurations. Use a broader linter such as agnix when you need configuration-format validation. ContextKit's experiment is narrower: repository-owned assertions about file reachability for specific agent/launch-directory combinations. These tools can be complementary; ContextKit does not replace their checks.

## Security and operating limits

Instruction text is data: the ordinary CLI neither executes it nor sends it elsewhere. Human-readable output escapes control characters. Analysis is capped at 100 contract cases, 256 loaded files and 8 MiB of loaded content per case, in addition to the 1 MiB per-file limit and four-hop import limit. These are safety limits, not agent context-window limits.

Path containment is checked after resolving symlinks. This is not a race-proof filesystem sandbox: another process changing files between checks and reads can invalidate assumptions, and hard links do not reveal the original location of their content. Run on a stable checkout with only the filesystem access you intend to grant. The developer-only runtime probe executes an explicitly selected installed Codex binary and is a separate trust boundary.

See [the security review](docs/SECURITY_REVIEW.md) for the audit scope, findings, evidence and remaining risks. No audit establishes that software has no vulnerabilities.

Security follow-up: contract symlinks cannot move the requested repository boundary outside their parent. Claude import parsing rejects unclosed HTML comments, lines longer than 4096 characters and backtick runs longer than 16 characters. Reformat such files or use a supported layout; an error must not be interpreted as a successful check.
