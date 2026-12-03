# Next session — December 3, noon IST

Verify the morning branch, PR checks and development log before starting.
Stack on the latest verified branch while its PR remains open.

| Proposed commit | Purpose and dependency | Validation and definition of done |
| --- | --- | --- |
| feat: verify completed landing packages | Use the morning package format to validate counts, checksums and metadata before a package can be planned for upload. | Accept intact fixture output and reject edited files or missing sources. |
| feat: generate a local deployment plan | Use verified artifacts to map exact GCS object names, BigQuery destinations and job identifiers without submitting requests. | Snapshot the three source mappings and prove changed batches produce distinct job IDs. |
| test: exercise deployment plan across fixture windows | Run the package verification and planning sequence on both history and delta after the planner is available. | Verify stable rerun results, correct quarantine separation and no cloud calls. |
| docs: document deployment planning and blockers | Explain the offline planning workflow and update acceptance, roadmap and the next plan. | Reproduce the commands and flag the remaining approved cloud execution dependency. |
