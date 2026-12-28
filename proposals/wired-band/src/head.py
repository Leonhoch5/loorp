"""charging head: turns any USB-C cable into the magnetic charger. No processor: comparators and latches give 5 V only to a dry band and cut it on every fault. 26 x 21 mm, two layers."""
import sys, os
HERE=os.path.dirname(os.path.abspath(__file__)); PROD=os.path.join(HERE,'../../../hardware/src'); sys.path[:0]=[HERE,PROD]
import schgen; schgen.OWN=os.path.join(HERE,'../lib/')
from schgen import Sheet
R='Resistor_SMD:R_0402_1005Metric'; C='Capacitor_SMD:C_0402_1005Metric'; S23='Package_TO_SOT_SMD:SOT-23'; S3='Package_TO_SOT_SMD:SOT-323_SC-70'; TP='TestPoint:TestPoint_Pad_D1.0mm'; sD='Diode_SMD:D_SOD-323'; SO8='Package_SO:SOIC-8_3.9x4.9mm_P1.27mm'
RV={'220R':'C25091','510R':'C25123','1k':'C11702','2k':'C4109','3.3k':'C25890','4.7k':'C25900','5.1k':'C25905','10k':'C25744','47k':'C25792','100k':'C25741','330k':'C25778','470k':'C25790','1M':'C26083'}
CV={'1n':'C1523','10n':'C15195','100n':'C1525','1u':'C52923'}; G='GND'; W,H=26,21; P=[]
def p(ref,sym,val,fp,lcsc,nets,sch,pcb,**k): P.append(dict(ref=ref,sym=sym,val=val,fp=fp,lcsc=lcsc,nets=nets,sch=sch,pcb=pcb,**k))
def r(ref,v,a,b,sch,pcb,**k): p(ref,'Device:R',v,R,RV[v],{'1':a,'2':b},sch,pcb,**k)
def c(ref,v,a,b,sch,pcb): p(ref,'Device:C',v,C,CV[v],{'1':a,'2':b},sch,pcb)
# ---- 1 USB-C, fuse, limiter
p('J1','Connector:USB_C_Receptacle_PowerOnly_6P','USB-C','Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-17','C283540',{'A5':'CC1','B5':'CC2','A9':'VBUS','B9':'VBUS','A12':G,'B12':G,'SH':G},(40,60),(13.0,17.65,0),mpn='TYPE-C-31-M-17')
r('R1','5.1k','CC1',G,(66,86),(9.6,12.6,0)); r('R2','5.1k','CC2',G,(78,86),(16.4,12.6,180))
p('F1','Device:Polyfuse','0.5 A','Fuse:Fuse_0805_2012Metric','C910822',{'1':'VBUS','2':'VF'},(80,44,90),(5.6,17.6,90),mpn='BSMD0805-050-24V'); c('C1','1u','VF',G,(92,64),(2.3,16.0,90))
p('U1','loorp:TPS25200DRV','TPS25200','Package_SON:WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm','C128401',{'6':'VF','4':'EN_U','1':'V5','3':'FLT_N','2':'ILIM','5':G,'7':G},(122,52),(4.4,13.0,180),mpn='TPS25200DRVR')
r('R13','100k','VF','EN_U',(102,44),(1.6,13.6,90)); r('R14','100k','EN_U',G,(102,72),(1.6,11.6,90)); r('R11','470k','ILIM','ILIM2',(144,66),(6.8,12.6,270)); r('R12','330k','ILIM2',G,(144,92),(6.8,10.6,270))
c('C2','1u','V5',G,(156,64),(4.2,11.0,0)); p('D4','Device:D_Schottky','1N5819WS',sD,'C191023',{'2':'V5','1':'VL'},(168,44,180),(3.6,9.35,180),mpn='1N5819WS'); p('C6','Device:C','22u','Capacitor_SMD:C_0603_1608Metric','C59461',{'1':'VL','2':G},(182,64),(1.5,7.3,90))
# ---- 2 switch and probe
p('Q1','Transistor_FET:AO3401A','AO3401A',S23,'C15127',{'1':'SW_G','2':'V5','3':'OUT'},(222,44),(7.4,2.1,0),mpn='AO3401A'); r('R3','10k','V5','SW_G',(206,42),(4.2,1.1,0)); p('Q2','Transistor_FET:2N7002','2N7002W',S3,'C7420322',{'1':'EN','2':G,'3':'SW_G'},(222,78),(4.1,3.2,180),mpn='2N7002W')
r('R5','47k','VL','OUT',(244,44),(10.0,3.6,0)); c('C4','10n','OUT',G,(256,60),(17.4,3.3,0)); p('D1','Device:D_TVS','SMF5.0CA','Diode_SMD:D_SOD-123F','C19077498',{'1':'OUT','2':G},(268,64,90),(20.2,1.5,0),mpn='SMF5.0CA')
p('J2','Connector:TestPoint','PIN +','TestPoint:TestPoint_Pad_2.0x2.0mm','',{'1':'OUT'},(284,40),(15.2,1.3),bom=False); p('J3','Connector:TestPoint','PIN -','TestPoint:TestPoint_Pad_2.0x2.0mm','',{'1':G},(284,66),(10.8,1.3),bom=False)
# seen from the parts side with the pins at the top, + is on the RIGHT: the board lies parts up behind the nose, and the contact + of the pod is at x = -2.2 of case/wired_case.py
# ---- 3 window: only a dry band answers
r('R6','10k','OUT','WS',(222,128),(12.3,3.45,0)); c('C3','1n','WS',G,(236,150),(14.4,3.4,0))
r('R7','47k','VL','REF_HI',(246,124),(9.2,5.4,90)); r('R8','4.7k','REF_HI','REF_LO',(246,150),(9.2,7.3,90)); r('R9','2k','REF_LO',G,(246,176),(9.2,9.2,90))
p('U3','Comparator:LM393','LM393',SO8,'C7955',{'3':'WS','2':'REF_LO','1':'DRY','5':'REF_HI','6':'WS','7':'DRY','8':'VL','4':G},[(280,132),(280,164),(272,196)],(13.6,7.5,0),mpn='LM393DR2G'); c('C5','100n','VL',G,(290,196),(18.0,5.2,90)); r('R10','10k','VL','DRY',(306,130),(13.6,11.0,0))
# ---- 4 clock: 1 ms off, about 5 times a second. Pin temperature
r('R15','100k','VL','THP',(22,138),(19.7,8.5,0)); r('R16','47k','THP',G,(22,164),(21.6,8.5,0)); r('R17','100k','THP','OSC',(38,126,90),(25.2,6.9,90)); r('R18','4.7k','VL','OSC',(84,132),(24.2,8.5,0))
r('R19','330k','OSC','CAP',(38,176,90),(19.0,15.5,0)); r('R20','510R','CAP','CAPD',(54,190,90),(21.0,15.5,0)); p('D5','Device:D','1N4148WS',sD,'C2128',{'2':'CAPD','1':'OSC'},(72,190,180),(23.7,15.8,180),mpn='1N4148WS'); c('C7','1u','CAP',G,(24,192),(20.0,16.6,0))
p('U4','Comparator:LM393','LM393',SO8,'C7955',{'3':'THP','2':'CAP','1':'OSC','5':'TN','6':'TR','7':'FLT_N','8':'VL','4':G},[(60,150),(60,232),(96,236)],(22.0,12.0,0),mpn='LM393DR2G')
p('TH1','Device:Thermistor_NTC','10k B3380',R,'C77131',{'1':'TN','2':G},(30,246),(13.0,1.3,90),mpn='NCP15XH103F03RC'); r('R21','10k','VL','TN',(30,220),(14.8,4.4,0)); r('R22','10k','VL','TR',(44,220),(17.75,9.0,90)); r('R23','3.3k','TR',G,(44,246),(17.75,11.0,90)); c('C8','100n','TN',G,(16,246),(12.4,4.4,0))
# ---- 5 latches
p('U2','loorp:SN74HCS74BQA','SN74HCS74','Package_DFN_QFN:DHWQFN-14-1EP_2.5x3mm_P0.5mm_EP1x1.5mm','C2919014',{'1':'OSC','2':'DRY','3':'CLK','4':'VL','5':'RUN','6':None,'7':G,'8':'OK','9':'LOCK','10':'FLT_N','11':G,'12':G,'13':'POR','14':'VL','15':G},(160,160),(22.0,5.2,0),mpn='SN74HCS74BQAR'); c('C9','100n','VL',G,(190,196),(19.8,3.3,0))
r('R24','10k','OSC','CLK',(116,150,90),(24.6,2.9,90)); c('C10','1n','CLK',G,(128,170),(24.6,4.8,90)); p('D6','Diode:BAT54AW','BAT54AW',S3,'C22466374',{'3':'OSC','1':'OK','2':'POR'},(116,196),(7.0,5.8,0),mpn='BAT54AW')
r('R25','100k','VL','POR',(140,212),(6.6,8.2,0)); c('C11','1u','POR',G,(140,238),(6.6,9.2,0)); r('R26','10k','VL','FLT_N',(116,120),(8.2,11.0,90))
r('R27','220R','RUN','RUNX',(176,232,90),(3.4,5.2,0)); c('C12','1u','RUNX','EN',(190,240),(3.4,6.15,0)); r('R28','1M','EN',G,(204,246),(1.1,4.6,90)); p('D7','Device:D','1N4148WS',sD,'C2128',{'2':G,'1':'EN'},(216,246,90),(3.6,7.55,0),mpn='1N4148WS')
r('R29','1k','RUN','LED_G',(232,226),(22.4,18.0,0)); p('D2','Device:LED','green','LED_SMD:LED_0805_2012Metric','C2297',{'2':'LED_G','1':G},(232,250,90),(22.4,19.6,0),mpn='KT-0805G'); r('R30','1k','LOCK','LED_R',(252,226),(7.0,15.0,90) if False else (1.6,18.2,90)); p('D3','Device:LED','red','LED_SMD:LED_0603_1608Metric','C2286',{'2':'LED_R','1':G},(252,250,90),(2.6,20.0,0),mpn='KT-0603R')
for i,(n,x,y) in enumerate((('VL',20.0,18.5),('RUN',22.0,18.5),('OSC',24.0,18.5),('LOCK',6.0,18.5),('FLT_N',4.0,18.5))): p(f'TP{i+1}','Connector:TestPoint',n,TP,'',{'1':n},(284+i*9,226),(x,y),bom=False,side='B')
SILK=[('loorp head 3.1',13.0,5.2,1.2,'B'),('DRY BAND ONLY',13.0,8.0,1.0,'B'),('-',8.8,1.4,1.0,'B'),('+',17.2,1.4,1.0,'B')]
def sheet():
    s=Sheet('loorp_charging_head','loorp charging head without processor: 5 V only for a dry band','A3','prototype 3.1',('Wearable prototype. Not built, not measured','No program needed'))
    s.box(10,14,196,104,'1  USB-C, FUSE, LIMITER 0.13 A, LOGIC SUPPLY'); s.box(196,14,316,104,'2  SWITCH AND PROBE'); s.box(212,104,316,206,'3  WINDOW: SIGNATURE OF A DRY BAND'); s.box(10,104,108,262,'4  CLOCK, PIN TEMPERATURE'); s.box(108,104,212,262,'5  LATCHES'); s.box(212,206,316,262,'6  LIGHTS, TEST PADS')
    s.text(320,20,'HOW IT WORKS\\n1. OSC goes low for about 1 ms, 7 times a second. That clears latch A (RUN): the 5 V are off.\\n2. While they are off, R5 sends 0.1 mA into the band. A dry band has 2.4 k: 0.2 V.\\n3. OSC rises. Latch A takes the answer of the window U3: 0.17 to 0.58 V means dry band.\\n   Wet, shorted, open or a band that reports a fault: RUN stays low.\\n4. RUN reaches the switch only through C12. When the clock stops, 5 V go off by themselves.\\n5. U1 limits to 0.13 A (0.08 to 0.16) and cuts above 7.6 V.\\n6. Overload for 8 ms or pins above 57 C set latch B (LOCK): off until the cable is pulled.\\nGreen: 5 V on. Red: locked. Nothing: no band, or wet contacts.',1.9)
    for i,n in enumerate((G,'VBUS','VF','VL','OUT')): s.flag(30+i*13,108,n)
    for q in P: s.part(q)
    return s
if __name__=='__main__':
    f=os.path.join(HERE,'../head/loorp_charging_head.kicad_sch'); sheet().write(f); t=open(f).read(); open(f,'w').write(t.replace('(date "2026-12-27")','(date "2026-12-28")')); print(len(P),'parts,',sum(1 for q in P if q.get('bom',True)),'to be fitted')
