# MVP: ContextKit Contracts

Status: implemented local alpha, not release-ready. Working name, not a registered package or public repository.

## User and job

A maintainer using Claude and Codex wants to prevent an instruction-file change from removing required guidance for a known launch directory. Write a contract once; run it during review.

## Acceptance scope

- Explicit JSON cases with required/forbidden paths, agent, and working directory.
- Explain selected project startup files and suppression reasons.
- Codex defaults and Claude default/both/legacy Claude-only modes.
- Conservative relative import subset, bounded reads and repository containment.
- Human/JSON output; exits 0 pass, 1 assertion failure, 2 incomplete/invalid analysis.
- Zero runtime dependencies, no instruction edits, shell execution, or network access.
- Real filesystem and command-line regression tests; runnable example and installation metadata.

No UI, generation, synchronization, AI grading, full Markdown parser, arbitrary agent adapters, live session capture, snapshot framework or automatic fixes in v0.1.

## Architecture decision

Python standard library keeps this first slice easy to inspect and run. JSON avoids a parser dependency. Keep two responsibilities: resolver for bounded file discovery, CLI for contracts and reports. The profile is a documented approximation; unsupported known syntax must not produce a confident pass. Global configuration is excluded deliberately and disclosed prominently.

## Public-release gate

- [x] Tested discovery and contract runner with example.
- [x] Invalid inputs and selected filesystem escape cases fail without stack traces.
- [x] Documentation states scope, assumptions and alternatives.
- [ ] Compare fixture results to real Claude/Codex sessions and record exact versions/settings. Current tests validate our model, not runtime conformance.
- [ ] Review agnix native contracts and exercise closest competitor workflows.
- [ ] Validate usefulness on two consented repositories; resolve or document false positives.
- [ ] Verify installation/tests on Python 3.11+ across Linux, macOS and Windows in hosted CI. Local checks alone do not satisfy this gate.
- [ ] Owner reviews code/limitations, chooses final name and license attribution, and explicitly directs external publication.

A feature freeze applies until the conformance and usefulness gates are met. A small tool we can explain and trust is the goal; release dates do not justify relaxing these gates.
