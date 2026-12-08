# Release review dependencies

The development branch carries a stack of open PRs. On December 8, the
delivery PR base was already an ancestor of main. Review the changes in
dependency order so each diff is evaluated against its intended base.

| Order | Pull requests | Review scope |
| --- | --- | --- |
| 1 | [#4](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/pull/4), [#5](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/pull/5), [#6](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/pull/6), [#7](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/pull/7), [#8](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/pull/8) | Return cohorts, replay, acceptance and Airflow readiness. |
| 2 | [#9](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/pull/9), [#10](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/pull/10), [#11](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/pull/11) | Landing packages, deployment plans and receipt registry. |
| 3 | [#13](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/pull/13), [#14](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/pull/14), [#15](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/pull/15) | Publication executor, adapters and sandbox setup and build. |
| 4 | [#16](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/pull/16), [#17](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/pull/17), [#18](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/pull/18) | Landing reconciliation, mart capture and evidence bundles. |

[#12](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/pull/12)
targets main independently. Review its scope alongside the acceptance criteria
already carried by the stack before integrating either version. For each
integration, recheck the target branch and required checks, and use the
repository's review and merge controls.

PR #18's [offline workflow](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/actions/runs/47764080734)
passed and produced the
[fixture reference](https://github.com/Sapphire-git/gcp-dbt-fulfillment-pipeline/actions/runs/47764080734/artifacts/16034803096).
The [acceptance matrix](acceptance.md) tracks offline evidence and the remaining checks on the integrated release commit. A reader can optionally collect live warehouse evidence using
the [sandbox guide](warehouse_deployment.md) in an approved environment.
