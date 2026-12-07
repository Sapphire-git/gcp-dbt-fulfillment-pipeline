# Next session — December 8, 8 AM IST

Verify the December 7 noon pull request, its hosted workflow and the
acceptance artifact. Continue offline within the Dec 9–10 feature target and
Dec 12 handoff target.

| Proposed commit | Purpose and dependencies | Validation and definition of done |
| --- | --- | --- |
| fix: verify the fixture cutoff in saved dbt run evidence | Tie build evidence to the exact documented dbt invocation. Depends on the artifact checker and dbt run-results schema. | Confirm the supported artifact representation and test the documented cutoff, a missing cutoff and a different cutoff. |
| feat: generate a fixture sandbox preflight plan | Give readers one review step for tools, target, schema paths and setup/build prerequisites. Depends on the existing setup and build commands. | Verify a valid target produces an offline plan and incomplete or conflicting inputs fail before any subprocess. |
| test: exercise sandbox preflight and handoff command consistency | Verify preflight and the documented setup, publication, build and evidence commands agree on target and fixture inputs. Depends on preflight and the capture tools. | Rehearse the reader path with stubs and verify no cloud command is invoked in plan mode. |
| docs: reconcile release review dependencies and acceptance evidence | Give the reviewer the exact PR order and remaining gate evidence, using verified remote state and the preflight rehearsal. | Check links and dependency order, record any approvals needed and sequence the next four tasks. |
