#!/usr/bin/env python3
"""Apply final artwork/metadata after routing; run once immediately after importing the accepted session."""
from pathlib import Path
import json
import pcbnew as p
r=Path(__file__).resolve().parents[1]
b=p.LoadBoard(str(r/'FPM4x8-SIMM.kicad_pcb'))
data=json.loads((r/'data/design-data.json').read_text())
def mm(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
for f in b.GetFootprints():
 ref=f.GetReference();component=data['components'][ref]
 f.SetFPID(p.LIB_ID(*component['footprint'].split(':')))
 if ref.startswith('U'):f.Reference().SetTextSize(mm(1,1))
 if ref=='J1':
  for pad in f.Pads():
   if data['maps']['J1'][pad.GetNumber()] is None:
    # Leave electrically unused contacts unassigned. KiCad reports their
    # generated NC schematic names as 22 documented parity-only warnings.
    pad.SetNetCode(0);pad.SetPinFunction('NC');pad.SetPinType('no_connect')
 if ref.startswith(('PD','R')):f.Reference().SetTextSize(mm(.8,.8))
 if ref in ['PD1','PD2','PD4']:f.SetAttributes(f.GetAttributes()|p.FP_DNP)
for d in b.GetDrawings():
 if isinstance(d,p.PCB_TEXT) and d.GetText()=='UK Computing':
  d.SetPosition(mm(124,87.3));d.SetTextSize(mm(.9,.9))
source=json.loads((r/'source/uk-logo-polygons.json').read_text())
x0,y0,x1,y1=source['bounds_mm'];scale=3/(y1-y0)
for points in source['polygons']:
 poly=p.SHAPE_POLY_SET();poly.NewOutline()
 for x,y in points:poly.Append(p.FromMM(115.5+(x-(x0+x1)/2)*scale),p.FromMM(87.3+(y-(y0+y1)/2)*scale))
 d=p.PCB_SHAPE(b);d.SetShape(p.SHAPE_T_POLY);d.SetPolyShape(poly);d.SetFilled(True);d.SetWidth(0);d.SetLayer(p.F_SilkS);b.Add(d)
title=b.GetTitleBlock();title.SetTitle('Amiga 4 / 8 MB FPM SIMM - x4 donor design');title.SetRevision('X1');title.SetDate('2026-11-09');title.SetCompany('UK Computing / JMC Electronics')
b.BuildConnectivity();p.ZONE_FILLER(b).Fill(b.Zones());p.SaveBoard(str(r/'FPM4x8-SIMM.kicad_pcb'),b)
print('Applied X1 artwork, native symbol/footprint metadata without altering routing')
