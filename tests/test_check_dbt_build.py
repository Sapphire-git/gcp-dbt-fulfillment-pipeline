import json
import unittest

from demo.acceptance import AS_OF

from warehouse.check_dbt_build import REQUIRED_MODELS, REQUIRED_TESTS, check_build


def build_artifacts():
    nodes = REQUIRED_MODELS | REQUIRED_TESTS | {"test.fulfillment.fixture_generic_test.hash"}
    return (
        {"metadata": {"invocation_id": "fixture-build"}, "nodes": dict.fromkeys(nodes, {})},
        {"metadata": {"invocation_id": "fixture-build"},
         "args": {"vars": {"fulfillment_as_of": AS_OF}}, "results": [
            {"unique_id": key, "status": "success" if key in REQUIRED_MODELS else "pass"}
            for key in sorted(nodes)
        ]},
    )


class DbtBuildEvidenceTests(unittest.TestCase):
    def test_reports_missing_models_and_failed_tests(self):
        manifest, run = build_artifacts()
        self.assertTrue(check_build(manifest, run)["complete"])
        name = "model.fulfillment.stg_orders"
        manifest["nodes"].pop(name)
        run["results"] = [result for result in run["results"] if result["unique_id"] != name]
        failed = "test.fulfillment.fixture_generic_test.hash"
        next(result for result in run["results"] if result["unique_id"] == failed)["status"] = "fail"
        summary = check_build(manifest, run)
        self.assertFalse(summary["complete"])
        self.assertEqual(summary["missing_nodes"], [name])
        self.assertEqual(summary["missing_results"], [name])
        self.assertEqual(summary["failed"], {failed: "fail"})

    def test_rejects_artifacts_from_distinct_invocations(self):
        manifest, run = build_artifacts()
        run["metadata"]["invocation_id"] = "another-build"
        with self.assertRaisesRegex(ValueError, "same invocation"):
            check_build(manifest, run)

    def test_requires_fixture_cutoff_in_captured_args(self):
        manifest, run = build_artifacts()
        run["args"]["vars"] = json.dumps({"fulfillment_as_of": AS_OF})
        self.assertEqual(check_build(manifest, run)["fulfillment_as_of"], AS_OF)
        for variables in ({}, {"fulfillment_as_of": "2026-12-02T09:00:00Z"}):
            with self.subTest(variables=variables):
                run["args"]["vars"] = variables
                with self.assertRaisesRegex(ValueError, "must record fulfillment_as_of"):
                    check_build(manifest, run)
