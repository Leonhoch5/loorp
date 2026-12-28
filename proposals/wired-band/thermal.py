"""Heat, efficiency, trip points and charges per year of the trial. CALCULATED. Every assumption is printed. Nothing is measured.
python3 thermal.py > thermal.txt"""
import math, random
random.seed(3); K=273.15; u=random.uniform
print('''EVERYTHING HERE IS CALCULATED. NOTHING HAS BEEN MEASURED.

1  EQUATIONS
   Charging current      I   = K_ISET / R_ISET                        (BQ21040 data sheet; K = 470 / 527 / 605 A*ohm at 25 to 60 mA)
   Voltage at charger    V_B = V_USB - I_t*(R_cable + R_head + 2*R_contact + R_F1) - V_D2(I_t) - I*R_Q7
   Heat in charger U2    P_2 = (V_B - V_bat) * I
   Heat in diode D2      P_D = V_D2 * I_t          fuse, contacts, switch: P = I^2 * R
   Heat in the cell      P_C = I^2 * R_cell
   Useful power          P_u = OCV(charge) * I     (what the cell really stores)
   Efficiency            eta = sum(P_u*dt) / sum(V_USB*I_t*dt)
   Chip temperature      T_j = T_board + P * R_thJB
   Warming of the pod    dT  = P_band / (h * A)

2  ASSUMPTIONS (A) AND DATA SHEET VALUES (D)
   V_USB 5.0 V, allowed 4.75 to 5.25 (D, USB). Cable and plugs 0.25 ohm (A). Head: fuse 1.2 + switch 0.05 + 1.0 sense ohm (A, D).
   Contact with spring pin 0.05 ohm each (A). F1 1.2 ohm (A; D: 0.5 to 4.5). D2: 0.25 V at 10 mA, 0.31 V at 55 mA (A). Q7 0.05 ohm (D).
   Band itself while on the cable: 3.5 mA (C: R3, R4, dividers, LM393B, processor). Cell: 120 mAh, 0.2 ohm (A; D: below 0.2 to 0.25 with its board).
   Rest voltage of the cell: usual LiPo curve, 3.0 V empty to 4.2 V full (A). R_thJB of U2: 45.5 K/W (D). h = 10 W/m2K in still air, 5 under a cloth (A).
''')
OCV=[(0,3.0),(.03,3.45),(.1,3.62),(.2,3.70),(.3,3.75),(.4,3.79),(.5,3.83),(.6,3.90),(.7,3.98),(.8,4.06),(.9,4.13),(1,4.20)]
def ocv(s):
    for (a,x),(b,v) in zip(OCV,OCV[1:]):
        if s<=b: return x+(v-x)*(s-a)/(b-a)
    return 4.2
vd=lambda i: .25+.0352*math.log(max(i,1e-4)/.010)
def step(i,vb,V=5.0,Rf=1.2,Rc=.25,Rh=2.25,Rk=.10,I0=.0035):
    it=i+I0; vp=V-it*(Rc+Rh+Rk+Rf)-vd(it); vq=vp-i*.05
    return dict(vq=vq,ch=(vq-vb)*i,di=vd(it)*it,fu=it*it*Rf+i*i*.05+it*it*Rk/2,own=vp*I0,cable=it*it*(Rc+Rh+Rk/2),inp=V*it)
def charge(I,V=5.0,R=.2,cap=.120,start=.05,**k):
    s=start; t=0; E=dict(use=0,inp=0,ch=0,di=0,fu=0,own=0,cable=0,cell=0); pk=0; t80=None; slow=False
    while True:
        o=ocv(s); i=min(I,(4.2-o)/R); vb=o+i*R; q=step(i,vb,V,**k)
        if q['vq']<4.38: # input limit of the charger: it takes less until 4.38 V are left
            lo,hi=0,i
            for _ in range(30):
                m=(lo+hi)/2; lo,hi=(m,hi) if step(m,o+m*R,V,**k)['vq']>4.38 else (lo,m)
            i=lo; slow=True; vb=o+i*R; q=step(i,vb,V,**k)
        if i<=.1*I or s>=.999: break
        for a in ('ch','di','fu','own','cable','inp'): E[a]+=q[a]
        E['use']+=o*i; E['cell']+=i*i*R; s+=i/3600/cap; t+=1; pk=max(pk,q['ch']+q['di']+q['fu']+q['own']+i*i*R)
        if t80 is None and s>.8: t80=t
    b=E['ch']+E['di']+E['fu']+E['own']+E['cell']; return dict(h=t/3600,h80=(t80 or 0)/3600,eta=E['use']/E['inp'],band=1e3*b/t,peak=1e3*pk,mAh=(s-start)*cap*1e3,parts={a:1e3*E[a]/t for a in E},slow=slow,wh=E['inp']/3600)
print('3  ONE CHARGE FROM 5 %, 25 C'); print('   case                                        hours  to 80 %  efficiency USB -> stored  heat in the band, mean / highest')
C=[('usual: 50.1 mA, 5.0 V',dict(I=.0501)),('highest current 58.1 mA, 5.25 V',dict(I=.0581,V=5.25)),('lowest current 44.3 mA, 5.0 V',dict(I=.0443)),('weak USB charger, 4.75 V',dict(I=.0501,V=4.75)),('fuses at their highest resistance, 4.5 ohm',dict(I=.0501,Rf=4.5,Rh=5.5)),('cell with 0.6 ohm',dict(I=.0501,R=.6))]
R={}
for n,k in C:
    r=charge(**k); R[n]=r; print(f"   {n:43s} {r['h']:4.1f}   {r['h80']:4.1f}     {100*r['eta']:4.0f} %                     {r['band']:3.0f} / {r['peak']:3.0f} mW{'   (the charger lowers the current)' if r['slow'] else ''}")
r=R[C[0][0]]; p=r['parts']; print(f"\n   Where the power goes, usual case, mean: from USB {p['inp']:.0f} mW = stored {p['use']:.0f} + charger {p['ch']:.0f} + diode {p['di']:.0f} + band electronics {p['own']:.0f} + fuse and switch {p['fu']:.0f} + cell {p['cell']:.0f} + cable and head {p['cable']:.0f}")
ef=[x['eta'] for x in R.values()]; print(f"   So: {100*min(ef):.0f} to {100*max(ef):.0f} % from the USB socket, by calculation. The 75 % of the first study left out the diode, the fuse, the cable and the electronics.")
print(f"   From the wall socket it is less: a small USB charger gives perhaps 60 to 75 % at 0.3 W (A), so {100*min(ef)*.6:.0f} to {100*max(ef)*.75:.0f} %. One charge takes {r['wh']:.2f} Wh from USB; 46 a year are {46*r['wh']/.65:.0f} Wh from the wall. Heat matters, the bill does not.")
A=(2*41.1*25.1+2*(41.1+25.1)*9.45)*1e-6; At=(41.1*25.1+2*(41.1+25.1)*9.45)*1e-6
print(f'\n4  WARMING OF THE POD (area {A*1e4:.0f} cm2; on a table only {At*1e4:.0f} cm2 count)'); print('   case                                             free air   on a table   on a bed, covered')
cases=[('charging, mean',r['band']),('charging, highest moment, empty cell and 58 mA',1e3*sum(step(.0581,3.0,5.25)[k] for k in('ch','di','fu','own'))+1e3*.0581**2*.2),('fault: 80 mA through the band, just below the limit of the head',80*4.9),('fault: head and its limit broken, 200 mA (fuse holds)',200*4.6)]
for n,w in cases: print(f'   {n:62s} {w:4.0f} mW   +{w/1e3/(10*A):3.0f} C   +{w/1e3/(10*At):3.0f} C   +{w/1e3/(5*At):3.0f} C')
q=step(.0581,3.0,5.25); print(f"   Charger chip, highest moment: {1e3*q['ch']:.0f} mW -> {q['ch']*45.5:.0f} C above the board. Diode D2: {1e3*q['di']:.0f} mW.")
print('   The mean values say nothing about the hottest spot. Only thermocouples can.')
T=lambda x,B=3435,r=1e4: 1/(1/298.15+math.log(x/r)/B)-K; Rt=lambda t,B=3435,r=1e4: r*math.exp(B*(1/(t+K)-1/298.15)); N=100000
def mc(f): v=sorted(f() for _ in range(N)); return f'{v[N//2]:5.1f}   ({v[0]:.1f} to {v[-1]:.1f})'
def bq(lo,hi,B0=3435):
    def f():
        x=u(lo,hi)/u(48e-6,53e-6); p=200e3*u(.99,1.01); return T(x*p/(p-x),B0*u(.99,1.01),1e4*u(.99,1.01))
    return f
def cmp(ref,B0):
    def f():
        vs=u(4.3,5.0); rt,r1,r2,r3=47e3*u(.99,1.01),47e3*u(.99,1.01),1000*u(.99,1.01),5600*u(.99,1.01); a=(r2+r3 if ref=='C' else r3); v=vs*a/(r1+r2+r3)+u(-.004,.004); return T(rt*v/(vs-v),B0*u(.99,1.01),1e4*u(.99,1.01))
    return f
print('\n5  WHEN DOES WHAT TRIP (all corners: 1 % resistors, 10 k and B +-1 %, chip limits from the data sheets)')
print(f'   Cell, latch, bead TH2 (47k, 1k, 5.6k)        {mc(cmp("C",3435))} C      hardware, stays off'); print(f'   Cell, charger U2, thermistor in the cell     {mc(bq(.260,.290))} C      hardware, starts again 2 C lower by itself'); print(f'   Cell too cold, charger U2                    {mc(bq(1.22,1.28))} C      hardware, starts again by itself; the processor stops at 5 C and locks')
print(f'   Skin side, latch, TH3 on the heat bridge     {mc(cmp("S",3380))} C      hardware, stays off'); print('   Board beside the charger, latch, U7           50.0   (48.0 to 52.0) C      hardware, stays off')
print(f'   Wrong thermistor in the cell, B = 3950: charger stops at {mc(bq(.260,.290,3950))} C, cold stop {mc(bq(1.22,1.28,3950))} C: still inside 0 to 45 C, but charging ends early in summer')
print('\n6  CHARGES PER YEAR'); 
for n,d in (('conservative plan, 8 days',8),('worst calculated case, 8.5 days',8.5),('normal calculated case, 17 days',17)): print(f'   {n:34s} 365 / {d} = {365/d:4.1f} a year, {365/d*r["h"]:3.0f} hours on the head = {365/d*r["h"]/87.6:.1f} % of the year')
print('   The 21 of the first study belong to 17 days, the hopeful case. Plan with 46. Cell: 500 cycles to 80 % (D) are 11 years at 46 a year; pins: 10,000 matings (D).')
