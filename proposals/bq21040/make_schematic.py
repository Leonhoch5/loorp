"""Draws the two proposal schematics. PROPOSAL ONLY: writes nothing outside this folder. Uses the project's own schematic writer.
python3 make_schematic.py"""
import os, sys, csv
HERE=os.path.dirname(os.path.abspath(__file__))+'/'
sys.path.insert(0,HERE+'../../hardware/src'); sys.dont_write_bytecode=True
import schgen; schgen.OWN=HERE+'lib/'
from schgen import Sheet as _S
class Sheet(_S):
    k=(1,1)
    def box(s,a,b,c,d,t):
        k=s.k; s.k=(1,1); _S.box(s,a*k[0],b*k[1],c*k[0],d*k[1],t); s.k=k
    def write(s,p): _S.write(s,p); t=open(p).read(); open(p,'w').write(t.replace('(date "2026-12-27")','(date "2026-12-28")'))
    def text(s,x,y,t,size=2.0,bold=False): _S.text(s,x*s.k[0],y*s.k[1],t,size,bold)
    def put(s,p):
        q=dict(p); f=lambda t:(t[0]*s.k[0],t[1]*s.k[1])+tuple(t[2:]); q['sch']=[f(t) for t in p['sch']] if isinstance(p['sch'],list) else f(p['sch']); s.part(q)
    def mark(s,x,y,n): s.flag(x*s.k[0],y*s.k[1],n)
# ------------------------------------------------------------------ own symbols: plain boxes with the pins of the data sheets
def box(name,ref,left,right,desc,ds,w=10.16,fp=''):
    n=max(len(left),len(right)); h=(n+1)*2.54/2; h=round(-(-h//2.54)*2.54,2); f='(effects (font (size 1.27 1.27)))'; hd='(effects (font (size 1.27 1.27)) (hide yes))'
    s=f'(kicad_symbol_lib (version 20251024) (generator "loorp") (generator_version "10.0")\n(symbol "{name}" (exclude_from_sim no) (in_bom yes) (on_board yes)\n(property "Reference" "{ref}" (at {-w:g} {h+1.27:g} 0) {f})\n(property "Value" "{name}" (at 0 {-h-1.9:g} 0) {f})\n(property "Footprint" "{fp}" (at 0 0 0) {hd})\n(property "Datasheet" "{ds}" (at 0 0 0) {hd})\n(property "Description" "{desc}" (at 0 0 0) {hd})\n(symbol "{name}_0_1" (rectangle (start {-w:g} {h:g}) (end {w:g} {-h:g}) (stroke (width 0.254) (type default)) (fill (type background))))\n(symbol "{name}_1_1"\n'
    top=round((n-1)//2*2.54,2)
    for side,L in ((-1,left),(1,right)):
        for i,q in enumerate(L):
            if q: num,nm,ty=q; s+=f'(pin {ty} line (at {side*(w+2.54):g} {top-i*2.54:g} {0 if side<0 else 180}) (length 2.54) (name "{nm}" {f}) (number "{num}" {f}))\n'
    open(f'{HERE}lib/loorp.kicad_symdir/{name}.kicad_sym','w').write(s+'))\n)\n')
P_,I,O,B,OC,PO,PI='passive','input','output','bidirectional','open_collector','power_out','power_in'
box('TPS70950DBV','U',[('1','IN',PI),('3','EN',I),None],[('5','OUT',PO),('4','NC','no_connect'),('2','GND',PI)],'5.0 V, 150 mA, 30 V input regulator','https://www.ti.com/lit/ds/symlink/tps709.pdf',fp='Package_TO_SOT_SMD:SOT-23-5')
box('TMP302A','U',[('5','VS',PI),('6','TRIPSET1',I),('1','TRIPSET0',I),('4','HYSTSET',I)],[('3','~{OUT}',OC),None,None,('2','GND',PI)],'Temperature switch 50, 55, 60 or 65 C, open drain','https://www.ti.com/lit/ds/symlink/tmp302.pdf',fp='Package_TO_SOT_SMD:SOT-563')
box('SN74HCS74BQA','U',[('3','1CLK',I),('2','1D',I),('4','~{1PRE}',I),('1','~{1CLR}',I),('11','2CLK',I),('12','2D',I),('10','~{2PRE}',I),('13','~{2CLR}',I)],[('14','VCC',PI),('5','1Q',O),('6','~{1Q}',O),None,('9','2Q',O),('8','~{2Q}',O),('15','PAD',P_),('7','GND',PI)],'Two D flip-flops with preset and clear, all inputs with Schmitt trigger','https://www.ti.com/lit/gpn/sn74hcs74',fp='Package_DFN_QFN:DHWQFN-14-1EP_2.5x3mm_P0.5mm_EP1x1.5mm')
box('U1_PART','U',[('27','P0.22 ARM',B),('28','P0.23 HEARTBEAT',B),('29','P0.24 TRIP_N',B),('37','P0.25 TALK',B),('38','P0.26 TS_OFF',B),('21','P0.18 NTC_HEAT',B)],[('39','P0.27 CHG_N',B),('41','P0.29/AIN5 VRECT',B),('42','P0.30/AIN6 TS',B),('43','P0.31/AIN7 NTC2',B),('6','P0.04 AFE_PWR',B),('48','VDD',P_)],'the pins of the nRF52832 that this circuit uses',''  ,w=25.4)
box('CELL_NTC','BT',[('1','CELL+',P_),('2','CELL-',P_)],[('3','NTC 10k',P_)],'Cell with protection board and built-in 10k thermistor (three wires)','',w=10.16)
# ------------------------------------------------------------------ parts
R4='Resistor_SMD:R_0402_1005Metric'; C4='Capacitor_SMD:C_0402_1005Metric'; C6='Capacitor_SMD:C_0603_1608Metric'; S3='Package_TO_SOT_SMD:SOT-23'; SD='Diode_SMD:D_SOD-323'; WP='TestPoint:TestPoint_THTPad_D1.5mm_Drill0.7mm'
RV={'330k':'C25778','100k':'C25741','200k':'C25764','47k':'C25792','5.6k':'C25908','10k':'C25744','15k':'C25756','1k':'C11702','1M':'C26083','10.5k':'C25850'}
CV={'22n':'C1532','100n':'C1525','1u':'C52923','10u':'C15525','10n':'C15195','1n':'C1523'}
G='GND'; V='+3V3'
class Board:
    def __init__(s): s.P=[]
    def r(s,ref,v,a,b,x,y,rot=0,fp=R4,lcsc=None,**k): s.P.append(dict(ref=ref,sym='Device:R',val=v,fp=fp,lcsc=lcsc or RV.get(v,''),nets={'1':a,'2':b},sch=(x,y,rot),**k))
    def c(s,ref,v,a,b,x,y,fp=C4,lcsc=None,**k): s.P.append(dict(ref=ref,sym='Device:C',val=v,fp=fp,lcsc=lcsc or CV.get(v,''),nets={'1':a,'2':b},sch=(x,y),**k))
    def p(s,ref,sym,val,fp,lcsc,nets,sch,**k): s.P.append(dict(ref=ref,sym=sym,val=val,fp=fp,lcsc=lcsc,nets=nets,sch=sch,**k))
    def bss(s,ref,g,src,d,x,y,**k): s.p(ref,'Transistor_FET:AO3400A','AO3400A',S3,'C20917',{'1':g,'2':src,'3':d},(x,y),mpn='AO3400A',**k)
def table(): return ''.join(f'  (lib (name "{l}")(type "KiCad")(uri "${{KICAD10_SYMBOL_DIR}}/{l}.kicad_symdir")(options "")(descr ""))\n' for l in ('Battery_Management','Comparator','Connector','Device','Regulator_Linear','Transistor_FET','Diode','Switch','power'))
open(HERE+'sym-lib-table','w').write('(sym_lib_table (version 7)\n'+table()+'  (lib (name "loorp")(type "KiCad")(uri "${KIPRJMOD}/lib/loorp.kicad_symdir")(options "")(descr ""))\n)\n')
# ================================================================== sheet 1, band
b=Board(); r,c,p,q=b.r,b.c,b.p,b.bss; SK='Device:D_Schottky'
p('J1','Connector:TestPoint','COIL A',WP,'',{'1':'RXA'},(26,40),bom=False); p('J2','Connector:TestPoint','COIL B',WP,'',{'1':'RXB'},(26,62),bom=False)
c('C1','22n','RXA','RXB',42,50)
for i,(a,k,y) in enumerate((('RXA','VRECT',36),('RXB','VRECT',46),(G,'RXA',56),(G,'RXB',66))): p(f'D{i+1}',SK,'1N5819WS',SD,'C191023',{'2':a,'1':k},(64,y,180),mpn='1N5819WS')
c('C3','10u 25V','VRECT',G,86,56,fp=C6,lcsc='C96446'); p('D5','Device:D_Zener','BZT52B8V2','Diode_SMD:D_SOD-123','C22399882',{'1':'VRECT','2':G},(98,56,270),mpn='BZT52B8V2')
r('R1','330k','VRECT','VRECT_SNS',110,42); r('R2','100k','VRECT_SNS',G,110,66)
r('R101','680R','VRECT','TALK_D',122,40,fp='Resistor_SMD:R_0805_2012Metric',lcsc='C17798'); r('R122','680R','VRECT','TALK_D',134,40,fp='Resistor_SMD:R_0805_2012Metric',lcsc='C17798'); q('Q101','TALK',G,'TALK_D',126,62); r('R102','100k','TALK',G,140,72)
p('U101','loorp:TPS70950DBV','TPS70950','Package_TO_SOT_SMD:SOT-23-5','C96028',{'1':'VRECT','3':None,'5':'V5','4':None,'2':G},(168,46),mpn='TPS70950DBVR'); c('C101','100n 16V','VRECT',G,150,56,lcsc='C1525'); c('C102','10u','V5',G,190,60)
p('D101',SK,'1N5819WS',SD,'C191023',{'2':'V5','1':'VSYS'},(214,36,180),mpn='1N5819WS'); p('Q102','Transistor_FET:AO3401A','AO3401A',S3,'C15127',{'1':'V5','2':'VSYS','3':'VBAT'},(212,58),mpn='AO3401A'); p('D103',SK,'1N5819WS',SD,'C191023',{'2':'VBAT','1':'VSYS'},(214,26,180),mpn='1N5819WS'); r('R103','100k','V5',G,204,76)
p('U3','Regulator_Linear:XC6206PxxxMR','XC6206P332','Package_TO_SOT_SMD:SOT-23-3','C5446',{'1':G,'2':V,'3':'VSYS'},(248,46),mpn='XC6206P332MR-G'); c('C5','1u','VSYS',G,234,66); c('C6','10u',V,G,264,66)
# charger
p('Q103','Transistor_FET:AO3401A','AO3401A',S3,'C15127',{'1':'SW_G','2':'V5','3':'VCHG'},(306,42),mpn='AO3401A'); r('R104','100k','V5','SW_G',292,40)
q('Q104','HB_DC','SW_MID','SW_G',304,66); q('Q105','ARMED',G,'SW_MID',304,86)
p('U102','Battery_Management:BQ21040DBV','BQ21040','Package_TO_SOT_SMD:SOT-23-6','C202311',{'1':'TS','2':'VBAT','3':'CHG_N','4':'ISET','5':G,'6':'VCHG'},(350,52),mpn='BQ21040DBVR'); c('C103','1u','VCHG',G,328,66); r('R105','10k','ISET','ISET_B',372,60); r('R123','510R','ISET_B',G,372,80,lcsc='C25123'); c('C104','10u','VBAT',G,386,62)
p('BT1','loorp:CELL_NTC','402020 120 mAh + 10k','','',{'1':'VBAT','2':G,'3':'TS'},(390,40),bom=False)
r('R106','200k','TS',G,330,96); c('C105','100n','TS',G,342,96); r('R108','100k','TS','TS_SNS',356,92); c('C106','1n','TS_SNS',G,368,100); p('Q106','Transistor_FET:2N7002','2N7002',S3,'C8545',{'1':'TS_OFF','2':G,'3':'TS'},(388,96),mpn='2N7002'); r('R107','100k','TS_OFF',G,402,104)
# trips
r('R114','10k','V5','VT3',24,122); r('R121','15k','VT3',G,24,146); c('C109','100n','VT3',G,38,146)
p('U104','loorp:TMP302A','TMP302A','Package_TO_SOT_SMD:SOT-563','C2877557',{'5':'VT3','6':'VT3','1':G,'4':'VT3','3':'TRIP_N','2':G},(66,132),mpn='TMP302ADRLR')
r('R115','47k','V5','SKIN_T',106,122); p('TH101','Device:Thermistor_NTC','10k B3435','','',{'1':'SKIN_T','2':G},(106,146),bom=False); c('C110','10n','SKIN_T',G,118,146); c('C115','10n','REF_HOT',G,142,146)
r('R116','47k','V5','REF_HOT',134,122); r('R117','5.6k','REF_HOT',G,134,146); r('R118','47k','V5','REF_OPEN',156,122); r('R119','47k','REF_OPEN',G,156,146)
p('U105','Comparator:LM393','LM393','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm','C7955',{'3':'SKIN_T','2':'REF_HOT','1':'TRIP_N','5':'REF_OPEN','6':'SKIN_T','7':'TRIP_N','8':'V5','4':G},[(184,122),(184,146),(212,134)],mpn='LM393DR2G'); c('C113','100n','V5',G,228,134)
# latch and heartbeat
p('U103','loorp:SN74HCS74BQA','SN74HCS74','Package_DFN_QFN:DHWQFN-14-1EP_2.5x3mm_P0.5mm_EP1x1.5mm','C2919014',{'3':'ARM','2':V,'4':V,'1':'TRIP_N','14':V,'5':'ARMED','6':None,'7':G,'11':G,'12':G,'10':V,'13':G,'9':None,'8':None,'15':G},(280,134),mpn='SN74HCS74BQAR'); r('R111','100k',V,'TRIP_N',252,122); c('C108','100n','TRIP_N',G,252,150); c('C107','100n',V,G,314,140); r('R112','100k','ARM',G,240,166); r('R113','100k','ARMED',G,314,164)
c('C111','100n','HEARTBEAT','HB_AC',338,140); p('D102','Device:D','1N4148WS',SD,'C2128',{'2':G,'1':'HB_AC'},(362,152,180),mpn='1N4148WS'); p('D104','Device:D','1N4148WS',SD,'C2128',{'2':'HB_AC','1':'HB_DC'},(362,134,180),mpn='1N4148WS'); c('C112','100n','HB_DC',G,386,142); r('R120','1M','HB_DC',G,398,142)
# second cell sensor and processor
r('R109','10k','AFE_PWR','NTC2',30,196); r('R110','1k','NTC_HEAT','NTC2',46,196); p('TH102','Device:Thermistor_NTC','10k B3435','','',{'1':'NTC2','2':G},(30,222),bom=False); c('C114','1n','NTC2',G,62,222)
p('U1','loorp:U1_PART','nRF52832 (part)','','C77540',{'27':'ARM','28':'HEARTBEAT','29':'TRIP_N','37':'TALK','38':'TS_OFF','21':'NTC_HEAT','39':'CHG_N','41':'VRECT_SNS','42':'TS_SNS','43':'NTC2','6':'AFE_PWR','48':V},(130,206),bom=False)
for i,(n,x) in enumerate((('VCHG',180),('TS',194),('ISET',208),('TRIP_N',222),('ARMED',236),('V5',250))): p(f'TP{i+1}','Connector:TestPoint',n,'TestPoint:TestPoint_Pad_D1.0mm','',{'1':n},(x,208),bom=False)
s=Sheet('loorp_bq21040_band','loorp band, proposal: charger with its own thermistor input','A2','proposal 1',('PROPOSAL ONLY. Not built, not measured, not in the production files','Not safe for wearing until the tests in README.md have passed'))
s.k=(1.38,1.5)
s.box(10,14,196,108,'1  RECEIVER, TALKING LOAD, 5 V SUPPLY (U2 TP4054 and its resistors go)'); s.box(196,14,280,108,'2  BAND RUNS FROM THE PACK'); s.box(280,14,414,108,'3  CHARGER, ITS SWITCH, CELL THERMISTOR')
s.box(10,108,240,176,'4  HARDWARE TRIPS: BOARD 60 C, SKIN SIDE 41 C, OPEN SENSOR'); s.box(240,108,414,176,'5  LATCH AND HEARTBEAT'); s.box(10,176,170,246,'6  SECOND CELL SENSOR, PROCESSOR PINS'); s.box(170,176,270,246,'7  TEST PADS')
s.text(130,22,'TALK pulls 16 mA more for 40 ms. The pack hears it with the charger on or off.',2.0); s.text(198,88,'With the pack on, V5 feeds the band, also when the cell is empty:\\nthe processor runs and knows the temperature BEFORE any charging.',2.0)
s.text(306,20,'Q103 is off unless BOTH: latch set (Q105) AND heartbeat running (Q104).',2.0); s.text(318,25,'R106 keeps an open thermistor below 1.55 V:\\nwithout it U102 would charge WITHOUT a temperature check.',2.0)
s.text(330,168,'After power-up and after any trip: ARMED = low. Only ARM sets it.',2.0); s.text(20,162,'TH101 is glued to the inside of the skin plate. An open or cut wire trips too.',2.0); s.text(12,240,'TH102 is a second thermistor on the cell. NTC_HEAT: 0.9 mW for 20 s. On the cell the bead stays cooler than in air.',2.0)
s.text(274,184,'WHAT PROTECTS WHAT\\nCell: U102 with the built-in thermistor (0 to 42 C, resets itself), processor with TH102 (5 to 42 C, latched).\\nBoard: U104, 60 C, latched. Skin side: U105 with TH101, 41 C, latched. TH101 sits on the skin plate.\\nCoil field: NOT in the band. The band can only stop taking power. See sheet 2.\\n\\nLimits are nominal. Tolerances: calc.py.',2.4)
for i,n in enumerate((G,'VRECT','VCHG','VT3','VSYS')): s.mark(180+i*14,232,n)
for x in b.P: s.put(x)
s.write(HERE+'loorp_bq21040_band.kicad_sch')
# ================================================================== sheet 2, pack
k=Board(); r,c,p,q=k.r,k.c,k.p,k.bss; R8='Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder'; C8='Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder'
RL={'100k':'C149504','10k':'C17414','68k':'C17801','30k':'C17621','5.1k':'C27834'}; CL={'100n':'C49678','10u':'C15850','10n':'C1710'}
R=lambda ref,v,a,b_,x,y,rot=0: r(ref,v,a,b_,x,y,rot,fp=R8,lcsc=RL[v]); C=lambda ref,v,a,b_,x,y: c(ref,v,a,b_,x,y,fp=C8,lcsc=CL[v])
p('Q201','Transistor_FET:AO3401A','AO3401A',S3,'C15127',{'1':'CSW_G','2':'VBAT','3':'VCOIL'},(48,46),mpn='AO3401A'); R('R201','100k','VBAT','CSW_G',30,44); C('C201','10n','VBAT','CSW_G',18,44); R('R202','10k','CSW_G','CSW_D',30,68); q('Q202','PARMED',G,'CSW_D',48,82)
C('C12','10u','VCOIL',G,72,60); C('C13','10u','VCOIL',G,84,60)
p('Q1','Transistor_FET:AO3401A','AO3401A',S3,'C15127',{'1':'PG','2':'VCOIL','3':'SW'},(130,46),mpn='AO3401A'); R('R13','10k','VCOIL','PG',108,40); p('D5',SK,'1N5819WS','Diode_SMD:D_SOD-323_HandSoldering','C191023',{'1':'VCOIL','2':'PG'},(96,40,270),mpn='1N5819WS')
p('Q2','Transistor_FET:AO3400A','AO3400A',S3,'C20917',{'1':'NG','2':'SNS','3':'SW'},(130,76),mpn='AO3400A'); c('C10','330n','SW','TXA',156,56,fp=C8,lcsc='C1740'); p('J4','Connector:TestPoint','TX COIL A',WP,'',{'1':'TXA'},(174,46),bom=False); p('J5','Connector:TestPoint','TX COIL B',WP,'',{'1':'SNS'},(174,70),bom=False)
p('U201','loorp:SN74HCS74BQA','SN74HCS74','Package_DFN_QFN:DHWQFN-14-1EP_2.5x3mm_P0.5mm_EP1x1.5mm','C2919014',{'3':'BTN','2':V,'4':V,'1':'PTRIP_N','14':V,'5':'PARMED','6':None,'7':G,'11':G,'12':G,'10':V,'13':G,'9':None,'8':None,'15':G},(62,136),mpn='SN74HCS74BQAR'); R('R203','100k',V,'BTN',24,124); p('SW1','Switch:SW_Push','button','Button_Switch_SMD:SW_SPST_TS-1088-xR020','C720477',{'1':'BTN','2':G},(30,150),mpn='TS-1088-AR02016'); C('C202','100n',V,G,90,140); R('R204','100k','PARMED',G,100,150); R('R205','100k',V,'PTRIP_N',24,172); C('C203','100n','PTRIP_N',G,40,176)
R('R206','68k','VCOIL','PAD_T',132,122); p('TH201','Device:Thermistor_NTC','10k B3435','','',{'1':'PAD_T','2':G},(132,150),bom=False); C('C204','10n','PAD_T',G,144,150); C('C206','10n','PREF_HOT',G,166,150); R('R207','68k','VCOIL','PREF_HOT',156,122); R('R208','5.1k','PREF_HOT',G,156,150); R('R209','68k','VCOIL','PREF_OPEN',180,122); R('R210','30k','PREF_OPEN',G,180,150)
p('U202','Comparator:LM393','LM393','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm','C7955',{'3':'PAD_T','2':'PREF_HOT','1':'PTRIP_N','5':'PREF_OPEN','6':'PAD_T','7':'PTRIP_N','8':'VCOIL','4':G},[(212,122),(212,146),(240,134)],mpn='LM393DR2G'); C('C205','100n','VCOIL',G,258,134)
for i,(n,x) in enumerate((('VCOIL',210),('PARMED',224),('PTRIP_N',238),('PAD_T',252))): p(f'TP{i+11}','Connector:TestPoint',n,'TestPoint:TestPoint_Pad_D1.5mm','',{'1':n},(x,50),bom=False)
t=Sheet('loorp_bq21040_pack','loorp pack, proposal: hardware cut-off for the coil','A3','proposal 1',('PROPOSAL ONLY. Not built, not measured, not in the production files','Not safe for wearing until the tests in README.md have passed'))
t.k=(1.38,1.32)
t.box(10,14,190,102,'1  COIL SUPPLY WITH SWITCH (Q1, Q2, R13, D5, C10, C12, C13: as today)'); t.box(190,14,287,102,'2  TEST PADS'); t.box(10,102,116,190,'3  LATCH: ONLY THE BUTTON SETS IT'); t.box(116,102,287,190,'4  HARDWARE TRIP AT THE COIL, 43 C')
t.text(196,66,'The processor cannot set the latch and cannot hold Q201 on.\\nPG, NG, SNS, BTN, +3V3 and VBAT go to the parts of the pack of today.',2.0); t.text(120,170,'TH201 glued to the middle of the coil, on the side of the band.',2.0); t.text(14,94,'C201 and R202 switch Q201 on slowly: C12 and C13 are empty then.',2.0)
for i,n in enumerate((G,'VBAT',V,'VCOIL','PG','NG','SNS')): t.mark(200+i*12,92,n)
for x in k.P: t.put(x)
t.write(HERE+'loorp_bq21040_pack.kicad_sch')
import json
for n in ('band','pack'): json.dump({'meta':{'filename':f'loorp_bq21040_{n}.kicad_pro','version':3},'erc':{'rule_severities':{'footprint_link_issues':'ignore'}}},open(f'{HERE}loorp_bq21040_{n}.kicad_pro','w'),indent=1)
# ------------------------------------------------------------------ parts list
OLD={'C1','C3','D1','D2','D3','D4','D5','R1','R2','U3','C5','C6','U1','J1','J2'}; OLDP={'Q1','Q2','R13','D5','C10','C12','C13','SW1','J4','J5'}
with open(HERE+'parts.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['Board','Reference','Value','Footprint','LCSC','MPN','New or as today'])
    for nm,L,o in (('band',b.P,OLD),('pack',k.P,OLDP)):
        for x in L:
            if not x['ref'].startswith('TP'): w.writerow([nm,x['ref'],x['val'],x['fp'].split(':')[-1],x['lcsc'],x.get('mpn',''),'as today' if x['ref'] in o else 'new'])
print(len(b.P),'parts on the band sheet,',len(k.P),'on the pack sheet')
