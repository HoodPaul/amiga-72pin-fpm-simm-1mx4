#!/usr/bin/env python3
"""Trim redundant pad escape tails reported by a fresh native KiCad DRC.

Keeps the pad-to-branch portion when another same-net conductor joins midway.
Only processes reported straight tracks whose start point is a pad centre.
Does not move pads, vias or other routes. Refill and rerun DRC afterwards.
"""
import argparse,json,math
from pathlib import Path
import pcbnew as p
R=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser();ap.add_argument('--input',type=Path,default=R/'FPM4x8-SIMM.kicad_pcb');ap.add_argument('--output',type=Path,default=R/'FPM4x8-SIMM.kicad_pcb');ap.add_argument('--report',type=Path,default=R/'validation/final-drc.json');args=ap.parse_args()
b=p.LoadBoard(str(args.input));drc=json.loads(args.report.read_text())
ids={i['uuid'] for v in drc['violations'] if v['type']=='track_dangling' for i in v['items']}
def xy(v):return (p.ToMM(v.x),p.ToMM(v.y))
def sub(a,c):return a[0]-c[0],a[1]-c[1]
def cross(a,c):return a[0]*c[1]-a[1]*c[0]
def dot(a,c):return a[0]*c[0]+a[1]*c[1]
def norm(a):return math.hypot(*a)
tracks=list(b.GetTracks());pads=[q for f in b.GetFootprints() for q in f.Pads()];changes=[]
for t in tracks:
 if isinstance(t,p.PCB_VIA) or t.m_Uuid.AsString() not in ids:continue
 a,c=xy(t.GetStart()),xy(t.GetEnd());v=sub(c,a);length=norm(v)
 if length<1e-6:continue
 unit=(v[0]/length,v[1]/length)
 anchor=next((q for q in pads if q.GetNetCode()==t.GetNetCode() and q.IsOnLayer(t.GetLayer()) and norm(sub(xy(q.GetPosition()),a))<.00001),None)
 if anchor is None:raise RuntimeError('Not a pad-centre escape: '+t.m_Uuid.AsString())
 contacts=[0.0]
 for o in tracks:
  if o is t or o.m_Uuid==t.m_Uuid or o.GetNetCode()!=t.GetNetCode():continue
  if isinstance(o,p.PCB_VIA):
   at=xy(o.GetPosition());along=dot(sub(at,a),unit);perp=abs(cross(sub(at,a),unit))
   if -.00001<=along<=length+.00001 and perp <= p.ToMM(o.GetWidth(t.GetLayer()))/2+p.ToMM(t.GetWidth())/2+.00001:contacts.append(max(0,min(length,along)))
   continue
  if o.GetLayer()!=t.GetLayer():continue
  q,r=xy(o.GetStart()),xy(o.GetEnd());w=sub(r,q);den=cross(v,w)
  if abs(den)>1e-10:
   at=cross(sub(q,a),w)/den;bt=cross(sub(q,a),v)/den
   if -.00001<=at<=1.00001 and -.00001<=bt<=1.00001:contacts.append(max(0,min(length,at*length)))
  elif abs(cross(sub(q,a),unit))<.00001:
   ends=[dot(sub(z,a),unit) for z in [q,r]]
   if max(ends)>=0 and min(ends)<=length:contacts.append(min(length,max(ends)))
 # Every initial escape is along the long axis of a rectangular SOJ land.
 # If all joins lie inside the land, the land itself preserves connection.
 ang=math.radians(anchor.GetOrientationDegrees());local=(unit[0]*math.cos(ang)-unit[1]*math.sin(ang),unit[0]*math.sin(ang)+unit[1]*math.cos(ang))
 half=[p.ToMM(anchor.GetSize().x)/2,p.ToMM(anchor.GetSize().y)/2]
 pad_reach=min(half[i]/abs(local[i]) for i in [0,1] if abs(local[i])>1e-6)
 reach=max(contacts)
 if reach>=length-.00001:raise RuntimeError('Reported tail still has end attachment: '+t.m_Uuid.AsString())
 entry={'uuid':t.m_Uuid.AsString(),'net':t.GetNetname(),'layer':b.GetLayerName(t.GetLayer()),'old_start':a,'old_end':c,'pad_reach_mm':pad_reach,'last_join_mm':reach}
 if reach<=pad_reach-.00001:b.Remove(t);entry['action']='removed redundant escape inside pad connection'
 else:
  endpoint=(a[0]+unit[0]*reach,a[1]+unit[1]*reach);t.SetEnd(p.VECTOR2I(p.FromMM(endpoint[0]),p.FromMM(endpoint[1])));entry['action']='trimmed to last branch';entry['new_end']=endpoint
 changes.append(entry)
b.BuildConnectivity();p.ZONE_FILLER(b).Fill(b.Zones());p.SaveBoard(str(args.output),b)
print(json.dumps({'changed':len(changes),'removed':sum(x['action'].startswith('removed') for x in changes),'trimmed':sum(x['action'].startswith('trimmed') for x in changes)},indent=2))
(R/'validation/tail-trim.json').write_text(json.dumps(changes,indent=2)+'\n')
