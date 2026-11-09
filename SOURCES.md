# Electrical and mechanical sources

Reviewed 9 November 2026.

| Source | Use |
| --- | --- |
| [Hyundai HY514400A manufacturer scan](https://www.ardent-tool.com/datasheets/Hyundai_HY514400A.pdf), PDF pages 1,17,18 | 1M×4 organisation, 5V, FPM,70ns,1024 refresh cycles/16ms, pinout and SOJ20/26 dimensions |
| [NEC uPD424400 manufacturer scan](https://wakamatsu.biz/uPD424400.pdf), PDF pages 1,2,4,26 | Electrical compatibility and maximum SOJ package envelope; LA package family |
| [Hyundai HYM532100A 4MB module scan](https://datasheet.datasheetarchive.com/originals/scans/Scans-101/DSAIHSC000142489.pdf), page 2 | RAS/CAS byte groups, OE grounded, 0.22µF per chip and4MB presence detect |
| [Hyundai HYM532200A 8MB module scan](https://datasheet.datasheetarchive.com/originals/scans/Scans-060/DSA2IH0067142.pdf), page 2 | Two-rank wiring and8MB presence detect |
| [Existing SIMM repository](https://github.com/HoodPaul/amiga-72pin-fpm-simm), b6bf8ff9898979521396618cf54d43f41eb394d4 | Exact connector/outline reference, rear-rank links, capacitor choice, artwork and manufacturing history |
| [JLCPCB rigid PCB capabilities](https://jlcpcb.com/capabilities/Capabilities) | Verification that four layers,1.2mm,0.20mm traces/spacing and0.60/0.30mm vias are within the listed manufacturing range |

Manufacturer documents were inspected as original scans. They are linked rather than redistributed. The NEC photograph appears to read424400-70, not42440-70. Date/batch markings do not establish full part provenance or recovered-chip health.

The combined package envelope used is17.60mm body length,8.67mm maximum outside lead span and3.76mm maximum height. The project land pattern uses2.1×0.7mm pads at±3.7mm row centres and1.27mm pitch, with physical positions6–8 and19–21 absent. This is a derived hand-assembly land pattern, not a manufacturer-published recommended footprint.
