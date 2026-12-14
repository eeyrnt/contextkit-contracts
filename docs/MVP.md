# MVP: ContextKit Contracts

Status: v1 release candidate in development; stable-release validation remains incomplete. Public alpha repository; package name remains provisional and is not registered.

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
- [x] Compare seven Codex fixtures with its local prompt inspector; record version and settings scope in CONFORMANCE.md.
- [ ] Validate Claude startup discovery and broaden Codex coverage beyond these seven cases.
- [x] Review agnix native-contract documentation (source revision recorded in CONFORMANCE.md).
- [ ] Exercise closest competitor workflows before expanding scope.
- [ ] Validate usefulness on two consented repositories; resolve or document false positives.
- [x] Hosted CI passed tests and installed-wheel checks on Python 3.11–3.13 across Linux, macOS and Windows; see VALIDATION.md.
- [x] Owner directed publication of the alpha repository on 3 December.
- [ ] Owner reviews stable-release scope, final name and license attribution.

The owner requested a complete v1 workflow on 14 December. Initialization and onboarding are now in scope; the conformance and usefulness gates still apply to a stable release. A small tool we can explain and trust is the goal; release dates do not justify relaxing these gates.
