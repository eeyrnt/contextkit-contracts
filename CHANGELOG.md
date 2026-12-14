# Changelog

## 1.0.0rc1 — development, 14 December 2026

- Added preview-first contract initialization with exclusive file creation.
- Added default contract lookup for check and CLI version reporting.
- Reject duplicate JSON fields instead of silently using the last value.
- Added onboarding and CI usage documentation.
- This is a release candidate, not a claim that outstanding runtime-validation gates are complete.

## 0.1.0a2 — development, 3 December 2026

- Fixed Codex empty-override handling: an existing empty override shadows the sibling AGENTS.md. The old profile could incorrectly pass a required-file assertion.
- Advanced the model profile to repo-startup-2026-12-03; rerun existing contracts after upgrading.
- Added an opt-in Codex prompt-inspection harness and seven recorded matching cases.
- Added a nine-job hosted test and wheel-installation matrix.

## 0.1.0a1 — local alpha, 2 December 2026

- Added repository-scoped startup instruction explanations for Codex and Claude.
- Added required/forbidden reachability contracts with human and JSON reports.
- Added conservative errors for unsupported imports, path escapes and byte overflow.
- Added offline regression tests and an example. Live-runtime conformance and public release remain pending.
