# Local validation — 2 December 2026

- 31 automated tests pass on local macOS with Python 3.12.9 and 3.13.
- Resolver tests cover launch-directory selection, same-directory overrides, empty files, Claude suppression/modes, relative imports, deduplication, cycles, depth, code examples, comments, missing files, byte overflow and selected path escapes.
- CLI subprocess tests cover JSON reports, pass-to-fail suppression regression, forbidden files, invalid contracts, malformed JSON, incomplete analysis and unchanged source files.
- Built the 0.1.0a1 wheel using local setuptools with no build isolation; installed it into a fresh virtual environment without an index. The installed command passed the bundled two-case example.
- `git diff --check` passed. No remote was configured, no repository was published, and no model-backed conformance tests were run.

These checks establish local implementation behavior. They do not establish parity with current agent runtimes, Windows/Linux support, or user demand. See MVP.md for the remaining release gates.
