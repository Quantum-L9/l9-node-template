# PINS: Quantum-L9's own version pins merge themselves

Campaign ADOPT-12-27, lane PINS, ledger L-24 [AD-PINS-4]. Coordinator:
session_0144YsS3eQf98sKWVnAN8KvG.

## Decision

The operator, 2026-12-29: "l9 autonomous pin moves? Those need to start getting
auto merged." and "Dependabot was never authorized to automerge".

- Pull requests by `repo-birth[bot]` titled `chore(binding): ...` merge
  themselves once their own proof is green.
- Dependabot pull requests never merge automatically.

## The engine's rule

`Quantum-L9/l9-ci-core` `docs/CONVERGENCE.md`, "Auto-merge (MC-A545)", and
`tools/l9_bindings/converge.py` `_merge_ready`. The engine merges its own open
proposal when every member binding has `auto_merge` true, the head is current
with main, and the proof holds on that head:

- main names a required check: GitHub reports the pull request `clean`. A red
  check that is not required still makes it `unstable`, which refuses.
- main names none: at least one workflow run on the head is green, none is
  running or red, and GitHub reports `clean`. No run is never proof.

## Items

One pull request per repository. No pin is typed by hand, no check is removed
without its successor named, and Dependabot pull requests are left alone.

### 1. l9-node-template: Dependabot auto-merge

`.github/workflows/auto-merge-dependabot.yml` was enabled (added 2026-06-17 in
pull request 7). It merged 12 Dependabot pull requests as
`github-actions[bot]` from 2026-06-17 to 2026-08-05: 13, 15, 22, 23, 25, 27, 29,
33, 36, 40, 42 and 44. Its runs since late August that tried to arm a merge
failed, and the repository's `allow_auto_merge` is off today; it merged nothing
more. No open Dependabot pull request has auto-merge armed.

Removed, together with the open item that asked for the setting to be turned
back on (`INTEGRATION_TODO.md` TODO-001). It verified nothing, so it has no
successor.

### 2. LLM-Router (Core pin)

Three callers name Core workflows retired on 2026-10-22 (l9-ci-core `06a7058`),
and `l9-analysis` passes no `provider-version`, which Core's `invoke-sdk` now
requires. Repair in the LLM-Router pull request.

### 3. l9-dependency-template (Core pin)

The same `l9-analysis` cause, a return type that tenacity 9.2 made wrong,
unlinted runner scripts, and a Node workflow in a repository with no Node
package. Repair in the l9-dependency-template pull request.

### 4. Mack-5.0 (gate-sdk and memory pins)

No workflow runs there, so nothing proves a proposal. Its own test suite was
also red on main. Repair in the Mack-5.0 pull request.

### 5. IdeaOS (gate-sdk pin)

The SDK is used: `src/ideaos/eie_provider.py` imports
`constellation_node_sdk.gate`. The binding is therefore not retired. The
proposal fails the repository's own `make validate`, because the revision is
written a second time in `.l9/sdk-compatibility.yaml`, which the engine does
not write. Repair in the IdeaOS pull request.

### 6. L9-Ops-MCP (read only)

The Protected Files Gate in `08-L11-CI-WORKFLOW-v3.3.yaml` refuses the files an
engine proposal has to change. Reported to the coordinator, not changed here.
