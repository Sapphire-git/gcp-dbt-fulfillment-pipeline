# Acceptance evidence

The [business requirements](business_requirements.md) define six gates.
This table records the December 8 offline evidence. Final handoff requires verification on the integrated release commit.

| Gate | Status | Evidence and remaining work |
| --- | --- | --- |
| Repeatable local demo | Verified | `python3 -m demo.acceptance` ran twice with identical output. The fixture returned one on-time delivery, 176,400 seconds of lead time, zero overdue orders, and one returned unit out of four. |
| Historical and incremental replay | Verified | The loader tests compare canonical records and quarantine counts. The KPI reconciliation test compares all three mart outputs after full load, incremental load and replay. |
| Late corrections and quarantine | Verified | The seed-42 reconciliation compares three ordered units and a 33⅓% return rate before the delta with four ordered units and a 25% rate after it. Delivery and overdue results stay consistent. The delta quarantines four rows. |
| Model grain and data tests | Partial | Model documentation and local fixtures cover grain and KPI examples. Offline parse found 32 declared tests. Recheck the offline fixtures, model declarations and dbt parse on the integrated release commit. Readers can run the declared dbt tests on their own warehouse. |
| Orchestration, CI and recovery | Verified | Dated replay, retry and recovery checks passed locally. Both jobs passed in the [December 2 final workflow](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/actions/runs/46825731948). |
| Runnable cloud handoff | Partial | The [deployment guide](warehouse_deployment.md) covers landing, identity, cost controls and validation. Local packaging, immutable replay and checksum-verified load planning are verified. Mocked Storage and BigQuery adapters and the publication CLI have offline evidence. Runnable setup and the fixed-cutoff build are available with offline command checks. The integrated sandbox rehearsal passed with cloud and dbt doubles. The reader evidence procedure checked both fixture packages using simulated query results. Rehearse the documented commands on the integrated release commit using offline fixtures and doubles. |

The December 6 default suite ran 32 tests, with 31 passing and the opt-in
Airflow integration skipped locally. The documented history and delta
packages produced the expected fixed-cutoff build command in plan mode.
Google Cloud execution and warehouse dbt results remain unverified.

The noon suite ran 35 tests, with 34 passing and the opt-in Airflow test
skipped locally. Hosted validation for the morning PR passed.

The morning suite passed 37 tests with one opt-in Airflow skip. The mart
capture and comparison flow passed using SQLite and the deterministic demo.
BigQuery query execution and warehouse dbt results remain unverified.

The noon rehearsal checked a synthetic dbt build and a 19-file evidence
bundle, including altered and missing captures. These checks add offline
evidence for the runnable cloud handoff.

The December 8 morning checks cover fixture cutoff provenance and a local
preflight rehearsal against generated packages. Live warehouse checks are optional reader exercises.

The December 8 noon check verified a copied synthetic bundle against its
reviewed target, SHA and checksums. The local query plans include optional
byte caps and estimate commands. No warehouse query ran.

The [December 8 noon offline workflow](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/actions/runs/48003658372) passed. Google Cloud execution is outside project acceptance.
