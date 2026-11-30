# Next session — December 1, 8 AM IST

Check both Day 5 PRs and the remote log before choosing a base. If the cohort
PR is still stacked on delivery, keep that dependency explicit.

| Proposed commit | Purpose and dependency | Validation and definition of done |
| --- | --- | --- |
| test: reconcile end-to-end fixture KPIs | Feed deterministic fixture batches through local ingestion and modeled KPI checks. Reuse the delivered, overdue and return SQL from Day 5. | Document expected KPI rows. Assert full and incremental loads agree and replay is unchanged. |
| feat: add bounded orchestration workflow | Use the verified local demo stages to define execution order, bounded retries and a validated date-range backfill interface. | Check order and bounds, and simulate a stage failure and retry without advancing downstream work. |
| ci: validate ingestion and dbt offline | Run Python tests and credential-free dbt parse in GitHub Actions after the local checks are repeatable. | Validate workflow syntax and report the actual workflow conclusion if available. |
| docs: document local recovery and acceptance evidence | Add runbook commands and triage for failures, replay and backfill. Update the roadmap from actual CI and integration evidence. | Reproduce the documented local steps and list remaining approved warehouse checks. |
