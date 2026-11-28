import json
import tempfile
import unittest
from pathlib import Path

from ingestion.fixtures import generate
from ingestion.validate import record_errors, validate


def read_rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


class IngestionContractTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.source = self.root / "source"
        self.output = self.root / "validated"
        generate(self.source, 42)

    def test_seed_is_reproducible(self):
        again = self.root / "again"
        generate(again, 42)
        self.assertEqual(sorted(p.name for p in self.source.iterdir()),
                         sorted(p.name for p in again.iterdir()))
        for path in self.source.iterdir():
            self.assertEqual(path.read_bytes(), (again / path.name).read_bytes())
        generate(again, 43)
        self.assertNotEqual((self.source / "orders.jsonl").read_bytes(),
                            (again / "orders.jsonl").read_bytes())

    def test_batch_reconciles_and_quarantine_traces_input(self):
        validate(self.source, self.output)
        expected = {
            "orders": (3, [(4, ["invalid_quantity:ordered_qty"])]),
            "carrier": (2, [(3, ["invalid_string:event_id", "invalid_timestamp:occurred_at"])]),
            "returns": (1, [(2, ["invalid_quantity:returned_qty"]), (3, ["invalid_json"])]),
        }
        for source, (accepted_count, rejected) in expected.items():
            with self.subTest(source=source):
                filename = f"{source}.jsonl"
                lines = (self.source / filename).read_text(encoding="utf-8").splitlines()
                accepted = read_rows(self.output / f"{source}.accepted.jsonl")
                quarantine = read_rows(self.output / f"{source}.quarantine.jsonl")
                self.assertEqual(len(accepted), accepted_count)
                self.assertEqual(len(accepted) + len(quarantine), len(lines))
                self.assertEqual(quarantine, [
                    dict(source=filename, line_number=line, reasons=reasons, raw=lines[line - 1])
                    for line, reasons in rejected
                ])

    def test_late_versions_and_duplicates_pass_through(self):
        validate(self.source, self.output)
        first, duplicate, correction = read_rows(self.output / "orders.accepted.jsonl")
        self.assertEqual(first, duplicate)
        self.assertEqual((first["order_id"], first["line_id"]),
                         (correction["order_id"], correction["line_id"]))
        self.assertGreater(correction["updated_at"], first["updated_at"])
        complete, partial = read_rows(self.output / "carrier.accepted.jsonl")
        self.assertLess(partial["occurred_at"], complete["occurred_at"])
        self.assertGreater(partial["ingested_at"], complete["ingested_at"])
        returned, = read_rows(self.output / "returns.accepted.jsonl")
        self.assertLess(returned["returned_qty"], first["ordered_qty"])

    def test_required_fields_and_strict_types(self):
        row = read_rows(self.source / "orders.jsonl")[0]
        del row["line_id"]
        row.update(ordered_qty=True, ordered_at="2026-02-30T00:00:00Z")
        self.assertEqual(record_errors(json.dumps(row), "orders")[1],
                         ["missing:line_id", "invalid_timestamp:ordered_at",
                          "invalid_quantity:ordered_qty"])
        self.assertEqual(record_errors("[]", "orders")[1], ["expected_object"])

    def test_existing_output_is_preserved(self):
        validate(self.source, self.output)
        with self.assertRaises(FileExistsError):
            validate(self.source, self.output)
        self.assertEqual(len(read_rows(self.output / "orders.accepted.jsonl")), 3)
