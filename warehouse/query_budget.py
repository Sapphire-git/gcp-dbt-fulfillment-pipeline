"""Shared cost options for reviewable BigQuery query commands."""


def query_budget_flags(maximum_bytes_billed, *, dry_run=False):
    flags = ["--dry_run"] if dry_run else []
    if maximum_bytes_billed is None:
        return flags
    if type(maximum_bytes_billed) is not int or not 0 < maximum_bytes_billed <= 2**63 - 1:
        raise ValueError("--maximum-bytes-billed requires a positive signed 64-bit integer")
    return [*flags, f"--maximum_bytes_billed={maximum_bytes_billed}"]
