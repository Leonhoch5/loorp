"""loorp band with magnetic charging contacts: TRIAL. The list of today's band is imported and never changed; the charging part is replaced here.
Refs that are gone: coil, rectifier, TP4054 with its resistors. New refs start at R22, C32, Q6, U7, D8, J9."""
import sys, os
HERE=os.path.dirname(os.path.abspath(__file__)); PROD=os.path.join(HERE,'../../../hardware/src'); sys.path[:0]=[HERE,PROD]
import schgen; schgen.OWN=os.path.join(HERE,'../lib/')
from schgen import Sheet
import band as B0, copy
from band import R,C,C6,S23,WP,TP,TW,RV,CV,sD,G,V
from place import PCB
P=copy.deepcopy(B0.P); GONE={'J1','J2','C1','C2','D1','D2','D3','D4','D5','C3','R1','R2','U2','R3','R4','C4','R21','C31','J7','J8','TP6','U3','C5','J5','J6','J3','J4'}
P=[q for q in P if q['ref'] not in GONE]; X={q['ref']:q for q in P}
X['U1']['nets'].update({'39':'FAULT','21':'ARM','37':'CHG_N','38':'FCLR_N','41':'VIN_SNS','42':'TS_SNS','43':'NTC'})
for q in ('PD1','PD2'): X[q].update(lcsc='C67891',val='BPW34S-Z',mpn='BPW34S-Z')      # the part this footprint was drawn for; the drawing of the PD70-01C could not be read
X['LED5'].update(lcsc='C396644',mpn='E6C0603IRAC1UDA(940nm)')      # same light, but its library shape (direction!) can be proven
X['U4']['side']='B'                       # memory chip, soldered by hand as today, now on the cell side beside the motor
RV={**RV,'1.5k':'C25867','18k':'C25762','8.2k':'C25924','5.6k':'C25908','510R':'C25123','15k':'C25756','2.4k':'C25882','12k':'C25752','470k':'C25790','5.1R':'C25118'}
X['R18'].update(val='5.1R',lcsc='C25197',fp='Resistor_SMD:R_0603_1608Metric'); P=[q for q in P if q['ref']!='R19']      # one 5.1 ohm instead of two times 10 ohm, for room
def add(ref,sym,val,fp,lcsc,nets,sch,**k): P.append(dict(ref=ref,sym=sym,val=val,fp=fp,lcsc=lcsc,nets=nets,sch=sch,**k))
def r(ref,v,a,b,x,y,rot=0,**k): add(ref,'Device:R',v,R,RV[v],{'1':a,'2':b},(x,y,rot),**k)
def c(ref,v,a,b,x,y,fp=C,lcsc=None,**k): add(ref,'Device:C',v,fp,lcsc or CV[v],{'1':a,'2':b},(x,y),**k)
SK='Device:D_Schottky'; T='Connector:TestPoint'
# ---- 1 contacts, fuse, surge, diode, change-over (left column, where the coil was)
add('J1',T,'CONTACT +',TW,'',{'1':'VIN'},(24,40),bom=False,side='B'); add('J2',T,'CONTACT -',TW,'',{'1':G},(24,66),bom=False,side='B')
r('R1','330k','VIN','VIN_SNS',36,40); r('R2','100k','VIN_SNS',G,36,72); r('R4','2.4k','VIN',G,50,56); r('R37','1k','VIN','CROW',50,30); add('Q10','Transistor_FET:2N7002','2N7002W','Package_TO_SOT_SMD:SOT-323_SC-70','C7420322',{'1':'FAULT','2':G,'3':'CROW'},(26,84),mpn='2N7002W')
add('F1','Device:Polyfuse','0.2 A','Fuse:Fuse_0805_2012Metric','C516070',{'1':'VIN','2':'VF'},(66,34,90),mpn='JK-SMD0805-020-30V'); add('D1','Device:D_TVS','SMF5.0CA','Diode_SMD:D_SOD-123F','C19077498',{'1':'VF','2':G},(78,60,90),mpn='SMF5.0CA')
add('D2',SK,'B16WS',sD,'C7420327',{'2':'VF','1':'VP'},(94,34,180),mpn='B16WS'); c('C1','4.7u','VP',G,104,60)
add('D3','Diode:BAT54CW','BAT54CW','Package_TO_SOT_SMD:SOT-323_SC-70','C22392482',{'1':'VP','2':'VBAT','3':'VSYS'},(134,34),mpn='BAT54CW')
add('Q6','Transistor_FET:AO3401A','AO3401A',S23,'C15127',{'1':'VP','2':'VSYS','3':'VBAT'},(134,64),mpn='AO3401A')
add('U3','Regulator_Linear:XC6206PxxxMR','XC6206P332','Package_TO_SOT_SMD:SOT-23-3','C5446',{'1':G,'2':V,'3':'VSYS'},(178,48),mpn='XC6206P332MR-G'); c('C5','1u','VSYS',G,162,68)
add('Q9','Transistor_FET:AO3401A','AO3401A',S23,'C15127',{'1':G,'2':'VBAT','3':'BAT'},(198,78),mpn='AO3401A')      # wrong way round cell: stays off
add('J3',T,'BAT +',TW,'',{'1':'BAT'},(190,40),bom=False,side='B'); add('J4',T,'BAT -',TW,'',{'1':'CELL_N'},(190,66),bom=False,side='B')      # not ground: the cell's own current passes R42
# ---- 2 switch, charger, cell thermistor (right column)
add('Q7','Transistor_FET:AO3401A','AO3401A',S23,'C15127',{'1':'SW_G','2':'VP','3':'VCHG'},(452,44),mpn='AO3401A'); r('R22','100k','VP','SW_G',434,40); add('Q8','Transistor_FET:2N7002','2N7002W','Package_TO_SOT_SMD:SOT-323_SC-70','C7420322',{'1':'ARM_G','2':G,'3':'SW_G'},(450,80),mpn='2N7002W')
add('U2','Battery_Management:BQ21040DBV','BQ21040','Package_TO_SOT_SMD:SOT-23-6','C202311',{'1':'TS','2':'VBAT','3':'CHG_N','4':'ISET','5':G,'6':'VCHG'},(502,44),mpn='BQ21040DBVR')
c('C3','1u','VCHG',G,476,66); r('R25','18k','ISET','ISET_B',524,62); r('R26','510R','ISET_B',G,524,96); c('C4','10u','VBAT',G,540,56)
r('R27','200k','TS',G,556,56); c('C32','100n','TS',G,568,56); r('R28','100k','TS','TS_SNS',548,92); c('C2','1n','TS_SNS',G,564,96); add('J9',T,'CELL NTC (10k in the cell)',TP,'',{'1':'TS'},(552,30),bom=False,side='B')
# ---- 3 trips
r('R29','10k','VP','VT',434,140); r('R30','2.4k','VT','BREF',434,174); r('R40','12k','BREF',G,422,174); c('C33','100n','VT',G,446,174)
add('U7','loorp:TMP302A','TMP302A','Package_TO_SOT_SMD:SOT-563','C2877557',{'5':'VT','6':G,'1':G,'4':'VT','3':'HEAT_N','2':G},(478,152),mpn='TMP302ADRLR')
r('R21','100k','VP','T_CELL',434,216); add('J7',T,'NTC on the cell',TP,'',{'1':'T_CELL'},(424,250),bom=False,side='B'); add('J8',T,'NTC on the cell',TP,'',{'1':G},(424,268),bom=False,side='B'); c('C31','10n','T_CELL',G,446,250); r('R36','100k','T_CELL','NTC',462,216); c('C39','1n','NTC',G,462,250)
r('R32','100k','VP','T_SKIN',482,216); add('TH3','Device:Thermistor_NTC','10k B3380',R,'C77131',{'1':'T_SKIN','2':G},(482,250),mpn='NCP15XH103F03RC'); c('C37','10n','T_SKIN',G,496,250)
r('R33','100k','VP','REF_C',514,206); c('C40','100n','REF_C',G,528,250); r('R34','1k','REF_C','REF_S',514,240); r('R35','5.6k','REF_S',G,514,274)
add('U9','Comparator:LM393','LM393B','Package_TO_SOT_SMD:TSOT-23-8','C2866191',{'3':'T_CELL','2':'REF_C','1':'HEAT_N','5':'T_SKIN','6':'REF_S','7':'HEAT_N','8':'VP','4':G},[(550,208),(550,236),(544,270)],mpn='LM393BIDDFR'); c('C36','100n','VP',G,566,270)
add('U10','Comparator:LM393','LM393B','Package_TO_SOT_SMD:TSOT-23-8','C2866191',{'3':'BREF','2':'T_CELL','1':'HEAT_N','5':'HEAT_N','6':'BREF','7':'ARM_G','8':'VP','4':G},[(618,150),(618,190),(612,225)],mpn='LM393BIDDFR')
r('R38','100k',V,'HEAT_N',600,60); c('C38','1n','HEAT_N',G,622,60)      # against the radio and sparks: a false fault would be stored
# ---- 3b the cell's own current: independent of the charger and of the processor
add('R42','Device:R','1R','Resistor_SMD:R_0603_1608Metric','C22936',{'1':'CELL_N','2':G},(606,318,0),mpn='0603WAF100KT5E'); add('D10',SK,'1N5819WS',sD,'C191023',{'1':'CELL_N','2':G},(618,340,90),mpn='1N5819WS')      # D10 carries motor and short-circuit current past R42
r('R45','10k','CELL_N','I_CELL',624,318,90); c('C44','100n','I_CELL',G,634,340); r('R43','100k',V,'W_REF',650,306); r('R46','8.2k','W_REF','I_REF',650,328); r('R44','1.5k','I_REF',G,650,350); c('C45','100n','I_REF',G,662,346); c('C46','100n','VP',G,690,346)
add('U11','Comparator:LM393','LM393B','Package_TO_SOT_SMD:TSOT-23-8','C2866191',{'3':'I_REF','2':'I_CELL','1':'HEAT_N','5':'WD','6':'W_REF','7':'TRIP_N','8':'VP','4':G},[(676,318),(676,340),(690,325)],mpn='LM393BIDDFR')
# ---- 5 heartbeat: only a living processor keeps WD up
c('C41','1u','ARM','PUMP',600,270); add('D9','Diode:BAT54SW','BAT54SW','Package_TO_SOT_SMD:SOT-323_SC-70','C22466373',{'1':G,'2':'WD','3':'PUMP'},(622,280),mpn='BAT54SW'); c('C42','1u','WD',G,640,300); r('R39','470k','WD',G,650,300)
# ---- 4 latch
add('U8','loorp:SN74HCS74BQA','SN74HCS74','Package_DFN_QFN:DHWQFN-14-1EP_2.5x3mm_P0.5mm_EP1x1.5mm','C2919014',{'3':'ARM','2':V,'4':V,'1':'TRIP_N','14':V,'5':'ARMED','6':None,'7':G,'11':G,'12':G,'10':'HEAT_N','13':'FCLR_N','9':'FAULT','8':'FAULT_N','15':G},(498,322),mpn='SN74HCS74BQAR')
add('D8',SK,'BAS70WS',sD,'C7502716',{'1':'FAULT_N','2':'TRIP_N'},(548,306,0),mpn='BAS70WS')      # a stored heat fault holds the latch off
r('R31','100k','VT','TRIP_N',434,306); r('R41','100k',V,'FCLR_N',600,100); c('C43','100n','FCLR_N',G,612,100); c('C34','10n','TRIP_N',G,434,340); r('R24','100k','ARM',G,452,340); r('R23','100k','ARM_G',G,570,340); r('R47','10k','ARMED','ARM_G',534,340); c('C35','100n',V,G,552,340)
add('J5',T,'MOTOR +',TW,'',{'1':'VBAT'},(262,180),bom=False,side='B'); add('J6',T,'MOTOR -',TW,'',{'1':'MOT_N'},(274,180),bom=False,side='B')
for i,(n,x) in enumerate((('VP',214),('TRIP_N',226),('ARM_G',238))): add(f'TP{8+i}',T,n,TP,'',{'1':n},(x,42),bom=False,side='B')
P=[q for q in P if q]
for q in P: q['pcb']=PCB[q['ref']]
SILK=[('loorp',28.0,10.2,2.6,'B'),('PROTOTYPE 3.1',28.0,13.2,1.0,'B'),('CHARGE OFF THE WRIST ONLY',28.0,14.8,1.0,'B'),('K',22.39,15.27,.7,'F'),('K',30.75,15.27,.7,'F')]
def sheet():
    s=Sheet('loorp_wired_band','loorp band with magnetic contacts: complete trial schematic','A1','prototype 3.1',('Wearable prototype. Not built, not measured','Not proven safe for wearing or charging until the tests in TESTS.md have passed'))
    s.box(10,14,205,88,'1  CONTACTS, FUSE, SURGE, SUPPLY'); s.box(205,14,292,88,'2  3.3 V AND CELL SENSE'); s.box(10,88,206,286,'3  PROCESSOR AND RADIO (as today)'); s.box(206,88,284,286,'4  MEMORY, MOTION, MOTOR, SIDE LIGHTS (as today)'); s.box(284,60,412,284,'5  PULSE LIGHT, SKIN TEMPERATURE (as today)')
    s.box(418,14,584,110,'6  SWITCH, CHARGER, CELL'); s.box(418,110,584,284,'7  HARDWARE TRIPS: BOARD 50 C, CELL 36 C, SKIN SIDE 42 C'); s.box(418,284,584,366,'8  LATCH: OFF UNLESS THE PROCESSOR ARMS IT')
    s.box(588,14,700,366,'9  SECOND COMPARATOR, HEARTBEAT, FAULT MEMORY, CELL CURRENT'); s.text(12,82,'R4 holds the contacts at 0 V. D2 blocks a wrong polarity and everything that could come back from the cell.',1.6)
    s.text(420,107,'R27 keeps an open thermistor from looking like "no cell" (then U2 would charge without a temperature check).',1.6)
    s.text(420,282,'U7 sits beside U2. TH3 sits on the heat bridge to the skin plate. The bead at J7 is glued to the cell, away from the built-in one.',1.6)
    s.text(420,360,'R31 hangs on the cable supply: every loss of contact clears the latch. ARM must pulse 5 to 10 times a second: the first edges set the latch, the pulses keep WD up.\\nHEAT_N low sets the fault memory (second half of U8). It holds the latch off through D8 and pulls the contacts down through Q10 and R37: the head then cuts the power too.\\nOnly FCLR_N from the processor releases the memory, and only when nothing is hot any more.',1.6)
    s.text(590,362,'R42 1 ohm sits between cell minus and ground: only the current INTO the cell makes I_CELL positive. U11 trips at 45 mA (38 to 53), the charger gives 25 to 33. Its second half watches the heartbeat (WD).',1.6)
    s.text(590,372,'Second half of U10: every trip on HEAT_N also pulls the gate of Q8 low through ARM_G, past U8. R47 lets it win against a U8 whose output is stuck high.',1.6)
    s.text(12,300,'PROCESSOR RULES: keep every heat fault in flash, arm again only after a confirmation in the app and below 32 C.\\nBefore arming: both cell sensors within 5 C, none open or shorted, TS_SNS = 0 (Q7 not shorted), contacts steady for 2 s. Never charge longer than 5 h in one go.\\nWhile charging: contact voltage may drop by 0.4 V at most between no load and full load, else stop and ask to clean the contacts.',2.2)
    for i,n in enumerate((G,'AFE_PWR','VIN','VP','VSYS','VCHG','VT','VF','BAT')): s.flag(214+i*13,330,n)
    for q in P: s.part(q)
    return s
if __name__=='__main__':
    p=os.path.join(HERE,'../board/loorp_wired_band.kicad_sch'); s=sheet(); s.write(p); t=open(p).read(); open(p,'w').write(t.replace('(date "2026-12-27")','(date "2026-12-28")')); print(len(P),'parts,',sum(1 for q in P if q.get('bom',True) and not q.get('dnp')),'to be fitted')
