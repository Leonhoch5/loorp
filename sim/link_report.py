"""worst cases of the charging link with the parts that are on the boards"""
from coil_link import *
from search2 import geo
f=48e6/376
D=(12,1,.3,.34,13,2,.2)
def solve(g,Vb,I,c1=330e-9,c2=22e-9,vt=4.9):
    lo,hi=.02,.5
    run=lambda d: linkp(Vb,f,d,g[0],g[1]+.03,c1,g[2],g[3],c2,g[4],I,8.2,10e-6,250,600)
    r=run(.5)
    if r[3]<vt: return .5,r
    for _ in range(9):
        m=(lo+hi)/2; r=run(m); lo,hi=(m,hi) if r[3]<vt else (lo,m)
    return hi,run(hi)
print('case                              duty  Vout  cell->DC  I coil rms  C1 peak V')
for nm,gap,ff in (('snug, good ferrite',3.0,.85),('nominal',3.4,.6),('loose strap, poor ferrite',4.2,.35),('0.5 mm sideways gap more',4.7,.35)):
    g=geo(*D,gap,ff)
    if nm=='nominal': print('   coils: L1 %.1f uH %.2f ohm, L2 %.1f uH %.2f ohm, k %.2f'%(g[0]*1e6,g[1],g[2]*1e6,g[3],g[4]/np.sqrt(g[0]*g[2])))
    for Vb in (3.4,4.2):
        for I in (.051,.021):
            d,r=solve(g,Vb,I); print(f'{nm:26s} {Vb} V {I*1e3:3.0f} mA {d:.2f}  {r[3]:.2f}  {r[5]/r[0]*100:4.0f} %   {r[1]:.2f} A    {r[8]:.1f}')
g=geo(*D,3.0,.85); r=linkp(4.2,f,.5,g[0],g[1]+.03,330e-9,g[2],g[3],22e-9,g[4],0.,8.2,10e-6,500,600); print('fault: full power, nothing charging: Vout %.2f V, clamp takes %.0f mW, cell gives %.0f mW'%(r[3],r[4]*1e3,r[0]*1e3))
g=geo(*D,3.4,.6)
for c1,c2 in ((.9,.9),(1.1,1.1),(.9,1.1),(1.1,.9)): d,r=solve(g,3.4,.051,330e-9*c1,22e-9*c2); print('capacitors x%.1f x%.1f: duty %.2f Vout %.2f eff %.0f %%'%(c1,c2,d,r[3],100*r[5]/r[0]))
r=linkp(3.8,f,.25,g[0],g[1]+.03,330e-9,5e-3,5.,1e-12,1e-9,0,8.2,10e-6,300,600); print('no band on the coil, duty 0.25: cell gives %.0f mA, coil %.2f A rms'%(r[0]/3.8*1e3,r[1]))
