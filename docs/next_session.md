# Next session — December 5, noon IST

Verify the morning branch, PR and hosted checks first. Continue the offline
acceptance scope from PR #12 and use fixture doubles for all cloud interfaces.

| Proposed commit | Purpose and dependencies | Validation and definition of done |
| --- | --- | --- |
| feat: implement conditional Cloud Storage uploads | Implement the object client against a configurable credentialed backend after the executor contract. | Mock preconditions, same-byte reuse and conflict. No network calls in tests. |
| feat: implement deterministic BigQuery load submission | Use planned URI, schema and job identity once immutable upload is available. | Simulate lookup, submission, lost response and mismatched configuration. Only successful matching jobs yield receipts. |
| feat: wire cloud publication into a configurable CLI | Connect adapters to the existing registry after both adapters pass their tests. | Exercise help, configuration validation and execution with injected clients. |
| docs: record cloud adapter checks and sequence setup | Update the deployment guide, README, roadmap and acceptance evidence after validation. | Reproduce offline commands and record remaining setup, dbt and Airflow work. |
