# Next session — December 8, noon IST

Verify the morning PR, its hosted checks and the acceptance artifact before
editing. Keep December 9–10 feature completion and December 12 handoff
targets. Develop offline.

| Proposed commit | Purpose and dependencies | Validation and definition of done |
| --- | --- | --- |
| feat: record sandbox run provenance with the evidence index | Record the reviewed target, Git SHA and fixture cutoff beside capture digests. Depends on the preflight and index. | Exercise matching and conflicting provenance, and confirm a copied index preserves those inputs. |
| feat: add a reader query byte cap to capture plans | Bound individual landing and mart queries using one explicit optional budget input. Depends on existing query planners. | Verify omission preserves existing commands and a valid cap reaches both planners while invalid values fail locally. |
| test: verify the portable evidence bundle with provenance | Combine the capture plan metadata and files from the synthetic rehearsal. Depends on both prior changes. | Verify a copied bundle passes and a mismatched target, SHA or changed capture is surfaced. |
| docs: document the budget and provenance checks for handoff | Walk the reader procedure and clarify which release and warehouse evidence remains open. Depends on the preceding checks. | Rehearse examples offline, validate links and sequence at least four follow-on tasks. |
