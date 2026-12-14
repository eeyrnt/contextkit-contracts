# Security review — 3 December 2026

Scope: local Python CLI, resolver, contract validation, developer Codex probe, packaging metadata and GitHub workflow. This is a source review and targeted regression testing, not an independent penetration test or certification.

## Trust model

Repository files, import paths, contract fields and filenames are untrusted. The operator chooses the repository root and grants the process filesystem access. Protect local files from unintended reads, prevent execution of instruction contents, keep reports from controlling the terminal, and bound analysis work.

## Findings and treatment

| Finding | Treatment | Evidence |
| --- | --- | --- |
| Terminal control characters in names/errors could alter displayed output | Escape non-printable characters in human reports; JSON already escapes controls | Regression failed before fix and passes after |
| Contract and import breadth lacked aggregate bounds | Limit contracts to 100 cases and each resolution to 256 loaded files / 8 MiB | Case-count regression; file/content limit tests |
| File checks and reads are separate operations | Document stable-checkout requirement; no claim of race-proof containment | Source review; not remediated as a filesystem sandbox |
| Simplified import parsing can differ from runtime Markdown | Retain conservative errors and explicit profile limitations | Existing import and conformance tests; full equivalence not established |

The ordinary package imports no subprocess or network clients, executes no instruction text, and has zero third-party runtime dependencies. The separate optional developer probe runs Git and the selected Codex executable with argument lists, a timeout and temporary fixtures; installed agent configuration remains active. Its trust and side effects are documented in CONFORMANCE.md.

The CI workflow uses commit-pinned actions, read-only repository permissions and disabled checkout credential persistence. Build tooling is downloaded by pip and is not fully locked; this is a remaining supply-chain reproducibility limitation. Zero runtime dependencies does not eliminate risks in Python, build tooling or the operating system.

## Remaining boundaries

Containment does not defend against concurrent filesystem mutation or identify outside-origin hard links. Reports may contain file paths and case names; they are not guaranteed free of sensitive metadata. Import limits bound individual analyses but do not provide a strict CPU/time limit for the ordinary CLI. No model-level policy enforcement, prompt-injection prevention or semantic instruction safety is claimed.

Claude runtime parity and real-repository usefulness remain separate, unfinished release gates. This review does not mark them complete.

## Follow-up adversarial review — 14 December 2026

Reproduced and fixed a boundary-confusion defect: resolving the manifest symlink before selecting the repository root could silently run the contract against an outside directory. The requested manifest parent now establishes the boundary before the file is resolved; outside targets fail. A regression demonstrated a false pass before the fix.

Replaced repeated regex searching for HTML comments with a linear scan and reject unclosed comments. Claude import parsing now rejects lines over 4096 characters or backtick runs over 16 characters, bounding potentially expensive code-span parsing. This is deliberately conservative: some valid Markdown now returns an analysis error rather than being approximated.

Added regression coverage for outside manifest symlinks, exclusive-init symlink refusal with unchanged target contents, NUL directory inputs, oversized Markdown lines and unclosed comments. All 49 tests pass locally. Core package import review found only standard-library/local modules and no subprocess/network clients. This was not a complete dependency advisory scan or an independent audit.

Residual risks remain: concurrent filesystem mutation, outside-origin hard links, installed runtime/build-tool trust, and incomplete fidelity to agent Markdown/discovery. Do not run the tool with privileges exceeding those needed to read the intended checkout. No claim of zero vulnerabilities or security enforcement is made.
