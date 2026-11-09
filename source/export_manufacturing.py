#!/usr/bin/env python3
"""Export X1 bare-board files and normalise Gerber job metadata, not copper."""
from pathlib import Path
import json,re,subprocess,zipfile,hashlib
r=Path(__file__).resolve().parents[1]
def normalise(out):
 path=out/'FPM4x8-SIMM-job.gbrjob';job=json.loads(path.read_text())
 # This installed KiCad build writes L5/L7 in the job despite correct L2/L3
 # in the actual four-layer Gerbers. Read each emitted file's authoritative
 # X2 FileFunction attribute. No copper/mask/silk coordinates are changed.
 for entry in job['FilesAttributes']:
  text=(out/entry['Path']).read_text()
  m=re.search(r'%TF.FileFunction,([^*]+)\*%',text)
  if m:entry['FileFunction']=m.group(1)
 job['GeneralSpecs']['Size']={'X':107.95,'Y':25.4}
 job['GeneralSpecs']['Finish']='ENIG'
 # Default equal dielectric thicknesses are not a JLCPCB stack-up order.
 job.pop('MaterialStackup',None)
 path.write_text(json.dumps(job,indent=2)+'\n')
 copper=[x['FileFunction'] for x in job['FilesAttributes'] if x['FileFunction'].startswith('Copper,')]
 assert sorted(copper)==sorted(['Copper,L1,Top','Copper,L2,Inr','Copper,L3,Inr','Copper,L4,Bot']),copper
 print('Four-layer Gerber job verified; actual laminate stack-up to be supplied by JLCPCB.')
if __name__=='__main__':
 out=r/'manufacturing/gerbers';out.mkdir(parents=True,exist_ok=True)
 if any(out.iterdir()):raise SystemExit('Export directory must be empty. Archive the previous export first.')
 board=r/'FPM4x8-SIMM.kicad_pcb'
 subprocess.run(['kicad-cli','pcb','export','gerbers','--layers','F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts','--subtract-soldermask','-o',str(out)+'/',str(board)],check=True)
 subprocess.run(['kicad-cli','pcb','export','drill','--excellon-separate-th','--generate-map','--map-format','svg','-o',str(out)+'/',str(board)],check=True)
 normalise(out)
