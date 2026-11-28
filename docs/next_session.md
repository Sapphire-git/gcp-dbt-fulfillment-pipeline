# Next session — Day 3, November 29, 2026

Day 2 ran early on November 28 IST, after Day 1 on the same date. Resume from the published Day 2 history and the [development log](development_log.md). Fixture generation, validation, quarantine and offline contract tests are complete.

## Tomorrow's Planned Commits

| Proposed commit | Purpose and implementation | Dependency | Validation and definition of done |
| --- | --- | --- | --- |
| feat: add local ingestion manifests and historical loading | Record immutable batch identity, source checksums and row counts. Load accepted records into a local target at the declared source keys and retain quarantine references. | Day 2 fixtures, validator and batch-first ADR. | Independently regenerate the same batch and compare checksums and counts. Load the historical batch twice and verify stable target content. Reject a changed payload under the same batch identity before target mutation. |
| feat: apply incremental batches with deterministic version ordering | Add historical and incremental fixture windows. Merge order lines and returns by source key and `updated_at`, and carrier events by `event_id` and `ingested_at`. Define tie behavior, allow late arrivals through a configurable overlap and commit the watermark after durable output and reconciliation. | Historical load and manifest. | Verify a late correction updates its target row, a duplicate replay leaves the target unchanged, and a rejected load leaves the last committed watermark intact. |
| test: reconcile historical and incremental ingestion replays | Exercise both load paths locally with expected target counts, late and duplicate cases, quarantine totals and failure recovery. | Both load paths. | Run the offline suite with no credentials. Reconcile the final target for full history against historical-plus-incremental input. Confirm replay leaves counts and contents stable and that a failed run can be resumed safely. |

Keep the session offline. BigQuery and dbt implementation follows the replay milestone. Cloud smoke tests remain pending approved access.
