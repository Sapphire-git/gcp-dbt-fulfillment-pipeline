"""Publish immutable landing objects with the Cloud Storage client."""

import hashlib
from urllib.parse import urlsplit


class CloudStorageObjects:
    def __init__(self, client, precondition_failed):
        self.client = client
        self.precondition_failed = precondition_failed

    def ensure(self, uri, content, sha256):
        target = urlsplit(uri)
        blob = self.client.bucket(target.netloc).blob(target.path[1:])
        try:
            blob.upload_from_string(
                content, content_type="application/x-ndjson", if_generation_match=0,
            )
        except self.precondition_failed:
            existing = blob.download_as_bytes()
            if hashlib.sha256(existing).hexdigest() != sha256:
                raise ValueError(f"Existing object has different bytes: {uri}") from None
