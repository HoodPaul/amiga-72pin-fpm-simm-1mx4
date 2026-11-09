#!/usr/bin/env python3
from pathlib import Path
import pcbnew as p, math,re
r=Path(__file__).resolve().parents[1]
b=p.LoadBoard(str(r/'FPM4x8-SIMM.kicad_pcb'))
b.BuildConnectivity();p.ZONE_FILLER(b).Fill(b.Zones())
p.SaveBoard(str(r/'routing/prepared.kicad_pcb'),b)
assert p.ExportSpecctraDSN(b,str(r/'routing/prepared.dsn'))
s=(r/'routing/prepared.dsn').read_text()
extra=[]
for name,cx,cy,rad in [('key',158.975,108.1298,2.08),('lhole',108.38,100.84,2.1),('rhole',209.4702,100.84,2.1)]:
 coords=[]
 for i in range(65):
  a=2*math.pi*i/64;coords.extend([f'{(cx+rad*math.cos(a))*1000:.3f}',f'{-(cy+rad*math.sin(a))*1000:.3f}'])
 extra.append('    (keepout '+name+' (polygon signal 0 '+' '.join(coords)+'))')
for name,pts in [('top',[(105,85.6),(212.95,85.6),(212.95,86.1),(105,86.1)]),('right',[(212.45,85.6),(212.95,85.6),(212.95,111),(212.45,111)]),('left',[(105,85.6),(105.5,85.6),(105.5,104.65),(105,104.65)])]:
 extra.append('    (keepout '+name+' (polygon signal 0 '+' '.join(f'{x*1000} {-y*1000}' for x,y in pts+pts[:1])+'))')
s=s.replace('    (via "Via[','\n'.join(extra)+'\n    (via "Via[',1)
# Filled GND plane is the second physical layer; autorouter leaves it intact.
(r/'routing/prepared.dsn').write_text(s)
print('DSN ready',len(s))
