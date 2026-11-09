# CAD workflow

- Read [WORKFLOW.md](WORKFLOW.md) before running any script. The native PCB and schematic at the repository root are the accepted X1 baseline. The files under `source/reference/` and `routing/` are historical checkpoints used for audit and traceability.
- For artwork edits, check the native PCB against the current baseline and review both faces. Use the method in `check_silkscreen_preservation.py` to check that non-artwork PCB forms and manufacturing geometry are preserved. That script records the X1 update against its specific earlier checkpoint.
- After an electrical or mechanical change, export a fresh XML netlist with KiCad, check the mapping with `check_schematic.py`, run native ERC and DRC with schematic parity, and run `audit_board.py` with KiCad's Python. Compare the new reports with [the X1 release review](../validation/RELEASE-REVIEW.md).
- Keep documentary credits in [NOTICE.md](../NOTICE.md) and record any new source material in [SOURCES.md](../SOURCES.md).
