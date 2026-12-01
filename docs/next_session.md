# Next session — December 1, noon IST

Check the remote branch heads, open PRs and development log first. Resume
only if the morning session has ended. The orchestration branch depends on
the cohort changes in PR #4.

| Proposed commit | Purpose and dependency | Validation and definition of done |
| --- | --- | --- |
| test: validate mid-range recovery | Exercise a failed second batch after the first has committed, using the bounded replay CLI. | Assert the first manifest persists, the third batch does not start and rerun matches a clean reference database. |
| feat: add an offline acceptance command | Reuse fixture generation and bounded replay to provide a repeatable demo in an isolated directory. | Run twice and compare the machine-readable manifests and KPI evidence. |
| docs: map acceptance gates to evidence | Record observed CI, demo and recovery results once available and identify approved warehouse prerequisites. | Link verified checks to each business acceptance criterion and identify remaining gaps. |
| docs: add orchestration and replay interview scenarios | Capture operational decisions once the recovery and demo behavior is verified. | Review scenarios against the runner, loader and roadmap, including concurrency, immutable batch IDs and warehouse validation. |
