# X1 source and continuation

The delivered FPM4x8-SIMM.kicad_pcb and .kicad_sch are authoritative. Edit them in KiCad 9 or newer. Keep the manufactured A7 project separate. Do not run a generator merely to inspect or change a label: generation replaces the current native design.

Useful read-only checks:

- Run check_schematic.py with ordinary Python after exporting a fresh KiCad XML netlist.
- Run audit_board.py with KiCad's Python. Its expected circuit is transcribed independently and its mechanical reference is included.
- Run kicad-cli pcb drc with --schematic-parity, then inspect all results. Final accepted findings are documented in validation/RELEASE-REVIEW.md.
- Run render_appearance.py with KiCad's Python to update previews. It also needs kicad-cli and Inkscape.

Historical construction tools are included for traceability: build_schematic.py, build_board.py, prepare_route.py and import_route.py. Routing checkpoints and the accepted Specctra session are in routing/. The generated placement was routed using Freerouting 2.0.1 on F.Cu/In2.Cu/B.Cu while retaining In1.Cu as GND. The native 2.5.0 binary was not used for the accepted result.

After importing that session, finish_board.py applies artwork and footprint metadata once. complete_routes.py adds the reviewed PD4 and ground completion. The routing cleanup removed 61 vias used on only one copper layer, then trim_tails.py removed 33 redundant escapes and trimmed one remaining escape to its active branch. These historical cleanup steps are not a substitute for re-running DRC on a changed design. The delivered board already contains all changes. Preserve it as the baseline rather than regenerating it to make routine edits.

The unused contacts remain electrically isolated. Do not connect them to power, data or control signals merely to silence the documented schematic NC metadata warnings. Preserve the 144 contact-tip findings rather than turning off the generic edge-clearance check.

export_manufacturing.py requires an empty manufacturing/gerbers directory. It exports the nine bare-board Gerbers and drill files, then corrects this KiCad build's Gerber job layer-number metadata using the actual Gerber headers. It does not alter copper coordinates. Manufacturer stack-up and ENIG/no-bevel settings must be selected as described in FABRICATION.md.

After any electrical or geometry edit, update the schematic/PCB, regenerate netlist/DRC, rerun independent mapping and mechanical checks, inspect layers and assembly previews, then export new manufacturing files and hashes. Keep actual fabrication/assembly/hardware test results separate from CAD validation.

## JMC-only silkscreen update, 9 November 2026

Paul requested removal of the UK Computing name/cog and AMIGA from the front title, equal top/right spacing for JMC, pin 1/72 labels on both faces, and Front/Rear end labels. The completed native board is authoritative. update_silkscreen_20261109.py records this one-off edit against source/reference/source/X1-before-silkscreen.kicad_pcb; it changes only silk drawing forms and the descriptive title, preserving all electrical CAD verbatim. Historical generators predate this artwork decision and must not be used to overwrite the current board. The preservation report is in validation/silkscreen-preservation.txt.
