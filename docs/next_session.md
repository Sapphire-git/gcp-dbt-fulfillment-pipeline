# Next session — December 7, 8 AM IST

Verify the December 6 noon branch, stacked pull request and hosted checks
before editing. Keep all execution offline and retain the December 9–10
feature completion and December 12 acceptance handoff targets.

| Proposed commit | Purpose and dependencies | Validation and definition of done |
| --- | --- | --- |
| feat: generate mart evidence query commands | Extend the reader evidence workflow from landing counts to the three documented marts using the sandbox dbt target. Depends on the model grain and sandbox inputs. | Check all three qualified relations and stable result ordering with offline tests. Emit only reviewable commands. |
| feat: compare captured mart results with fixture expectations | Check warehouse captures against the local demo at the documented cutoff. Depends on the mart output columns and fixed fixture results. | Use synthetic captures to cover known matches, missing rows and KPI differences. Return a failing status on a mismatch. |
| ci: retain the deterministic offline acceptance report | Preserve the canonical demo output for PR reviewers. Depends on the existing acceptance demo and offline CI. | Run the demo twice, compare outputs, and verify workflow syntax and artifact path before publication. |
| docs: connect mart evidence to the final handoff checklist | Tie the new CLI and CI evidence to the relevant acceptance gates. Depends on the preceding commands and checks. | Rehearse the documented commands with fixtures, verify links, and record each outstanding warehouse or review gate. |
