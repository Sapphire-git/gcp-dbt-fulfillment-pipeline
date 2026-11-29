# Next session — Day 5

Review the Day 4 feature branch and pull request. If review is pending, base further work on the verified Day 4 head and keep its dependency explicit. Keep cloud execution pending approved access.

| Proposed commit | Purpose and dependency | Validation and definition of done |
| --- | --- | --- |
| test: verify dbt staging contracts | With the BigQuery adapter available, run a clean parse and declare staging grain and required keys. | All three sources and models appear in the manifest. Record the adapter version and actual parse outcome. |
| feat: derive order-grain delivery facts | Aggregate staged order lines and join only the explicit full-order carrier completion signal. | Fixtures cover partial shipments, duplicate delivery signals, overdue orders and one row per order. |
| feat: calculate daily delivery KPIs | Build date-grain metrics on the delivery fact using promise eligibility and lead-time rules. | Reconcile fixture denominators and durations against the documented KPI definitions. |
| docs: record delivery checks and plan returns modeling | Record actual evidence and hand off the cohort-based unit return model. | The next plan specifies a cutoff, a maturity rule and tests for partial returns. |
