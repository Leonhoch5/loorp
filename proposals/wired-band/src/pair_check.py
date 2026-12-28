"""band and head together, read from the two exported net lists only (no source of mine is used). usage: pair_check.py band.net head.net"""
import re,sys,itertools
def load(f):
    t=open(f).read(); V=dict(re.findall(r'\(comp\s*\(ref "([^"]+)"\)\s*\(value "([^"]*)"\)',t)); N={}
    for m in re.split(r'\n\t*\s*\(net\s',t[t.index('(nets'):])[1:]: N[re.search(r'\(name "([^"]*)"\)',m)[1].lstrip('/')]=re.findall(r'\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)',m)
    return V,N,{(r,p):n for n,l in N.items() for r,p in l}
VB,NB,PB=load(sys.argv[1]); VH,NH,PH=load(sys.argv[2]); bad=0
def ok(c,s):
    global bad; bad+=not c; print('ok   ' if c else 'FAIL ',s)
def R(V,r): m=re.match(r'([\d.]+)([kMR]?)',V[r]); return float(m[1])*{'k':1e3,'M':1e6,'R':1,'':1}[m[2]]
def on(P,net,*pins): return all(P.get(p)==net for p in pins)
def par(*r): return 1/sum(1/x for x in r)
print('1  THE TWO CONTACTS'); 
ok(on(PH,'OUT',('J2','1'),('Q1','3'),('R5','2'),('D1','1')),'head pin + (J2) hangs on the switched output: Q1 drain, sense resistor R5, surge part D1')
ok(on(PB,'VIN',('J1','1'),('F1','1'),('R4','1'),('R37','1')),'band contact + (J1) goes to fuse F1, answer resistor R4, fault resistor R37')
ok(on(PH,'GND',('J3','1'),('J1','A12')) and on(PB,'GND',('J2','1'),('R4','2')),'head pin - (J3) and band contact - (J2) are ground on both boards')
print('   only two contacts exist: power, presence, wetness and faults all travel over this pair')
print('2  PRESENCE AND WETNESS'); T=.01
def span(f,*r): v=[f(*(x*(1+s*T) for x,s in zip(r,c))) for c in itertools.product((-1,1),repeat=len(r))]; return min(v),max(v)
r5,r7,r8,r9=(R(VH,x) for x in('R5','R7','R8','R9')); hi=span(lambda a,b,c:(b+c)/(a+b+c),r7,r8,r9); lo=span(lambda a,b,c:c/(a+b+c),r7,r8,r9); VL=4.6; os=.009/VL   # 9 mV: largest offset of the LM393 from 0 to 70 C (5 mV at 25 C)
ok(on(PH,'VL',('R5','1'),('R7','1')) and on(PH,'WS',('R6','2'),('U3','3'),('U3','6')) and on(PH,'REF_HI',('U3','5')) and on(PH,'REF_LO',('U3','2')) and on(PH,'DRY',('U3','1'),('U3','7'),('U2','2')),'head compares the pin through R6 with two limits; both comparators together give DRY, the data input of the latch U2')
ok(on(PB,'VIN',('R1','1')) and on(PB,'VIN_SNS',('R1','2'),('R2','1')) and on(PB,'GND',('R2','2')),'band answers with R4 across R1 + R2')
b=lambda r4,r1,r2,*x:par(r4,r1+r2,*x); band=(R(VB,'R4'),R(VB,'R1'),R(VB,'R2')); r37=R(VB,'R37')
win=(r5*(1-T)*(lo[1]+os)/(1-lo[1]-os), r5*(1+T)*(hi[0]-os)/(1-hi[0]+os))   # resistances that surely pass
no=(r5*(1-T)*max(lo[0]-os,0)/(1-lo[0]+os), r5*(1+T)*(hi[1]+os)/(1-hi[1]-os)) # resistances that surely fail outside
sig=span(b,*band); print(f'   sure "dry band": {win[0]:.0f} to {win[1]:.0f} ohm; sure "no": below {no[0]:.0f} or above {no[1]:.0f} ohm (1 % resistors, 9 mV comparator error, 0 to 70 C)')
ok(win[0]<sig[0] and sig[1]<win[1],f'healthy band {sig[0]:.0f} to {sig[1]:.0f} ohm: always accepted')
f=span(lambda a,c,d,e:b(a,c,d,e+7),*band,r37); ok(f[1]<no[0],f'band that reports a fault (R37 through Q10) {f[0]:.0f} to {f[1]:.0f} ohm: always refused')
ok(no[1]<r5*20,'no band: the pin rises to the supply of the logic, far above the upper limit: refused')
ok(0<no[0],'coin, key, short circuit: near 0 ohm: refused')
wet=1/(1/no[0]-1/sig[1]); wet2=1/(1/win[0]-1/sig[0]); print(f'   water film across the contacts: below {wet/1000:.1f} kohm always refused, above {wet2/1000:.1f} kohm not noticed (limits.txt says 5.9 with the smaller comparator error at 25 C)')
print('3  FAULT, FROM THE BAND TO THE HEAD')
ok(on(PB,'FAULT',('U8','9'),('Q10','1')) and on(PB,'CROW',('Q10','3'),('R37','2')) and on(PB,'GND',('Q10','2')),'stored fault (U8 pin 9) switches Q10, which puts R37 across the contacts: the head reads "refused"')
ok(on(PH,'DRY',('U2','2')) and on(PH,'CLK',('U2','3')) and on(PH,'RUN',('U2','5'),('R27','1')) and on(PH,'RUNX',('R27','2'),('C12','1')) and on(PH,'EN',('C12','2'),('Q2','1')) and on(PH,'SW_G',('Q2','3'),('Q1','1')),'head: answer > latch U2 > pulse through C12 > Q2 > switch Q1. No fresh pulse, no 5 V')
ok(on(PH,'FLT_N',('U1','3'),('U2','10'),('U4','7')),'head: overload (U1) and hot pins (U4) set the memory half of U2')
print('4  FROM THE BAND\'S SENSORS TO ITS SWITCH')
ok(on(PB,'HEAT_N',('U7','3'),('U9','1'),('U9','7'),('U10','1'),('U11','1'),('U10','5')),'one trip line: board heat U7, cell and skin heat U9, open sensor U10, too much current U11')
ok(on(PB,'HEAT_N',('U8','10')) and on(PB,'FAULT_N',('U8','8'),('D8','1')) and on(PB,'TRIP_N',('D8','2'),('U8','1')) and on(PB,'ARMED',('U8','5'),('R47','1')),'way 1, stored: trip line > memory half of U8 > clears the latch half')
ok(on(PB,'BREF',('U10','6')) and on(PB,'ARM_G',('U10','7'),('R47','2'),('Q8','1'),('R23','1')) and on(PB,'GND',('R23','2')),'way 2, without U8: trip line > second half of U10 > pulls the gate of Q8 down; R47 separates it from U8')
ok(on(PB,'VP',('Q7','2'),('R22','1')) and on(PB,'VCHG',('Q7','3'),('U2','6')),'Q8 off > R22 closes Q7 > the charger U2 has no input')
print('5  THE CELL'); cn={r for r,p in NB['CELL_N']}
ok(cn=={'J4','R42','D10','R45'} and on(PB,'GND',('R42','2')),'minus of the cell (J4) reaches ground only through R42 and D10; R45 only measures')
ok({r for r,p in NB['BAT']}=={'J3','Q9'} and on(PB,'VBAT',('Q9','2'),('U2','2')),'plus of the cell (J3) reaches the band only through Q9')
ok(on(PB,'T_CELL',('J7','1')) and on(PB,'TS',('J9','1'),('U2','1')) and on(PB,'GND',('J8','1')),'two separate temperature sensors: J7 to the comparators, J9 to the charger, J8 common return')
print('\nband and head from their net lists:','pass' if not bad else f'{bad} FAILED'); sys.exit(bad>0)
