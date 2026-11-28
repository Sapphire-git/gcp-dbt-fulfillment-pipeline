# Next session — November 29, 2026

| Proposed commit | Purpose and implementation | Dependency | Validation and definition of done |
| --- | --- | --- | --- |
| feat: generate deterministic fulfillment source fixtures | Generate orders, carrier events and returns with controlled late and invalid rows | Source contracts | Two runs with the same seed produce identical outputs |
| feat: validate ingestion records and quarantine rejects | Check required fields, keys, timestamp formats and quantities with traceable reject reasons | Fixtures | Known valid rows pass and expected invalid rows are quarantined |
| test: verify source fixtures and validation contracts | Exercise duplicates, late rows, invalid quantities and parse failures | Generator and validation | Offline test suite runs and expected case counts reconcile |
