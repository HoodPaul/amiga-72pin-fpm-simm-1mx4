#!/usr/bin/env python3
"""Complete PD4 and PD-link ground routes without moving existing copper.

The stored orthogonal/45-degree path was checked with native KiCad 9 DRC.
Run on the routed PCB before final validation/export. Refills both zones.
"""
from pathlib import Path
import json
import pcbnew as p
R=Path(__file__).resolve().parents[1]
b=p.LoadBoard(str(R/'FPM4x8-SIMM.kicad_pcb'))
d=json.loads((R/'source/pd4-route.json').read_text())
def mm(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def xy(pt):return (round(p.ToMM(pt.x),5),round(p.ToMM(pt.y),5))
# Remove the two rejected GND-via trial positions, if present in a working file.
for t in list(b.GetTracks()):
 if isinstance(t,p.PCB_VIA) and t.GetNetname()=='/GND' and xy(t.GetPosition()) in [(110.1,96.5),(108.9,91.5)]:b.Remove(t)
 elif not isinstance(t,p.PCB_VIA) and t.GetNetname()=='/GND' and t.GetLayer()==p.F_Cu and {xy(t.GetStart()),xy(t.GetEnd())}=={(108.9,96.5),(110.1,96.5)}:b.Remove(t)
seen_tracks=set();seen_vias=set()
for t in b.GetTracks():
 if isinstance(t,p.PCB_VIA):seen_vias.add((t.GetNetname(),xy(t.GetPosition())))
 else:seen_tracks.add((t.GetNetname(),t.GetLayer(),tuple(sorted([xy(t.GetStart()),xy(t.GetEnd())]))))
def track(net,la,a,c,w):
 key=(net,la,tuple(sorted([tuple(a),tuple(c)])))
 if key in seen_tracks:return
 t=p.PCB_TRACK(b);t.SetStart(mm(*a));t.SetEnd(mm(*c));t.SetWidth(p.FromMM(w));t.SetLayer(la);t.SetNet(b.FindNet(net));b.Add(t);seen_tracks.add(key)
def via(net,at):
 key=(net,tuple(at))
 if key in seen_vias:return
 v=p.PCB_VIA(b);v.SetPosition(mm(*at));v.SetWidth(p.F_Cu,p.FromMM(d['via_diameter_mm']));v.SetDrill(p.FromMM(d['via_drill_mm']));v.SetLayerPair(p.F_Cu,p.B_Cu);v.SetViaType(p.VIATYPE_THROUGH);v.SetNet(b.FindNet(net));b.Add(v);seen_vias.add(key)
for a,c in zip(d['path'],d['path'][1:]):
 if a[0]==c[0]:track('/PD4',b.GetLayerID(a[0]),a[1:],c[1:],d['track_width_mm'])
 else:
  assert a[1:]==c[1:]
  via('/PD4',a[1:])
a,c=d['ground_stub'];track('/GND',p.F_Cu,a,c,d['ground_track_width_mm']);via('/GND',c)
b.BuildConnectivity();p.ZONE_FILLER(b).Fill(b.Zones())
p.SaveBoard(str(R/'FPM4x8-SIMM.kicad_pcb'),b)
print('PD4 and PD-link ground completion applied; rerun native DRC.')
