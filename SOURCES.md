# Electrical and mechanical sources

Reviewed 9 November 2026.

| Source | Use |
| --- | --- |
| [Hyundai HY514400A manufacturer scan](https://www.ardent-tool.com/datasheets/Hyundai_HY514400A.pdf), PDF pages 1,17,18 | 1M×4 organisation, 5V, FPM,70ns,1024 refresh cycles/16ms, pinout and SOJ20/26 dimensions |
| [NEC uPD424400 manufacturer scan](https://wakamatsu.biz/uPD424400.pdf), PDF pages 1,2,4,26 | Electrical compatibility and maximum SOJ package envelope; LA package family |
| [Hyundai HYM532100A 4MB module scan](https://datasheet.datasheetarchive.com/originals/scans/Scans-101/DSAIHSC000142489.pdf), page 2 | RAS/CAS byte groups, OE grounded, 0.22µF per chip and4MB presence detect |
| [Hyundai HYM532200A 8MB module scan](https://datasheet.datasheetarchive.com/originals/scans/Scans-060/DSA2IH0067142.pdf), page 2 | Two-rank wiring and8MB presence detect |
| [Existing SIMM repository](https://github.com/HoodPaul/amiga-72pin-fpm-simm-1mx16), b6bf8ff9898979521396618cf54d43f41eb394d4 | Exact connector/outline reference, rear-rank links, capacitor choice, artwork and manufacturing history |
| [JLCPCB rigid PCB capabilities](https://jlcpcb.com/capabilities/Capabilities) | Verification that four layers,1.2mm,0.20mm traces/spacing and0.60/0.30mm vias are within the listed manufacturing range |

The links above point to the original manufacturer scans.

## Donor photograph

The [two damaged SIMMs](references/donor-modules.png) show the reason for the replacement board. The NEC UK devices on the left read `424400-70`. The Hyundai devices on the right show `HY514400A` and `J-70` on separate lines. The right-hand module carries an IBM 4M 70NS label.

The photograph shows the condition of the contacts. The NEC ordering suffix and the electrical condition of the chips remain unconfirmed. See the [X1 assembly drawing](previews/board-preview.png) and [donor recovery checks](ASSEMBLY.md#recover-and-fit-the-components).

## Package dimensions

The design allows for a 17.60 mm body length, an 8.67 mm maximum outside lead span and a 3.76 mm maximum height. The project uses 2.1 × 0.7 mm pads at ±3.7 mm row centres and 1.27 mm pitch, with physical positions 6–8 and 19–21 absent. The team derived this land pattern for hand assembly. It has no published manufacturer recommendation.
