"""Numbers of the BQ21040 proposal. CALCULATED from data sheet limits, nothing measured. python3 calc.py > calc.txt"""
import math, random
K=273.15; R=lambda T,B=3435,r=1e4: r*math.exp(B*(1/(T+K)-1/298.15)); T=lambda x,B=3435,r=1e4: 1/(1/298.15+math.log(x/r)/B)-K
par=lambda a,b:a*b/(a+b); random.seed(1); N=200000
def mc(f):
    v=sorted(f() for _ in range(N)); return f'{v[N//2]:5.1f}   {v[0]:5.1f} to {v[-1]:5.1f}'
u=random.uniform
print('1  INPUT VOLTAGE OF THE CHARGER')
print(f'   VRECT: 0 to {8.2*1.02:.2f} V (D5 BZT52B8V2, 2 %; link model at 18 mA: 8.35 V). U101 is rated for 30 V in.')
v5=(4.9,5.1); print(f'   U101 out 5.0 V +-2 %: {v5[0]} to {v5[1]} V. Q103 at 60 mA, 85 mOhm at 2.5 V gate: 5 mV.')
print(f'   U102 window: 4.45 to 6.45 V. Room above: {6.45-v5[1]:.2f} V. Room below: {v5[0]-.005-4.45:.2f} V when VRECT is above 5.3 V.')
print(f'   VRECT where U101 falls out of regulation at 58 + 6 mA: about {5.0+.245*63/50:.2f} V (245 mV at 50 mA, typical). At VRECT 5.05 V: V5 = {5.05-.31:.2f} V, still above 4.46 V.\n')
print('2  CELL THERMISTOR AT U102 (nominal, then all corners of the data sheet and 1 % parts, B 3435 +-1 %)')
def ts(vlo,vhi,rp):
    def f():
        v=u(vlo,vhi); i=u(48e-6,53e-6); x=v/i
        p=rp*u(.99,1.01) if rp else 1e12
        if x>=p: return -40
        return T(x*p/(p-x),3435*u(.99,1.01),1e4*u(.99,1.01))
    return f
for rp in (0,200e3,237e3):
    n=lambda v:(lambda x:T(x*rp/(rp-x)) if rp else T(x))(v/50e-6)
    print(f"   parallel {('none' if not rp else '%d k'%(rp/1e3)):6s} hot stop: nominal {n(.275):.1f}, all corners {mc(ts(.260,.290,rp))} C | cold stop: nominal {n(1.25):.1f}, all corners {mc(ts(1.22,1.28,rp))} C")
print(f'   resistance at the hot stop {par(.275/50e-6,1e12)/1e3:.2f} k, at the cold stop {1.25/50e-6/1e3:.1f} k (network)')
for rp in (200e3,237e3): print(f'   open thermistor, {rp/1e3:.0f} k alone: fold-back current 4 to 6.5 uA gives {4e-6*rp*.99:.2f} to {6.5e-6*rp*1.01:.2f} V. Danger starts at 1.55 V: {"ok" if 6.5e-6*rp*1.01<1.55 else "NOT ok"}')
print(f'   self-heating of the thermistor at 25 C: {50e-6**2*1e4*1e6:.0f} uW, {50e-6**2*1e4*1e3/2:.3f} C in air (2 mW/C)')
print('   warm resume: 20 mV lower temperature threshold =',f'{T(.275/50e-6)-T(.295/50e-6):.1f} C below the stop, by itself\n')
print('3  COMPARATORS (1 % parts, B +-1 %, offset +-9 mV)')
def cmp(vs,top,ref):
    def f():
        r1,r2,r3=(u(.99,1.01) for _ in range(3)); vr=vs*ref*r3/(ref*r3+top*r1)+u(-.009,.009); return T(top*r2*vr/(vs-vr),3435*u(.99,1.01),1e4*u(.99,1.01))
    return f
for n,vs,top,ref in (('skin side, V5 5.0 V',5,47e3,5.6e3),('skin side, V5 4.7 V',4.7,47e3,5.6e3),('pack coil, 4.2 V',4.2,68e3,5.1e3),('pack coil, 3.3 V',3.3,68e3,5.1e3),('skin side open detector',5,47e3,47e3),('pack open detector',3.7,68e3,30e3)): print(f'   {n:24s} trip at {mc(cmp(vs,top,ref))} C')
print('\n4  CHARGE CURRENT, RISET 10.5 k'); print(f'   {470/10.605e3*1e3:.1f} / {527/10.5e3*1e3:.1f} / {605/10.395e3*1e3:.1f} mA (min, typ, max). Cell limit 0.5C = 60 mA. Pre-charge below 2.5 V: about {.2*527/10.5e3*1e3:.0f} mA, chip stops after 30 min.\n')
print('5  HEAT IN THE BAND WHILE CHARGING (mW)'); print('   VRECT  cell    LDO   chip  diodes  coil  total')
for vr,vb,i in ((5.2,3.8,50),(5.2,3.0,58),(6.0,3.8,50),(6.5,3.0,58),(8.35,3.0,58),(5.2,2.0,10)):
    it=i+6; ld=max(vr-5,.25)*it; ch=(min(5,vr-.25)-vb)*i; di=.37*2*it; co=24*(it/55)**2; o=6*5; print(f'   {vr:4.2f} V {vb} V  {ld:5.0f}  {ch:5.0f}  {di:5.0f}  {co:5.0f}  {ld+ch+di+co:5.0f}   LDO +{ld*.212:.0f} C, chip +{ch*.131:.0f} C above the board')
print('   Today (TP4054 from 4.7 V, 50 mA): about 113 mW. The regulator makes the band warmer, not cooler.')
print('\n6  HEAT WITH THE CHARGER OFF AND THE COIL ON AT FULL POWER (from the link model, 4.2 V pack)'); print('   snug 127 mW, normal 133 mW, loose 301 mW (153 mW of it in D5). The band cannot switch this off.')
print('\n7  SURFACE (ASSUMED: 52 cm2 to air at 10 W/m2K free or 5 covered, 9.75 cm2 to skin at 20 W/m2K, skin 34 C)')
print('   heat     '+''.join(f'air {a} C       ' for a in (25,30,35,40))+'(free / covered)')
for w in (.113,.140,.170,.301):
    row=''
    for a in (25,30,35,40):
        t=[(w+h*52e-4*a+20*9.75e-4*34)/(h*52e-4+20*9.75e-4) for h in (10,5)]; row+=f'{t[0]:4.1f} / {t[1]:4.1f} C   '
    print(f'   {w*1e3:.0f} mW   {row}')
print('\n8  TIMES'); print(f'   heartbeat stops: gate 2.1 V falls below 0.65 V (AO3400A threshold, min) after {1e6*100e-9*math.log(2.1/.65)*1e3:.0f} ms (parts +-10 %: up to {1.2*1e6*100e-9*math.log(2.3/.65)*1e3:.0f} ms)')
print(f'   trip: comparator pulls C108 (100 nF) down with at least 6 mA in {100e-9*3.3/6e-3*1e6:.0f} us, then R104 and the gate charge (about 7 nC) open Q103 in about {7e-9/(4/1e5)*1e6:.0f} us')
print(f'   TALK load: {5.2/340*1e3:.0f} mA, {5.2**2/340*1e3:.0f} mW at 5.2 V, {8.36**2/340*1e3:.0f} mW at 8.36 V (R101 and R122: 125 mW each)')
print(f'   second sensor, heating pulse: {(3.3/(1000+R(35)))**2*R(35)*1e3:.2f} mW at 35 C, +{(3.3/(1000+R(35)))**2*R(35)*1e3/2:.2f} C in still air at 2 mW/C')
