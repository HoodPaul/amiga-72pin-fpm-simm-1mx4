# Assembly and first test

This is a 5 V, 70 ns FPM prototype. The donor chips and this new PCB have not been qualified together in an Amiga. Do not transfer the earlier A7 hardware result to this design.

## Choose the population first

| Item | 4 MB front only | 8 MB front and rear |
| --- | --- | --- |
| DRAM | U1–U8 | U1–U16 |
| 220 nF / 16 V or higher, X7R, 0805 | C1–C8 | C1–C16 |
| 4.7 µF / 16 V or higher, X7R, 0805 | CB1 | CB1 and CB2 |
| R1/R2, 0603 | Leave empty | 0 Ω each |
| R3/R4, 0603 | Leave empty | 10 kΩ each |
| PD1/PD2, 0603 | 0 Ω each | Leave empty |
| PD3, 0603 | 0 Ω | 0 Ω |
| PD4 | Leave empty | Leave empty |

For a 4 MB assembly, omit every rear DRAM/capacitor and R1–R4. A fully populated module with rear control links removed remains physically double-sided and has not been specified as an alternative 4 MB population.

## Recover and fit the components

1. Record clear photographs of every chip and its pin-one orientation. Test an intact donor where suitable equipment is available. Corroded boards can also contain damaged chips; recovery alone does not establish that a chip works.
2. Check the complete DRAM family, speed suffix, package and lead arrangement against the manufacturer datasheet. Both specified families have twenty physical leads in twenty-six positions. Positions 6–8 and 19–21 are missing. Do not number the fitted pads consecutively from 1 to 20.
3. Measure a removed device against the supplied footprint. Inspect the body width, 1.27 mm lead pitch, missing-pin gaps and pin-one mark. Do this before soldering a complete board.
4. Inspect the bare PCB for edge quality, retaining-hole clearance, contact finish and shorts. Measure finished thickness and check its fit in the intended socket without force. The nominal order thickness is 1.2 mm.
5. Fit the selected new capacitors, links and pull-ups. Fit DRAMs with the orientation shown on that face's silkscreen. Rear footprints are mirrored in the PCB view; their visible pin-one mark is the assembly reference.
6. Inspect all joints under magnification. Check for adjacent-pin bridges, unsoldered J-leads, lifted pads and corrosion residue. Confirm that +5 V is not shorted to GND before insertion. Capacitors may cause a temporary changing resistance reading.
7. Confirm the installed population and PD settings against the table. A PD strap does not change a 70 ns chip into a faster device.

## First hardware test

Switch the host off and disconnect power before changing a SIMM. Record the computer/motherboard revision, CPU, memory configuration, donor markings and board revision with each result.

Start with one 4 MB front-only module in a known-compatible Fast RAM arrangement. Confirm detection, then run full address/data-pattern and sustained memory tests. Exercise cold start, warm reset and an idle/retention interval. Repeat with the fully populated 8 MB build in a host slot/configuration that supports it. Test both byte halves and both ranks; initial capacity detection alone is insufficient.

The previous A7 project demonstrated four 4 MB modules as Fast RAM and a physically 8 MB module supplying 2 MB Chip RAM. That evidence applies to the HY5118160 A7 hardware. This new twenty-lead design, including any Chip RAM use and the two-8 MB Fast RAM arrangement, needs its own test record. An 8 MB module cannot give an A4000 8 MB of Chip RAM.

If a module is misdetected, unstable or warms unexpectedly, switch off and recheck the donor family, orientation, supply shorts, byte/CAS mapping, rank links and solder joints. Do not try to compensate for a faulty build by changing the stated speed straps.
