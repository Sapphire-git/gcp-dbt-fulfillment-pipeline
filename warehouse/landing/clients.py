"""Client contracts for retryable publication of verified landing artifacts."""

from typing import Mapping, Protocol, TypedDict


class LoadReceipt(TypedDict):
    job_id: str
    destination: str
    location: str
    output_rows: int


class ObjectStore(Protocol):
    def ensure(self, uri: str, content: bytes, sha256: str) -> None:
        """Atomically create or reuse equal bytes at URI, raising on conflicts."""


class LoadClient(Protocol):
    def ensure_loaded(self, job: Mapping[str, str | int]) -> LoadReceipt:
        """Reuse or submit by planned ID and return only a matching successful job."""
