# Manufacturing exports

- Read [FABRICATION.md](../FABRICATION.md) and [the release review](../validation/RELEASE-REVIEW.md). The JLCPCB ZIP contains the bare-board manufacturing files. The KiCad sources, assembly notes and BOMs live outside that ZIP.
- Export from the reviewed native PCB. `source/export_manufacturing.py` requires an empty Gerber output directory. Verify the four copper layers against [LAYER-MAP.txt](LAYER-MAP.txt), the intended ENIG finish and no bevel, and the retaining holes represented on Edge.Cuts. Compare the ZIP members with the loose Gerber and drill files.
- After a revised export, update this directory's `SHA256SUMS.txt` from the files in `gerbers/` and update the repository-level manifest for the changed files. Record which archive and board revision were reviewed.
- Record manufacturer CAM approval and physical test results separately from CAD validation. The X1 package documents a prototype awaiting its own CAM review and hardware testing.
