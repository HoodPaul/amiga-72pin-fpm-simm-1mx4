#!/usr/bin/env python3
"""Generate x4 donor prototype from proven A6 mechanical reference, KiCad 9."""
import json, re, uuid, math, shutil
from pathlib import Path
import pcbnew as p
R=Path(__file__).resolve().parents[1]
REF=R/'source/reference'
NAME='FPM4x8-SIMM'
plug=p.PCB_IO_MGR.PluginFind(p.PCB_IO_MGR.KICAD_SEXP)
def mm(x,y): return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def xy(v): return p.ToMM(v.x),p.ToMM(v.y)
old=p.LoadBoard(str(REF/'source/copper-reference-A6.kicad_pcb'))
b=p.BOARD();b.SetCopperLayerCount(4);b.GetDesignSettings().SetBoardThickness(p.FromMM(1.2))
b.SetLayerType(p.In1_Cu,p.LT_POWER);b.SetLayerType(p.In2_Cu,p.LT_SIGNAL)
for d in old.GetDrawings():
 if d.GetLayer()==p.Edge_Cuts:b.Add(d.Duplicate())
data=json.loads((R/'data/design-data.json').read_text())
maps={r:{int(k):v for k,v in m.items()} for r,m in data['maps'].items()}
nets={}
for s in sorted({v for d in maps.values() for v in d.values() if v}):
 n=p.NETINFO_ITEM(b,'/'+s);b.Add(n);nets[s]=n
lib=R/'FPM4x8.pretty';lib.mkdir(exist_ok=True)
def path_for(ref):
 c=data.get('components',{}).get(ref,{})
 if isinstance(c,dict):u=c.get('uuid')
 else:u=c[0] if c else None
 root=data.get('root_uuid',data.get('rootid'))
 if u and root:return p.KIID_PATH('/'+root+'/'+u)
 return p.KIID_PATH()
def assign(f,ref,value):
 f.SetReference(ref);f.SetValue(data['components'][ref]['value']);f.Value().SetVisible(False);f.SetPath(path_for(ref))
 for pad in f.Pads():
  name=maps[ref].get(int(pad.GetNumber()))
  pad.SetNet(nets[name]) if name else pad.SetNetCode(0)
 f.Reference().SetTextSize(mm(.75,.75));f.Reference().SetTextThickness(p.FromMM(.12))
connector=next(f for f in old.GetFootprints() if f.GetReference()=='J1').Duplicate()
b.Add(connector);connector.SetFPID(p.LIB_ID('FPM4x8','SIMM72'));assign(connector,'J1','72-pin SIMM');connector.Reference().SetVisible(False)
cf=connector.Duplicate();cf.SetPosition(mm(0,0));cf.SetReference('REF**');cf.SetValue('SIMM72')
for pad in cf.Pads():pad.SetNetCode(0)
plug.FootprintSave(str(lib),cf)
def line(f,a,c,layer,w=.12):
 d=p.PCB_SHAPE(f)
 d.SetShape(p.SHAPE_T_SEGMENT);d.SetStart(mm(*a));d.SetEnd(mm(*c));d.SetLayer(layer);d.SetWidth(p.FromMM(w))

 f.Add(d)
def rect(f,w,h,layer):
 vs=[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]
 for a,c in zip(vs,vs[1:]+vs[:1]):line(f,a,c,layer)
soj=p.FOOTPRINT(b);soj.SetFPID(p.LIB_ID('FPM4x8','SOJ20_26_300mil'));soj.SetAttributes(p.FP_SMD)
soj.SetReference('REF**');soj.SetValue('SOJ20_26_300mil');soj.Value().SetVisible(False)
for n in list(range(1,6))+list(range(9,19))+list(range(22,27)):
 pad=p.PAD(soj);pad.SetNumber(str(n));pad.SetAttribute(p.PAD_ATTRIB_SMD);pad.SetShape(p.PAD_SHAPE_RECT)
 pad.SetSize(mm(2.1,.7));pad.SetPosition(mm(-3.7 if n<=13 else 3.7,(n-7)*1.27 if n<=13 else (20-n)*1.27))
 ls=p.LSET()
 for la in [p.F_Cu,p.F_Paste,p.F_Mask]:ls.AddLayer(la)
 pad.SetLayerSet(ls);soj.Add(pad)
rect(soj,7.75,17.6,p.F_Fab);rect(soj,10.0,18.1,p.F_CrtYd)
line(soj,(-3.9,-8.9),(3.9,-8.9),p.F_SilkS);line(soj,(-3.9,8.9),(3.9,8.9),p.F_SilkS)
line(soj,(-5.1,-8.2),(-5.1,-7.6),p.F_SilkS,.22)
soj.Reference().SetPosition(mm(0,-9.5));plug.FootprintSave(str(lib),soj)
for name in ['C_0805','R_0603']:
 f=plug.FootprintLoad(str(REF/'HY8M.pretty'),name);f.SetFPID(p.LIB_ID('FPM4x8',name));plug.FootprintSave(str(lib),f)
positions={};order=[1,5,2,6,3,7,4,8]
for pos,i in enumerate(order):
 x=116.6+12.1*pos
 for back in (False,True):
  n=i+8*back;positions['U'+str(n)]=(x,98.,back,0)
  positions['C'+str(n)]=(x+6.05,98.,back,90)
for i in range(1,5):
 positions['PD'+str(i)]=(108.1,90.5+(i-1)*2.0,False,0)
 positions['R'+str(i)]=(108.1,90.5+(i-1)*2.0,True,0)
positions['C8']=(209.8,96.8,False,90);positions['C16']=(209.8,96.8,True,90)
positions['CB1']=(209.8,92.4,False,90);positions['CB2']=(209.8,92.4,True,90)
fps={'J1':connector}
for ref,(x,y,back,ang) in positions.items():
 if ref not in maps:continue
 typ='SOJ20_26_300mil' if ref.startswith('U') else 'C_0805' if ref.startswith('C') else 'R_0603'
 f=plug.FootprintLoad(str(lib),typ);b.Add(f);f.SetPosition(mm(x,y));f.SetOrientationDegrees(ang)
 if back:f.Flip(f.GetPosition(),False)
 val='HY514400AJ-70' if ref.startswith('U') else '4.7uF' if ref.startswith('CB') else '220nF' if ref.startswith('C') else '10k' if ref in ['R3','R4'] else '0R'
 assign(f,ref,val);fps[ref]=f
 # References inside the IC body are for assembly; pin-one mark remains exposed.
 f.Reference().SetPosition(mm(x,y if ref.startswith('U') else y-1.5))
 f.Reference().SetTextAngle(p.EDA_ANGLE(0,p.DEGREES_T))
 if ref.startswith('C'):f.Reference().SetVisible(False)
 if ref.startswith(('PD','R')):f.Reference().SetPosition(mm(x+2.35,y));f.Reference().SetTextSize(mm(.65,.65))
def text(s,x,y,layer=p.F_SilkS,size=1.):
 t=p.PCB_TEXT(b);t.SetText(s);t.SetPosition(mm(x,y));t.SetTextSize(mm(size,size));t.SetTextThickness(p.FromMM(.14));t.SetLayer(layer);t.SetMirrored(layer==p.B_SilkS);b.Add(t)
text('AMIGA FPM 4 / 8 MB',158.8,86.9,size=1.15)
text('x4 SOJ  |  REV X1  |  70 ns',158.8,88.1,size=.8)
text('4MB: FRONT ONLY   8MB: BOTH SIDES',158.8,86.7,p.B_SilkS,.95)
text('4MB PD1/2/3   8MB PD3 + R1/2=0R R3/4=10k',158.8,88.0,p.B_SilkS,.8)
text('1',111.35,107.4,size=.8);text('72',210.8,107.4,size=.8)
text('UK Computing',116,87.3,size=.95)
# Original supplied logos preserved as artwork, fitted into the new top strip.
# Use token-level extraction to avoid loading the KiCad10 project in KiCad9.
s=(REF/'HY8M-SIMM.kicad_pcb').read_text()
tokens=re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+',s);stack=[];forms=[]
for tok in tokens:
 if tok=='(':
  a=[]
  if stack:stack[-1].append(a)
  stack.append(a)
 elif tok==')':
  a=stack.pop()
  if not stack:forms=a
 else:stack[-1].append(tok)
def kid(a,n):return next((v for v in a if isinstance(v,list) and v and v[0]==n),None)
polycount=0
for a in forms:
 if not isinstance(a,list) or a[0]!='gr_poly':continue
 la=kid(a,'layer')
 if not la or la[1]!='"F.SilkS"':continue
 pts=kid(a,'pts');coords=[(float(z[1]),float(z[2])) for z in pts[1:]]
 cx=sum(x for x,y in coords)/len(coords)
 # A7 right logo around202,88.8; UK left logo occupies115.5,88.8.
 if max(y for x,y in coords)>92:continue
 origin=202 if cx>180 else 115.5
 out=[(origin+(x-origin)*.55,87.35+(y-88.8)*.55) for x,y in coords]
 d=p.PCB_SHAPE(b);d.SetShape(p.SHAPE_T_POLY);poly=p.SHAPE_POLY_SET();poly.NewOutline()
 for x,y in out:poly.Append(p.FromMM(x),p.FromMM(y))
 d.SetPolyShape(poly);d.SetFilled(True);d.SetWidth(0);d.SetLayer(p.F_SilkS);b.Add(d);polycount+=1
print('Artwork polygons',polycount)
trackkeys=set();vias={}
def tr(a,c,layer,net,width=.2,locked=True):
 if a==c:return
 t=p.PCB_TRACK(b);t.SetStart(mm(*a));t.SetEnd(mm(*c));t.SetWidth(p.FromMM(width));t.SetLayer(layer);t.SetNet(net);t.SetLocked(locked);b.Add(t)
def via(at,net):
 key=tuple(round(v,5) for v in at)
 if key in vias:
  assert vias[key]==net.GetNetCode(),key;return
 v=p.PCB_VIA(b);v.SetPosition(mm(*at));v.SetWidth(p.F_Cu,p.FromMM(.6));v.SetDrill(p.FromMM(.3));v.SetLayerPair(p.F_Cu,p.B_Cu);v.SetViaType(p.VIATYPE_THROUGH);v.SetNet(net);v.SetLocked(True);b.Add(v);vias[key]=net.GetNetCode()
# Pair the front/back edge contacts before routing. No via in exposed fingers.
for pad in connector.Pads():
 if not pad.GetNetCode():continue
 x,y=xy(pad.GetPosition());at=(x,107.35)
 # Keep the two closest contacts away from the key notch.
 n=int(pad.GetNumber())
 if n==37:at=(x-.4,107.35)
 if n==38:at=(x+.4,107.35)
 tr((x,y),at,p.F_Cu if pad.IsOnLayer(p.F_Cu) else p.B_Cu,pad.GetNet(),.25);via(at,pad.GetNet())
# Deterministic parallel pad escapes, front inward and rear outward.
for ref,f in fps.items():
 if not ref.startswith('U'):continue
 cx,cy=xy(f.GetPosition());back=f.GetLayer()==p.B_Cu
 for pad in f.Pads():
  x,y=xy(pad.GetPosition());side=1 if x>cx else -1
  at=(x+side*(1.65 if back else -1.65),y)
  net=pad.GetNet();tr((x,y),at,f.GetLayer(),net,.3 if net.GetNetname() in ['/+5V','/GND'] else .2);via(at,net)
# Dedicated vias at every capacitor, placed in the central lead-gap corridor.
for ref,f in fps.items():
 if not ref.startswith('C'):continue
 for pad in f.Pads():
  x,y=xy(pad.GetPosition());cx,cy=xy(f.GetPosition())
  at=(x+(-1.4 if f.GetLayer()==p.F_Cu else 1.4),y)
  tr((x,y),at,f.GetLayer(),pad.GetNet(),.4);via(at,pad.GetNet())
# Ground plane, kept above the contact area. +5V added after signal routing.
z=p.ZONE(b);z.SetLayer(p.In1_Cu);z.SetNet(nets['GND']);z.SetZoneName('Continuous GND plane');z.SetLocalClearance(p.FromMM(.2));z.SetMinThickness(p.FromMM(.2));z.SetPadConnection(p.ZONE_CONNECTION_FULL);z.Outline().NewOutline()
for x,y in [(105.5,86.1),(212.45,86.1),(212.45,107.7),(105.5,107.7)]:z.Outline().Append(p.FromMM(x),p.FromMM(y))
b.Add(z);b.BuildConnectivity()
settings=json.loads((REF/'source/base-project-settings.json').read_text())
ds=settings['board']['design_settings'];ds['drc_exclusions']=[]
ds['rules']['min_clearance']=.2;ds['rules']['min_track_width']=.2;ds['rules']['min_copper_edge_clearance']=.5
ds['rules']['min_via_diameter']=.6;ds['rules']['min_through_hole_diameter']=.3
for key in list(ds['rule_severities']):
 if ds['rule_severities'][key]=='ignore':ds['rule_severities'][key]='warning'
settings['net_settings']['classes'][0].update({'clearance':.2,'track_width':.2,'via_diameter':.6,'via_drill':.3})
(R/(NAME+'.kicad_pro')).write_text(json.dumps(settings,indent=2))
(R/'fp-lib-table').write_text('(fp_lib_table (lib (name "FPM4x8") (type "KiCad") (uri "${KIPRJMOD}/FPM4x8.pretty") (options "") (descr "Project-local footprints")))\n')
p.SaveBoard(str(R/(NAME+'.kicad_pcb')),b)
print('Saved placed board',len(b.GetFootprints()),'footprints',len(b.GetTracks()),'tracks/vias')
