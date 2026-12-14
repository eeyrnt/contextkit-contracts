# Contributing

Use Python 3.11+. Run `python3 -m unittest discover -s tests -v` from the repository root. Run the example with `python3 -m contextkit check examples/shared/contextkit.json`.

For behavior changes, add a failing regression fixture first. Use temporary directories and no live network/model calls in the test suite. Keep source instruction files untouched. Update the profile documentation when discovery semantics change, cite official evidence, and distinguish a model test from a live-runtime conformance test.

Unsupported input must fail clearly instead of silently widening a claim. Keep CLI JSON stable within a profile and reject misspelled contract fields. Before proposing a release, complete docs/MVP.md's gates.

To report a defect, include Python/OS versions, a minimal sanitized directory tree, the contract, expected result, and actual output. Never include credentials or private instruction contents. Report issues at https://github.com/eeyrnt/contextkit-contracts/issues.

The hosted test matrix covers Python 3.11–3.13 on Linux, macOS and Windows, including wheel installation outside the source checkout. Live agent probes are opt-in developer checks, never part of ordinary CI. See docs/CONFORMANCE.md.
