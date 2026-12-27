"""loorp power pack board: slides onto the band, charges it through the strap. Two layers, large parts that can be soldered by hand."""
from schgen import Sheet
R='Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder'; C='Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder'; S23='Package_TO_SOT_SMD:SOT-23'; WP='TestPoint:TestPoint_THTPad_D2.0mm_Drill1.0mm'; TP='TestPoint:TestPoint_Pad_D1.5mm'
RV={'1R':'C25271','10R':'C17415','330R':'C17630','1k':'C17513','4.7k':'C17673','5.1k':'C27834','10k':'C17414','100k':'C149504'}
CV={'100n':'C49678','330n':'C1740','1u':'C28323','10u':'C15850'}
P=[]
def r(ref,v,a,b,sch,pcb,**k): P.append(dict(ref=ref,sym='Device:R',val=v,fp=R,lcsc=RV.get(v,''),nets={'1':a,'2':b},sch=sch,pcb=pcb,**k))
def c(ref,v,a,b,sch,pcb,**k): P.append(dict(ref=ref,sym='Device:C',val=v,fp=C,lcsc=CV.get(v,''),nets={'1':a,'2':b},sch=sch,pcb=pcb,**k))
def p(ref,sym,val,fp,lcsc,nets,sch,pcb,**k): P.append(dict(ref=ref,sym=sym,val=val,fp=fp,lcsc=lcsc,nets=nets,sch=sch,pcb=pcb,**k))
G='GND'; V='+3V3'; B='VBAT'
p('J1','Connector:USB_C_Receptacle_PowerOnly_6P','USB-C','Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-17','C283540',{'A5':'CC1','B5':'CC2','A9':'VUSB','B9':'VUSB','A12':G,'B12':G,'SH':G},(38,60),(3.35,13.5,270),mpn='TYPE-C-31-M-17')
r('R1','5.1k','CC1',G,(70,84),(10.4,9.7,0)); r('R2','5.1k','CC2',G,(82,84),(10.4,17.4,0))
c('C1','10u','VUSB',G,(96,62),(10.4,11.9,0))
p('U1','Battery_Management:TP4056-42-ESOP8','TP4056','Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.3mm','C16581',{'1':G,'2':'PROG','3':G,'4':'VUSB','5':B,'6':'STDBY_N','7':'CHRG_N','8':'CE','9':G},(128,60),(16.5,14.0,0),mpn='TP4056-42-ESOP8')
r('R3','4.7k','PROG',G,(152,80),(12.2,19.8,0)); c('C2','10u',B,G,(164,64),(22.4,15.4,90))
p('J2','Connector:TestPoint','CELL +',WP,'',{'1':'CELLP'},(178,46),(40.9,24.6),bom=False); p('J3','Connector:TestPoint','CELL -',WP,'',{'1':G},(178,66),(37.6,24.6),bom=False)
p('U2','Regulator_Linear:XC6206PxxxMR','XC6206P332','Package_TO_SOT_SMD:SOT-23-3','C5446',{'1':G,'2':V,'3':B},(222,52),(23.4,21.0,0),mpn='XC6206P332MR-G')
c('C3','1u',B,G,(204,64),(20.3,21.0,90)); c('C4','10u',V,G,(242,64),(27.0,21.4,90))
r('R4','100k',B,'VBAT_SNS',(262,46),(31.2,24.6,0)); r('R5','100k','VBAT_SNS',G,(262,68),(31.2,22.6,180)); c('C5','100n','VBAT_SNS',G,(276,68),(31.2,20.6,0))
p('U3','MCU_ST_STM32F0:STM32F030F4Px','STM32F030F4P6','Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm','C89040',{'1':'BOOT0','2':'CHRG_N','3':'STDBY_N','4':'NRST','5':V,'6':'ISNS','7':'VBAT_SNS','8':'VUSB_SNS','9':'LED1','10':'LED2','11':'LED3','12':'LED4','13':'BTN','14':'PWM_L','15':G,'16':V,'17':'CE','18':'PWM_H','19':'SWDIO','20':'SWCLK'},(76,170),(23.2,7.4,0),mpn='STM32F030F4P6TR')
c('C6','100n',V,G,(30,150),(28.8,8.8,90)); c('C7','100n','NRST',G,(44,150),(16.9,9.8,0)); r('R6','10k','BOOT0',G,(30,184),(17.0,3.0,0))
r('R7','10k','VUSB','VUSB_SNS',(110,196),(16.8,19.8,180)); r('R8','10k','VUSB_SNS',G,(124,196),(16.8,21.9,180))
for i,(n,net) in enumerate((('SWDIO','SWDIO'),('SWCLK','SWCLK'),('RESET','NRST'),('3V3',V),('GND',G),('CE','CE'))): p(f'TP{i+1}','Connector:TestPoint',n,TP,'',{'1':net},(26+i*15,226),(12+i*2.6,25.4),bom=False,side='F')
p('SW1','Switch:SW_Push','button','Button_Switch_SMD:SW_SPST_TS-1088-xR020','C720477',{'1':'BTN','2':G},(130,226),(3.6,4.2,0),mpn='TS-1088-AR02016')
for i in range(4):
    r(f'R{9+i}','330R',f'LED{i+1}',f'L{i+1}',(150+i*14,160),(8.7,(19.6,21.4,23.2,25.0)[i],0)); p(f'D{i+1}','Device:LED','green','LED_SMD:LED_0805_2012Metric_Pad1.15x1.40mm_HandSolder','C2297',{'2':f'L{i+1}','1':G},(150+i*14,184,90),(4.2,(19.6,21.4,23.2,25.0)[i],180),mpn='KT-0805G')
p('Q1','Transistor_FET:AO3401A','AO3401A',S23,'C15127',{'1':'PG','2':B,'3':'SW'},(272,136),(37.2,9.2,0),mpn='AO3401A'); p('Q2','Transistor_FET:AO3400A','AO3400A',S23,'C20917',{'1':'NG','2':'SNS','3':'SW'},(272,176),(37.2,13.6,0),mpn='AO3400A')
c('C8','100n','PWM_H','PG',(232,136,90),(32.6,6.3,180)); r('R13','10k',B,'PG',(250,116),(32.6,8.3,180)); p('D5','Device:D_Schottky','1N5819WS','Diode_SMD:D_SOD-323_HandSoldering','C191023',{'1':B,'2':'PG'},(238,116,270),(32.8,10.3,180),mpn='1N5819WS')
r('R14','10R','PWM_L','NG',(236,176,90),(32.6,13.0,0)); r('R15','10k','NG',G,(252,192),(32.6,15.0,0))
r('R16','1R','SNS',G,(272,206),(36.4,17.4,0)); r('R17','1R','SNS',G,(286,206),(36.4,19.3,0)); r('R18','1k','SNS','ISNS',(256,226,90),(28.0,12.4,0)); c('C9','1u','ISNS',G,(272,232),(28.0,14.4,0))
c('C10','330n','SW','TXA',(296,152,90),(37.0,5.4,0)); c('C11','TUNE','SW','TXA',(296,166,90),(37.0,3.4,0),dnp=True)
p('J4','Connector:TestPoint','TX COIL A',WP,'',{'1':'TXA'},(318,152),(40.9,3.4),bom=False); p('J5','Connector:TestPoint','TX COIL B',WP,'',{'1':'SNS'},(318,186),(40.9,14.6),bom=False)
p('F1','Device:Polyfuse','0.5 A',R,'C269104',{'1':'CELLP','2':B},(184,28,90),(40.9,20.6,90),mpn='SMD0805B050TF')
r('R19','100k','VUSB','CE',(110,40),(24.4,13.2,90)); r('R20','100k','CE',G,(96,40),(24.4,16.7,90))
c('C12','10u',B,G,(208,136),(37.0,21.6,0)); c('C13','10u',B,G,(208,160),(32.6,3.8,0))
SILK=[('loorp pack 0.2',22,12.5,2.0,'B'),('CERN-OHL-S 2026   JLCJLCJLCJLC',22,16,1.0,'B'),('CELL+',40.2,22.8,.8,'F'),('CELL-',36.6,22.9,.8,'F') if False else ('-',36.0,24.6,1.2,'F'),('+',42.3,23.2,1.2,'F'),('COIL',41.2,1.5,.8,'F'),('COIL',40.9,16.6,.8,'F'),('SWDIO CK RST 3V3 G CE',18.5,23.85,.0001,'B') if False else ('IO',12,23.9,.8,'F'),('CK',14.6,23.9,.8,'F'),('RS',17.2,23.9,.8,'F')]
def sheet():
    s=Sheet('loorp_pack','loorp power pack: slides onto the band','A3','0.2',('Use only a cell with its own protection board','Coil runs at 128 kHz. Not for phones or other chargers'))
    s.box(10,14,190,104,'1  USB-C AND CELL CHARGER, 255 mA'); s.box(190,14,292,104,'2  3.3 V AND CELL SENSE'); s.box(10,104,204,250,'3  CONTROLLER, BUTTON, LEVEL LIGHTS'); s.box(204,104,340,250,'4  COIL DRIVER, 128 kHz HALF BRIDGE')
    s.text(208,240,'C8 lets only pulses through: a gate signal that gets stuck switches Q1 off. If the controller hangs, its watchdog ends it within 2 s.\\nR16 and R17 carry the whole supply current, so ISNS shows what the band takes.',1.5)
    s.text(16,246,'Coil: 12 turns of 0.3 mm wire, about 10 uH on ferrite.',1.5)
    for i,n in enumerate(('GND','VUSB','+3V3')): s.flag(28+i*13,88,n) if n!='+3V3' else None
    for q in P: s.part(q)
    return s
if __name__=='__main__': sheet().write('../pack/loorp_pack.kicad_sch'); print(len(P),'parts')
