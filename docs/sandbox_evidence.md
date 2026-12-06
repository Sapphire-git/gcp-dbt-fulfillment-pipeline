# Reader sandbox evidence

Use the [sandbox setup and publication guide](warehouse_deployment.md) with
seed 42 in a dedicated fixture environment. Keep evidence outside the
repository. Record the source Git SHA, target project and location, fixed
cutoff, and any incomplete check in the evidence index.

## Landing reconciliation

Generate one plan per verified package from the repository root:

```bash
mkdir -p "$demo/evidence/history" "$demo/evidence/delta"
for batch in history delta; do
  python -m warehouse.landing.reconcile "$demo/output/$batch" \
    > "$demo/evidence/$batch/plan.json"
done
```

Review each plan's command arguments and expected counts. History expects
orders 2, carrier 1 and returns 1. Delta expects orders 1, carrier 1 and
returns 0. The zero count verifies that a skipped source did not gain rows.
After publication, the sandbox owner can run each reviewed command array
using its arguments as written. Capture stdout as `orders.json`,
`carrier.json` and `returns.json` beside that batch's plan. Retain query job
IDs and bytes billed separately. Each result file must contain exactly one
row with a nonnegative `row_count`.

```bash
for batch in history delta; do
  evidence_dir="$demo/evidence/$batch"
  python -m warehouse.landing.check_counts "$evidence_dir/plan.json" \
    "$evidence_dir" > "$evidence_dir/comparison.json" || exit 1
done
```

A mismatch blocks the reader smoke test. Use the package manifest, the
publication registry and BigQuery job details to investigate. Do not append
another batch to repair a count without determining the cause.

## Evidence for the six acceptance gates

| Gate | Evidence to retain |
| --- | --- |
| Repeatable local demo | Two matching JSON outputs from `python -m demo.acceptance` and the source Git SHA. |
| Historical and incremental replay | Both verified manifests, the local replay results and per-batch landing comparisons. |
| Late corrections and quarantine | Rejected-row provenance and the before/after KPI outputs from the [acceptance matrix](acceptance.md). Keep quarantine in a restricted local directory. |
| Model grain and data tests | CI parse evidence, documented model grain, and the warehouse build's `manifest.json` and `run_results.json` with test results when available. |
| Orchestration, CI and recovery | Hosted workflow URL, local Airflow run outcome and recovery test showing that retry reaches dbt only after all receipts reconcile. |
| Deployment and cloud validation | Reviewed setup and publication commands, target and location, receipts, landing comparisons, warehouse KPI results, job IDs and bytes billed. |

After the authorized warehouse build, compare delivery, overdue and return
cohort results with the local demo at the same cutoff. Save both snapshots
and explain any differences. If warehouse execution was unavailable, record
the missing warehouse evidence and retain the completed offline checks.
