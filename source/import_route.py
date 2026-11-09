#!/usr/bin/env python3
"""Import the reviewed DSN/SES route, add mixed-layer supply fill and check."""
from pathlib import Path
import pcbnew as p
r=Path(__file__).resolve().parents[1]
b=p.LoadBoard(str(r/'routing/prepared.kicad_pcb'))
assert p.ImportSpecctraSES(b,str(r/'routing/routed.ses'))
z=p.ZONE(b);z.SetLayer(p.In2_Cu);z.SetNet(b.FindNet('/+5V'));z.SetZoneName('+5V fill around signals');z.SetLocalClearance(p.FromMM(.2));z.SetMinThickness(p.FromMM(.2));z.SetPadConnection(p.ZONE_CONNECTION_FULL);z.Outline().NewOutline()
for x,y in [(105.5,86.1),(212.45,86.1),(212.45,107.7),(105.5,107.7)]:z.Outline().Append(p.FromMM(x),p.FromMM(y))
b.Add(z);b.BuildConnectivity();p.ZONE_FILLER(b).Fill(b.Zones());p.SaveBoard(str(r/'FPM4x8-SIMM.kicad_pcb'),b)
print('Imported routing;',len(b.GetTracks()),'tracks/vias',len(b.Zones()),'zones')
