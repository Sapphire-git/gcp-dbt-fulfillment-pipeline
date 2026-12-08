# BigQuery landing contracts

| Table | Business key | Source version |
| --- | --- | --- |
| orders | order_id, line_id | updated_at |
| carrier | event_id | ingested_at |
| returns | return_id | updated_at |

Each table retains accepted source versions. Partition daily on `loaded_at` in UTC so a late correction lands in the current batch's partition. A downstream full-history staging build must read all retained partitions. Rejected rows and batch manifests have separate destinations.

The exporter projects the declared schema fields into UTF-8 newline-delimited JSON. It adds `batch_id` from the immutable manifest, a UTC `loaded_at` fixed for the batch, and `canonical_payload` from the original validated object using Python `json.dumps(row, sort_keys=True)`. Preserve that string verbatim so staging can use the same equal-timestamp tie-break as the SQLite loader. Skip an already reconciled batch when its manifest matches and reject reuse of its ID with changed inputs. Verify each source's loaded row count against its accepted manifest count before publishing a batch as ready.

The [reader sandbox guide](../../docs/warehouse_deployment.md) covers setup, publication and the warehouse smoke workflow. Cloud execution remains unverified.
