"""link table for the firmware test: rectified volts and pack current over duty, load, cell voltage and geometry"""
from coil_link import *
from search2 import geo
f=48e6/376; D=(12,1,.3,.34,13,2,.2); du=[.12,.18,.24,.30,.36,.42,.48]; lo=[0,.003,.021,.051]; vb=[3.4,4.2]; G=((3.0,.85),(3.4,.6),(4.7,.35))
V=[];I=[]
for gp,ff in G:
    g=geo(*D,gp,ff)
    for v in vb:
        for d in du:
            for l in lo:
                r=linkp(v,f,d,g[0],g[1]+.03,330e-9,g[2],g[3],22e-9,g[4],l,8.2,10e-6,300,400); V.append(r[3]); I.append(r[0]/v*1e3)
e=[]
for v in vb:
    for d in du:
        L=9e-6*.8; r=linkp(v,f,d,L,.29,330e-9,5e-3,5.,1e-12,1e-9,0,8.2,10e-6,300,400); e.append(r[0]/v*1e3)
a=lambda n,x,p: f"static const float {n}[] = {{{', '.join(f'{q:.{p}f}f' for q in x)}}};\n"
open('../firmware/tests/link_table.h','w').write("/* made by sim/make_table.py: 3 fits (snug, nominal, loose), 2 cell voltages, 7 duties, 4 loads */\n"+a('T_DUTY',du,2)+a('T_LOAD',lo,3)+a('T_VRECT',V,3)+a('T_IPACK',I,1)+a('T_EMPTY',e,1))
print('ok',min(V),max(V),max(I)); print([round(x) for x in I[28:56]],[round(x,1) for x in e])
# ---- the search: short, weak pulses at five frequencies. The ferrite in the band shifts the coil's resonance
FR=[48e6/n for n in (552,510,470,434,400)]
def sweep(L1,R1,L2,R2,M,c1,v=3.8,dut=.05): return [linkp(v,fr,dut,L1,R1+.03,c1,L2,R2,22e-9,M,.021,8.2,10e-6,120,300)[0]/v*1e3 for fr in FR]
ge=geo(*D,3.4,0.); g0=geo(*D,3.4,.6)
Lair=ge[0]*1.35 # empty: only the pack's own ferrite
rows=[]
for tol in (.9,1.,1.1):
    rows.append(sweep(Lair,g0[1],5e-3,5.,1e-12,330e-9*tol))
    for gp,ff in G: g=geo(*D,gp,ff); rows.append(sweep(g[0],g[1],g[2],g[3],g[4],330e-9*tol))
    rows.append(sweep(Lair*.75,g0[1]+.25,5e-3,5.,1e-12,330e-9*tol)) # a coin: less inductance, more loss
open('../firmware/tests/link_table.h','a').write("/* search current, mA at 3.8 V. 3 capacitor tolerances x (empty, snug, nominal, loose, coin) x 5 frequencies */\n"+a('T_SWEEP',[x for r in rows for x in r],2))
print('Lair',Lair)
for r in rows: print([round(x,1) for x in r])
