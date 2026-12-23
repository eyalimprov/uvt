# uvt-main revisions

Naming: every file of a revision carries its tag, e.g. kicad/uvt-main_X01_1/uvt-main_X01_1.kicad_pcb.
Each layout step that goes to Eyal for review is a new revision (X01_1, X01_2, ...). Older revisions
stay in the repo history and in the review folder copies; libraries (kicad/lib) are not revisioned.

| Rev | Date | Schematic | Layout state | Notes |
|---|---|---|---|---|
| X01_1 | 2026-12-22 | A.14 (unchanged) | Step 1: placement. No copper. Rules 4/4 mil, via 24/12 mil, 20 mil to edge. | SW602 rotated 90 and moved to (-13.75, 0); BZ601 body to (33.36, 3.34). Review: docs/review/uvt-main_X01_1_placement.md |
