# JLCPCB prototype fabrication settings

Use only the final, dated manufacturing archive accompanied by its validation report. Intermediate placed boards, router inputs and incomplete exports are not ordering files.

| Setting | Intended choice |
| --- | --- |
| Board type | Rigid FR-4, one common PCB for both populations |
| Dimensions | 107.95 × 25.4 mm |
| Copper layers | Four: F.Cu / In1.Cu / In2.Cu / B.Cu |
| Nominal finished thickness | 1.2 mm |
| Copper weight | 1 oz on all four layers, matching the earlier prototype order; confirm available stack-up with JLCPCB |
| Solder mask / silkscreen | Black / white |
| Surface finish | ENIG, matching the earlier prototype approach |
| Gold thickness | 2 microinch if available as before; confirm the quoted process |
| Edge bevel | None |
| Edge plating | None |
| Vias | 0.60 mm pad / 0.30 mm drill; ink plugging/tenting as ordered |
| Retaining holes | Non-plated; preserve the supplied geometry and verify CAM interpretation |
| Electrical test | Required |
| Manufacturer marking | Remove/order-number placement outside contacts and component areas |

The inner ground layer is In1.Cu. In2.Cu is a mixed signal/+5 V layer, not an uninterrupted separate power plane. Check the uploader's layer order against the filenames and Gerber job data.

The preserved edge contacts intentionally approach the board edge more closely than the generic 0.50 mm rule. The native setback is approximately 0.2286 mm. The earlier A7 CAM review does not constitute approval of this new file set: ask JLCPCB to retain the complete contacts and review their new CAM output. No bevel is specified because substantial bevelling could cut into the existing contact geometry.

ENIG is the selected prototype finish. It is not equivalent to wear-resistant selective hard gold for repeated insertion. Do not substitute a gold-finger bevel process without reviewing contact length and setback.

The original retaining-hole outlines may be represented as circular profiles rather than drill records. Confirm that the CAM result has the correct finished non-plated retaining holes and does not silently remove them. Do not double-drill a hole already represented in another supplied layer.

For bare-PCB manufacture, solder-paste files are not needed. If making a stencil, the common paste layers contain all front and rear footprints: select the correct population and face. These files do not authorise paid ordering or assembly of recovered devices by the fabricator.

Before approving manufacture, check board dimensions, 1.2 mm thickness, four copper layers, notch/holes, contact count, contact mask openings, silk legibility and the PCB revision against the preview. Retain the CAM-reviewed files with the manufacturing date; they are distinct from the design source.
