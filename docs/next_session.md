# Next session — Accelerated closeout · December 8–9 IST

The December 8 noon hosted workflow passed. Complete offline release verification and handoff by December 9 IST.

| Proposed commit | Purpose and dependencies | Validation and definition of done |
| --- | --- | --- |
| fix: make the dbt readiness check read-only | Query the existing publication registry without adding a batch or modifying receipts. Depends on the current plan identity and receipt schema. | Verify an unregistered batch fails, ready batches pass and the database is unchanged. |
| feat: report registered publication readiness for readers | Expose a local status CLI for each verified package and target. Depends on the read-only registry check. | Verify complete, pending, missing and conflicting states with a temporary registry and no SDK imports. |
| test: rehearse recovery before the reader smoke build | Surface a partial publication, recover the missing receipt and confirm the build gate and status CLI agree. Depends on both prior changes. | Exercise the reader commands with fixture packages and injected doubles, preserving job identity. |
| docs: record feature closeout evidence and remaining release gates | Update the runbook, roadmap, development log and remaining plan after the rehearsal. | Validate reader examples, integrate the ready PRs through normal review controls and record offline evidence for the final release commit. |
