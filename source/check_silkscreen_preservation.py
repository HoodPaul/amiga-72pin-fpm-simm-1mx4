#!/usr/bin/env python3
"""Exact read-only X1 silkscreen-edit preservation and placement audit.

Every complete native top-level form is compared byte-for-byte, except
front/rear board silkscreen drawings and title-block metadata. This includes
all footprints/pads, routing, vias, board setup, nets, outline and saved zones.
No KiCad load/save, re-routing or zone refill is performed by this script.
"""
from pathlib import Path
from decimal import Decimal
from collections import Counter
import argparse, hashlib, json, re

ROOT=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--before',type=Path,default=ROOT/'source/reference/source/X1-before-silkscreen.kicad_pcb')
ap.add_argument('--after',type=Path,default=ROOT/'FPM4x8-SIMM.kicad_pcb')
ap.add_argument('--before-gerbers',type=Path)
ap.add_argument('--after-gerbers',type=Path,default=ROOT/'manufacturing/gerbers')
args=ap.parse_args()
checks=[];failures=[]
def check(condition,label):
 (checks if condition else failures).append(label)
 return condition
def digest(data):return hashlib.sha256(data).hexdigest()
def forms(text):
 depth=0;start=None;result=[]
 for match in re.finditer(r'"(?:\\.|[^"\\])*"|[()]',text):
  if match.group()=='(':
   depth+=1
   if depth==2:start=match.start()
  elif match.group()==')':
   if depth==2:result.append(text[start:match.end()])
   depth-=1
 assert depth==0 and result
 return result
def kind(form):return re.match(r'\(([^\s()]+)',form).group(1)
def layer(form):
 m=re.search(r'\(layer "([^"]+)"\)',form)
 return m.group(1) if m else None
def is_silk(form):
 return kind(form).startswith('gr_') and layer(form) in ('F.SilkS','B.SilkS')
def preserved(fs):return [f for f in fs if not is_silk(f) and kind(f)!='title_block']
def text_record(f):
 label=json.loads(re.match(r'\(gr_text\s+("(?:\\.|[^"\\])*")',f).group(1))
 m=re.search(r'\(at\s+([-\d.]+)\s+([-\d.]+)',f)
 return {'text':label,'layer':layer(f),'x':Decimal(m.group(1)),'y':Decimal(m.group(2)),'mirrored':bool(re.search(r'\(justify[^)]*mirror',f))}
before=args.before.read_text();after=args.after.read_text();bf=forms(before);af=forms(after)
bp=preserved(bf);cp=preserved(af)
check(bp==cp,'Every non-silkscreen/non-title native form is byte-for-byte identical')
counts=Counter(kind(f) for f in cp)
for name in ['footprint','segment','via','zone','general','layers','setup','net']:
 old=[f for f in bf if kind(f)==name];new=[f for f in af if kind(f)==name]
 check(old==new,f'All {name} forms preserved exactly ({len(new)})')
edge_before=[f for f in bf if layer(f)=='Edge.Cuts'];edge_after=[f for f in af if layer(f)=='Edge.Cuts']
check(edge_before==edge_after,'All 13 outline, notch and retaining-hole forms preserved exactly')
check(len(edge_after)==13,'Expected 13 Edge.Cuts forms retained')
footprints=[f for f in af if kind(f)=='footprint']
pad_count=sum(len(re.findall(r'\(pad\s',f)) for f in footprints)
check(pad_count==516,'All 516 physical footprint pads retained')
check(counts['segment']==2192 and counts['via']==409,'Routing remains 2192 tracks and 409 vias')
zone_forms=[f for f in af if kind(f)=='zone']
check(len(zone_forms)==2 and all('(filled_polygon' in f for f in zone_forms),'Both saved filled copper zones retained')
texts=[text_record(f) for f in af if kind(f)=='gr_text' and is_silk(f)]
check(not any('UK Computing' in t['text'] or 'AMIGA' in t['text'].upper() for t in texts),'No UK Computing or AMIGA text on either silkscreen')
polys=[f for f in af if kind(f)=='gr_poly' and is_silk(f)]
check(len(polys)==76,'Only the 76 JMC silkscreen polygons remain; all five UK polygons removed')
pts=[(Decimal(x),Decimal(y)) for f in polys for x,y in re.findall(r'\(xy\s+([-\d.]+)\s+([-\d.]+)\)',f)]
bounds=[min(x for x,y in pts),min(y for x,y in pts),max(x for x,y in pts),max(y for x,y in pts)]
top_margin=bounds[1]-Decimal('85.6');right_margin=Decimal('212.95')-bounds[2]
check(abs(top_margin-Decimal('.65'))<Decimal('.000002') and abs(right_margin-Decimal('.65'))<Decimal('.000002'),'JMC artwork has equal 0.65 mm top/right edge margins')
check(all(layer(f)=='F.SilkS' for f in polys),'JMC remains on the front silkscreen')
def one(label,la):
 found=[t for t in texts if t['text']==label and t['layer']==la]
 check(len(found)==1,f'Exactly one {label!r} label on {la}')
 return found[0] if len(found)==1 else None
for la in ['F.SilkS','B.SilkS']:
 for label,x in [('1','111.35'),('72','206.6')]:
  t=one(label,la)
  if t:check(t['x']==Decimal(x) and t['y']==Decimal('107.4'),f'{la} pin {label} label aligned with its actual contact')
  if t:check(t['mirrored']==(la=='B.SilkS'),f'{la} pin {label} text face orientation correct')
for name,la in [('Front','F.SilkS'),('Rear','B.SilkS')]:
 t=one(name,la)
 if t:
  check(t['x']==Decimal('209.8') and t['y']==Decimal('109.45'),f'{name} end label outside contact 72')
  check(t['mirrored']==(la=='B.SilkS'),f'{name} label reads correctly when viewing that face')
 # Rear viewing mirrors X, so physical X>pin72 is visibly to its left.

gerbers=[]
def payload(text):
 return '\n'.join(line for line in text.splitlines() if not (
  line.startswith('%TF.CreationDate,') or line.startswith('G04 Created by ') or
  line.startswith('; DRILL file ') or line.startswith('; #@! TF.CreationDate,')))
if args.before_gerbers:
 names=['F_Cu.gtl','In1_Cu.g1','In2_Cu.g2','B_Cu.gbl','F_Mask.gts','B_Mask.gbs','Edge_Cuts.gm1','PTH.drl','NPTH.drl']
 for suffix in names:
  name='FPM4x8-SIMM-'+suffix;old=args.before_gerbers/name;new=args.after_gerbers/name
  same=payload(old.read_text())==payload(new.read_text())
  check(same,f'Manufacturing payload unchanged: {name}')
  gerbers.append({'filename':name,'same_payload':same,'before_sha256':digest(old.read_bytes()),'after_sha256':digest(new.read_bytes())})
report={'status':'PASS' if not failures else 'FAIL','scope':'Exact native non-silkscreen/non-title comparison, saved zone preservation and requested silk placement. No hardware test implied.',
 'before':str(args.before),'after':str(args.after),'before_sha256':digest(args.before.read_bytes()),'after_sha256':digest(args.after.read_bytes()),
 'non_silkscreen_native_forms':len(cp),'physical_pads':pad_count,'tracks':counts['segment'],'vias':counts['via'],'filled_zones':counts['zone'],
 'jmc_bounds_mm':[str(v) for v in bounds],'jmc_top_margin_mm':str(top_margin),'jmc_right_margin_mm':str(right_margin),
 'passed_checks':checks,'failures':failures,'manufacturing_comparisons':gerbers}
out=ROOT/'validation';out.mkdir(exist_ok=True)
(out/'silkscreen-preservation.json').write_text(json.dumps(report,indent=2)+'\n')
(out/'silkscreen-preservation.txt').write_text(report['status']+f': {len(checks)} checks passed; {len(failures)} failures.\n\n'+report['scope']+'\n\n'+'\n'.join('PASS '+x for x in checks)+'\n'+'\n'.join('FAIL '+x for x in failures)+'\n\nBefore SHA-256: '+report['before_sha256']+'\nAfter SHA-256: '+report['after_sha256']+'\n')
print(report['status']+f': {len(checks)} checks; {len(failures)} failures; unchanged {counts["segment"]} tracks, {counts["via"]} vias and both filled zones.')
if failures:raise SystemExit(1)
