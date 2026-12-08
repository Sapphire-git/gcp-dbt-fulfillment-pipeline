# Delivery roadmap

All target dates are in IST. Mark each milestone complete only when there is linked validation evidence.

| Date | Milestone | Status and evidence |
| --- | --- | --- |
| Nov 28 | Foundation | Complete. See the Day 1 requirements, architecture and handoff in the [development log](development_log.md#day-1--november-28-2026). |
| Nov 28–Dec 2 | Fixtures and ingestion | In progress. Day 2 finished fixtures, validation and quarantine with [five offline tests](development_log.md#day-2--november-28-2026-early-rerun). Day 3 verified historical and incremental replay offline. PR #1 merged. The cloud scripts are available for optional reader execution. See the [Day 3 evidence](development_log.md#day-3--november-29-2026). |
| Dec 3–6 | BigQuery and dbt | In progress. Day 4 added landing contracts and canonical staging with offline checks. Day 5 added staging contracts and delivery KPI fixtures. See the [development log](development_log.md). Overdue tracking and return cohorts have offline fixture evidence. Integrated fixture replay now reconciles three KPIs offline. Deployment prerequisites and cost checks are documented. Local artifact packaging and verified load planning are implemented. Local publication identity and receipt recovery are validated. Offline publication recovery is validated. Cloud publication adapters and a configurable CLI are implemented and tested with offline doubles. Runnable setup and the fixed-cutoff dbt launcher have offline command evidence. The integrated sandbox rehearsal, parameterized reconciliation query plans and offline comparison have deterministic fixture evidence. Mart capture commands and offline comparisons now have fixture evidence. Build-artifact checks and checksum indexing passed a synthetic reader bundle rehearsal. Cutoff validation, reader preflight, query budget previews and evidence provenance are implemented and rehearsed offline. Release integration and final offline verification remain open. |
| Dec 8–9 | Feature completion | In progress. Bounded local replay and a recovery runbook have offline evidence. The morning hosted CI passed. The offline demo and mid-range recovery have validation evidence. Local Airflow replay and failure propagation passed. The Airflow workflow commands passed locally. Both hosted checks passed on the December 2 noon head. |
| Dec 9 | Acceptance handoff | In progress. Final offline verification is pending on the integrated release commit. See the [acceptance evidence](acceptance.md). |

The business requirements define offline acceptance and a runnable cloud handoff. Reader execution is optional.

See the [release review dependencies](release_review.md) for the verified
open PR order and remaining evidence.
