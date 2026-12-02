# Acceptance evidence

The [business requirements](business_requirements.md) define six gates.
This table records the December 2 noon assessment.

| Gate | Status | Evidence and remaining work |
| --- | --- | --- |
| Repeatable local demo | Verified | `python3 -m demo.acceptance` ran twice with identical output. The fixture returned one on-time delivery, 176,400 seconds of lead time, zero overdue orders, and one returned unit out of four. |
| Historical and incremental replay | Verified | The loader tests compare canonical records and quarantine counts. The KPI reconciliation test compares all three mart outputs after full load, incremental load and replay. |
| Late corrections and quarantine | Verified | The seed-42 reconciliation compares three ordered units and a 33⅓% return rate before the delta with four ordered units and a 25% rate after it. Delivery and overdue results stay consistent. The delta quarantines four rows. |
| Model grain and data tests | Partial | Model documentation and local fixtures cover grain and KPI examples. Offline parse found 32 declared tests. Execute the declared tests on the approved warehouse target. |
| Orchestration, CI and recovery | Partial | Local CLI recovery matches a clean execution after a middle-batch failure. The [December 2 morning CI run](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/actions/runs/46797113463) passed. The local Airflow test verifies success and failure propagation. The noon workflow adds an Airflow job whose commands passed locally. Confirm the hosted result. |
| Deployment and cloud validation | Partial | The [deployment guide](warehouse_deployment.md) covers landing, identity, cost controls and validation. The publisher and approved smoke test remain open. Record missing cloud evidence at handoff if approval is unavailable. |
