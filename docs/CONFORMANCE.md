# Compatibility evidence — 3 December 2026

## Codex: seven observed matches

Runtime: `codex-cli 0.171.0-alpha.13`, macOS. Method: `codex debug prompt-input` on temporary Git repositories containing unique synthetic markers. No model turn was submitted. We searched the rendered JSON values for each marker and compared that presence with ContextKit's predicted file set. Raw prompt content and stderr were neither printed nor retained by the harness.

[Recorded results](codex-conformance-2026-12-03.json): shared file, override, empty override, whitespace-only override, nested launch, descendant excluded at root launch, and nested override all match after the fix.

The installed user's configuration remained active; this is not a hermetic runtime test. Global instructions could have been included in memory, but were not copied into the report. The positive-control cases establish that ordinary shared instructions were observable. Marker presence is evidence of inclusion, not proof of adherence, complete byte equality, or ordering. These seven cases do not qualify every option or future version.

## Confirmed bug and correction

The alpha assumed an empty override falls back to AGENTS.md. The installed runtime showed the shared marker absent with an empty override and present when the override was removed. Codex's [source at c3bef1e9](https://github.com/openai/codex/blob/c3bef1e9ccd418f58ffd60064f67b0c378784818/codex-rs/core/src/agents_md.rs) also selects a file by metadata before checking content. Reading an empty selected file does not resume candidate discovery.

The new profile selects the override first, excludes its empty content, and reports that the sibling file remains shadowed. A regression test failed before the correction. Profile `repo-startup-2026-12-03` replaces the initial profile; existing contracts can change from pass to fail. This corrects a false-positive result rather than migrating source instruction files.

## Repeat locally

From the checkout, with Git and a Codex version offering `debug prompt-input`:

```sh
python3 -m scripts.codex_conformance --codex /absolute/path/to/codex
```

Exit 0 means all cases match, 1 means a mismatch, and 2 means an inspection error. A failed inspection is never counted as a match. Each command has a 30-second timeout. The developer explicitly opts into running their installed binary; ContextKit's normal CLI remains offline and does not execute agents. Codex may initialize its own local application state. The harness does not change the user's configuration or credentials.

## Claude: not yet qualified

Installed version observed: Claude Code 2.1.314. Its help did not expose an equivalent local prompt-input dump. No Claude model request or live-context assertion was made. The current Claude model remains documentation-based, with the limitations in README.md. A future check should capture the runtime's actual loaded-context list under recorded settings, including shared fallback, local-file suppression, both mode and imports. A model merely saying it read a file is weaker evidence and should not silently satisfy that gate.

## Competitor follow-up

The previously unavailable [agnix native contracts](https://github.com/agent-sh/agnix/blob/5b6ae3aafccb1158cd91f2c4eb83d394e45ab587/knowledge-base/NATIVE-TOOL-CONTRACTS.md) were retrieved. That document details static configuration contracts for Pi, Antigravity CLI and Grok Code. It is not evidence of a directly equivalent user-authored Claude/Codex reachability assertion runner. It also does not prove one is absent elsewhere in agnix. Exercising competitor tools and testing usefulness on two real repositories remain open gates.
