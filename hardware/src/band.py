"""loorp band board: every part, its connections, its place in the schematic (mm on an A3 sheet) and on the board (mm, seen from the skin side)."""
from schgen import Sheet
R='Resistor_SMD:R_0402_1005Metric'; C='Capacitor_SMD:C_0402_1005Metric'; C6='Capacitor_SMD:C_0603_1608Metric'
S23='Package_TO_SOT_SMD:SOT-23'; WP='TestPoint:TestPoint_THTPad_D1.5mm_Drill0.7mm'; TP='TestPoint:TestPoint_Pad_D1.0mm'; TW='TestPoint:TestPoint_Pad_D1.5mm'
RV={'0R':'C17168','10R':'C25077','330R':'C25104','1k':'C11702','2.2k':'C25879','10k':'C25744','33k':'C25779','47k':'C25792','51k':'C25794','100k':'C25741','200k':'C25764','220k':'C25767','330k':'C25778','1M':'C26083'}
CV={'1p':'C1550','12p':'C1547','18p':'C1549','22p':'C1555','100p':'C1546','1n':'C1523','10n':'C15195','22n':'C1532','100n':'C1525','1u':'C52923','4.7u':'C23733','10u':'C15525'}
P=[]
from place_band import PCB
def r(ref,v,a,b,sch,pcb,**k): P.append(dict(ref=ref,sym='Device:R',val=v,fp=R,lcsc=RV.get(v,''),nets={'1':a,'2':b},sch=sch,pcb=pcb,**k))
def c(ref,v,a,b,sch,pcb,fp=C,lcsc=None,**k): P.append(dict(ref=ref,sym='Device:C',val=v,fp=fp,lcsc=lcsc or CV.get(v,''),nets={'1':a,'2':b},sch=sch,pcb=pcb,**k))
def p(ref,sym,val,fp,lcsc,nets,sch,pcb,**k): P.append(dict(ref=ref,sym=sym,val=val,fp=fp,lcsc=lcsc,nets=nets,sch=sch,pcb=pcb,**k))
G='GND'; V='+3V3'
# ---------------------------------------------------------------- 1 wireless power, charger, supplies
sD='Diode_SMD:D_SOD-323'
p('J1','Connector:TestPoint','COIL A',WP,'',{'1':'RXA'},(30,40),(9.2,19.6),bom=False)
p('J2','Connector:TestPoint','COIL B',WP,'',{'1':'RXB'},(30,60),(11.6,19.6),bom=False)
c('C1','22n','RXA','RXB',(46,50),(14.0,19.9,0))
c('C2','TUNE','RXA','RXB',(58,50),(14.0,18.9,0),dnp=True)
p('D1','Device:D_Schottky','1N5819WS',sD,'C191023',{'2':'RXA','1':'VRECT'},(78,38,180),(9.1,17.3,0))
p('D2','Device:D_Schottky','1N5819WS',sD,'C191023',{'2':'RXB','1':'VRECT'},(78,48,180),(13.0,17.3,180))
p('D3','Device:D_Schottky','1N5819WS',sD,'C191023',{'2':G,'1':'RXA'},(78,58,180),(9.1,15.6,180))
p('D4','Device:D_Schottky','1N5819WS',sD,'C191023',{'2':G,'1':'RXB'},(78,68,180),(13.0,15.6,0))
c('C3','10u 25V','VRECT',G,(104,56),(17.1,16.4,90),fp=C6,lcsc='C96446')
p('D5','Device:D_Zener','BZT52B8V2','Diode_SMD:D_SOD-123','C22399882',{'1':'VRECT','2':G},(118,56,270),(18.0,19.8,180),mpn='BZT52B8V2')
r('R1','330k','VRECT','VRECT_SNS',(130,46),(16.1,14.6,0)); r('R2','100k','VRECT_SNS',G,(130,68),(16.1,13.6,0))
p('U2','Battery_Management:LTC4054ES5-4.2','TP4054','Package_TO_SOT_SMD:SOT-23-5','C32574',{'1':'CHRG_N','2':G,'3':'VBAT','4':'VRECT','5':'PROG'},(160,52),(20.4,16.6,0),mpn='TP4054-42-SOT25R')
r('R3','47k','PROG',G,(142,70),(22.6,14.8,0)); r('R4','33k','PROG','CHG_CTL',(154,74),(20.4,14.6,0))
c('C4','10u','VBAT',G,(180,66),(22.7,17.6,90))
p('J3','Connector:TestPoint','BAT +',WP,'',{'1':'VBAT'},(190,46),(33.3,19.3),bom=False)
p('J4','Connector:TestPoint','BAT -',WP,'',{'1':G},(190,66),(33.3,16.9),bom=False)
p('U3','Regulator_Linear:XC6206PxxxMR','XC6206P332','Package_TO_SOT_SMD:SOT-23-3','C5446',{'1':G,'2':V,'3':'VBAT'},(232,48),(25.6,18.6,0),mpn='XC6206P332MR-G')
c('C5','1u','VBAT',G,(214,62),(23.8,19.9,180)); c('C6','10u',V,G,(252,62),(27.6,17.6,90))
r('R5','1M','VBAT','VBAT_SNS',(268,46),(18.6,14.2,90)); r('R6','1M','VBAT_SNS',G,(268,68),(17.6,12.6,90)); c('C7','100n','VBAT_SNS',G,(280,70),(18.6,12.2,90))
# ---------------------------------------------------------------- 2 processor
p('U1','MCU_Nordic:nRF52832-QFxx','nRF52832-QFAA','Package_DFN_QFN:QFN-48-1EP_6x6mm_P0.4mm_EP4.6x4.6mm','C77540',{
 '1':'DEC1','2':'XL1','3':'XL2','4':'TEMP','5':'PPG','6':'AFE_PWR','7':'LEDI0','8':'LEDI1','9':'LEDI2','10':'LED_G','11':'LED_R','12':'LED_IR','13':V,
 '14':'FL_CS','15':'MISO','16':'SCK','17':'MOSI','18':'ACC_SDA','19':'ACC_SCL','20':'SIDE_G','21':None,'22':'SIDE_R','23':'MOTOR','24':'RESET_N','25':'SWDCLK','26':'SWDIO',
 '27':None,'28':None,'29':None,'30':'ANT','31':G,'32':None,'33':'DEC3','34':'XC1','35':'XC2','36':V,'37':None,'38':None,'39':'CHRG_N','40':'VBAT_SNS','41':'VRECT_SNS','42':'CHG_CTL','43':'NTC','44':None,'45':G,'46':'DEC4','47':None,'48':V,'49':G},
 (104,160),(13.6,9.2,180),mpn='nRF52832-QFAA-R',dx=(14,-45))
c('C8','100n','DEC1',G,(24,106),(17.7,11.6,0)); c('C9','100p','DEC3',G,(24,128),(9.7,9.3,180)); c('C11','1u','DEC4',G,(24,150),(15.4,13.3,0))
c('C12','100n',V,G,(44,106),(16.9,5.3,0)); c('C13','100n',V,G,(44,128),(9.7,11.5,180)); c('C14','100n',V,G,(44,150),(17.7,12.5,0)); c('C15','4.7u',V,G,(44,172),(17.5,4.3,0))
p('Y1','Device:Crystal_GND24','32MHz 8pF','Crystal:Crystal_SMD_2016-4Pin_2.0x1.6mm','C2965582',{'1':'XC1','2':G,'3':'XC2','4':G},(34,196),(8.6,12.9,0),mpn='XL7EL89CKI-111YLC-32M')
c('C16','12p','XC1',G,(20,208),(7.0,12.2,90)); c('C17','12p','XC2',G,(48,208),(10.4,13.2,90))
p('Y2','Device:Crystal','32.768kHz','Crystal:Crystal_SMD_3215-2Pin_3.2x1.5mm','C32346',{'1':'XL1','2':'XL2'},(34,232),(19.2,10.1,90),mpn='Q13FC13500004')
c('C18','18p','XL1',G,(20,244),(17.7,8.6,0)); c('C19','18p','XL2',G,(48,244),(17.7,10.6,0))
# radio
p('L1','Device:L','3.9nH','Inductor_SMD:L_0402_1005Metric','C14033',{'1':'ANT','2':'RF1'},(150,196,90),(9.0,8.4,180),mpn='SDCL1005C3N9STDF')
c('C20','1p','RF1',G,(160,208),(7.4,8.9,270)); c('C21','DNP','RF1',G,(172,208),(8.4,7.2,0),dnp=True); r('R7','0R','RF1','RF2',(180,196,90),(7.2,6.9,90)); c('C22','DNP','RF2',G,(190,208),(8.4,5.6,0),dnp=True)
p('AE1','Device:Antenna_Shield','2.4GHz IFA','RF_Antenna:Texas_SWRA117D_2.4GHz_Right','',{'1':'RF2','2':G},(197,186),(6.1,5.6,90),bom=False,side='B')
for i,(n,net) in enumerate((('SWDIO','SWDIO'),('SWCLK','SWDCLK'),('RESET','RESET_N'),('3V3',V),('GND',G))):
    p(f'TP{i+1}','Connector:TestPoint',n,TP,'',{'1':net},(130+i*14,240),(8.0+i*1.8,9.0),bom=False,side='B')
# ---------------------------------------------------------------- 3 memory, motion, motor, side lights
p('U4','Memory_Flash:W25Q128JVS','W25Q128JVSIQ','Package_SO:SOIC-8_5.3x5.3mm_P1.27mm','C97521',{'1':'FL_CS','2':'MISO','3':V,'4':G,'5':'MOSI','6':'SCK','7':V,'8':V},(236,108),(26.1,3.2,90),mpn='W25Q128JVSIQ',hand=True)
c('C23','100n',V,G,(266,108),(21.6,1.6,90))
p('U5','loorp:MMA8452Q','MMA8452Q','loorp:NXP_QFN-16_3x3mm_P0.5mm','C11360',{'1':V,'2':'ACC_BYP','3':None,'4':'ACC_SCL','5':G,'6':'ACC_SDA','7':G,'8':None,'9':None,'10':G,'11':None,'12':G,'13':None,'14':V,'15':None,'16':None},(236,150),(18.6,3.2,0),mpn='MMA8452QR1')
c('C24','100n',V,G,(270,150),(19.1,5.4,0)); c('C30','100n','ACC_BYP',G,(211,176),(16.35,3.6,90))
p('Q5','Transistor_FET:2N7002','BSS138',S23,'C7420339',{'1':'MOTOR','2':G,'3':'MOT_N'},(228,190),(9.6,3.9,90),mpn='BSS138')
r('R8','100k','MOTOR',G,(212,198),(12.0,4.6,90)); p('D6','Device:D_Schottky','1N5819WS',sD,'C191023',{'1':'VBAT','2':'MOT_N'},(248,184,270),(12.9,3.0,90))
p('J5','Connector:TestPoint','MOTOR +',WP,'',{'1':'VBAT'},(262,180),(10.3,1.4),bom=False); p('J6','Connector:TestPoint','MOTOR -',WP,'',{'1':'MOT_N'},(274,180),(7.9,1.4),bom=False)
r('R9','330R','SIDE_G','SG',(222,222,90),(14.4,1.7,90)); p('LED6','Device:LED','green','LED_SMD:LED_0805_2012Metric','C2297',{'2':'SG','1':G},(240,222,180),(16.0,1.0,0),mpn='KT-0805G')
r('R10','330R','SIDE_R','SR',(222,238,90),(14.2,3.4,90)); p('LED7','Device:LED','red','LED_SMD:LED_0603_1608Metric','C2286',{'2':'SR','1':G},(240,238,180),(16.0,2.7,0),mpn='KT-0603R')
# ---------------------------------------------------------------- 4 light front end
pd='OptoDevice:Osram_BPW34S-SMD'
p('PD1','Device:D_Photo','PD70-01C',pd,'C131196',{'1':'PDK','2':G},(300,110,90),(22.75,10.4,90),mpn='PD70-01C/TR7'); p('PD2','Device:D_Photo','PD70-01C',pd,'C131196',{'1':'PDK','2':G},(312,110,90),(32.0,10.4,90),mpn='PD70-01C/TR7')
p('U6','Amplifier_Operational:MCP6002-xSN','MCP6002T-I/SN','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm','C7377',{'1':'PPG','2':'PDK','3':'VREF','4':G,'5':'LED_SET','6':'LED_RS','7':'LED_GATE','8':'AFE_PWR'},[(346,104),(346,172),(398,126)],(30.2,17.6,90),mpn='MCP6002T-I/SN')
r('R11','220k','PDK','PPG',(346,84,90),(28.6,14.2,0)); c('C25','22p','PDK','PPG',(346,74,90),(28.6,13.3,0))
r('R12','10k','AFE_PWR','VREF',(322,90),(33.2,14.6,90)); r('R13','1k','VREF',G,(332,122),(31.6,14.2,0)); c('C26','10n','VREF',G,(322,122),(31.6,13.3,0)) 
c('C27','100n','AFE_PWR',G,(380,130),(27.4,20.2,0))
r('R14','200k','LEDI0','LED_SET',(300,150,90),(25.3,14.3,90)); r('R15','100k','LEDI1','LED_SET',(300,162,90),(26.3,14.3,90)); r('R16','51k','LEDI2','LED_SET',(300,174,90),(24.3,14.3,90)); r('R17','2.2k','LED_SET',G,(318,188),(26.0,15.6,0))
p('Q4','Transistor_FET:2N7002','BSS138',S23,'C7420339',{'1':'LED_GATE','2':'LED_RS','3':'LED_COM'},(376,186),(33.4,5.0,180),mpn='BSS138')
r('R18','10R','LED_RS',G,(360,198),(31.2,5.9,90)); r('R19','10R','LED_RS',G,(376,206),(30.2,6.0,90))
for i,(q,g,d,x,pc) in enumerate((('Q1','LED_G','LG',300,(33.0,2.2,270)),('Q2','LED_R','LR',324,(21.6,6.4,0)),('Q3','LED_IR','LI',348,(24.9,6.6,0)))):
    p(q,'Transistor_FET:2N7002','BSS138',S23,'C7420339',{'1':g,'2':'LED_COM','3':d},(x+4,236),pc,mpn='BSS138')
for i in range(3): p(f'LED{i+1}','Device:LED','green 525nm','LED_SMD:LED_0805_2012Metric','C2297',{'2':'VBAT','1':'LG'},(300+i*12,204,90),(27.4,(7.7,9.5,11.3)[i],0),mpn='KT-0805G')
p('LED4','Device:LED','red 625nm','LED_SMD:LED_0603_1608Metric','C2286',{'2':'VBAT','1':'LR'},(336,204,90),(27.4,12.7,0),mpn='KT-0603R')
p('LED5','Device:LED','infrared 940nm','LED_SMD:LED_0603_1608Metric','C965886',{'2':'VBAT','1':'LI'},(350,204,90),(27.4,6.3,0),mpn='XL-1608IRC940')
c('C28','22u','VBAT',G,(288,204),(29.9,8.0,90),fp=C6,lcsc='C59461')
p('D7','Device:D','1N4148WS',sD,'C2128',{'2':'TEMP','1':G},(396,212,90),(14.3,3.8,0),mpn='1N4148WS')
r('R20','100k','AFE_PWR','TEMP',(396,186),(19.9,18.6,90)); c('C29','1n','TEMP',G,(408,212),(20.0,13.0,90))
# thermistor on the cell, soldered by hand: 100k, B 3950. Without it the band only charges slowly
r('R21','100k','AFE_PWR','NTC',(300,262),(17.1,17.85,0)); c('C31','1n','NTC',G,(316,262),(18.9,17.85,0))
p('J7','Connector:TestPoint','NTC',TW,'',{'1':'NTC'},(330,262),(12.2,18.3),bom=False,side='B'); p('J8','Connector:TestPoint','NTC',TW,'',{'1':G},(342,262),(14.4,18.3),bom=False,side='B')
p('TP6','Connector:TestPoint','VRECT',TP,'',{'1':'VRECT'},(200,240),(12.6,20.7),bom=False,side='B'); p('TP7','Connector:TestPoint','PPG',TP,'',{'1':'PPG'},(200,256),(23.0,19.6),bom=False,side='B')
for q in P: q['pcb']=PCB[q['ref']]
SILK=[('loorp',26.5,11.2,3.2,'B'),('band 0.2  CERN-OHL-S',26.4,14.4,.9,'B'),('JLCJLCJLCJLC',25.0,17.0,.8,'B'),('BAT+',33.4,18.3,.8,'B'),('BAT-',30.9,19.0,.8,'B'),
 ('COIL',8.5,18.6,.8,'B'),('M+',7.5,3.1,.8,'B'),('M-',9.9,3.1,.8,'B'),('IO',8.2,13.9,.7,'B'),('CK',10.0,13.9,.7,'B'),('RST',11.8,13.9,.7,'B'),('3V3',13.6,13.9,.7,'B'),('G',15.4,13.9,.7,'B'),('NTC',13.3,16.9,.8,'B'),('VR',14.0,20.7,.7,'B'),('PPG',24.9,19.6,.7,'B'),('ANTENNA: NO METAL',3.0,20.6,.6,'F',0) if False else ('+',35.0,20.8,.8,'F')]
def sheet():
    s=Sheet('loorp_band','loorp band: the whole wrist board','A3','0.2',('Research project, not a medical device','All parts sit on the skin side. The cell lies on the flat back'))
    s.box(10,14,205,88,'1  WIRELESS POWER AND CHARGER'); s.box(205,14,292,88,'2  3.3 V AND CELL SENSE'); s.box(10,88,206,286,'3  PROCESSOR AND RADIO'); s.box(206,88,284,286,'4  MEMORY, MOTION, MOTOR, SIDE LIGHTS'); s.box(284,60,412,284,'5  PULSE LIGHT, SKIN AND CELL TEMPERATURE')
    s.text(118,20,'Coil: 2 x 13 turns of 0.2 mm wire, about 52 uH on ferrite. The pack drives it at 128 kHz.',1.5)
    s.text(118,24,'CHG_CTL open: 21 mA. Low: 51 mA. High: charging stops. The same pin talks to the pack and reads the charging current.',1.5)
    s.text(100,266,'RF: keep L1 and C20 as in Nordic reference. C21, R7, C22 tune the antenna on a real, worn band.',1.5)
    s.text(290,69,'The processor powers U6 only while it measures. LED current = 7 mA x (LEDI2 LEDI1 LEDI0), 0 to 48 mA.',1.4)
    for i,n in enumerate(('GND','VRECT','AFE_PWR')): s.flag(214+i*13,270,n)
    for q in P: s.part(q)
    return s
if __name__=='__main__':
    import os; sheet().write('../band/loorp_band.kicad_sch'); print(len(P),'parts')
