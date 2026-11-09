#!/usr/bin/env python3
"""Rebuild only schematic/symbols/population files, never PCB or fabrication data."""
import csv,json,uuid,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
NAME='FPM4x8-SIMM'; LIB='FPM4x8'
def uid(s):return str(uuid.uuid5(uuid.NAMESPACE_URL,'ukc-fpm4x8-reva1/'+s))
def q(s):return json.dumps(str(s))
rootid=uid('schematic')
chip={1:'DQ0',2:'DQ1',3:'WE_N',4:'RAS_N',5:'A9',9:'A0',10:'A1',11:'A2',12:'A3',13:'VCC',14:'A4',15:'A5',16:'A6',17:'A7',18:'A8',22:'OE_N',23:'CAS_N',24:'DQ2',25:'DQ3',26:'GND'}
edge={1:'GND',2:'DQ0',3:'DQ16',4:'DQ1',5:'DQ17',6:'DQ2',7:'DQ18',8:'DQ3',9:'DQ19',10:'+5V',11:None,12:'A0',13:'A1',14:'A2',15:'A3',16:'A4',17:'A5',18:'A6',19:None,20:'DQ4',21:'DQ20',22:'DQ5',23:'DQ21',24:'DQ6',25:'DQ22',26:'DQ7',27:'DQ23',28:'A7',29:None,30:'+5V',31:'A8',32:'A9',33:'RAS3_N',34:'RAS2_N',35:None,36:None,37:None,38:None,39:'GND',40:'CAS0_N',41:'CAS2_N',42:'CAS3_N',43:'CAS1_N',44:'RAS0_N',45:'RAS1_N',46:None,47:'WE_N',48:None,49:'DQ8',50:'DQ24',51:'DQ9',52:'DQ25',53:'DQ10',54:'DQ26',55:'DQ11',56:'DQ27',57:'DQ12',58:'DQ28',59:'+5V',60:'DQ29',61:'DQ13',62:'DQ30',63:'DQ14',64:'DQ31',65:'DQ15',66:None,67:'PD1',68:'PD2',69:'PD3',70:'PD4',71:None,72:'GND'}
maps={'J1':edge}
for i in range(1,17):
 b=4*((i-1)%8); back=i>8; d={}
 for n,s in chip.items():
  d[n]= '+5V' if s=='VCC' else 'GND' if s=='OE_N' else ('REAR_LO_N' if b<16 else 'REAR_HI_N') if s=='RAS_N' and back else ('RAS0_N' if b<16 else 'RAS2_N') if s=='RAS_N' else f'CAS{b//8}_N' if s=='CAS_N' else f'DQ{b+int(s[2:])}' if s.startswith('DQ') else s
 maps[f'U{i}']=d; maps[f'C{i}']={1:'+5V',2:'GND'}
maps.update({'CB1':{1:'+5V',2:'GND'},'CB2':{1:'+5V',2:'GND'},'R1':{1:'RAS1_N',2:'REAR_LO_N'},'R2':{1:'RAS3_N',2:'REAR_HI_N'},'R3':{1:'+5V',2:'REAR_LO_N'},'R4':{1:'+5V',2:'REAR_HI_N'}})
for i in range(1,5):maps[f'PD{i}']={1:f'PD{i}',2:'GND'}
# Symbols present electrical function rather than unhelpful pin-number order.
symbols={}; pinpos={}
def make_symbol(name,ref,names,kind):
 if kind=='dram':
  coords={n:(-15.24,12.7-int(s[1:])*2.54,0) for n,s in names.items() if s.startswith('A')}
  coords.update({n:(15.24,12.7-int(s[2:])*2.54,180) for n,s in names.items() if s.startswith('DQ')})
  coords.update({3:(15.24,-2.54,180),4:(15.24,-5.08,180),23:(15.24,-7.62,180),22:(15.24,-10.16,180),13:(0,22.86,270),26:(0,-22.86,90)})
  draw='(rectangle (start -10.16 17.78)(end 10.16 -17.78)(stroke (width 0.254)(type default))(fill (type background)))'
 elif kind=='connector':
  coords={n:((-15.24 if n<=36 else 15.24),round((17.5-(n-1 if n<=36 else 72-n))*2.54,3),0 if n<=36 else 180) for n in names}
  draw='(rectangle (start -10.16 48.26)(end 10.16 -48.26)(stroke (width 0.254)(type default))(fill (type background)))'
 elif kind=='flag':
  coords={1:(0,0,90)}; draw='(polyline (pts (xy -1.27 2.54)(xy 0 3.81)(xy 1.27 2.54)(xy 0 1.27)(xy -1.27 2.54))(stroke (width 0.254)(type default))(fill (type none)))'
 else:
  coords={1:(-5.08,0,0),2:(5.08,0,180)}
  draw='(rectangle (start -1.905 0.762)(end 1.905 -0.762)(stroke (width 0.254)(type default))(fill (type none)))' if kind=='res' else '(polyline (pts (xy -0.635 -2.54)(xy -0.635 2.54))(stroke (width 0.254)(type default))(fill (type none))) (polyline (pts (xy 0.635 -2.54)(xy 0.635 2.54))(stroke (width 0.254)(type default))(fill (type none)))'
 pinpos[name]=coords; pins=[]
 for n,s in names.items():
  x,y,a=coords[n];typ='passive'
  if kind=='flag':typ='power_out'
  if kind=='connector' and s is None:typ='no_connect'
  if kind=='dram':typ='power_in' if s in ['VCC','GND'] else 'bidirectional' if s.startswith('DQ') else 'input'
  # Host controls are driven externally; connector has explicit outputs for ERC.
  if kind=='connector' and s and (s.startswith('A') or s.startswith('RAS') or s.startswith('CAS') or s=='WE_N'):typ='output'
  ln=5.08 if kind in ['dram','connector'] else 2.54 if kind=='flag' else 4.445
  pins.append(f'(pin {typ} line (at {x} {y} {a})(length {ln})(name {q(s or "NC")} (effects (font (size 1 1))))(number "{n}" (effects (font (size 1 1)))))')
 symbols[name]=f'''(symbol "{LIB}:{name}" (pin_names (offset 0.508))(in_bom {"no" if kind=="flag" else "yes"})(on_board {"no" if kind=="flag" else "yes"})
(property "Reference" "{ref}" (at 0 0 0)(effects (font (size 1.27 1.27))))
(property "Value" "{name}" (at 0 0 0)(effects (font (size 1.27 1.27))))
(symbol "{name}_0_1" {draw})(symbol "{name}_1_1" {''.join(pins)}))'''
make_symbol('DRAM_1Mx4_SOJ20_26','U',chip,'dram')
make_symbol('SIMM72','J',edge,'connector')
make_symbol('C','C',{1:'1',2:'2'},'cap');make_symbol('R','R',{1:'1',2:'2'},'res');make_symbol('PWR_FLAG','#FLG',{1:'pwr'},'flag')
sheet=[f'(kicad_sch (version 20250114)(generator "eeschema")(uuid {rootid})(paper "A1")',f'(title_block (title "4 / 8 MB 72-pin FPM SIMM, 1M x 4 donor DRAM")(date "2026-11-09")(rev "X1 prototype")(company "UK Computing Limited / JMC Electronics")(comment 1 "4 MB: front U1-U8; 8 MB: front and rear U1-U16")(comment 2 "70 ns / 5 V / non-parity / 1024 refresh cycles per 16 ms"))','(lib_symbols '+''.join(symbols.values())+')']
components={}
def text(s,x,y,size=1.5):sheet.append(f'(text {q(s)} (at {x} {y} 0)(effects (font (size {size} {size}))(justify left bottom))(uuid {uid("text"+s+str(x)+str(y))}))')
def line(x1,y1,x2,y2):sheet.append(f'(polyline (pts (xy {x1} {y1})(xy {x2} {y2}))(stroke (width 0.3)(type default))(uuid {uid(str((x1,y1,x2,y2)))}))')
def inst(ref,name,value,x,y,nets,fp='',dnp=False):
 u=uid(ref);components[ref]={'uuid':u,'footprint':fp,'value':value,'symbol':name,'path':f'/{rootid}/{u}'}
 top=52 if name=='SIMM72' else 31 if name.startswith('DRAM') else 7
 sheet.append(f'''(symbol (lib_id "{LIB}:{name}")(at {x} {y} 0)(unit 1)(in_bom {"no" if name=="PWR_FLAG" else "yes"})(on_board {"no" if name=="PWR_FLAG" else "yes"})(dnp {'yes' if dnp else 'no'})(uuid {u})
(property "Reference" {q(ref)} (at {x} {y-top-3} 0)(effects (font (size 1.5 1.5))))
(property "Value" {q(value)} (at {x} {y-top} 0)(effects (font (size 1.27 1.27))))
(property "Footprint" {q(fp)} (at {x} {y} 0)(effects (font (size 1 1)) hide))
(instances (project "{NAME}" (path "/{rootid}" (reference {q(ref)})(unit 1)))))''')
 for n,(px,py,a) in pinpos[name].items():
  xx=round(x+px,4);yy=round(y-py,4);net=nets[n]
  if net is None:sheet.append(f'(no_connect (at {xx} {yy})(uuid {uid(ref+str(n)+"nc")}))');continue
  ex=round(xx+(-5.08 if a==0 else 5.08 if a==180 else 0),4);ey=round(yy+(-5.08 if a==270 else 5.08 if a==90 and name!='PWR_FLAG' else 0),4)
  if (xx,yy)!=(ex,ey):sheet.append(f'(wire (pts (xy {xx} {yy})(xy {ex} {ey}))(stroke (width 0)(type default))(uuid {uid(ref+str(n)+"wire")}))')
  sheet.append(f'(label {q(net)} (at {ex} {ey} 0)(effects (font (size 1.1 1.1))(justify {"right" if a==0 else "left"} bottom))(uuid {uid(ref+str(n)+"label")}))')
text('FPM4x8 X1  |  DONOR-DRAM REPLACEMENT PCB',20.32,25.4,3)
text('HY514400AJ-70 or NEC uPD424400LA-70 family  |  20 leads in a 26-position 300 mil SOJ',20.32,33.02,1.8)
text('72-PIN HOST INTERFACE',20.32,48.26,2)
inst('J1','SIMM72','72-pin SIMM / same nets on both faces',60.96,114.3,edge,LIB+':SIMM72')
text('NC contacts: 11, 19, 29, 35-38, 46, 48, 66, 71.',20.32,175.26,1.4)
text('Each contact number is duplicated front/back.',20.32,182.88,1.4)
text('External host drives address/control inputs.',20.32,190.5,1.4)
text('REAR RANK ENABLE',20.32,213.36,2)
for i in range(1,5):inst('R'+str(i),'R','0R / REAR ENABLE' if i<3 else '10k / RAS PULL-UP',60.96,238.76+(i-1)*22.86,maps['R'+str(i)],LIB+':R_0603')
text('Fit R1-R4 only for the 8 MB population.',20.32,330.2,1.4)
text('70 ns PRESENCE DETECT',20.32,355.6,2)
for i in range(1,5):inst('PD'+str(i),'R','0R / POPULATION OPTION',60.96,378.46+(i-1)*22.86,maps['PD'+str(i)],LIB+':R_0603',i!=3)
text('4 MB: PD1 + PD2 + PD3 fitted; PD4 open.',20.32,469.9,1.4)
text('8 MB: PD3 fitted; PD1 + PD2 + PD4 open.',20.32,477.52,1.4)
text('BULK DECOUPLING / POWER',20.32,500.38,2)
for i in range(1,3):inst('CB'+str(i),'C','4.7uF / 16V X7R',60.96,520.7+(i-1)*22.86,maps['CB'+str(i)],LIB+':C_0805')
inst('#FLG01','PWR_FLAG','PWR_FLAG',116.84,520.7,{1:'+5V'})
inst('#FLG02','PWR_FLAG','PWR_FLAG',116.84,543.56,{1:'GND'})
text('FRONT RANK: U1-U8 + C1-C8 = 4 MB',167.64,50.8,2.3)
text('RAS0 selects DQ0-DQ15. RAS2 selects DQ16-DQ31. CAS0-CAS3 select bytes.',167.64,58.42,1.5)
text('REAR RANK: ADD U9-U16 + C9-C16 FOR 8 MB TOTAL',167.64,304.8,2.3)
text('Rear data/address/CAS share front nets. RAS1/RAS3 reach the rear through R1/R2.',167.64,312.42,1.5)
for i in range(1,17):
 k=(i-1)%8;back=i>8;col=k%4;row=k//4;x=213.36+col*139.7;y=(101.6 if not back else 355.6)+row*114.3
 inst(f'U{i}','DRAM_1Mx4_SOJ20_26','1Mx4 FPM / 70 ns',x,y,maps[f'U{i}'],LIB+':SOJ20_26_300mil')
 text(f'DQ{k*4}-DQ{k*4+3}  /  CAS{k//2}',x-15.24,y+36.83,1.3)
 inst(f'C{i}','C','220nF / 16V X7R',x,y+58.42,maps[f'C{i}'],LIB+':C_0805')
line(152.4,43.18,152.4,556.26);line(160.02,289.56,817.88,289.56)
text('ASSEMBLY NOTES',167.64,546.1,2)
text('Fit one new 220 nF capacitor beside every populated DRAM. CB1 is front; CB2 is rear. Omit CB2 for 4 MB.',167.64,553.72,1.4)
text('Pin numbers 6-8 and 19-21 do not exist on the package. /OE is tied to GND. No address/data permutation.',167.64,561.34,1.4)
text('Retain intact donor orientation evidence. This new layout has not yet been tested in hardware.',167.64,568.96,1.4)
sheet.append(')')
ROOT.joinpath(NAME+'.kicad_sch').write_text('\n'.join(sheet))
ROOT.joinpath(LIB+'.kicad_sym').write_text('(kicad_symbol_lib (version 20241209)(generator "kicad_symbol_editor")'+''.join(v.replace('"'+LIB+':','"') for v in symbols.values())+')')
ROOT.joinpath('sym-lib-table').write_text(f'(sym_lib_table (version 7)(lib (name "{LIB}")(type "KiCad")(uri "${{KIPRJMOD}}/{LIB}.kicad_sym")(options "")(descr "Project-local symbols")))')
ROOT.joinpath('data/design-data.json').write_text(json.dumps({'name':NAME,'library':LIB,'root_uuid':rootid,'maps':maps,'chip_pinout':chip,'components':components},indent=2)+'\n')
for capacity in [4,8]:
 d=ROOT/'variants'/f'{capacity}MB-70ns';d.mkdir(parents=True,exist_ok=True)
 rows=[]
 for ref,c in components.items():
  if ref.startswith('#') or ref=='J1':continue
  fit=True
  if ref.startswith('U'):fit=capacity==8 or int(ref[1:])<=8
  elif ref.startswith('CB'):fit=capacity==8 or ref=='CB1'
  elif ref.startswith('C'):fit=capacity==8 or int(ref[1:])<=8
  elif ref.startswith('R'):fit=capacity==8
  elif ref.startswith('PD'):fit=ref=='PD3' or capacity==4 and ref in ['PD1','PD2']
  v=c['value']
  if ref.startswith('U'):v='HY514400AJ-70 or pin/package-verified uPD424400LA-70'
  if ref.startswith('R'):v='0 ohm' if ref in ['R1','R2'] else '10 kohm'
  if ref.startswith('PD'):v='0 ohm'
  rows.append({'Reference':ref,'Value':v,'Footprint':c['footprint'],'Fit': 'YES' if fit else 'DNP','Quantity':1 if fit else 0})
 with (d/'BOM.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
 (d/'README.md').write_text(f'# {capacity} MB / 70 ns population\n\nUse the common PCB. Follow BOM.csv; DNP means do not populate. Eight front chips make 4 MB; sixteen chips across both faces make 8 MB. Capacitors are new 220 nF, X7R, 16 V or higher, 0805. Bulk capacitors are 4.7 microfarad, 16 V or higher, X7R, 0805.\n\n'+('Fit PD1, PD2 and PD3. Leave PD4 and R1-R4 open. Omit all rear components.\n' if capacity==4 else 'Fit R1/R2 at 0 ohm, R3/R4 at 10 kohm and PD3 at 0 ohm. Leave PD1/PD2/PD4 open.\n'))
with (ROOT/'assembly-options.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['Capacity','Speed','DRAM','Local capacitors','Bulk capacitors','R1,R2','R3,R4','Fitted PD links','Open PD links']);w.writerow(['4 MB','70 ns','U1-U8','C1-C8:220 nF','CB1:4.7uF','DNP','DNP','PD1,PD2,PD3','PD4']);w.writerow(['8 MB','70 ns','U1-U16','C1-C16:220 nF','CB1,CB2:4.7uF','0 ohm','10 kohm','PD3','PD1,PD2,PD4'])
print('Wrote schematic, local symbols, design-data, and both BOM variants.')
