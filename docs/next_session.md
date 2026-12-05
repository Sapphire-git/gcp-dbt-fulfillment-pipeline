# Next session — December 6, 8 AM IST

Verify the December 5 noon branch, pull request and hosted checks before
starting. Maintain offline execution scope and use shell or SDK doubles.

| Proposed commit | Purpose and dependencies | Validation and definition of done |
| --- | --- | --- |
| feat: generate sandbox landing setup commands | Provide parameterized dataset, bucket and table setup using the existing schema files and region inputs. Depends on the publication target contract. | Run with stub commands and confirm all three schemas, matching location and plan-only defaults. |
| feat: add reproducible dbt sandbox invocation | Validate required profile variables and invoke the documented fixed-cutoff build after publication is ready. Depends on target setup and receipt output. | Stub dbt, check cutoff and failure propagation, and run a credential-free parse if the adapter is available. |
| docs: define Airflow sandbox invocation and recovery | Describe DAG variables, handoff and receipt recovery after the setup and dbt interfaces are known. | Check variable names against the DAG and run the local replay test in its constrained environment. |
| docs: reconcile release evidence and sequence acceptance | Record checks and remaining gaps after the setup, dbt and orchestration work. | Verify README, acceptance matrix and handoff commands agree and record every unverified gate. |
