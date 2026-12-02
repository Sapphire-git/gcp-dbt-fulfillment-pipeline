# Next session — December 3, 8 AM IST

Verify the noon PR head and both hosted jobs. Stack on the latest verified PR
while the dependency remains open. If the new Airflow job fails, diagnose and
repair it first, then resume the dependency order below.

| Proposed commit | Purpose and dependency | Validation and definition of done |
| --- | --- | --- |
| feat: export accepted landing artifacts locally | Project validated source versions and batch metadata into the documented BigQuery schemas. Reuse the ingestion contracts and stable serialization. | Fixture export conforms to all three schemas and preserves canonical payload and UTC batch metadata. No cloud calls. |
| feat: reconcile local batch publication artifacts | Add quarantine and manifest outputs after the accepted artifact contract is established. Publish local readiness only after all three source counts reconcile. | Verify counts and provenance, and ensure an incomplete export cannot appear ready. |
| test: validate landing artifact replay and conflicts | Exercise retry behavior against published local artifacts. Depends on the completed exporter and readiness contract. | Identical inputs preserve artifacts and changed bytes under the same batch ID fail without overwriting prior output. |
| docs: document fixture packaging and acceptance evidence | Document the command and boundaries after exporter checks pass. Update the README, roadmap, development log and next-session plan. | Reproduce the documented command and link actual evidence and any remaining cloud blockers. |
