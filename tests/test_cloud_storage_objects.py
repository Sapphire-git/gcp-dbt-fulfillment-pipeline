import hashlib
import unittest
from unittest.mock import Mock

from warehouse.landing.gcs import CloudStorageObjects


class AlreadyExists(Exception):
    pass


class CloudStorageTests(unittest.TestCase):
    def test_create_reuse_and_conflict(self):
        client = Mock()
        blob = client.bucket.return_value.blob.return_value
        store = CloudStorageObjects(client, AlreadyExists)
        uri = "gs://landing/accepted/orders.jsonl"
        content = b'{"id":1}\n'
        digest = hashlib.sha256(content).hexdigest()
        store.ensure(uri, content, digest)
        client.bucket.assert_called_once_with("landing")
        client.bucket.return_value.blob.assert_called_once_with("accepted/orders.jsonl")
        blob.upload_from_string.assert_called_once_with(
            content, content_type="application/x-ndjson", if_generation_match=0,
        )
        blob.download_as_bytes.assert_not_called()
        blob.upload_from_string.side_effect = AlreadyExists
        blob.download_as_bytes.return_value = content
        store.ensure(uri, content, digest)
        blob.download_as_bytes.return_value = b"different"
        with self.assertRaisesRegex(ValueError, "different bytes"):
            store.ensure(uri, content, digest)
