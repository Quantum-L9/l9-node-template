# INTEGRATION_TODO.md

> Generated: 2026-06-18
> Plan: Einesium Integration v2
> No open items.

---

## TODO-001 - Auto-merge Branch Ruleset (withdrawn 2026-12-29)

This item asked an administrator to turn on GitHub auto-merge and a branch
ruleset so that `.github/workflows/auto-merge-dependabot.yml` could merge
Dependabot pull requests without a person.

It is withdrawn. The operator, 2026-12-29: "Dependabot was never authorized to
automerge". The workflow is removed, and a person merges every Dependabot pull
request. Do not turn on `allow_auto_merge` for it.

Quantum-L9's own version pins are different: the binding engine in
`Quantum-L9/l9-ci-core` merges its own proposals once their proof is green
(`docs/CONVERGENCE.md`, "Auto-merge (MC-A545)"). It needs nothing from this
repository's settings. The record is
[`docs/campaigns/ADOPT-12-27/lanes/PINS.md`](docs/campaigns/ADOPT-12-27/lanes/PINS.md).
