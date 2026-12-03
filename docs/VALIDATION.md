# Local validation — 2 December 2026

- 31 automated tests pass on local macOS with Python 3.12.9 and 3.13.
- Resolver tests cover launch-directory selection, same-directory overrides, empty files, Claude suppression/modes, relative imports, deduplication, cycles, depth, code examples, comments, missing files, byte overflow and selected path escapes.
- CLI subprocess tests cover JSON reports, pass-to-fail suppression regression, forbidden files, invalid contracts, malformed JSON, incomplete analysis and unchanged source files.
- Built the 0.1.0a1 wheel using local setuptools with no build isolation; installed it into a fresh virtual environment without an index. The installed command passed the bundled two-case example.
- `git diff --check` passed. No remote was configured, no repository was published, and no model-backed conformance tests were run.

These checks establish local implementation behavior. They do not establish parity with current agent runtimes, Windows/Linux support, or user demand. See MVP.md for the remaining release gates.

## Next-stage validation — 3 December 2026

- 35 tests pass locally; the empty-override regression failed before correction.
- All nine [hosted test and package jobs](https://github.com/eeyrnt/contextkit-contracts/actions/runs/47039661683) passed for commit `a4d4559`: Python 3.11–3.13 on Linux, macOS and Windows. Every job built and installed the wheel, then ran the installed CLI outside the checkout.
- Seven Codex prompt-inspection fixtures match runtime `0.171.0-alpha.13`; method and limitations are recorded in CONFORMANCE.md.
- Package version is `0.1.0a2`; the alpha repository and draft change are public. No package-registry release or stable release was created. Claude runtime checks and real-repository usefulness tests remain pending.
