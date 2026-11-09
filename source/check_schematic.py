#!/usr/bin/env python3
"""Verify exported schematic connectivity against the committed pin map.
Run after kicad-cli sch export netlist --format kicadxml.
This verifies CAD connectivity, not donor identity or hardware operation.
"""
import json,xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
d=json.loads((ROOT/'data/design-data.json').read_text());maps=d['maps']
r=ET.parse(ROOT/'data/schematic-netlist.xml').getroot();actual={};errors=[];count=0
for net in r.findall('./nets/net'):
 for node in net.findall('node'):actual[node.get('ref'),node.get('pin')]=net.get('name')
for ref,pins in maps.items():
 for pin,net in pins.items():
  if net is None:
   got=actual.get((ref,pin))
   if got is not None and not got.startswith('unconnected-'):errors.append(f'{ref}.{pin} should be NC, found {got}')
   continue
  count+=1;got=actual.get((ref,pin));want='/'+net
  if got!=want:errors.append(f'{ref}.{pin}: expected {want}, found {got}')
# Device-family and bank assertions independent of generator loop structure.
expected={1:'DQ0',2:'DQ1',3:'WE_N',4:'RAS_N',5:'A9',9:'A0',10:'A1',11:'A2',12:'A3',13:'VCC',14:'A4',15:'A5',16:'A6',17:'A7',18:'A8',22:'OE_N',23:'CAS_N',24:'DQ2',25:'DQ3',26:'GND'}
assert {int(k):v for k,v in d['chip_pinout'].items()}==expected
assert len(maps['J1'])==72
assert [maps['J1'][str(i)] for i in range(67,71)]==['PD1','PD2','PD3','PD4']
for i in range(1,17):
 m=maps[f'U{i}'];b=4*((i-1)%8)
 assert [m[str(p)] for p in [1,2,24,25]]==[f'DQ{j}' for j in range(b,b+4)]
 assert m['23']==f'CAS{b//8}_N'
 assert m['22']=='GND' and m['13']=='+5V' and m['26']=='GND'
 expected_ras=('RAS0_N' if b<16 else 'RAS2_N') if i<=8 else ('REAR_LO_N' if b<16 else 'REAR_HI_N')
 assert m['4']==expected_ras
 for p in [5,9,10,11,12,14,15,16,17,18]:assert m[str(p)]==expected[p]
report=f'KiCad XML netlist checked against design-data.json: {count} connected symbol pins checked; {len(errors)} mismatches.\n'
report+='Independent device pinout, all sixteen data/CAS/RAS mappings, address mapping, power/OE and PD contact assertions passed.\n'
report+='No-connect connector contacts also checked. This is CAD-only validation.\n'
if errors:report+='\n'.join(errors)+'\n'
(ROOT/'validation/schematic-map.txt').write_text(report);print(report)
assert not errors
