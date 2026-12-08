# Reader sandbox evidence

Use the [sandbox setup and publication guide](warehouse_deployment.md) with
seed 42 in a dedicated fixture environment. Keep evidence outside the
repository. Record the source Git SHA, target project and location, fixed
cutoff, and any incomplete check in the evidence index.

## Review capture costs

Pass `--maximum-bytes-billed` to either local query planner to add a
per-query BigQuery cap. For example, to preview the mart estimate commands
with a 100 MiB cap:

```bash
python -m warehouse.mart_evidence --maximum-bytes-billed 104857600 --dry-run
```

The landing planner accepts the same options. Keep estimate plans separate
from the capture commands and omit `--dry-run` when generating the commands
that return evidence rows. Generating either plan is local. An authorized
reader can run the reviewed estimate commands against the sandbox. Apply a
separate total budget for repeated queries, loads and dbt work.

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

## Mart reconciliation after the reader build

From the repository root, generate the capture commands and the local fixture
reference after building the marts at the documented cutoff:

```bash
mkdir -p "$demo/evidence/marts"
python -m warehouse.mart_evidence > "$demo/evidence/marts/commands.json"
python -m demo.acceptance > "$demo/evidence/fulfillment-acceptance.json"
```

The sandbox owner can run each reviewed argument array against the dedicated
fixture target. Save the JSON outputs as `delivery.json`, `overdue.json` and
`return_cohorts.json` in the marts directory. For an empty mart, save `[]`.
The queries capture up to 1,000 rows per mart, which covers this fixture run.

```bash
python -m warehouse.check_marts "$demo/evidence/fulfillment-acceptance.json" \
  "$demo/evidence/marts" > "$demo/evidence/mart-comparison.json"
```

A passing comparison reports no missing keys, unexpected keys or differing
columns. Save it with the three captures, the dbt build artifacts and the
query job records. The offline workflow also prepares a
`fulfillment-acceptance` artifact with the reference for the run's Git SHA.
If warehouse execution was unavailable, record the missing warehouse evidence
and retain the completed offline checks.

## Check the dbt build and index the captures

After the warehouse build, copy both artifacts from that build's target
directory before another dbt command can replace them. The default directory
for the documented invocation is `dbt/target`.

```bash
mkdir -p "$demo/evidence/dbt"
cp dbt/target/manifest.json dbt/target/run_results.json "$demo/evidence/dbt/"
python -m warehouse.check_dbt_build "$demo/evidence/dbt/manifest.json" \
  "$demo/evidence/dbt/run_results.json" > "$demo/evidence/dbt/summary.json"
```

The summary checks that both artifacts have the same invocation ID, all
seven required models succeeded and all declared project data tests passed.
It also checks that the run args record the documented fixture cutoff.
An incomplete summary blocks warehouse acceptance. Keep the raw artifacts
and record the unresolved test or model.

Once the landing, mart and dbt checks pass, produce an index outside the
capture directory and verify it after copying the bundle:

```bash
REVIEWED_SHA="$(git rev-parse HEAD)"
python -m warehouse.evidence_index "$demo/evidence" --git-sha "$REVIEWED_SHA" \
  > "$demo/evidence-index.json"
python -m warehouse.evidence_index "$demo/evidence" --git-sha "$REVIEWED_SHA" \
  --verify "$demo/evidence-index.json"
```

Keep the original index as the comparison reference. It covers 19 required
capture files and checks their bytes. The index also records the supplied
Git SHA, exported sandbox target and fixture cutoff. For a copied bundle,
compare against the independently reviewed SHA and target. Keep job records
and restricted package manifests with the handoff separately.
An offline rehearsal uses synthetic captures and does not establish that
warehouse queries or dbt tests ran.
