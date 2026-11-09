# X1 prototype release review

Date: 9 November 2026. Native CAD: KiCad 9.0.2. Source baseline: HoodPaul/amiga-72pin-fpm-simm commit b6bf8ff9898979521396618cf54d43f41eb394d4.

This is a completed routed prototype package for manufacturer CAM review and initial fabrication. It has not been assembled or tested in an Amiga. The existing A7 hardware result does not establish operation of this new design.

## Native checks

| Check | Result |
| --- | --- |
| Schematic ERC | Zero violations |
| Actual PCB pads versus independent map and schematic XML | 2,478 assertions passed |
| Preserved contact geometry | All 144 face contacts exactly match the A6/A7 mechanical baseline |
| Preserved outline, notch and retaining holes | All 13 Edge.Cuts objects match exactly |
| Functional unrouted connections | Zero |
| Shorts, track spacing, hole spacing and track width | Zero violations |
| Dangling tracks and vias | Zero |
| Routed tracks / through vias | 2192 / 409 |
| Generic contact-to-edge rule | 144 inherited findings, detailed below |
| Schematic parity | 22 unused-contact metadata warnings, detailed below |

The reported independent audit counts are CAD assertions, not physical measurements. Complete reports are included alongside this document.

## Findings retained deliberately

The 144 contact-edge errors are the two-face connector's original contact tips, each approximately 0.2286mm from the lower edge, compared with the generic 0.50mm rule. They are not shorts or missing connections. The pad shapes, positions, outline and setback are unchanged from the established module. No edge-related DRC check was disabled. The previous JLCPCB CAM approval applied only to the previous board; this new file set still needs its own CAM review. Order with no bevel and retain the complete contacts.

The 22 schematic-parity warnings are exactly the two physical faces of unused connector contacts 11,19,29,35,36,37,38,46,48,66,71. The schematic has an explicit no-connect on each; the PCB leaves these contacts electrically unassigned and isolated, preserving the original approach. KiCad's generated schematic NC names therefore differ from the PCB's empty net names. There are no functional-net parity mismatches and no missing functional connections. No parity warning was suppressed.

## Manufacturing export

Four copper Gerbers are present, with X2 attributes L1 top, L2 inner ground, L3 inner mixed signal/+5V, L4 bottom. Masks, silkscreens, outline, drill and job files accompany them. The native drill file contains only 0.30mm plated vias. The two approximately 3.18mm retaining holes remain circular Edge.Cuts profiles, as in the previous design, so the NPTH drill file is intentionally empty. Manufacturer CAM must recognise these as non-plated openings.

The installed KiCad version emitted incorrect L5/L7 inner-layer numbers in its Gerber job JSON, although the Gerber headers themselves correctly stated L2/L3. The job has been normalised to the actual file attributes, exact centreline outline dimensions 107.95×25.4mm and intended ENIG finish. Default guessed dielectric thicknesses were removed from the job; JLCPCB must supply its actual 1.2mm four-layer stack. No Gerber copper, mask, silk, profile or drill coordinates were changed. See source/export_manufacturing.py.

The JLCPCB archive contains bare-board manufacturing data only. Native project, schematic, BOMs and notes are in the outer project archive. No order has been submitted.

## Remaining physical work

Confirm the recovered devices have the correct 20/26-position SOJ leads and match the footprint before soldering. Test one 4 MB front-only module first, then one 8 MB dual-rank module; run extended memory and refresh/retention tests, including cold and warm starts. Verify socket/case clearance and the fabricated connector thickness and edge quality. A physical 8 MB module supplying 2 MB Chip RAM, and the two 8 MB Fast-module configuration, both require validation for this new design.

## Silkscreen update, 9 November 2026

Removed the UK Computing text and cog and the word AMIGA from the front title. JMC is the sole logo, with equal 0.65 mm margins from the top and right edges. Both faces have contact 1 and 72 labels. Front appears beyond contact 72 on the front right; Rear appears at the corresponding left end when viewed from the rear.

The preservation audit passes 45 checks. All non-silkscreen/non-title native forms, including footprints, pads, tracks, vias, outline and filled zones, are byte-for-byte unchanged. The exported four copper layers, two solder masks, outline and drill payloads also match the earlier exports, ignoring only generated date headers. Native DRC findings remain unchanged. See silkscreen-preservation.txt.

## Frozen source

Final native PCB SHA-256: `d38b3695380e1cc3297295a32903697c77cc66b4ba8d973d33c7dd38d4d2c2a4`

## Check configuration

The project retains KiCad default ignored severities for these non-routing checks: footprint_filters_mismatch, footprint_type_mismatch, missing_courtyard, npth_inside_courtyard, pth_inside_courtyard. No ignored severity applies to shorting, track/copper clearance, copper-edge clearance or unconnected items.
