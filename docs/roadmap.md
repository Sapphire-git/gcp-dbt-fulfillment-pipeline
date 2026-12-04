# Delivery roadmap

All target dates are in IST. Mark each milestone complete only when there is linked validation evidence.

| Date | Milestone | Status and evidence |
| --- | --- | --- |
| Nov 28 | Foundation | Complete. See the Day 1 requirements, architecture and handoff in the [development log](development_log.md#day-1--november-28-2026). |
| Nov 28–Dec 2 | Fixtures and ingestion | In progress. Day 2 finished fixtures, validation and quarantine with [five offline tests](development_log.md#day-2--november-28-2026-early-rerun). Day 3 verified historical and incremental replay offline. PR #1 merged. Runnable cloud ingestion scripts are planned. See the [Day 3 evidence](development_log.md#day-3--november-29-2026). |
| Dec 3–6 | BigQuery and dbt | In progress. Day 4 added landing contracts and canonical staging with offline checks. Day 5 added staging contracts and delivery KPI fixtures. See the [development log](development_log.md). Overdue tracking, return cohorts and offline model checks remain open. |
| Dec 9–10 | Feature completion | Planned. Validate orchestration, CI, backfills, the runbook and a reproducible local demo. |
| Dec 11–12 | Acceptance handoff | Planned. Execute the acceptance checklist and document results and limitations. |

Use offline evidence for the [acceptance criteria](business_requirements.md#acceptance-criteria). Deliver configurable cloud execution scripts and a runbook for readers who choose to deploy. Live Google Cloud execution is optional for readers.
