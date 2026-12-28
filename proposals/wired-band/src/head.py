"""charging head: turns any USB-C cable into the magnetic charger. TRIAL. 22 x 13 mm, two layers. Gives 5 V only when a dry band answers."""
import sys, os
HERE=os.path.dirname(os.path.abspath(__file__)); PROD=os.path.join(HERE,'../../../hardware/src'); sys.path[:0]=[HERE,PROD]
import schgen; schgen.OWN=os.path.join(HERE,'../lib/')
from schgen import Sheet
R='Resistor_SMD:R_0402_1005Metric'; C='Capacitor_SMD:C_0402_1005Metric'; S23='Package_TO_SOT_SMD:SOT-23'; TP='TestPoint:TestPoint_Pad_D1.0mm'
RV={'1k':'C11702','5.1k':'C25905','47k':'C25792','100k':'C25741','10R':'C25077'}; G='GND'; P=[]
def p(ref,sym,val,fp,lcsc,nets,sch,pcb,**k): P.append(dict(ref=ref,sym=sym,val=val,fp=fp,lcsc=lcsc,nets=nets,sch=sch,pcb=pcb,**k))
def r(ref,v,a,b,sch,pcb,**k): p(ref,'Device:R',v,R,RV[v],{'1':a,'2':b},sch,pcb,**k)
def c(ref,v,a,b,sch,pcb,l): p(ref,'Device:C',v,C,l,{'1':a,'2':b},sch,pcb)
p('J1','Connector:USB_C_Receptacle_PowerOnly_6P','USB-C','Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-17','C283540',{'A5':'CC1','B5':'CC2','A9':'VBUS','B9':'VBUS','A12':G,'B12':G,'SH':G},(40,60),(11.0,9.65,0),mpn='TYPE-C-31-M-17')
r('R1','5.1k','CC1',G,(72,86),(7.0,4.35,0)); r('R2','5.1k','CC2',G,(86,86),(15.0,4.6,180))
p('F1','Device:Polyfuse','0.2 A','Fuse:Fuse_0805_2012Metric','C516070',{'1':'VBUS','2':'V5'},(100,44,90),(4.3,9.0,90),mpn='JK-SMD0805-020-30V'); p('D1','Device:D_TVS','SMF5.0CA','Diode_SMD:D_SOD-123F','C19077498',{'1':'V5','2':G},(114,64,90),(1.9,8.6,90),mpn='SMF5.0CA')
c('C1','1u','V5',G,(134,64),(4.4,6.7,0),'C52923'); c('C2','100n','V5',G,(146,64),(20.9,3.9,0),'C1525')
p('U1','MCU_Microchip_ATtiny:ATtiny202-SS','ATtiny202','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm','C2052951',{'1':'V5','2':'VOUT_SNS','3':'I_SNS','4':'PROBE','5':'ON','6':'UPDI','7':'LED','8':G},(176,60),(19.05,8.55,90),mpn='ATTINY202-SSNR')
p('Q1','Transistor_FET:AO3401A','AO3401A',S23,'C15127',{'1':'SW_G','2':'V5','3':'OUT'},(222,44),(5.6,2.1,0),mpn='AO3401A'); r('R3','100k','V5','SW_G',(206,42),(2.6,1.1,0)); p('Q2','Transistor_FET:2N7002','2N7002W','Package_TO_SOT_SMD:SOT-323_SC-70','C7420322',{'1':'ON','2':G,'3':'SW_G'},(222,78),(2.4,3.3,180),mpn='2N7002W'); r('R4','100k','ON',G,(206,88),(2.2,5.2,0))
r('R5','47k','PROBE','OUT',(244,44),(9.0,3.5,0)); r('R6','100k','OUT','VOUT_SNS',(256,42),(11.0,3.1,0)); r('R7','100k','VOUT_SNS',G,(256,76),(13.0,3.5,0))
p('R8','Device:R','1R','Resistor_SMD:R_0805_2012Metric','C25271',{'1':'RET','2':G},(270,76),(16.2,1.3,180)); r('R9','1k','RET','I_SNS',(270,42),(19.0,1.0,0)); c('C3','100n','I_SNS',G,(282,76),(19.0,2.0,0),'C1525')
r('R10','1k','LED','LED_A',(150,88),(4.9,11.9,90)); p('D2','Device:LED','green','LED_SMD:LED_0805_2012Metric','C2297',{'2':'LED_A','1':G},(166,88),(2.45,11.6,180),mpn='KT-0805G')
p('J2','Connector:TestPoint','PIN +','TestPoint:TestPoint_Pad_2.0x2.0mm','',{'1':'OUT'},(292,40),(8.8,1.3),bom=False); p('J3','Connector:TestPoint','PIN -','TestPoint:TestPoint_Pad_2.0x2.0mm','',{'1':'RET'},(292,60),(13.2,1.3),bom=False)
p('TP1','Connector:TestPoint','UPDI',TP,'',{'1':'UPDI'},(196,110),(17.0,6.0),bom=False,side='B')
def sheet():
    s=Sheet('loorp_charging_head','loorp charging head: 5 V only for a dry band','A3','trial 1',('TRIAL for bench tests. Not built, not measured','Program for U1 is not written yet: the rules are on this sheet'))
    s.box(10,14,152,104,'1  USB-C, FUSE, SURGE'); s.box(152,14,196,104,'2  PROCESSOR'); s.box(196,14,300,104,'3  SWITCH, PROBE, CURRENT')
    s.text(14,122,'RULES FOR U1\\n1. Start: switch off. PROBE gives 5 V through 47k (0.1 mA at most) for 60 ms, twice a second. The pins then carry 0.5 V with a band, 5 V without one.\\n2. A dry band answers with 3.4 to 9 kOhm. Three good answers in a row: switch on.\\n3. Less than 3.4 kOhm: wet or shorted. Stay off, blink. More than 9 kOhm: nothing there.\\n4. On: more than 100 mA for 10 ms or more than 80 mA for 1 s: off. After 5 h: off until the band was taken away. F1 trips at 0.5 A if U1 fails.\\n5. On: every 2 s off for 0.5 ms. The answer must be 8.5 to 11.5 kOhm (the band is then separated by its diode). If not: off, go to 1.\\n   This finds a missing band. The current cannot: 1 ohm gives 0.4 mV at 0.4 mA, less than one step of the converter.\\n6. Watchdog and brown-out reset on. After any reset the switch is off (R3, R4).',2.2)
    for i,n in enumerate((G,'VBUS','V5')): s.flag(30+i*13,108,n)
    for q in P: s.part(q)
    return s
if __name__=='__main__':
    f=os.path.join(HERE,'../head/loorp_charging_head.kicad_sch'); sheet().write(f); t=open(f).read(); open(f,'w').write(t.replace('(date "2026-12-27")','(date "2026-12-28")')); print(len(P),'parts,',sum(1 for q in P if q.get('bom',True)),'to be fitted')
