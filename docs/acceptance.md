# Acceptance evidence

The [business requirements](business_requirements.md) define six gates.
This table records the December 5 noon assessment.

| Gate | Status | Evidence and remaining work |
| --- | --- | --- |
| Repeatable local demo | Verified | `python3 -m demo.acceptance` ran twice with identical output. The fixture returned one on-time delivery, 176,400 seconds of lead time, zero overdue orders, and one returned unit out of four. |
| Historical and incremental replay | Verified | The loader tests compare canonical records and quarantine counts. The KPI reconciliation test compares all three mart outputs after full load, incremental load and replay. |
| Late corrections and quarantine | Verified | The seed-42 reconciliation compares three ordered units and a 33⅓% return rate before the delta with four ordered units and a 25% rate after it. Delivery and overdue results stay consistent. The delta quarantines four rows. |
| Model grain and data tests | Partial | Model documentation and local fixtures cover grain and KPI examples. Offline parse found 32 declared tests. Execute the declared tests on the approved warehouse target. |
| Orchestration, CI and recovery | Verified | Dated replay, retry and recovery checks passed locally. Both jobs passed in the [December 2 final workflow](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/actions/runs/46825731948). |
| Deployment and cloud validation | Partial | The [deployment guide](warehouse_deployment.md) covers landing, identity, cost controls and validation. Local packaging, immutable replay and checksum-verified load planning are verified. Mocked Storage and BigQuery adapters and the publication CLI have offline evidence. Runnable setup and the reader smoke procedure remain open. Record missing cloud evidence at handoff if approval is unavailable. |

December 5 offline evidence covers client-injected publication recovery using a
real SQLite registry. The deployment gate still requires runnable cloud setup,
publication, dbt and Airflow instructions with offline validation.
