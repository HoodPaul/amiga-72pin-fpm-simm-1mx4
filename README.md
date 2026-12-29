# FPM4x8 SIMM, revision X1

A four-layer, 72-pin, 32-bit non-parity FPM SIMM for replacing damaged modules and reusing working **1M × 4 DRAMs** recovered from them. Populate eight chips on the front for **4 MB**, or eight on each face for **8 MB**. This is a separate design from the four-chip HY5118160-based A7 module.

> [!WARNING]
> **Hobbyist project. Build and use at your own risk.**
>
> Developed with AI assistance under human guidance. Designs may contain errors or untested revisions. Always independently verify before manufacturing, assembling or connecting to valuable hardware.
>
> Please read the full [Disclaimer and Safety Notice](DISCLAIMER.md) before proceeding.

The connector geometry and 107.95 × 25.4 mm outline come from the established [Amiga 72-pin FPM SIMM project](https://github.com/HoodPaul/amiga-72pin-fpm-simm), reviewed at commit `b6bf8ff9898979521396618cf54d43f41eb394d4`. The copper is newly designed for the twenty-lead donor packages. The finished thickness remains nominally **1.2 mm**.

**Prototype status:** this circuit/layout has not been tested in hardware. The successful A7 test does not validate the new DRAM family, increased loading or new routing. Read the supplied validation reports and fabrication release notes before ordering.

The current silkscreen uses JMC branding only, a generic FPM title, and pin/face labels on both sides. The JMC logo has equal 0.65 mm clearance from the upper and right board edges.

## Board preview

The KiCad renders show the bare X1 board with black solder mask, white silkscreen and gold pads.

**Front** · Eight DRAM positions for the 4 MB build.

![Front of the X1 SIMM PCB, showing the JMC logo and pin labels](previews/kicad-front.png)

**Rear** · Eight additional DRAM positions for the 8 MB build.

![Rear of the X1 SIMM PCB, showing population and link settings](previews/kicad-rear.png)

[Front layout drawing](previews/appearance-front.png) · [Rear layout drawing](previews/appearance-rear.png)

## Downloads and validation

The [X1 prototype release](https://github.com/HoodPaul/amiga-72pin-fpm-simm-1mx4/releases/tag/X1) provides the full KiCad project ZIP and the JLCPCB bare-board fabrication ZIP.

- [JLCPCB bare-board ZIP](manufacturing/FPM4x8-SIMM-X1-JLCPCB.zip) · Use this archive for the bare-board upload.
- [Fabrication guide](FABRICATION.md) and [release review](validation/RELEASE-REVIEW.md) · Read both before approving CAM.
- [Schematic PDF](previews/FPM4x8-SIMM-schematic.pdf) and [assembly guide](ASSEMBLY.md) · Check the circuit and component placement for your chosen capacity.

The repository also includes the native KiCad source, local libraries, both bills of materials and populated and unpopulated board previews.

Final CAD results: zero unrouted connections, shorts, spacing violations or dangling tracks/vias. Schematic ERC is clear and the independent mapping/mechanical audit passes 2,478 assertions. The inherited 144 contact-edge findings and 22 unused-contact parity warnings remain explicitly documented. This is a new hardware prototype, not a tested replacement.

## Open the project

Open `FPM4x8-SIMM.kicad_pro` in **KiCad 9 or newer**. The schematic, PCB, symbols and footprints are included locally. The project does not require the original repository to open.

The X1 schematic is arranged with host interface, rear-rank links, presence-detect links and power on the left, followed by eight front DRAMs and eight rear DRAMs. `previews/FPM4x8-SIMM-schematic.pdf` is a searchable vector export.

## Donor parts

| Family | Required characteristics |
| --- | --- |
| Hyundai HY514400AJ-70 | 1M × 4, 5 V ±10%, fast-page mode, 70 ns, 1024 refresh cycles per 16 ms, 20/26-position 300 mil SOJ |
| NEC uPD424400LA-70 family | Same organisation, voltage, FPM mode, refresh and common pinout; confirm the exact recovered package and full part marking |

The photograph shows NEC markings read as **424400-70** and Hyundai **HY514400AJ-70**. The shortened NEC top marking does not itself identify every ordering suffix. Confirm each recovered package has the stated twenty leads and matches the supplied footprint before fitting. Date/batch markings such as 9440MSM16 and 9508B are not speed grades.

One chip stores 4 Mbit, equivalent to 0.5 MB. Eight chips form one 32-bit 4 MB rank; sixteen form two ranks and 8 MB. These are **5 V** modules. The design is for FPM chips, not similarly named EDO or low-voltage substitutes.

Manufacturer sources: [Hyundai HY514400A scan](https://www.ardent-tool.com/datasheets/Hyundai_HY514400A.pdf), [NEC uPD424400 scan](https://wakamatsu.biz/uPD424400.pdf).

## Population

| Build | DRAMs | Local capacitors | Bulk capacitors | Rear-rank links | PD links fitted |
| --- | --- | --- | --- | --- | --- |
| 4 MB / 70 ns | U1–U8, front | C1–C8 | CB1 | R1–R4 omitted | PD1, PD2, PD3 |
| 8 MB / 70 ns | U1–U16, both faces | C1–C16 | CB1, CB2 | R1/R2 = 0 Ω; R3/R4 = 10 kΩ | PD3 |

PD4 is always open. Local capacitors are **220 nF, 0805, X7R, 16 V or higher**. Bulk capacitors are **4.7 µF, 0805, X7R, 16 V or higher**. Fitted PD links are 0 Ω, 0603. Use new passive components.

Use `variants/4MB-70ns/BOM.csv` or `variants/8MB-70ns/BOM.csv` and [ASSEMBLY.md](ASSEMBLY.md). The common PCB and paste layers include every component position; the selected BOM determines what is fitted.

## Circuit

- All seventy-two connector contacts have corresponding same-number contacts on both faces. This is not a 36-contact-per-face connector.
- DQ0–DQ31, A0–A9, WE and the four CAS byte enables are shared across ranks. Each DRAM has four consecutive data bits, with no address permutation.
- Front lower/upper sixteen-bit groups use RAS0/RAS2. Rear groups use RAS1/RAS3 through R1/R2. R3/R4 pull rear RAS inputs high.
- OE is tied to GND. Parity and unused connector positions are unconnected.
- The four physical copper layers are F.Cu, In1.Cu, In2.Cu and B.Cu. In1.Cu is the ground plane; In2.Cu carries signal routing and +5 V fill, as in the earlier four-layer approach.

The increased number of DRAM inputs changes address/control loading compared with A7. A connected schematic and clean spacing checks cannot establish refresh margin or Amiga operation. Test both capacities independently. Any use of a physical 8 MB module in a 2 MB Chip RAM socket requires separate verification for this new design.

## Fabrication and checks

See [FABRICATION.md](FABRICATION.md) for intended JLCPCB settings. The release reports are under `validation/`; they distinguish native CAD checks from physical testing. The inherited contact setback produces known contact-to-edge findings under a generic 0.50 mm rule; these must be reviewed explicitly rather than hidden by disabling checks.

The schematic generator is `source/build_schematic.py`. It rewrites only schematic, local symbols, mapping and population files. `source/check_schematic.py` compares a fresh KiCad XML netlist with the design map and verifies the device, bank and PD mappings. Neither tool tests donor-chip health or hardware timing.

## Reproduction

You may make this board or have it made for **personal and non-commercial use only**. We charge no licence fee. Please [contact us](https://ukcomputing.co.uk/contact-us/) for permission before selling boards or kits or making any other commercial use of the design. See the [reproduction terms](NOTICE.md#permission-to-reproduce).

## Attribution

Project collaboration: **Paul, UK Computing Limited; Jon, JMC Electronics; and AI assistance through Codex**. Revision X1 carries only the JMC logo. Please keep it in its existing upper-right position on shared versions and manufactured boards, and retain the project and template credits. The connector geometry comes from the [A7 project](https://github.com/HoodPaul/amiga-72pin-fpm-simm) and the original [wiretap-retro template](https://github.com/wiretap-retro/72-pin-SIMM-KiCAD-Template). See [attribution and supplied artwork](NOTICE.md).

## Related projects

- [A7 SIMM for 1M × 16 DRAMs](https://github.com/HoodPaul/amiga-72pin-fpm-simm) · Compare the two-chip and four-chip layouts and read the initial A4000D test results.
- [Amiga 4000D IDE expansion](https://github.com/HoodPaul/amiga-4000d-ide-expansion) · Explore a storage expansion for the A4000 desktop.

[Browse all our public Amiga projects on GitHub](https://github.com/search?q=user%3AHoodPaul+topic%3Aamiga+fork%3Atrue+is%3Apublic&type=repositories)
