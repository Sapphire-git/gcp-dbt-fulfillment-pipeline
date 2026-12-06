# Next session — December 6, noon IST

Verify the morning branch, pull request and hosted checks before editing.
Resume only work absent from the remote. Keep all validation offline.

| Proposed commit | Purpose and dependencies | Validation and definition of done |
| --- | --- | --- |
| test: exercise the sandbox handoff end to end offline | Join setup plans, generated history and incremental packages, simulated receipts and the dbt launcher. Depends on the morning commands. | Use real packages and a temporary SQLite registry with cloud clients and dbt doubled. Show incomplete readiness blocks the build and a recovered batch permits it. |
| feat: produce a warehouse reconciliation query plan | Derive per-source batch count queries and expectations from verified packages. Depends on manifest and target contracts. | Assert historical and delta queries use qualified tables, parameterized batch IDs and manifest counts including zero-row sources. |
| docs: define a sandbox acceptance evidence bundle | Give readers one procedure to capture reconciliation, dbt artifacts and KPI comparisons. Depends on the query plan and offline expected outcomes. | Walk through the steps with fixture artifacts and verify all six acceptance gates identify their required evidence. |
| docs: record reconciliation checks and sequence handoff | Consolidate verified outcomes, open gaps and the following session's plan. Depends on the preceding validation. | Verify exact remote SHAs and CI state, check links, and record the remaining acceptance criteria and done conditions. |
