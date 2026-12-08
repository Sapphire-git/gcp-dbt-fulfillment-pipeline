# Development log

## Day 1 — November 28, 2026

- [a8cf903](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/a8cf9039c7c8abccb83e18bfb8669887d785138f) Defines business requirements, source grains, KPI rules and acceptance gates. GitHub verification confirmed the head and one changed file.
- [6596cf9](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/6596cf96dd4e0c0102f93ed3d4d596a49ce0e291) Documents batch architecture, replay strategy and release milestones. GitHub verification confirmed the head and three changed files.
- This commit adds repository instructions, artifact exclusions and the next session plan. Its SHA is available in Git history and the day-end report.

The foundation milestone is complete once this commit is published. Pipeline acceptance gates remain open. No runtime tests or cloud operations were needed for the documentation and repository setup. No defects encountered in the validated changes.

## Day 2 — November 28, 2026 (early rerun)

This was a separate development session after Day 1 on the same IST calendar date. The work covered source fixtures and offline ingestion validation.

1. [`dc699e7`](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/dc699e75be95fc701261c8b578feec25ecd45b18) `feat: generate deterministic fulfillment source fixtures` adds the fixture CLI in `ingestion/fixtures.py`. A seeded generator produces repeatable orders, carrier events and returns so late arrivals, duplicate versions and invalid rows can be replayed locally. Two seed-42 CLI runs produced byte-identical exports.
2. [`cbc09ff`](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/cbc09ff271b284da32540b05ab23094845a216b5) `feat: validate ingestion records and quarantine rejects` adds the validator CLI in `ingestion/validate.py`. It routes valid records and traces invalid records to their source line with reason codes and raw input. The CLI reconciled 10 input lines to 6 accepted and 4 quarantined.
3. [`e2dced7`](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/e2dced72e1500990b9af40c99223b744208d96cf) `test: verify source fixtures and validation contracts` adds five offline tests in `tests/test_ingestion.py`. `python3 -m unittest discover -s tests -v` passed. It covers repeatability, reconciliation and reject provenance, retention of late and duplicate versions, required fields and strict types, and protection of existing outputs.
4. `docs: record Day 2 validation and plan ingestion replay` documents the CLI and results in the README, updates the roadmap and hands off historical loading and incremental replay. Review included checking the README command sequence and `git diff --check`.

The foundation milestone is complete and the fixtures and ingestion milestone has offline validation evidence. Zero of the six end-to-end acceptance criteria are fully satisfied (0%). Each still requires downstream integration, modeling, orchestration or deployment evidence. No source-contract defects surfaced in the checks. The validator processes bounded local fixtures and leaves version resolution for the loading layer. Cloud integration tests remain pending approved access. See the [next-session plan](next_session.md).

## Day 3 — November 29, 2026

**Status: complete for offline development.** The work is on the Day 3 feature branch for review. Main and cloud environments were left untouched.

| Verified commit | What changed | Why it was needed | How it was implemented and validated |
| --- | --- | --- | --- |
| [`df183e5e6364bcf38d75ee2a3aad1a67f15ab5dc`](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/df183e5e6364bcf38d75ee2a3aad1a67f15ab5dc) | Historical loading and batch manifests in `ingestion/load.py`. | Retries need immutable identity and traceable rejects. | Snapshots inputs, hashes them and atomically writes SQLite records, rejects and counts. Five tests passed. A separate check verified independent fixture manifests match and changed bytes under the same ID are rejected. |
| [`96f534b47a651959baec427fa6bd74897480ad85`](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/96f534b47a651959baec427fa6bd74897480ad85) | Incremental windows and watermarks in `ingestion/fixtures.py` and `ingestion/load.py`. | Late arrivals and duplicate versions need repeatable results. | The loader applies a per-source overlap and commits watermarks with data. Five tests passed and both CLI batches loaded, reconciling ten raw rows to six accepted versions and four rejects. |
| [`2756aa99645ba960988922489416afc53ea66d3c`](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/2756aa99645ba960988922489416afc53ea66d3c) | Replay integration tests in `tests/test_load.py`. | Recovery needs evidence that a rejected batch leaves no partial state. | Seven tests passed. Full and split loads produced the same four target records. Tests also checked identical replay state, conflict rejection, a late order correction, quarantine counts and rollback followed by retry. |

The documentation commit also adds the README replay commands, this evidence,
and the sequenced Day 4 plan. Its SHA is recorded in Git history. The offline
replay milestone has evidence. Zero of six end-to-end acceptance gates are
fully closed because KPI replay, dbt, orchestration and deployment evidence
remain pending. Cloud smoke tests require approval. No cloud resources were
used. See [Day 4](next_session.md).

## Day 4 — November 29, 2026 (early run)

**Status: complete for offline development.** Day 3 was merged in PR #1 before this session.

- [11147c73ff6d6c4b84ccdad6d97e74226398b163](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/11147c73ff6d6c4b84ccdad6d97e74226398b163) Define raw BigQuery landing schemas. Maps all three Python source contracts to explicit BigQuery JSON schemas and documents batch metadata, UTC partitions and reconciliation. The offline field and type comparison passed.
- [9c69dbe4dd4384a7ede26a9d74619dd18343932b](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/9c69dbe4dd4384a7ede26a9d74619dd18343932b) Initialize dbt and declare landing sources. Adds the dbt project, BigQuery profile example and source configuration so models can address environment-specific landing tables. Static validation found all three source declarations. The dbt adapter was unavailable in this session.
- [3e60e7c80aca35756920a1a071dd060db8910d26](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/3e60e7c80aca35756920a1a071dd060db8910d26) Model canonical staging records. Adds one staging view per source. Window functions select the latest version per business key and use the canonical payload for timestamp ties. Six SQLite fixture checks passed across both insertion orders.

The handoff updates the README, roadmap and Day 5 plan. Zero of six end-to-end acceptance gates are fully closed. SQLite checks cover row selection. dbt parsing and BigQuery execution remain pending. No cloud resources were used.

## Day 5 — November 30, 2026, 8 AM IST

**Status: complete for offline development.** Delivery models passed offline
checks. The dbt BigQuery adapter download timed out initially and succeeded on retry.
Warehouse execution remains open pending approved access.
The verified base was main at 2281d2e after PR #2. No open issues or PRs were
returned at session start.

| Verified commit | Change and rationale | Actual checks |
| --- | --- | --- |
| [4b699999b37ba47eeaca544e36bb830483f0866d](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/4b699999b37ba47eeaca544e36bb830483f0866d) | Defines required staging fields and keys in `dbt/models/staging/contracts.yml`. A singular test in `dbt/tests/stg_orders_unique_line.sql` checks order-line grain. | JSON syntax check and 7 Python tests passed. dbt tests were declared and remain unrun. |
| [aba985526b565ad518eb206bf25068d3b6135676](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/aba985526b565ad518eb206bf25068d3b6135676) | Adds `int_order_delivery.sql` and fixtures in `tests/test_delivery.py`. Aggregates order lines and selects the earliest valid full-order delivery event to avoid counting partial shipments. | 8 Python tests passed, covering partial events, duplicate signals, pre-order timestamps and absent promises. |
| [1f2d1c62bdcf7dfc64924ec7a1d41652bc706fe2](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/1f2d1c62bdcf7dfc64924ec7a1d41652bc706fe2) | Adds `mart_daily_delivery.sql` and a reconciliation test. Groups by UTC delivery date, excludes unknown promises from the rate and averages elapsed seconds across deliveries. | 9 Python tests passed. The fixture reconciles a 50% rate, a zero-denominator date and lead times. SQLite uses a test function for BigQuery timestamp arithmetic. |

This handoff updates the README, roadmap and [noon plan](next_session.md).
Zero of six end-to-end acceptance gates are fully closed. Overdue tracking,
mature return cohorts, orchestration and end-to-end verification remain open.

A clean `dbt parse` passed with dbt Core 1.12.7 and BigQuery adapter 1.9.2.
The manifest contained 3 sources, 5 models and 21 declared tests. Parsing ran
without warehouse queries. The declared dbt data tests still require warehouse execution.

## Day 5 — November 30, 2026, noon IST

**Status: complete for offline development.** Resumed from PR #3 at 873dff1,
with five verified morning commits and no open issues. The noon branch depends
on PR #3. No cloud operations were used.

| Verified commit | Change and rationale | Actual checks |
| --- | --- | --- |
| [d0f9a3c2df1d4a1d0ecbdfc454b7e6aeeca2d531](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/d0f9a3c2df1d4a1d0ecbdfc454b7e6aeeca2d531) | Adds `fulfillment_as_of.sql`, `mart_overdue_orders.sql` and a delivery fixture. Compares promise and completion timestamps to a supplied UTC cutoff for repeatable backlog reporting. | 10 Python tests passed, including future completion, missing promises and exact boundaries. |
| [f87de91c23b8e26852021953efe350765ae983b2](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/f87de91c23b8e26852021953efe350765ae983b2) | Adds `mart_return_cohorts.sql` and `test_returns.py`. Sums qualifying returns per line before grouping mature cohorts by UTC date and product, keeping ordered units from being counted twice. | 11 Python tests passed. The fixture reconciled 3 returned units out of 8 ordered and excluded immature and out-of-window records. |
| [84b76fdc13714a5ef566000db35b4ab9e651e5c3](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/84b76fdc13714a5ef566000db35b4ab9e651e5c3) | Adds model YAML and two singular dbt tests for composite return cohort grain and return-to-order-line integrity. | 11 Python tests passed. Two clean dbt parses, with and without the cutoff variable, each found 3 sources, 7 models and 32 declared tests. Used dbt Core 1.12.7 and BigQuery adapter 1.9.2. |

The handoff commit documents the cutoff rules, model status, and four sequenced
[December 1 tasks](next_session.md). Zero of six end-to-end acceptance gates
are fully closed. Remaining work includes integrated KPI replay, orchestration,
CI, the runbook and warehouse execution pending approved access. See Git history
for the handoff commit.

## Day 6 — December 1, 2026, 8 AM IST

Resumed from the verified cohort branch at ff7c1a4. Delivery PR #3 had
merged and cohort PR #4 remained open. GitHub returned no open issues.
The new feature branch builds on PR #4.

| Verified commit | Change and rationale | Actual checks |
| --- | --- | --- |
| [dbc16608d0f13cd83284b621c095d9d9567eddb2](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/dbc16608d0f13cd83284b621c095d9d9567eddb2) | Adds `tests/test_pipeline.py` to reconcile the same three mart queries against canonical SQLite rows from full and incremental loads. Replaying the delta produced the same KPI rows. | 12 Python tests passed. Delivery lead time was 176,400 seconds, overdue count was zero and the return rate was 25%. |
| [8a7449f34cdb64334a3aab4a0529ee7ee4d51817](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/8a7449f34cdb64334a3aab4a0529ee7ee4d51817) | Adds `orchestration/replay.py` and `tests/test_replay.py` for date-ordered local replay, input preflight and bounded SQLite lock retries. A failed batch stops subsequent batches. | 14 Python tests passed, including retry exhaustion and successful rerun. |

The recovery runbook describes the CLI sequence. Two invocations produced
byte-identical manifest output under `cmp`. The README and roadmap now
point to the local recovery evidence. Zero of six end-to-end acceptance
gates are fully closed. Airflow execution, approved warehouse execution
and final acceptance remain pending. No cloud operations were performed.
See the [noon plan](next_session.md).

[722652b949c07978ae27d6ba401a43ec102acc28](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/722652b949c07978ae27d6ba401a43ec102acc28) adds
`.github/workflows/offline-validation.yml` to run the Python suite and a
credential-free dbt parse on pull requests and main. The workflow YAML
parsed locally and all 14 Python tests passed. Hosted CI was pending when
this evidence was recorded.

**Day status: complete for the morning offline scope.** The noon session
is pending. See Git history for this documentation commit.

## Day 6 — December 1, 2026, noon IST

**Day status: complete for the planned offline scope.** Resumed the
verified morning head d465e84 with four morning commits. No open issues
were returned. The morning [GitHub Actions run](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/actions/runs/46561991151)
passed. Noon work is in [PR #6](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/pull/6),
stacked on PR #5.

| Verified commit | Change and rationale | Actual validation |
| --- | --- | --- |
| [45fb8e586b58c6d177417fc71ed423b1cfb216f5](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/45fb8e586b58c6d177417fc71ed423b1cfb216f5) | `tests/test_range_recovery.py` exercises a second-batch rejection through the CLI so partial success and recovery can be verified. | 15 tests passed. The failed database matched the first-batch-only reference. The recovered database and manifests matched a clean full-range run. |
| [365a502aa9e4b2ab5a428b17b20a3b26b03f1fe1](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/365a502aa9e4b2ab5a428b17b20a3b26b03f1fe1) | `demo/acceptance.py` and `demo/kpis.py` generate an isolated fixture run and reuse the mart SQL compatibility layer. Model tests share that layer. | 16 tests passed. Two CLI runs emitted identical JSON with 4 quarantined rows, 1 on-time delivery, 176,400 seconds lead time, 0 overdue orders and a 25% return rate. |
| [51e7bfaa3c951849037b16f70d23a125f1b82401](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/51e7bfaa3c951849037b16f70d23a125f1b82401) | `docs/interview_preparation.md` explains transaction boundaries, lock handling, manifest conflicts and BigQuery release evidence. | Reviewed against the runner and loader and ran `git show --check`. |

The handoff commit adds the [acceptance matrix](acceptance.md), updates the
README and roadmap, and records the [December 2 plan](next_session.md).
Two of six gates are verified. Airflow execution, a direct late-correction
KPI check, approved warehouse execution and cloud deployment guidance
remain open. No cloud resources were used. See Git history for the handoff
commit and the final write-up for post-publication CI status.

## Day 7 — December 2, 2026, 8 AM IST

**Day status: complete for the morning offline scope.** Noon work is pending.
Resumed from PR #6 at bd00452 after its offline workflow passed. GitHub
returned no open issues. [PR #7](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/pull/7)
is stacked on PR #6.

| Verified commit | Change and rationale | Actual validation |
| --- | --- | --- |
| [0a327e7e4dff4662e98fd52eff886f9442a306a2](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/0a327e7e4dff4662e98fd52eff886f9442a306a2) | `tests/test_pipeline.py` compares historical and corrected KPI rows at a common cutoff to verify that a late correction reaches the mart. | 16 tests passed. The return rate moved from 1/3 to 1/4, delivery and overdue rows matched, and four invalid rows were quarantined. |
| [097ef33b8360741aa2eb8c2e3f0d1617fcedaab6](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/097ef33b8360741aa2eb8c2e3f0d1617fcedaab6) | `orchestration/dags/local_replay.py` and `orchestration/requirements-airflow.txt` wrap bounded replay in a manually triggered two-task DAG with worker-local storage. | Airflow 3.2.2 imported the DAG and exposed both tasks with no schedule. The base suite passed all 16 tests. |
| [9321a4778cbbe8a0648b01e37a8396c604e52f19](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/9321a4778cbbe8a0648b01e37a8396c604e52f19) | `tests/test_airflow_replay.py` exercises the real local Airflow task runner so replay failures cannot report success. | All 17 tests passed with the Airflow integration enabled and upstream Python 3.12 constraints. An oversized range and a missing batch each left the success task upstream-failed. A valid run created the replay database. |

This documentation commit updates the README, runbook, milestone evidence and
[noon plan](next_session.md). The documented two-day Airflow CLI smoke test
passed and the default suite passed 16 tests with one opt-in skip.
Unconstrained dependencies failed during task startup. The upstream
constraints resolved the failure. Three of six acceptance gates are
verified. Hosted Airflow validation and approved warehouse execution remain
open. No cloud resources were used.

## Day 7 — December 2, 2026, noon IST

**Day status: complete for the planned offline scope.** Resumed the four
morning commits from PR #7 at 422afbe after its [offline CI passed](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/actions/runs/46797113463).
GitHub returned no open issues. [PR #8](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/pull/8)
is stacked on PR #7.

| Verified commit | Change and rationale | Actual validation |
| --- | --- | --- |
| [3c2391e478230c41cb7fb0ca5484f224d29877e3](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/3c2391e478230c41cb7fb0ca5484f224d29877e3) | `.github/workflows/offline-validation.yml` adds a separate credential-free Airflow job with Python 3.12 constraints and a temporary metadata database. | Workflow YAML parsed. A fresh constrained install, metadata migration and targeted replay test passed locally. |
| [d50e898d5ea1b77948c3426939801110f8cb4928](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/d50e898d5ea1b77948c3426939801110f8cb4928) | `docs/warehouse_deployment.md` defines the sandbox, artifact layout, identity scopes and reconciliation prerequisites. | Compared all four environment variables and all three table schemas with the profile and source declarations. |
| [8a51b73c819e865c515a4f531c5a675e31ef1e58](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/8a51b73c819e865c515a4f531c5a675e31ef1e58) | Extends the deployment guide with a fixed-cutoff dbt build, expected KPI evidence and cost review. | Checked build flags with dbt help. A clean cutoff parse found 3 sources, 7 models and 32 declared tests. BigQuery execution remains pending. |

The handoff updates README, the roadmap, the evidence matrix and the
[December 3 plan](next_session.md). The offline demo reconciled the expected
delivery, overdue and return rows. The default suite passed 16 tests with one
opt-in skip. The morning and noon scopes account for eight commits including
this handoff. Three of six acceptance gates had confirmed evidence when the
log was written. Hosted Airflow checks were still running. No cloud operations
were performed. The local artifact publisher and approved warehouse checks
remain open.

## Day 8 — December 3, 2026, 8 AM IST

**Day status: complete for the morning offline scope.** Started from PR #8
at 5ab86ee after its offline and Airflow jobs passed. GitHub returned no
open issues. [PR #9](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/pull/9)
is stacked on PR #8.

| Verified commit | Change and rationale | Actual validation |
| --- | --- | --- |
| [1e58e77bb8a4c74336f5cf77c968e901b90380fa](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/1e58e77bb8a4c74336f5cf77c968e901b90380fa) | `warehouse/landing/export.py` projects the ingestion contracts into landing fields and retains the original canonical JSON for deterministic tie-breaking. | Checked fixture rows against all three schema field sets, including extra fields preserved inside canonical payload and the exact UTC load timestamp. |
| [a9e2caebbaf287215a7f1cd85e7f6d8f03db2271](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/a9e2caebbaf287215a7f1cd85e7f6d8f03db2271) | The exporter snapshots input bytes, emits accepted and quarantine JSONL and records per-source hashes and counts. A single directory rename exposes the completed package. | Ran the incremental CLI and observed two accepted rows and four rejects. The default suite passed 16 tests with one opt-in skip. |
| [a7333dd36ce9c250d38d37798ccbb0cdd8cfbf42](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/a7333dd36ce9c250d38d37798ccbb0cdd8cfbf42) | `tests/test_landing_export.py` verifies artifact integrity and replay to catch partial publication and overwrite regressions. | 18 tests passed with one opt-in skip. A simulated write failure left no public batch and recovered on retry. Identical retries preserved bytes and modification times. Changed inputs were rejected. |

The documentation commit records the local command, updates acceptance and
the roadmap, and gives the [noon plan](next_session.md). The documented
command reproduced the delta counts. Four of six gates have evidence.
Remote publishing and approved BigQuery validation remain open. No cloud
operations were performed.

## Day 8 — December 3, 2026, noon IST

**Day status: complete for the planned offline scope.** PR #9 was verified at
5582282 with both hosted jobs passing. [PR #10](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/pull/10) is stacked
on PR #9. GitHub returned no open issues.

| Verified commit | Change and rationale | Actual checks |
| --- | --- | --- |
| [8db86553f95fcba120328da2a9afd15345ab5efc](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/8db86553f95fcba120328da2a9afd15345ab5efc) | `warehouse/landing/export.py` and `warehouse/landing/verify.py` record file digests and check package completeness, counts and batch metadata before plans can use the files. | 18 tests passed with one opt-in skip. The planner smoke test exercised the verifier on a newly generated full package. |
| [a245538ce8f5a6fce6f1fac0caf8971a45a74c0e](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/a245538ce8f5a6fce6f1fac0caf8971a45a74c0e) | `warehouse/landing/plan.py` derives object names, table names, explicit schemas and deterministic proposed job IDs locally. Zero-row sources are skipped and quarantine stays local. | The full fixture CLI generated three plans with expected counts of 3 orders, 2 carrier events and 1 return. |
| [c6a640f136762f41e6907cb222975c83c3760979](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/c6a640f136762f41e6907cb222975c83c3760979) | `tests/test_deployment_plan.py` covers history and delta mappings, stable reruns, distinct job IDs and blocking altered or missing artifacts. | 20 tests passed with one opt-in skip. |

The documentation commit updates the README, deployment guide, acceptance,
roadmap and [December 4 plan](next_session.md). The documented delta command
generated two jobs of one row each. Older packages require regeneration in a
fresh output directory to add digests. Acceptance remains at four of six gates.
Durable publication and approved cloud testing remain open. No cloud
operations were performed. The two sessions account for eight commits
including this handoff.

## Day 9 — December 4, 2026, noon IST

**Day status: complete for the planned offline scope upon publication of this handoff.**
The 8 AM session prepared three commits locally and was interrupted before
publishing them. Noon verified that the feature branch still pointed at
PR #10, whose hosted offline workflow passed, then resumed those changes.
No open GitHub issues were found.

| Verified commit | Change and rationale | Actual checks |
| --- | --- | --- |
| [dbf346d512fef541eacad4ba08589c6927ab7a70](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/dbf346d512fef541eacad4ba08589c6927ab7a70) | `warehouse/landing/plan.py` and `state.py` bind the verified manifest and deployment target to one batch in SQLite to prevent a retry from changing the plan. | 20 tests passed, one opt-in skip. |
| [7ee3c89931e0b76615b2e22a244dc98f6ad9bdee](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/7ee3c89931e0b76615b2e22a244dc98f6ad9bdee) | `warehouse/landing/state.py` reconciles destination, location and rows in a transaction and returns only pending jobs. | 20 tests passed, one opt-in skip. |
| [2caa430d06d22703c20d46d6c38c43340bfb12dc](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/2caa430d06d22703c20d46d6c38c43340bfb12dc) | `tests/test_publication_state.py` tests interrupted retries, conflicting receipts and zero-row source skipping with an on-disk registry. | 22 tests passed, one opt-in skip. |

This handoff documents the registry, updates the roadmap and sequences the
[December 5 plan](next_session.md). Both targeted tests and the whitespace
check passed. Four of six acceptance gates are verified. A remote execution
adapter and approved BigQuery execution remain pending. No cloud operations
were performed.

## Day 10 — December 5, 2026, 8 AM IST

**Day status: complete for the planned offline scope upon verified push.**
Started from PR #11 at 32b1e76 after its hosted offline workflow passed.
PR #12 defines offline acceptance plus a configurable cloud handoff. This
branch applies its acceptance criterion while preserving the stacked history.

| Commit | Change and rationale | Actual checks |
| --- | --- | --- |
| [83ee4a8f7fb28e52d78f57ef9bbf27072ee6c164](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/83ee4a8f7fb28e52d78f57ef9bbf27072ee6c164) | `warehouse/landing/clients.py` defines replaceable storage and load interfaces and a typed receipt. | Local discovery passed 22 tests with one opt-in skip. Whitespace check passed. |
| [28d8caa7895cf3c7fe34b512fbba6c9165afab84](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/28d8caa7895cf3c7fe34b512fbba6c9165afab84) | `warehouse/landing/executor.py` checks bytes against planned digests and records each matching receipt to resume pending loads safely. | Local discovery passed 22 tests with one opt-in skip. Whitespace check passed. |
| [0c563fa3995ba3ffb24589e4c55acbb1944aa61a](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/0c563fa3995ba3ffb24589e4c55acbb1944aa61a) | `tests/test_publication_executor.py` simulates interrupted uploads, lost load responses and conflicts to verify resumed execution and readiness. | Local discovery passed 24 tests with one opt-in skip. Whitespace check passed. |

The documentation commit records recovery instructions and the [noon plan](next_session.md).
Four of six acceptance gates have verified evidence. Cloud adapters, setup and
handoff validation remain open. No cloud operations were performed.

## Day 10 — December 5, 2026, noon IST

**Day status: complete for the planned offline scope upon verified publication of this handoff.**
Resumed from PR #13 at b88ea2b after its hosted offline workflow
[passed](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/actions/runs/47468029690).
GitHub returned no open issues.

| Verified commit | Change and rationale | Actual checks |
| --- | --- | --- |
| [b089abc5b2b7cefe7af0ac03f13f2218bbf2160f](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/b089abc5b2b7cefe7af0ac03f13f2218bbf2160f) | `warehouse/landing/gcs.py` uses create-only writes and compares SHA-256 on collision so retries cannot replace a landing object. | 25 tests passed, one opt-in skip. Mock tests cover create, reuse and conflict. Whitespace check passed. |
| [33e2c260ed20642ee1c975d099f7ce52a739692a](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/33e2c260ed20642ee1c975d099f7ce52a739692a) | `warehouse/landing/bigquery_load.py` recovers load jobs by planned ID and validates configuration and row counts, preventing duplicate append attempts after a lost response. | 28 tests passed, one opt-in skip. Mock tests cover submission, collision, lost response and mismatches. Whitespace check passed. |
| [85a66e05d9ae832c32db811a2ba05dfc7476c500](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/85a66e05d9ae832c32db811a2ba05dfc7476c500) | `warehouse/landing/publish.py` exposes local planning by default and requires explicit execution and a durable registry for cloud clients. `warehouse/requirements-cloud.txt` pins the optional SDKs. | CLI help worked. 29 tests passed, one opt-in skip. Mock CLI checks cover both modes and missing registry rejection. Whitespace check passed. |

This handoff updates README, deployment, roadmap, acceptance and the
[December 6 plan](next_session.md). The documented delta command produced two
one-row plans and kept four rejects local. The full default suite passed 29
tests with one opt-in skip. Four of six acceptance gates are verified. Runnable
sandbox setup and dbt and Airflow handoff checks remain open. No Google Cloud
operations were performed.

## Day 11 — December 6, 2026, 8 AM IST

**Day status: complete for the planned offline scope upon publication of this handoff.**
Started at PR #14 head `8a03371` after its
[hosted offline workflow passed](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/actions/runs/47489846194).
No open issues were returned.

| Verified commit | Change and rationale | Actual checks |
| --- | --- | --- |
| [8e38fc664b2e9c71237c587eff633b08923b20b5](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/8e38fc664b2e9c71237c587eff633b08923b20b5) | `warehouse/setup_sandbox.py` and `tests/test_sandbox_setup.py` build a six-command plan with a private bucket, two datasets and three daily-partitioned tables. Explicit execution is required so readers can review the target first. | The stub test passed for plan-only behavior, all schemas and location. The documented plan printed six commands. |
| [713914c300bba9878b8873f686dd46d188a37e09](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/713914c300bba9878b8873f686dd46d188a37e09) | `warehouse/build_sandbox.py` and `tests/test_sandbox_build.py` verify two fixture plans and gate the fixed-cutoff dbt build on registry receipts. | Stub checks passed for a pending incremental receipt, the fixed cutoff and a failing dbt subprocess. Real fixture packages worked in plan mode. |
| [0041e6b8494b7212dc7d26571467b7b2a4651dc4](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/0041e6b8494b7212dc7d26571467b7b2a4651dc4) | `docs/runbook.md` describes local Airflow inputs, task completion and the separate publication retry path. | Checked documented variables and task IDs against DAG source. Both bounded replay tests passed. |

The handoff documents reader commands in README and the deployment guide,
updates the acceptance matrix and records the [noon plan](next_session.md).
The fixture acceptance demo completed and the default suite passed 31 tests
with one opt-in skip. Four of six acceptance gates are verified. Warehouse dbt
results and fully rehearsed handoff evidence remain open. No Google Cloud
operations were performed.

## Day 11 — December 6, 2026, noon IST

**Day status: complete for the planned offline scope upon publication of this handoff.**
The four morning commits are on PR #15 at `b03d2ab`. The
[hosted offline workflow passed](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/actions/runs/47599158778).
No open GitHub issues were returned.

| Verified commit | Change and rationale | Actual checks |
| --- | --- | --- |
| [8413a28564705c808c17d731a4085c52f30db5bc](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/8413a28564705c808c17d731a4085c52f30db5bc) | `tests/test_sandbox_handoff.py` joins real fixture packages, SQLite receipts and the dbt launcher to test the full offline readiness gate. | The integration test blocked dbt after a lost delta load response and allowed one dbt invocation after recovery with five unique load jobs. |
| [5aaf264cf25576be61da90b0532aff55605cf530](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/5aaf264cf25576be61da90b0532aff55605cf530) | `warehouse/landing/reconcile.py` and `tests/test_reconciliation.py` derive parameterized count commands from verified package plans, including sources skipped by publication. | Checked qualified tables, batch parameters, and counts of 2/1/1 for history and 1/1/0 for delta in orders/carrier/returns order. |
| [a6d1a81b31c451725bd49b5ddb69e2685401d5f7](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/a6d1a81b31c451725bd49b5ddb69e2685401d5f7) | `warehouse/landing/check_counts.py` and `tests/test_check_counts.py` compare saved BigQuery count results offline and signal mismatches. | Verified string counts, zero, mismatch status, and rejection of a boolean count. |
| [01549a6b964684882e0e412b03f953ce4a6c098b](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/01549a6b964684882e0e412b03f953ce4a6c098b) | `docs/sandbox_evidence.md`, deployment guide and README define evidence for all six gates and show capture and comparison steps. | Ran both documented plans against generated fixtures, obtained six matches using simulated captures, and compared two identical demo outputs. |

This handoff updates the roadmap, acceptance matrix and [December 7 plan](next_session.md).
The default suite passed 34 tests with one opt-in Airflow skip. Four of six
acceptance gates are verified. Warehouse model tests and live smoke results
remain unverified. No Google Cloud operations were performed.

## Day 12 — December 7, 2026, 8 AM IST

**Day status: complete for the planned offline scope upon publication of this handoff.**
Started from PR #16 at `20e0aa1` after the
[hosted offline workflow passed](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/actions/runs/47618969853).
No open GitHub issues were returned.

| Verified commit | Change and rationale | Actual checks |
| --- | --- | --- |
| [03ec8b8993c19780421808698ebfae05792265c4](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/03ec8b8993c19780421808698ebfae05792265c4) | `warehouse/mart_evidence.py` and its test emit reviewable capture commands at the published mart grains with UTC timestamp projections. | Verified all three qualified relations, grain ordering and sandbox location. |
| [c04c12d862961955a238f1b468b51b14791f8761](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/c04c12d862961955a238f1b468b51b14791f8761) | `warehouse/check_marts.py` and its test compare captured rows at the demo cutoff, with numerical tolerance for floating KPIs. `demo/acceptance.py` exposes the cutoff. | Verified all marts matched a simulated capture and that a changed KPI and missing cohort produced a failing status. |
| [dbbb7964bbc57e3e87408dbbf24cab82a8abae78](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/dbbb7964bbc57e3e87408dbbf24cab82a8abae78) | The offline workflow compares two demo runs and retains the reference for reviewers. | Parsed YAML, ran the comparison step locally and verified its report path and nonempty output. |
| [9e3d90af85e654bff4bf428761a8d787d52a9ad8](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/9e3d90af85e654bff4bf428761a8d787d52a9ad8) | `tests/test_mart_evidence_flow.py` connects generated SQL projections to comparison input to catch schema drift. | Ran all three projections in SQLite using fixture rows and a timestamp stub. The comparison passed. |
| [100e01d8aa5bdc0a84dbcc2c6d236db9d8d2e606](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/100e01d8aa5bdc0a84dbcc2c6d236db9d8d2e606) | README and `docs/sandbox_evidence.md` show how to generate, save and compare mart evidence. | Ran the command generator and all three mart checks locally. |

This handoff updates the roadmap, acceptance matrix and [noon plan](next_session.md).
The default suite passed 37 tests with one opt-in Airflow skip. Four of six
acceptance gates are verified. Warehouse model tests and live smoke evidence
remain unverified. No Google Cloud operations were performed.

## Day 12 — December 7, 2026, noon IST

**Day status: complete for the planned offline scope upon publication of this handoff.**
PR #17 at `696c1ed` passed its
[hosted offline workflow](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/actions/runs/47736424884).
The `fulfillment-acceptance` artifact was listed for that head. No open
GitHub issues were returned.

| Verified commit | Change and rationale | Actual checks |
| --- | --- | --- |
| [2b4738f0a606f9b233f85c957e246c0e157c24c1](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/2b4738f0a606f9b233f85c957e246c0e157c24c1) | `warehouse/check_dbt_build.py` summarizes same-invocation manifest and run-results evidence to expose missing models and nonpassing tests. | Tested complete synthetic evidence, missing nodes/results, a failed data test and mismatched invocation IDs. |
| [cff96ab02af9f7f580bcf259216e284d9aab9dca](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/cff96ab02af9f7f580bcf259216e284d9aab9dca) | `warehouse/evidence_index.py` hashes 19 required files in sorted order so omissions are visible before delivery. | Checked ordering, a known SHA-256 digest and rejection of an absent artifact. |
| [56bce5195c3ca1def25cf489b70bc1e4b276309e](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/56bce5195c3ca1def25cf489b70bc1e4b276309e) | Added index verification so reviewers can detect changed files against the original reference. | Verified unchanged files pass, a modified file is reported by path and a partial index is rejected. |
| [3a951286610603089b889f92d4da1e137a5e4d0b](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/3a951286610603089b889f92d4da1e137a5e4d0b) | `tests/test_reader_evidence_bundle.py` integrates generated packages, simulated captures, dbt summary and checksums to rehearse the reader flow. | A complete bundle passed. An altered delta count changed its checksum and a missing capture blocked verification. |

This handoff documents the checked commands and the [December 8 plan](next_session.md).
The default suite passed 41 tests with one opt-in Airflow skip. Four of six
acceptance gates are verified. Actual warehouse build and smoke evidence remain
unverified. No Google Cloud operations were performed.

## Day 13 — December 8, 2026, 8 AM IST

**Day status: complete for the planned offline scope upon publication of this handoff.**
PR #18 at `09b9664` passed its
[hosted workflow](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/actions/runs/47764080734)
and listed the fixture reference artifact. No open issues were returned.

| Verified commit | Change and rationale | Actual checks |
| --- | --- | --- |
| [d85b08f35782d872a921d67e56c64eae2ec3f868](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/d85b08f35782d872a921d67e56c64eae2ec3f868) | `warehouse/build_sandbox.py` and `warehouse/check_dbt_build.py` share the fixture cutoff and check it in saved run arguments so evidence from a different window fails. | Validated mapping and JSON-string argument forms, missing and incorrect cutoff, and the default suite. |
| [624c46ca6c43465cca3d8abe4baa4d96e9479227](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/624c46ca6c43465cca3d8abe4baa4d96e9479227) | `warehouse/preflight.py` uses existing target and setup helpers to list local prerequisites and review commands before publication. | Checked a valid plan, missing and modified profile, conflicting datasets and no subprocess calls. |
| [38d0ae187ac2f9823247efae1a6ad3d157a3fbb2](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/38d0ae187ac2f9823247efae1a6ad3d157a3fbb2) | `tests/test_preflight_handoff.py` feeds generated history and delta arguments through the publication and build previews and checks the mart target. | The test passed with real fixture packages. No subprocess, cloud client or registry creation occurred. |

The documentation handoff adds reader preflight instructions, the release review
order and the [noon plan](next_session.md). The default suite passed 44 tests
with one opt-in Airflow skip. Four of six gates are verified. Warehouse dbt
execution and the live smoke test remain unverified. No Google Cloud calls
were made.

## Day 13 — December 8, 2026, noon IST

**Day status: complete for the planned offline scope upon publication of this handoff.**
PR #19 at `321fe18` passed its [hosted workflow](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/actions/runs/47971297577).
GitHub listed the fixture artifact for that head. No open issues were returned.

| Verified commit | Change and rationale | Actual checks |
| --- | --- | --- |
| [f6c9a34d60260f9c7deff0de2bbfe2dbd1df7044](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/f6c9a34d60260f9c7deff0de2bbfe2dbd1df7044) | `warehouse/evidence_index.py` records optional fixture cutoff, target and supplied Git SHA so recipients can verify provenance with the checksums. | Index tests covered round-trip, matching and differing SHA, legacy index and malformed SHA. |
| [5d64e1b72b7727b4779bf503421d550c4fc5e036](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/5d64e1b72b7727b4779bf503421d550c4fc5e036) | The landing and mart planners share the positive byte-cap validator in `warehouse/query_budget.py`. | Checked both planners, preserved unbounded commands on omission and rejected invalid values. |
| [b3e855c44e74514645538b1102ca90687f2b21d7](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/b3e855c44e74514645538b1102ca90687f2b21d7) | Added opt-in dry-run command rendering for reviewing query estimates before capture. | Targeted tests checked the dry-run flag, unchanged SQL and composition with the cap. |
| [05b914ae084486a8cb377259feede42e3418c37e](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/05b914ae084486a8cb377259feede42e3418c37e) | `tests/test_reader_evidence_bundle.py` rehearses copying the 19-file synthetic bundle and checks both integrity and provenance. | The copy passed and wrong target, wrong SHA, altered capture and missing capture were detected. |
| [07bee97faf029adfebc61fdf268d710d312ffce3](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/commit/07bee97faf029adfebc61fdf268d710d312ffce3) | Fixed the mart CLI argument parser after the documented walkthrough exposed the missing options. | Added a CLI regression check for default invocation and cost flags. Reran both documented planners successfully. |

This handoff documents the budget and provenance commands and the
[December 9 plan](next_session.md). The default suite passed 48 tests with one
opt-in Airflow skip. Four of six gates are verified. Warehouse model and
smoke results remain unverified. No Google Cloud calls were made.
