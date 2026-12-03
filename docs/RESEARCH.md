# Research and decision — 2 December 2026

## Decision

Do not build another cross-agent configuration synchronizer. Build a small experimental **instruction reachability contract runner** for maintainers who use both Codex and Claude in repositories with multiple launch directories.

Hypothesis: user-authored assertions over `(agent, launch directory, explicit mode)` offer a useful regression workflow alongside existing generation and lint tools. This is a defensible narrow experiment, not validated demand or a claim of unique technology. No interviews or competitor execution were performed. Primary README/docs review and targeted web searches informed the decision; GitHub CLI requests failed in this environment, so browser search retrieval was used.

## Competition reviewed

| Project | Documented offering | Implication |
| --- | --- | --- |
| [Ruler](https://github.com/intellectronica/ruler) | Shared rules distributed to coding agents, including nested rule loading | Original sync idea duplicates existing work |
| [Rulesync](https://github.com/dyoshikawa/rulesync) | Unified configuration generation/import across agent targets and features | Avoid an adapter-count contest |
| [agnix](https://github.com/agent-sh/agnix) | Extensive configuration validation, autofix, IDE integrations, CI and native-tool contracts | Strong adjacent competitor; broad validation is not our differentiator |
| [agent-context-lint](https://github.com/mattschaller/agent-context-lint) | Path/script checks, quality checks, token budgets and JSON CI output | Staleness linting is also occupied |
| [Agint](https://github.com/itsdandanlai/agint) | Static/AI conflict and drift checks; `chain` inspection | Merely showing a chain is insufficient differentiation |

The reviewed usage documentation did not establish a directly equivalent user-authored cross-agent launch-directory assertion runner. That is bounded negative evidence, not proof of absence. agnix's linked native-contract detail page could not be retrieved; inspect it and run competing tools before investing beyond this alpha. Search coverage is not exhaustive and repository activity or adoption was not independently assessed.

## Actual conventions and consequences

[OpenAI's current instruction guide](https://learn.chatgpt.com/docs/agent-configuration/agents-md) documents global guidance plus a root-to-working-directory project chain. Within each directory, override precedes AGENTS, then configured fallback names; at most one non-empty file is selected. The default project byte limit is 32 KiB. Consequence: starting in a different directory or adding an override changes the selected files. ContextKit models only the explicit project portion and rejects overflow rather than predicting truncation.

[Anthropic's current memory guide](https://code.claude.com/docs/en/memory) documents native AGENTS support from v2.1.277, with availability caveats on early versions. Default discovery suppresses AGENTS when project/local Claude files occur on the startup ancestor chain. User and managed Claude files do not cause this suppression. Other modes allow both families or Claude-only. Imports are relative to their containing file, expand up to four hops, and skip code spans/blocks. Descendant instructions can load later. Consequence: filenames alone cannot establish equivalent context. Our model is explicitly repository-bounded and supports only a conservative import subset; it does not model the whole runtime.

These sources were retrieved on the date above; profile behavior is frozen for review rather than silently following upstream changes. No claims about instruction adherence or performance improvements are made.

## Why this MVP

A repository can require shared guidance for each chosen agent/directory and forbid an unintended override. A change produces a deterministic pass/fail and explains why a file is absent. It runs locally without credentials, does not own the source instructions, and can coexist with Ruler or Rulesync output.

Stop or contribute upstream if a competitor already handles this workflow well, if runtime differences make the model misleading, or if maintainers cannot identify a useful real regression. Before a public release, validate against installed agents and try the workflow on at least two consented repositories.

## Follow-up — 3 December 2026

Live Codex inspection disproved the initial empty-override fallback assumption: selection occurs before empty content is discarded. The corrected profile and source-pinned evidence are in [CONFORMANCE.md](CONFORMANCE.md). The agnix native-contract detail document was also retrieved; its reviewed scope is recorded there. Earlier notes above describe the initial research state, not the current validation status.
