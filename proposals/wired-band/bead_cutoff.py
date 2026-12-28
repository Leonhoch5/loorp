"""Hardware cut-off for a broken or torn-off cell bead (second half of U8 and D8). Worst cases, calculated. Not measured.
U8 levels: TI data sheet at 2 V and 4.5 V, straight line between them. D8 BAS70WS: shop page 100 nA (25 C), forward drop at 30 uA assumed 0.20 to 0.35 V."""
import math, itertools
lin=lambda v,a,b: a+(v-2)/2.5*(b-a)
NTC=lambda t,b,r=10e3: r*math.exp(b*(1/(t+273.15)-1/298.15))
print('U8 at 3.2 to 3.4 V: input counts as high above',f"{lin(3.2,.7,1.7):.2f} to {lin(3.4,1.5,3.15):.2f} V, as low below {lin(3.2,.3,.9):.2f} to {lin(3.4,1.0,2.2):.2f} V")
vp=(4.0,4.6,5.0)
print('\n1 BEAD OPEN: T_CELL is pulled to the cable supply through 47k and held at about 3.3 + 0.5 V by the input protection of U8.')
for v in vp: print(f'   supply {v} V: T_CELL {min(v,3.8):.1f} V, needed {lin(3.4,1.5,3.15):.2f} V: {"trips" if min(v,3.8)>lin(3.4,1.5,3.15) else "NO TRIP"}; current into U8 {(v-3.8)/47e3*1e6 if v>3.8 else 0:.0f} uA (allowed 20000)')
print('\n2 TRIP LINE pulled down by D8 through 100k:')
hi=max(.35+.1 for _ in vp); print(f'   highest level {hi:.2f} V, latch is cleared for certain below {lin(3.2,.3,.9):.2f} V: {"ok" if hi<lin(3.2,.3,.9) else "NOT OK"}')
print('\n3 LOSS OF CONTACT must still clear the latch although D8 leaks from U8 into the trip line:')
for t,k in((25,1),(50,6),(70,20)): u=100e-9*k*106e3; print(f'   {t} C, leak {100*k} nA (above 25 C assumed: doubles every 10 C): {u:.3f} V, limit {lin(3.2,.3,.9):.2f} V: {"ok" if u<lin(3.2,.3,.9) else "NOT OK"}')
print('\n4 COLD CELL: a cold bead looks a little like a broken one. Lowest temperature at which charging is never refused by mistake:')
def lowest(vt,b,r,ru,v):
    x=vt/v; R=ru*x/(1-x); return 1/(1/298.15+math.log(R/r)/b)-273.15
a=[lowest(lin(3.2,.7,1.7),b,r,ru,v) for b in(3435*.99,3435*1.01) for r in(9900,10100) for ru in(46530,47470) for v in vp]
m=[lowest(lin(3.3,1.1,2.4),3435,1e4,47e3,v) for v in vp]
print(f'   worst part, highest supply: {max(a):.0f} C; middle of the range: {min(m):.0f} to {max(m):.0f} C. Below that it refuses: the safe side, but a nuisance in a cold room.')
