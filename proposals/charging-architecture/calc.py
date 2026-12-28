"""Charging time, efficiency and heat of the three options. CALCULATED with a simple cell model (ASSUMED: 120 mAh, 0.5 ohm with its
protection board, usual LiPo rest voltage). Nothing measured.  python3 calc.py > calc.txt"""
OCV=[(0,3.0),(.03,3.45),(.1,3.62),(.2,3.70),(.3,3.75),(.4,3.79),(.5,3.83),(.6,3.90),(.7,3.98),(.8,4.06),(.9,4.13),(1,4.20)]
def ocv(s):
    for (a,u),(b,v) in zip(OCV,OCV[1:]):
        if s<=b: return u+(v-u)*(s-a)/(b-a)
    return 4.2
def charge(I,r=.5,cap=.120,start=.05,vset=4.2,vin=5.0,extra=.0015):
    s=start; t=q=e=ein=0; peak=0
    while True:
        i=min(I,(vset-ocv(s))/r); v=ocv(s)+i*r
        if i<=.1*I or s>=1: break
        s+=i/3600/cap; t+=1; q+=i/3.6; e+=ocv(s)*i; ein+=vin*(i+extra); peak=max(peak,(vin-v)*i)
        if s-start>.75 and 't80' not in locals(): t80=t
    return t/3600,t80/3600,q,e/3600,ein/3600,peak
print('A and B: 5.0 V in, BQ21040 with 10.5 k')
for n,I in (('least 44.3 mA',.0443),('usual 50.2 mA',.0502),('most 58.2 mA',.0582)):
    t,t80,q,e,ein,pk=charge(I); print(f'   {n}: {t:.1f} h to full, {t80:.1f} h to 80 %. {q:.0f} mAh. USB {ein:.2f} Wh in, {e:.2f} Wh kept: {100*e/ein:.0f} %. Heat in the band: {1e3*(ein-e)/t:.0f} mW on average, {1e3*pk:.0f} mW at most')
t,t80,q,e,ein,pk=charge(.0502)
print(f'\nC today: 51 mA only while cool, 21 mA when warm. {charge(.051)[0]:.1f} h to about {charge(.021)[0]:.1f} h')
for a in (.45,.50,.55): print(f'   pack cell to band cell {a*100:.0f} % (docs/v0.2/BATTERY.md: about 50 %), USB to pack cell 74 %: USB to band cell {a*74:.0f} %, {e/(a*.74):.2f} Wh for one charge')
print('\nWarming of the band, lying free, 31 cm2 surface (ASSUMED 10 W/m2K, half of it when it lies on a cushion)')
for n,p in (('A, B average',1e3*(ein-e)/t),('A, B peak',1e3*pk),('C today, on the wrist',113),('C, coil at full power by a fault',301)): print(f'   {n:34s} {p:4.0f} mW   +{p/31:.0f} to +{p/15.5:.0f} C')
print('\nA year of charging (6.3 mAh a day used, charge at 10 %): ',f'{365*6.3/(.9*120):.0f} charges')
