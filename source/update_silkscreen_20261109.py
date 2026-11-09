#!/usr/bin/env python3
"""Apply Paul's JMC-only artwork edit without reserialising electrical CAD.

Run once on the retained X1 baseline. Only top-level silk drawings and the
human-readable title change. Copper, mask, footprints and zones stay verbatim.
"""
from pathlib import Path
from decimal import Decimal
import re,uuid
R=Path(__file__).resolve().parents[1]
path=R/'FPM4x8-SIMM.kicad_pcb'
s=path.read_text()
assert '(gr_text "UK Computing"' in s, 'This edit has already been applied or the baseline differs.'
def top_forms(text):
 depth=0;start=0
 for m in re.finditer(r'"(?:\\.|[^"\\])*"|[()]',text):
  if m.group()=='(':
   depth+=1
   if depth==2:start=m.start()
  elif m.group()==')':
   if depth==2:yield start,m.end(),text[start:m.end()]
   depth-=1
changes=[];removed_polys=0;moved_polys=0
for a,z,block in top_forms(s):
 new=block
 if block.startswith('(gr_poly') and '(layer "F.SilkS")' in block:
  pts=re.findall(r'\(xy ([^\s()]+) ([^\s()]+)\)',block)
  xs=[Decimal(x) for x,y in pts]
  if max(xs)<150:
   new='';removed_polys+=1
  elif min(xs)>180:
   def shift(m):
    x=Decimal(m[1])+Decimal('5.35');y=Decimal(m[2])-Decimal('0.142967')
    return f'(xy {x:f} {y:f})'
   new=re.sub(r'\(xy ([^\s()]+) ([^\s()]+)\)',shift,block);moved_polys+=1
 elif block.startswith('(gr_text "UK Computing"'):new=''
 elif block.startswith('(gr_text "AMIGA FPM 4 / 8 MB"'):new=block.replace('AMIGA FPM 4 / 8 MB','FPM 4 / 8 MB',1)
 elif block.startswith('(gr_text "72"') and '(layer "F.SilkS")' in block:
  new=re.sub(r'\(at [^()]+\)','(at 206.6 107.4 0)',block,count=1)
 elif block.startswith('(title_block'):
  new=block.replace('Amiga 4 / 8 MB FPM SIMM','4 / 8 MB FPM SIMM')
 if new!=block:changes.append((a,z,new))
assert removed_polys==5 and moved_polys==76,(removed_polys,moved_polys)
for a,z,new in reversed(changes):s=s[:a]+new+s[z:]
def label(text,x,y,layer,size):
 ident=uuid.uuid5(uuid.NAMESPACE_URL,'fpm4x8/jmc-only/'+layer+'/'+text)
 mirror=' (justify mirror)' if layer=='B.SilkS' else ''
 return f'''\n\t(gr_text "{text}"
\t\t(at {x} {y} 0)
\t\t(layer "{layer}")
\t\t(uuid "{ident}")
\t\t(effects (font (size {size} {size}) (thickness 0.14)){mirror})
\t)\n'''
extra=label('1',111.35,107.4,'B.SilkS',.8)+label('72',206.6,107.4,'B.SilkS',.8)
# In the mirrored rear view, the same physical end is the left-hand end.
extra+=label('Front',209.8,109.45,'F.SilkS',1.0)+label('Rear',209.8,109.45,'B.SilkS',1.0)
i=s.rfind(')');s=s[:i]+extra+s[i:]
path.write_text(s)
print('Removed UK name/logo and AMIGA; positioned JMC with 0.65 mm top/right margins; added face/end labels.')
