# mech/ - enclosure (written by the enclosure thread only)

The repo is the source of truth. Everything the enclosure thread produces is committed here: models, scripts,
exports, decisions and open items. Nothing should live only in a chat or a chat's workspace.

## Layout

| Path | Contents |
|---|---|
| rev2_2/ | Rev 2.2 package as delivered (PETG). Frozen. |
| rev2_3/ | Rev 2.3 board-facing files (DXFs, fixed parts). Board delta in its README. |
| rev2_4/ | Rev 2.4, the current PLA build: print set, hinge stubs, cover DXF, STEPs, renders, model source. |
| src/ | Shared model modules (models2.py, models4.py) that the per-revision model sources import. |
| backlog-next-revision.md | Open items for the next enclosure revision. |
| TO_ELECTRONICS.md | Inbox from the enclosure thread to the electronics thread. Newest entry at the top. |

## Rules
- The enclosure thread writes only under mech/. The electronics thread writes kicad/, docs/ and tools/ and leaves mech/ alone.
- Messages to the enclosure thread go in docs/TO_ENCLOSURE.md, or wherever the electronics thread keeps its inbox.
- Frame for every board-facing file: hinge-axis coordinates in mm, +x toward the jaws, +y left, +z up.
  KiCad X = 100 + x, KiCad Y = 100 - y.
- Each revision folder gets its own commit. Pull with rebase before pushing; never force-push.
- Text files are ASCII only. No file over 50 MB.

## Rebuilding a revision
1. Put the revision's model source (e.g. rev2_4/cad/models9_rev2_4_source.py) next to src/models2.py and src/models4.py.
2. Run it with CadQuery installed.

The export and render scripts for rev 2.3/2.4 were lost with an earlier workspace. They will be committed under src/
from the next revision on.
