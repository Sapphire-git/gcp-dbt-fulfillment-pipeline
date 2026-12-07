# Next session — December 7, noon IST

Check the morning stacked PR, its hosted workflow and the acceptance artifact
before picking up the next work. All development checks remain offline.

| Proposed commit | Purpose and dependencies | Validation and definition of done |
| --- | --- | --- |
| feat: inspect captured dbt build evidence | Summarize saved manifest and run result artifacts against the required models and test outcomes. Depends on the documented repo models and reader build. | Exercise missing model IDs, failed tests and a complete synthetic build. Report incomplete evidence and return a failing status. |
| feat: index sandbox evidence files and checksums | Make omissions and changed files visible for reviewers using the evidence directory layout and build summary. | Build an index from synthetic captures and verify stable sorted paths, digests and missing-file errors. |
| test: rehearse a reader evidence bundle offline | Combine landing, mart and dbt captures from a deterministic fixture rehearsal. Depends on the two preceding tools. | Verify a complete bundle passes and an altered or absent capture fails. Use no cloud clients. |
| docs: record acceptance bundle checks and sequence feature closeout | Update the guide, roadmap, acceptance matrix and development log after the rehearsal. | Walk all documented commands and record which gates still require hosted, review or warehouse evidence. Keep December 9–10 feature completion and December 12 handoff targets visible. |
