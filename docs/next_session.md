# Next session — December 4, 8 AM IST

Verify the noon branch and hosted checks before continuing. Stack on the noon
PR while it remains open.

| Proposed commit | Purpose and dependency | Validation and definition of done |
| --- | --- | --- |
| feat: define publication identity and state | Bind batch identity to the verified plan and proposed target before job execution can be modeled. | Identical plans retain the same identity, and changed manifests for an existing batch are rejected. |
| feat: reconcile per-source load receipts locally | Use that identity to associate load receipts with expected rows and expose readiness only when every source is reconciled. | Reject missing, mismatched and duplicate conflicting receipts. Confirm zero-row sources need no job. |
| test: exercise publication recovery across retries | Drive interrupted, completed and conflicting fixture publication through the local receipt workflow. | Retry resumes pending sources without duplicating completed state. No cloud calls. |
| docs: document publication state and recovery | Document the local sequence and update the evidence, roadmap and next-session plan. | Reproduce the documented steps and identify the approved cloud checks still pending. |
