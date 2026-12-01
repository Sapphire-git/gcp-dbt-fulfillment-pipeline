# Next session — December 2, 8 AM IST

Verify the feature branches, open PRs and latest GitHub Actions conclusion
before choosing a base. Keep the noon work stacked on the morning PR while
the dependency remains open.

| Proposed commit | Purpose and dependency | Validation and definition of done |
| --- | --- | --- |
| test: prove late corrections change affected KPIs | Reuse the documented seed-42 fixture and shared KPI runner to close the correction evidence gap. | Compare the historical and corrected return denominator and rate. Confirm delivery and quarantine expectations. |
| feat: define local Airflow replay DAG | Wrap the existing bounded replay entry point with explicit configuration and a manual backfill trigger. Reuse the validated retry behavior. | Verify pinned Airflow compatibility, DAG import and bounded date parameters without provisioning cloud resources. |
| test: validate DAG import and dependencies | Verify execution order and failure propagation for the DAG after its tasks are defined. | Confirm import, expected edges and that an unsuccessful replay prevents downstream success reporting. |
| docs: document local Airflow operation and evidence | Update the runbook, roadmap and day log using the observed DAG results. | Reproduce documented commands where feasible and record the distinction between local and warehouse checks. |
