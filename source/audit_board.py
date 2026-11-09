#!/usr/bin/env python3
"""Independent read-only native PCB/schematic/mechanical audit.

Run with the Python supplied with KiCad (here /usr/bin/python3). This script
does not import the generator or use design-data.json as its expected map.
It never saves, refills or routes a board. Run DRC separately after routing.

Manufacturer pin/package drawings manually reviewed for this audit:
  Hyundai HY514400A, 1AC07-30-MAY95, PDF pp. 1 and 17.
  NEC uPD424400, PDF pp. 4 and 26 (printed pp. 418 and 440).
  Hyundai HYM532100A/HYM532200A module connection/PD tables, PDF p. 2.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

import pcbnew as p

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--board', type=Path, default=ROOT/'FPM4x8-SIMM.kicad_pcb')
parser.add_argument('--netlist', type=Path, default=ROOT/'data/schematic-netlist.xml')
parser.add_argument('--reference', type=Path,
                    default=ROOT/'source/reference/source/copper-reference-A6.kicad_pcb')
parser.add_argument('--report-dir', type=Path, default=ROOT/'validation')
args = parser.parse_args()
checks = []
failures = []

def check(condition, description):
    (checks if condition else failures).append(description)
    return bool(condition)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def pt(v):
    return (v.x, v.y)

def mmpt(v):
    return (round(p.ToMM(v.x), 6), round(p.ToMM(v.y), 6))

NC_CONTACTS = {'11','19','29','35','36','37','38','46','48','66','71'}

def normalise_nc(ref, pin, name):
    """Accept only the exact KiCad NC metadata for an intended unused J1 pin."""
    name = name.removeprefix('/')
    if ref == 'J1' and pin in NC_CONTACTS and name == f'unconnected-(J1-NC-Pad{pin})':
        return ''
    return name

def net(pad):
    return normalise_nc(pad.GetParentFootprint().GetReference(),
                        pad.GetNumber(), pad.GetNetname())

def layers(item):
    return tuple(sorted(p.BOARD.GetStandardLayerName(i) for i in item.GetLayerSet().Seq()))

def pad_geometry(pad):
    return (pad.GetNumber(), pt(pad.GetPosition()), pt(pad.GetSize()),
            pad.GetOrientationDegrees(), int(pad.GetShape()),
            int(pad.GetAttribute()), layers(pad), pt(pad.GetDrillSize()),
            pad.GetRoundRectCornerRadius(), pad.GetLocalSolderMaskMargin(),
            pad.GetLocalSolderPasteMargin())

def edge_geometry(board):
    result = []
    for g in board.GetDrawings():
        if g.GetLayer() != p.Edge_Cuts:
            continue
        result.append((g.GetShapeStr(), pt(g.GetStart()), pt(g.GetEnd()),
                       pt(g.GetArcMid()) if g.GetShape() == p.SHAPE_T_ARC else None,
                       g.GetWidth()))
    return sorted(result)

# Explicit JEDEC non-parity 72-contact assignment, independently transcribed.
edge_signals = '''GND DQ0 DQ16 DQ1 DQ17 DQ2 DQ18 DQ3 DQ19 +5V NC A0 A1 A2 A3 A4 A5 A6 NC DQ4 DQ20 DQ5 DQ21 DQ6 DQ22 DQ7 DQ23 A7 NC +5V A8 A9 RAS3_N RAS2_N NC NC NC NC GND CAS0_N CAS2_N CAS3_N CAS1_N RAS0_N RAS1_N NC WE_N NC DQ8 DQ24 DQ9 DQ25 DQ10 DQ26 DQ11 DQ27 DQ12 DQ28 +5V DQ29 DQ13 DQ30 DQ14 DQ31 DQ15 NC PD1 PD2 PD3 PD4 NC GND'''.split()
assert len(edge_signals) == 72
expected = {'J1': {str(i): ('' if v == 'NC' else v)
                   for i, v in enumerate(edge_signals, 1)}}

# SOJ20/26 uses physical numbers 1..26 with absent leads 6..8 and 19..21.
# Hyundai calls data DQ0..3; NEC calls the same pins I/O1..4.
address_pins = {5: 9, 9: 0, 10: 1, 11: 2, 12: 3,
                14: 4, 15: 5, 16: 6, 17: 7, 18: 8}
lead_numbers = set(range(1, 6)) | set(range(9, 19)) | set(range(22, 27))
for n in range(1, 17):
    base = ((n - 1) % 8) * 4
    ras = ('RAS0_N' if base < 16 else 'RAS2_N') if n <= 8 else (
           'REAR_LO_N' if base < 16 else 'REAR_HI_N')
    pins = {1: f'DQ{base}', 2: f'DQ{base+1}', 3: 'WE_N', 4: ras,
            13: '+5V', 22: 'GND', 23: f'CAS{base//8}_N',
            24: f'DQ{base+2}', 25: f'DQ{base+3}', 26: 'GND'}
    pins.update({pin: f'A{a}' for pin, a in address_pins.items()})
    expected[f'U{n}'] = {str(pin): signal for pin, signal in pins.items()}
    expected[f'C{n}'] = {'1': '+5V', '2': 'GND'}
for ref in ['CB1', 'CB2']:
    expected[ref] = {'1': '+5V', '2': 'GND'}
expected.update({
    'R1': {'1': 'RAS1_N', '2': 'REAR_LO_N'},
    'R2': {'1': 'RAS3_N', '2': 'REAR_HI_N'},
    'R3': {'1': '+5V', '2': 'REAR_LO_N'},
    'R4': {'1': '+5V', '2': 'REAR_HI_N'},
})
for n in range(1, 5):
    expected[f'PD{n}'] = {'1': f'PD{n}', '2': 'GND'}

inputs = {str(path.resolve()): digest(path) for path in [args.board, args.netlist, args.reference]}
b = p.LoadBoard(str(args.board))
refb = p.LoadBoard(str(args.reference))
fps = {f.GetReference(): f for f in b.GetFootprints() if list(f.Pads())}
check(len(fps) == len([f for f in b.GetFootprints() if list(f.Pads())]), 'Unique electrical footprint references')
check(set(fps) == set(expected), 'Exact expected component/reference population')

xml = ET.parse(args.netlist)
xmlnets = {}
for xnet in xml.findall('./nets/net'):
    name = xnet.get('name', '').removeprefix('/')
    for node in xnet.findall('node'):
        key = (node.get('ref'), node.get('pin'))
        check(key not in xmlnets, f'XML assigns {key[0]}.{key[1]} only once')
        xmlnets[key] = normalise_nc(*key, name)
xmlrefs = {c.get('ref') for c in xml.findall('./components/comp')}
check(xmlrefs == set(expected), 'Exported schematic has exact electrical component references')

physical_count = 0
logical_count = 0
for ref, assignments in expected.items():
    if ref not in fps:
        continue
    fp = fps[ref]
    pads = list(fp.Pads())
    actual_counts = Counter(pad.GetNumber() for pad in pads)
    check(actual_counts == Counter({pin: (2 if ref == 'J1' else 1) for pin in assignments}),
          f'{ref}: exact pad numbering and multiplicity')
    for pin, expected_net in assignments.items():
        check(xmlnets.get((ref, pin), '') == expected_net,
              f'{ref}.{pin}: schematic agrees with independently expected {expected_net or "NC"}')
        logical_count += 1
    for pad in pads:
        pin = pad.GetNumber()
        if pin not in assignments:
            continue
        check(net(pad) == assignments[pin],
              f'{ref}.{pin} on {layers(pad)}: native pad net is {assignments[pin] or "NC"}')
        physical_count += 1
check(all(ref in expected and pin in expected[ref] for ref, pin in xmlnets),
      'No unexpected schematic net nodes')

oldj = next(f for f in refb.GetFootprints() if f.GetReference() == 'J1')
if 'J1' in fps:
    check(sorted(pad_geometry(x) for x in fps['J1'].Pads()) ==
          sorted(pad_geometry(x) for x in oldj.Pads()),
          'All 144 connector pad geometries, layers, positions and mask/paste settings exactly preserve A6')
    check(all(not any('Paste' in layer for layer in layers(x)) for x in fps['J1'].Pads()),
          'No solder paste aperture on any edge contact')
    nc_codes = {pad.GetNetCode() for pad in fps['J1'].Pads()
                if pad.GetNumber() in NC_CONTACTS and pad.GetNetCode()}
    for pad in fps['J1'].Pads():
        if pad.GetNumber() not in NC_CONTACTS or not pad.GetNetCode():
            continue
        check(pad.GetPinFunction() == 'NC' and pad.GetPinType() == 'no_connect',
              f'J1.{pad.GetNumber()}: explicit unused-pad metadata is NC/no_connect')
    check(not any(track.GetNetCode() in nc_codes for track in b.GetTracks()),
          'No track or via is assigned to an unused contact net')
    check(not any(zone.GetNetCode() in nc_codes for zone in b.Zones()),
          'No copper zone is assigned to an unused contact net')
check(edge_geometry(b) == edge_geometry(refb),
      'All 13 Edge.Cuts lines/arcs/circles exactly preserve A6, including key and retaining holes')
check(b.GetCopperLayerCount() == 4, 'Exactly four copper layers')
check(b.GetDesignSettings().GetBoardThickness() == p.FromMM(1.2), 'Board thickness is 1.2 mm nominal')

for n in range(1, 17):
    ref = f'U{n}'
    if ref not in fps:
        continue
    fp = fps[ref]
    back = n > 8
    check(fp.GetLayer() == (p.B_Cu if back else p.F_Cu), f'{ref}: correct front/rear face')
    check(set(int(pad.GetNumber()) for pad in fp.Pads()) == lead_numbers,
          f'{ref}: 20 leads; absent 6–8 and 19–21')
    origin = fp.GetPosition()
    for pad in fp.Pads():
        number = int(pad.GetNumber())
        # Marking-side pin1 is upper left; bottom footprints mirror that geometry.
        x = (-3.7 if number <= 13 else 3.7) * (-1 if back else 1)
        y = (number-7)*1.27 if number <= 13 else (20-number)*1.27
        actual = mmpt(pad.GetPosition()-origin)
        check(actual == (round(x, 6), round(y, 6)),
              f'{ref}.{number}: manufacturer physical lead position/gap/pin1 orientation')
        check(mmpt(pad.GetSize()) == (2.1, .7), f'{ref}.{number}: 2.1 × 0.7 mm land')
        check(layers(pad) == tuple(sorted(['B.Cu','B.Mask','B.Paste'] if back else ['F.Cu','F.Mask','F.Paste'])),
              f'{ref}.{number}: correct face/copper/mask/paste')
    courtyard = [g for g in fp.GraphicalItems() if g.GetLayer() == (p.B_CrtYd if back else p.F_CrtYd)]
    vertices = {mmpt(v-origin) for g in courtyard for v in [g.GetStart(), g.GetEnd()]}
    check(len(courtyard) == 4 and vertices == {(-5.,-9.05),(-5.,9.05),(5.,-9.05),(5.,9.05)},
          f'{ref}: 10 × 18.1 mm closed courtyard, 0.25 mm beyond 9.5 mm land span and 17.6 mm maximum body')

# Check rank contents without trusting component ordering or declared JSON map.
for rank in [range(1, 9), range(9, 17)]:
    bits = [net(pad) for n in rank for pad in fps[f'U{n}'].Pads()
            if pad.GetNumber() in ['1','2','24','25']]
    check(Counter(bits) == Counter(f'DQ{i}' for i in range(32)),
          f'U{rank.start}–U{rank.stop-1}: each 32-bit rank has every data bit exactly once')
    check(len(bits) * 1048576 // 8 == 4194304, f'U{rank.start}–U{rank.stop-1}: rank is 4 MiB')

# Net topology counts catch inadvertent joining or missing supply/control pads.
for signal, required in {
    '+5V': {(f'U{n}','13') for n in range(1,17)},
    'GND': {(f'U{n}',pin) for n in range(1,17) for pin in ['22','26']},
    'WE_N': {(f'U{n}','3') for n in range(1,17)},
}.items():
    actual = {(ref,pad.GetNumber()) for ref,fp in fps.items() for pad in fp.Pads()
              if ref.startswith('U') and net(pad) == signal}
    check(actual == required, f'{signal}: complete and exclusive DRAM supply/OE/write topology')
check(len({fps['U1'].FindPadByNumber(str(pin)).GetNetCode() for pin in address_pins}) == 10,
      'Ten separate address nets; no address alias')
check(len({fps[f'U{n}'].FindPadByNumber('23').GetNetCode() for n in [1,3,5,7]}) == 4,
      'Four separate byte CAS nets')

for path, before in inputs.items():
    check(digest(Path(path)) == before, f'Input unchanged throughout read-only audit: {Path(path).name}')

limits = [
    'This audit checks native pad assignments, schematic parity and package/mechanical geometry.',
    'It does not check completed trace/zone connectivity, shorts, clearance or Gerber equivalence; run final KiCad DRC and fabrication export review separately.',
    'J-lead pad sizing is a reviewed custom land pattern, not a manufacturer-issued recommended footprint or physical recovered-part measurement.',
    'Courtyard envelopes cover the published maximum 17.6 mm body length and 8.67 mm lead span; nominal lead pitch is 1.27 mm with the 20/26 central gap.',
    'No hardware timing, refresh, authenticity, thermal behaviour or A4000 compatibility is established by this audit.',
]
report = {
    'result': 'PASS' if not failures else 'FAIL',
    'date_utc': datetime.now(timezone.utc).isoformat(),
    'kicad_version': p.GetBuildVersion(),
    'input_sha256': inputs,
    'checks_passed': len(checks), 'failures': failures,
    'physical_pads_checked': physical_count, 'logical_pins_checked': logical_count,
    'scope_limits': limits, 'checks': checks,
}
args.report_dir.mkdir(parents=True, exist_ok=True)
(args.report_dir/'independent-audit.json').write_text(json.dumps(report, indent=2)+'\n')
lines = ['FPM4x8-SIMM independent native audit', '', f'Result: {report["result"]}',
         f'KiCad: {report["kicad_version"]}', f'Checks passed: {len(checks)}; failures: {len(failures)}',
         f'Physical pads: {physical_count}; logical pins: {logical_count}', '',
         'Input SHA256:'] + [f'{path}: {sha}' for path,sha in inputs.items()]
lines += ['', 'Scope and limits:']+limits+['','Failures:']+(failures or ['None'])+['','Passed checks:']+checks
(args.report_dir/'independent-audit.txt').write_text('\n'.join(lines)+'\n')
print(f'{report["result"]}: {len(checks)} checks; {len(failures)} failures; {physical_count} physical pads.')
for failure in failures:
    print('FAIL:', failure)
sys.exit(bool(failures))
