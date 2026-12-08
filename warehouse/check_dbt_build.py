"""Inspect saved artifacts from the full fixture dbt build."""

import argparse
import json
from pathlib import Path

from demo.acceptance import AS_OF

REQUIRED_MODELS = {
    f"model.fulfillment.{name}" for name in (
        "stg_orders", "stg_carrier", "stg_returns", "int_order_delivery",
        "mart_daily_delivery", "mart_overdue_orders", "mart_return_cohorts",
    )
}
REQUIRED_TESTS = {
    f"test.fulfillment.{name}" for name in (
        "mart_return_cohorts_unique_product_date", "stg_orders_unique_line",
        "stg_returns_reference_order_line",
    )
}


def check_build(manifest, run_results):
    invocation = manifest["metadata"]["invocation_id"]
    if not invocation or invocation != run_results["metadata"]["invocation_id"]:
        raise ValueError("Manifest and run results must come from the same invocation")
    variables = run_results.get("args", {}).get("vars", {})
    if isinstance(variables, str):
        # The documented launcher supplies JSON, which is also valid YAML.
        variables = json.loads(variables)
    if not isinstance(variables, dict) or variables.get("fulfillment_as_of") != AS_OF:
        raise ValueError(f"Run results must record fulfillment_as_of={AS_OF}")
    nodes = manifest["nodes"]
    tests = {key for key in nodes if key.startswith("test.fulfillment.")}
    missing_nodes = sorted((REQUIRED_MODELS | REQUIRED_TESTS) - nodes.keys())
    statuses = {}
    for result in run_results["results"]:
        key = result["unique_id"]
        if key in statuses:
            raise ValueError(f"Duplicate run result for {key}")
        statuses[key] = result["status"]
    expected = dict.fromkeys(REQUIRED_MODELS, "success")
    expected.update(dict.fromkeys(tests | REQUIRED_TESTS, "pass"))
    missing_results = sorted(expected.keys() - statuses.keys())
    failed = {
        key: statuses[key] for key in sorted(expected.keys() & statuses.keys())
        if statuses[key] != expected[key]
    }
    return {
        "invocation_id": invocation,
        "fulfillment_as_of": AS_OF,
        "models_expected": len(REQUIRED_MODELS),
        "tests_expected": len(tests | REQUIRED_TESTS),
        "missing_nodes": missing_nodes,
        "missing_results": missing_results,
        "failed": failed,
        "complete": not (missing_nodes or missing_results or failed),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("run_results", type=Path)
    args = parser.parse_args(argv)
    try:
        summary = check_build(json.loads(args.manifest.read_text()),
                              json.loads(args.run_results.read_text()))
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.error(str(error))
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0 if summary["complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
