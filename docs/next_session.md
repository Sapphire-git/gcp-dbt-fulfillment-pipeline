# Next session — Day 4

Start by checking the Day 3 PR and remote branch, then resume from the reviewed
ingestion changes. Keep builds offline. Cloud smoke tests depend on approval.

## Tomorrow's Planned Commits

| Proposed commit | Purpose and implementation | Dependency | Validation and definition of done |
| --- | --- | --- | --- |
| feat: define raw BigQuery landing schemas | Map declared source fields and batch metadata to BigQuery types and document partitioning and load boundaries. | Reviewed ingestion manifest and source contracts. | Compare schema names and types to Python contracts. All three sources have explicit keys, version fields and batch metadata. |
| feat: initialize dbt project and sources | Add dbt configuration, offline-safe profile example and source YAML for the landing datasets. | Landing schemas and verified adapter prerequisites. | Run dbt parse without warehouse execution where dependencies are available. All three sources appear in the manifest. |
| feat: model canonical dbt staging records | Add one staging model per source with declared grain and deterministic version selection. | dbt source graph. | Parse the models and add offline fixtures that demonstrate stable duplicate resolution and key grain. |
| docs: record staging validation and plan fulfillment models | Update README, roadmap, development log and next-session sequence. | Actual staging validation results. | Cross-check links, SHAs and evidence. Identify warehouse checks pending approved access. |
