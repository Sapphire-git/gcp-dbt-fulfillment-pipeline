# Next session — November 30 noon IST

Verify the morning branch, PR and log against remote history. Base work on
the latest verified delivery models. If still under review, document the dependency.
Validate locally with fixtures and dbt parsing. Deliver configurable cloud commands for optional use by readers.

## Tomorrow's Planned Commits

| Proposed commit | Purpose and dependency | Validation and definition of done |
| --- | --- | --- |
| feat: track overdue orders at an explicit cutoff | Build an as-of backlog model from order-grain delivery. Treat delivery after the cutoff as open at the cutoff. | Verify open, already delivered, missing promise and exact cutoff cases using fixed inputs. |
| feat: model mature return cohorts | Join staged returns to staged order lines by both keys. Apply the 30-day observation window and explicit cutoff before product and order-date aggregation. | Check partial returns, late returns, immature cohorts and line-level reconciliation. |
| test: validate fulfillment relationships and KPI grain | Add dbt grain and relationship checks for delivery and returns after their models are available. | Run offline fixtures and attempt a clean dbt parse when the adapter is available. Record actual results and any offline checks still outstanding. |
| docs: record cohort validation and plan orchestration | Document model grain, observation rules, evidence and sequencing after tests. | Cross-check README commands, acceptance checklist and the next plan against the verified branch. |
