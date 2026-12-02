# Next session — December 2, noon IST

Verify the morning branch and PR #7 head, review CI and check for an active
morning execution before starting. Stack on PR #7 while it remains open.

| Proposed commit | Purpose and dependency | Validation and definition of done |
| --- | --- | --- |
| ci: run local Airflow replay integration | Add a separate Python 3.12 job using the validated dependency pins and temporary metadata database. Depends on the morning integration test. | Run the job commands locally and verify hosted results when available. Success and failure paths execute without credentials. |
| docs: define GCS landing and warehouse deployment prerequisites | Specify environment inputs, artifact layout, dataset locations and permission requirements before documenting warehouse execution. | Cross-check names against existing landing schemas and dbt profile. Distinguish required setup from provisioned resources. |
| docs: specify warehouse validation and cost controls | Document the dbt build and test sequence, cost checks and evidence collection after prerequisites are known. | Confirm commands against the profile and model graph. Identify approval gates for warehouse operations. |
| docs: record deployment readiness and acceptance gaps | Update the README, evidence matrix, roadmap, log and next-session plan after CI and the warehouse runbook are reviewed. | Link actual results and open dependencies. Record a done criterion for every remaining gate. |
