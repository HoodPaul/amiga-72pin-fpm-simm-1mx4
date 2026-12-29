# FPM4x8-SIMM X1 project instructions

## Project context

- Repository: `HoodPaul/amiga-72pin-fpm-simm-1mx4`, default branch `main`.
- Purpose: replace damaged 72-pin FPM SIMMs and reuse working DRAM chips recovered from them.
- Baseline: the JMC-only X1 package from 9 November 2026. Open `FPM4x8-SIMM.kicad_pro` in KiCad 9 or newer.
- Start with `README.md` for project status and donor part requirements. Use `ASSEMBLY.md` and the capacity-specific BOM under `variants/` for population. Read `FABRICATION.md` and `validation/RELEASE-REVIEW.md` before using manufacturing outputs.
- See `source/AGENTS.md` for CAD workflow and `manufacturing/AGENTS.md` for export and verification. Record new decisions and physical test evidence in the relevant project documentation so future sessions can pick up from the repository.

## Design constraints

Read README.md, source/WORKFLOW.md, ASSEMBLY.md and validation/RELEASE-REVIEW.md before editing. This is a KiCad hardware project, separate from HY5118160 Rev A7.

Native PCB and schematic are authoritative. Preserve exact SIMM contact/outline/hole geometry unless Paul requests a mechanical change. Latest artwork instruction, 9 November 2026: JMC is the only PCB logo. Do not reintroduce UK Computing text or the cog logo, and omit AMIGA from the silkscreen title. Keep JMC at the upper-right with equal 0.65 mm top/right margins. Both faces have pin 1 and 72 labels; Front is beyond pin 72 on the front, and Rear is at the matching left-hand end when viewed from the rear. Retain the documentary attribution. Do not run generation or routing-import scripts for routine documentation/artwork edits.

Use exact HY514400AJ-70 or NEC uPD424400LA-70 family characteristics and the SOJ20/26 pin numbering, with central lead gaps. One rank is eight 1M×4 chips. Four MB uses the front rank only; eight MB uses both ranks. Use 220nF new capacitors per fitted chip. Follow the selected BOM and PD/R1–R4 table.

No hardware test exists for X1. A7 success does not validate X1. Preserve the known 144 inherited contact-edge findings and 22 unused-connector parity warnings. Do not suppress new routing errors or call the full DRC clean. After CAD changes, run native ERC/DRC and independent mapping/mechanical audits, inspect previews, then regenerate exports and hashes. Paid ordering, CAM approval and hardware tests are separate actions.

Use British English and keep manufacturing status factual. The accepted delivered PCB is the baseline. Historical generators overwrite later edits.
