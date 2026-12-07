import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from warehouse.evidence_index import REQUIRED_FILES, evidence_index, verify_index


class EvidenceIndexTests(unittest.TestCase):
    def test_indexes_sorted_required_files_and_rejects_omissions(self):
        with TemporaryDirectory() as temporary:
            directory = Path(temporary)
            for name in reversed(REQUIRED_FILES):
                path = directory / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(name.encode())
            index = evidence_index(directory)
            self.assertEqual(list(index["sha256"]), sorted(REQUIRED_FILES))
            self.assertEqual(index["sha256"]["dbt/manifest.json"],
                             hashlib.sha256(b"dbt/manifest.json").hexdigest())
            self.assertEqual(verify_index(directory, index), [])
            (directory / "dbt/manifest.json").write_bytes(b"changed")
            self.assertEqual(verify_index(directory, index), ["dbt/manifest.json"])
            with self.assertRaisesRegex(ValueError, "required evidence files"):
                verify_index(directory, {"version": 1, "sha256": {}})
            (directory / "dbt/manifest.json").unlink()
            with self.assertRaisesRegex(ValueError, "dbt/manifest.json"):
                evidence_index(directory)
