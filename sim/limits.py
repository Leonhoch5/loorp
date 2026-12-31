"""worst cases of the protection circuits: all parts at the edge of their data sheets, in every combination. CALCULATED, nothing measured. python3 limits.py > limits.txt"""
import itertools, math
def corners(f,**k):
    v=[f(*c) for c in itertools.product(*k.values())]; return min(v),max(v)
p=lambda x,t: (x*(1-t),x*(1+t)); par=lambda *r: 1/sum(1/x for x in r)
B=lambda R,b,R0=1e4: 1/(1/298.15+math.log(R/R0)/b)-273.15
print('CALCULATED from data sheet limits. Nothing here has been measured.\nResistors 1 %. LM393 (head): offset 5 mV. LM393B (band): offset 2.5 mV. Thermistors 1 %, B 1 %.\n')
# window of the head
print('1  WHAT THE HEAD ACCEPTS AS A DRY BAND (probe 47k, band R4 2.4k with R1+R2 430k beside it)')
VL=4.7
lo=lambda t,m,b,o: b/(t+m+b)+o/VL; hi=lambda t,m,b,o:(m+b)/(t+m+b)+o/VL
O=(-.005,.005); L=corners(lo,t=p(47e3,.01),m=p(4.7e3,.01),b=p(2e3,.01),o=O); H=corners(hi,t=p(47e3,.01),m=p(4.7e3,.01),b=p(2e3,.01),o=O)
R=lambda x,rp: rp*x/(1-x)
warm=corners(lambda r,rp: par(r,430e3)/(par(r,430e3)+rp),r=p(2.4e3,.01),rp=p(47e3,.01)); cold=corners(lambda r,rp,s:(lambda q:q/(q+rp))(par(r,430e3,s)),r=p(2.4e3,.01),rp=p(47e3,.01),s=(14.3e3,1e9))
print(f'   lower limit {1e3*L[0]*VL:.0f} to {1e3*L[1]*VL:.0f} mV, upper {1e3*H[0]*VL:.0f} to {1e3*H[1]*VL:.0f} mV. Dry band: {1e3*warm[0]*VL:.0f} to {1e3*warm[1]*VL:.0f} mV while charging, {1e3*cold[0]*VL:.0f} to {1e3*cold[1]*VL:.0f} mV at the first contact')
print(f'   dry band always accepted: {"yes" if cold[0]>L[1] else "NO, margin "+format(1e3*(cold[0]-L[1])*VL,".1f")+" mV in the worst case (ideal diode D2, everything against us)"}')
def film(l,r,rp):
    x=R(l,rp); q=par(r,430e3); return 1/(1/x-1/q) if x<q else 1e9
F=[film(l,r,rp) for l in L for r in p(2.4e3,.01) for rp in p(47e3,.01)]; print(f'   water film that is always refused, also while charging: {min(F)/1e3:.1f} kOhm or less; never refused above {max(F)/1e3:.0f} kOhm\n   what remains: a film just above the limit carries {5e3/min(F):.1f} mA at 5 V. That eats contacts slowly, it does not heat')
print(f'   a band that reports a fault (R37 1k): {1e3*VL*par(1.01e3+8,2.4e3)/(par(1.01e3+8,2.4e3)+46.5e3):.0f} mV at most: refused. Dirty contacts are accepted up to {(R(H[0],46.5e3)-2.42e3)/1e3:.1f} kOhm; the band then sees its voltage drop and stops')
# limiter
r=800; mn=97399/r**1.015-30; nm=98322/r**1.003; mx=96754/r**.985+30
print(f'\n2  CURRENT LIMIT IN THE HEAD (TPS25200, 470k + 330k): {mn:.0f} / {nm:.0f} / {mx:.0f} mA lowest, typical, highest (equations of the data sheet)')
need=dict(charger=33.0,R4=5/2.4,comparators=2*.7,dividers=4.7/25+3*4.7/107,processor=6.); s=sum(need.values()); print(f'   the band needs at most {s:.0f} mA ({", ".join(f"{k} {v:.1f}" for k,v in need.items())}): {"always below the limit" if s<mn else "CAN REACH THE LIMIT"}')
print(f'   largest power a faulty band can take: {5*mx/1e3:.2f} W for at most 12 ms, then the head locks; without a lock at most {5*mn/1e3:.2f} W below the limit until a heat trip')
# trips
print('\n3  HEAT TRIPS OF THE BAND')
def trip(top,bot,b,off):
    def f(rt,ru,rb,o,r25,bb): x=rb/(rb+rt)+o/4.55; return B(ru*x/(1-x),bb,r25)
    return corners(f,rt=p(top,.01),ru=p(1e5,.01),rb=p(bot,.01),o=(-off,off),r25=p(1e4,.01),bb=p(b,.01))
for n,b,bt in (('cell, bead at J7',6.6e3,3435),('skin side, TH3',5.6e3,3380)):
    t=(1e5+1e3) if b==5.6e3 else 1e5; a=trip(t,b,bt,.0025); x=b/(b+t); print(f'   {n:22s} {B(1e5*x/(1-x),bt):.1f} C, between {a[0]:.1f} and {a[1]:.1f}')
x=12/(10+2.4+12); print(f'   bead missing: seen from {1e5*x/(1-x)/1e3:.0f} kOhm (colder than {B(1e5*x/(1-x),3435):.0f} C)')
print('   board, U7              50 C, between 48 and 52 (data sheet)\n   second sensor at J9    40.8 C, between 37.5 and 44.3 (charger U2, data sheet)')
x=3.3/13.3; a=corners(lambda ru,rd,rp,o,r25,bb:B(rp*(lambda y:y/(1-y))(rd/(rd+ru)+o/VL),bb,r25),ru=p(1e4,.01),rd=p(3.3e3,.01),rp=p(1e4,.01),o=O,r25=p(1e4,.01),bb=p(3380,.01)); print(f'   contact pins, head TH1 {B(1e4*x/(1-x),3380):.1f} C, between {a[0]:.1f} and {a[1]:.1f}')
# heartbeat
print('\n4  WHEN A PROCESSOR OR THE CLOCK STOPS')
def wd(c,r,v): ref=3.3*9.7/109.7; return c*r*math.log(v/ref)
a=corners(wd,c=(.6e-6,2.2e-6),r=p(470e3,.01),v=(1.9,2.9)); print(f'   band: charger off after {a[0]:.1f} to {a[1]:.1f} s (C42 1 uF minus 40 % under voltage, plus C41 when the pin sticks high). Pulses come every 0.16 s')
a=corners(lambda c,v,t:c*1e6*math.log(v/t),c=(.55e-6,1.1e-6),v=(3.9,4.6),t=(1.0,2.5)); print(f'   head: 5 V off after {a[0]:.1f} to {a[1]:.1f} s. The clock comes every 0.09 to 0.18 s, the store then still holds {3.9*math.exp(-.18/.55):.1f} V, the switch needs 2.5 V at most: {"ok" if 3.9*math.exp(-.18/.55)>2.5 else "TIGHT"}')
# voltage left for the charger
print('\n5  CURRENT INTO THE CELL')
lo_,hi_=470/((18e3+510)*1.01)*1e3,605/((18e3+510)*.99)*1e3; print(f'   normal: {lo_:.1f} to {hi_:.1f} mA, usual {527/18.51:.0f} (BQ21040, factor 470 to 605 between 25 and 60 mA, R25 + R26 = 18.5 k). Cell: 60 mA at most')
a=corners(lambda v,t,u,b,o,r,s:1e3*(v*b/(t+u+b)+o+s*25e-9*1e4)/r,v=p(3.3,.02),t=p(1e5,.01),u=p(8.2e3,.01),b=p(1.5e3,.01),o=(-.004,.004),r=(.99*.984,1.01*1.016),s=(-1,1)); print(f'   trip of U11: {1e3*3.3*1.5/109.7:.1f} mA, between {a[0]:.1f} and {a[1]:.1f} (3V3 2 %, offset 4 mV over temperature, input current 25 nA, R42 1 % and 400 ppm over 40 degrees): {"no false trip, margin "+format(a[0]-hi_,".1f")+" mA" if a[0]>hi_ else "CAN TRIP IN NORMAL USE"}; {"below 60 mA, margin "+format(60-a[1],".1f")+" mA" if a[1]<60 else "ABOVE THE CELL LIMIT"}')
print(f'   without U11 a shorted charger would give the cell up to {mx-3:.0f} mA: the limiter in the head protects cable, contacts and board, NOT the cell')
print(f'   start: C4 and the motor capacitor sit on the band side of Q9, they cannot push more than the charger gives; a shorted charger empties C3 (1 uF) once: {1e6*1e-6*(4.7-3.3):.1f} uC, nothing')
print('\n6  VOLTAGE LEFT FOR THE CHARGER at 39 mA')
for V in(5.25,5.0,4.75):
    for n,rh,rf,vd in(('usual',.35,1.2,.36),('worst',.85,4.5,.45)): v=V-.039*(.25+rh+.07+.06+.1+rf)-vd-.033*.05; print(f'   USB {V:.2f} V, {n}: {v:.2f} V'+('' if v>4.46 else '   -> charger lowers the current (it holds 4.3 to 4.46 V)' ))
print('\n7  LAMPS: R18 5.1 ohm instead of 5.0: light current 2 % lower. Set point and brightness control are unchanged.')
