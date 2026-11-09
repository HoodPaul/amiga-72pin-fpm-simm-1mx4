#!/usr/bin/env python3
"""Render exact current CAD in black/gold/white, without modifying the PCB.
Requires KiCad pcbnew (/usr/bin/python3), kicad-cli and Inkscape. Native KiCad
SVG preserves profile arcs and silkscreen; pad/body geometry comes from PCB.
Illustrative material colours and body labels are not manufacturer markings.
"""
from pathlib import Path
import copy,re,subprocess,xml.etree.ElementTree as ET
import pcbnew as p
R=Path(__file__).resolve().parents[1]; OUT=R/'previews'; OUT.mkdir(exist_ok=True)
BOARD=R/'FPM4x8-SIMM.kicad_pcb'
NS='http://www.w3.org/2000/svg';ET.register_namespace('',NS)
def tag(n):return '{'+NS+'}'+n
def nums(s):return [float(v) for v in re.findall(r'-?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?',s)]
def same(a,b):return abs(a[0]-b[0])<.0002 and abs(a[1]-b[1])<.0002
def profile(group):
 edges=[]
 for n in group:
  if n.tag!=tag('path'):continue
  s=n.get('d','');v=nums(s);edges.append((tuple(v[:2]),tuple(v[-2:]),'A' if 'A' in s else 'L',v[2:-2] if 'A' in s else []))
 points=[a for e in edges for a in e[:2]];bounds=(min(a[0] for a in points),min(a[1] for a in points),max(a[0] for a in points),max(a[1] for a in points))
 cur=edges[0][0];start=cur;path=[f'M {cur[0]} {cur[1]}']
 while edges:
  hit=None
  for i,(a,z,kind,extra) in enumerate(edges):
   if same(cur,a):hit=i,z,kind,list(extra);break
   if same(cur,z):
    extra=list(extra)
    if kind=='A':extra[-1]=1-extra[-1]
    hit=i,a,kind,extra;break
  if hit is None:raise ValueError('Native Edge.Cuts profile is discontinuous')
  i,cur,kind,extra=hit;edges.pop(i);path.append(kind+' '+' '.join(f'{x:g}' for x in extra+list(cur)))
 if not same(cur,start):raise ValueError('Native profile not closed')
 path.append('Z')
 for n in group:
  if n.tag==tag('circle'):
   x,y,r=(float(n.get(k)) for k in ['cx','cy','r']);path.append(f'M {x-r:g} {y:g} a {r:g} {r:g} 0 1 0 {2*r:g} 0 a {r:g} {r:g} 0 1 0 {-2*r:g} 0 Z')
 return ' '.join(path),bounds

def recolour(g):
 for n in g.iter():
  for a in ['style','fill','stroke']:
   if a in n.attrib:n.attrib[a]=re.sub(r'#[0-9A-Fa-f]{6}','#FFFFFF',n.attrib[a])
 return g

def merge_triangles(element):
 for parent in element.iter():
  ts=[n for n in parent if n.tag==tag('path') and 'stroke:none' in n.get('style','') and n.get('d','').strip().endswith('Z') and len(nums(n.get('d','')))==6]
  if len(ts)>1:
   for n in ts:parent.remove(n)
   ET.SubElement(parent,tag('path'),{'d':' '.join(n.get('d') for n in ts),'style':'fill:#FFFFFF;stroke:none;fill-rule:nonzero;'})
 return element

def raster(svg,png,width=2400):
 subprocess.run(['inkscape',str(svg),'--export-type=png',f'--export-width={width}',f'--export-filename={png}'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)

def text(parent,s,x,y,size,colour='#343a40',anchor='start',rotate=None):
 a={'x':f'{x:g}','y':f'{y:g}','font-family':'DejaVu Sans,sans-serif','font-size':str(size),'fill':colour,'text-anchor':anchor}
 if rotate is not None:a['transform']=f'rotate({rotate} {x} {y})'
 n=ET.SubElement(parent,tag('text'),a);n.text=s;return n

def render(board,face,populated=False,capacity=8):
 front=face=='front';src=ET.parse(OUT/f'silk-{face}.svg').getroot()
 eg=[g for g in src if g.tag==tag('g') and '#D0D2CD' in g.get('style','') and any(n.tag==tag('circle') for n in g)]
 if len(eg)!=1:raise ValueError('Expected one native profile group')
 shape,(xmin,ymin,xmax,ymax)=profile(eg[0]);w=xmax-xmin;h=ymax-ymin
 assert abs(w-107.95)<.001 and abs(h-25.4)<.001,(w,h)
 margin=1.5;svg=ET.Element(tag('svg'),{'version':'1.1','width':f'{w+2*margin}mm','height':f'{h+2*margin}mm','viewBox':f'{xmin-margin} {ymin-margin} {w+2*margin} {h+2*margin}'})
 ET.SubElement(svg,tag('title')).text=f'FPM4x8 SIMM {face}, '+(f'{capacity} MB assembly illustration' if populated else 'unpopulated CAD')
 ET.SubElement(svg,tag('desc')).text='Exact native KiCad profile, pad geometry and silk. Black solder mask, gold pads and white silk are illustrative. Populated body envelopes come from footprint fabrication outlines. Component markings are schematic references, not photographs.'
 ET.SubElement(svg,tag('rect'),{'x':str(xmin-margin),'y':str(ymin-margin),'width':str(w+margin*2),'height':str(h+margin*2),'fill':'#eef0f2'})
 defs=ET.SubElement(svg,tag('defs'));clip=ET.SubElement(defs,tag('clipPath'),{'id':'board-outline'})
 ET.SubElement(clip,tag('path'),{'d':shape,'fill-rule':'evenodd','clip-rule':'evenodd'})
 ET.SubElement(svg,tag('path'),{'d':shape,'fill':'#14191b','fill-rule':'evenodd','stroke':'#454b4e','stroke-width':'.035'})
 layer=ET.SubElement(svg,tag('g'),{'clip-path':'url(#board-outline)'})
 phys=p.SHAPE_POLY_SET();assert board.GetBoardPolygonOutlines(phys)
 po=phys.Outline(0);pts=[po.CPoint(i) for i in range(po.PointCount())]
 bx0=min(p.ToMM(v.x) for v in pts);bx1=max(p.ToMM(v.x) for v in pts);by0=min(p.ToMM(v.y) for v in pts)
 def pos(v):
  x,y=p.ToMM(v.x),p.ToMM(v.y)
  return (x-bx0+xmin if front else bx1-x+xmin,y-by0+ymin)
 cu=p.F_Cu if front else p.B_Cu;mask=p.F_Mask if front else p.B_Mask;fab=p.F_Fab if front else p.B_Fab
 count=0
 for fp in board.GetFootprints():
  for pad in fp.Pads():
   ls=pad.GetLayerSet()
   if not ls.Contains(cu) or not ls.Contains(mask):continue
   assert pad.GetShape()==p.PAD_SHAPE_RECT,'Non-rectangular pad needs explicit renderer update'
   x,y=pos(pad.GetPosition());sz=pad.GetSize();pw,ph=p.ToMM(sz.x),p.ToMM(sz.y);angle=pad.GetOrientationDegrees()%180
   if abs(angle-90)<.001:pw,ph=ph,pw
   else:assert abs(angle)<.001
   ET.SubElement(layer,tag('rect'),{'x':str(x-pw/2),'y':str(y-ph/2),'width':str(pw),'height':str(ph),'fill':'#d9b65e'})
   count+=1
 ink='#F2EDA1' if front else '#E8B2A7'
 silk=[g for g in src if g.tag==tag('g') and any(ink.lower() in n.get('style','').lower() for n in g.iter())]
 assert silk
 for g in silk:layer.append(merge_triangles(recolour(copy.deepcopy(g))))
 bodies=0
 if populated:
  for fp in board.GetFootprints():
   if fp.GetLayer()!=cu:continue
   ref=fp.GetReference()
   if ref=='J1':continue
   if capacity==4 and not front:continue
   if ref.startswith('PD') and ref not in (['PD1','PD2','PD3'] if capacity==4 else ['PD3']):continue
   if capacity==4 and ref.startswith('R'):continue
   coords=[]
   for sh in fp.GraphicalItems():
    if sh.GetLayer()==fab and isinstance(sh,p.PCB_SHAPE):coords.extend([pos(sh.GetStart()),pos(sh.GetEnd())])
   if not coords:continue
   x0,y0,x1,y1=min(a for a,b in coords),min(b for a,b in coords),max(a for a,b in coords),max(b for a,b in coords)
   bodyw,bodyh=x1-x0,y1-y0
   dram=ref.startswith('U');cap=ref.startswith('C')
   ET.SubElement(layer,tag('rect'),{'x':str(x0),'y':str(y0),'width':str(bodyw),'height':str(bodyh),'rx':'.22' if dram else '.1','fill':'#2c3032' if dram else '#9a7c55' if cap else '#42464a','stroke':'#555a5e' if dram else '#c5c2b8','stroke-width':'.09'})
   if dram:
    cx=(x0+x1)/2;cy=(y0+y1)/2
    text(layer,ref,cx,cy-.7,.9,'#d8dcdd','middle')
    text(layer,'1M × 4',cx,cy+.65,.7,'#c9cecf','middle')
    text(layer,'70 ns',cx,cy+1.8,.65,'#c9cecf','middle')
    pin1=next(z for z in fp.Pads() if z.GetNumber()=='1');px,py=pos(pin1.GetPosition())
    px=max(x0+.6,min(x1-.6,px));py=max(y0+.6,min(y1-.6,py))
    ET.SubElement(layer,tag('circle'),{'cx':str(px),'cy':str(py),'r':'.3','fill':'#9ea5a8'})
   bodies+=1
 prefix=f'populated-{capacity}MB' if populated else 'appearance'
 dest=OUT/f'{prefix}-{face}.svg';ET.ElementTree(svg).write(dest,encoding='utf-8',xml_declaration=True);raster(dest,dest.with_suffix('.png'))
 print(dest.name,':',count,'exposed pads;',bodies,'fitted body envelopes')
 return svg

def combined(front,rear):
 # Two independently face-oriented CAD drawings retain all source geometry.
 svg=ET.Element(tag('svg'),{'version':'1.1','width':'125mm','height':'84mm','viewBox':'0 0 125 84'})
 ET.SubElement(svg,tag('rect'),{'x':'0','y':'0','width':'125','height':'84','fill':'#eef0f2'})
 text(svg,'FPM SIMM · 4 / 8 MB',7,7,3,'#19242a')
 text(svg,'Four layers  |  107.95 × 25.4 mm  |  1.2 mm nominal',7,11.6,1.65,'#5b6870')
 for n,(doc,label,yy) in enumerate([(front,'FRONT  ·  EIGHT DRAMs = 4 MB',17),(rear,'REAR  ·  ADD EIGHT DRAMs FOR 8 MB',48.5)]):
  text(svg,label,7,yy,1.7,'#293941')
  c=copy.deepcopy(doc);c.set('x','7');c.set('y',str(yy+1.7));c.set('width','111');c.set('height','28.4')
  # Nested SVG clipPath ids must be unique per face.
  for e in c.iter():
   if e.get('id')=='board-outline':e.set('id',f'board-outline-{n}')
   if e.get('clip-path')=='url(#board-outline)':e.set('clip-path',f'url(#board-outline-{n})')
  svg.append(c)
 text(svg,'CAD assembly illustration. Both faces shown populated for the 8 MB build. Hardware testing pending.',7,82,1.35,'#626d74')
 dest=OUT/'board-preview.svg';ET.ElementTree(svg).write(dest,encoding='utf-8',xml_declaration=True);raster(dest,dest.with_suffix('.png'),2600)

if __name__=='__main__':
 for face,layer in [('front','F.SilkS'),('rear','B.SilkS')]:
  args=['kicad-cli','pcb','export','svg','--layers',layer+',Edge.Cuts','--mode-single','--fit-page-to-board','--exclude-drawing-sheet','-o',str(OUT/f'silk-{face}.svg')]
  if face=='rear':args+=['--mirror']
  subprocess.run(args+[str(BOARD)],check=True,stdout=subprocess.DEVNULL)
 board=p.LoadBoard(str(BOARD));assert board is not None
 for face in ['front','rear']:render(board,face)
 f=render(board,'front',True,8);r=render(board,'rear',True,8)
 render(board,'front',True,4);combined(f,r)
