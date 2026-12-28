"""Circuit simulation (ngspice) of the switch, heartbeat, latch and supply change-over of the band sheet. SIMULATED with simple models:
regulators and latch are ideal formulas, transistors are level 1. It shows that the logic works, not that the hardware is safe.
python3 sim.py > sim.txt      needs libngspice (LIBNGSPICE=path)"""
import ctypes as C, os, sys, tempfile
L=C.CDLL(os.environ.get('LIBNGSPICE','/opt/lt/AppDir/shared/lib/libngspice.so')); log=[]
SC=C.CFUNCTYPE(C.c_int,C.c_char_p,C.c_int,C.c_void_p); EX=C.CFUNCTYPE(C.c_int,C.c_int,C.c_bool,C.c_bool,C.c_int,C.c_void_p)
f=SC(lambda s,i,u:log.append(s.decode()) or 0); e=EX(lambda *a:0); L.ngSpice_Init(f,f,e,None,None,None,None)
def run(net,stop,out,step='20u'):
    t=tempfile.mktemp(); lines=['* loorp']+[x for x in net.strip().split('\n') if x]+['.end']; a=(C.c_char_p*(len(lines)+1))(*[x.encode() for x in lines],None); del log[:]
    if L.ngSpice_Circ(a): sys.exit('\n'.join(log))
    for c in ('set wr_singlescale',f'tran {step} {stop} 0 {step} uic',f'wrdata {t} '+' '.join(f'v({x})' for x in out),'destroy all','remcirc'): L.ngSpice_Command(c.encode())
    if not os.path.exists(t+'.data') and not os.path.exists(t): sys.exit('\n'.join(log[-20:]))
    p=t if os.path.exists(t) else t+'.data'; r=[[float(x) for x in l.split()] for l in open(p)]; os.remove(p); return r
def net(vrect,vbat,hb,arm,trip='0',q104='',extra=''):
    return f'''
Vr vrect 0 {vrect}
Bl v5i 0 v=max(0,min(5,v(vrect)-0.25))
Dl v5i v5a dideal
Rl v5a v5 0.5
C102 v5 0 10u
R103 v5 0 100k
D101 v5 vsys dsk
D103 vbat vsys dsk
Q102b vsys v5 vbat vbat 0 nothing
Mq102 vsys v5 vbat vsys pm
Vb vbat 0 {vbat}
C5 vsys 0 1u
Rmcu vsys 0 600
B33 v33i 0 v=max(0,min(3.3,v(vsys)-0.15))
R33 v33i v33 2
C6 v33 0 10u
Mq103 vchg swg v5 v5 pm
R104 v5 swg 100k
Mq104 swg hbdc mid 0 bss
Mq105 mid armed 0 0 bss
{q104}
C103 vchg 0 1u
Rbq vchg 0 90
Vhb hbsrc 0 {hb}
Bhb hb 0 v=v(hbsrc)*v(v33)/3.3
Rhb hb hbx 200
C111 hbx hbac 100n
Dp1 0 hbac dsi
Dp2 hbac hbdc dsi
C112 hbdc 0 100n
R120 hbdc 0 1meg
Vtr trip 0 {trip}
Str tripn 0 trip 0 swt
R111 v33 tripn 100k
C108 tripn 0 100n
Varm arm 0 {arm}
Bset set 0 v=(v(arm)>1.6 && v(tripn)>1.6)?3.3:0
Bq qd 0 v=(v(tripn)<1.0 || v(v33)<2)?0:((v(set)>1.6||v(armed)>1.6)?v(v33):0)
Rq qd armed 100
Cq armed 0 1n
R113 armed 0 100k
{extra}
.model dideal d(is=1e-9 n=0.1)
.model dsk d(is=5e-7 n=1.05 rs=0.6 cjo=100p)
.model pm pmos(level=1 vto=-0.9 kp=8 rd=0.02 rs=0.02 cgso=1u cgdo=1u is=1e-12)
.model dsi d(is=3e-9 n=1.8 rs=0.6)
.model bss nmos(level=1 vto=1.0 kp=20 rd=0.02 rs=0.02 cgso=1u cgdo=1u is=1e-12)
.model swt sw(vt=0.5 vh=0.1 ron=60 roff=1e9)
.ic v(tripn)=0 v(armed)=0 v(hbdc)=0 v(v5)=0 v(vchg)=0
'''.replace('Q102b vsys v5 vbat vbat 0 nothing\n','')
O=['vrect','v5','vsys','v33','vchg','hbdc','armed','tripn','swg']; ix={n:i+1 for i,n in enumerate(O)}
hb=lambda t0,t1:f'pulse(0 3.3 {t0} 10u 10u 2.5m 5m) ' if t1 is None else None
def beat(t0,t1): # square wave, 200 Hz, that stops at t1 and stays low or high
    p=[(0,0)]; t=t0
    while t<t1: p+=[(t,0),(t+1e-5,3.3),(t+2.5e-3,3.3),(t+2.51e-3,0)]; t+=5e-3
    return p
W=lambda p:'pwl('+' '.join(f'{a:.6g} {b:g}' for a,b in p)+')'
RAMP='pwl(0 0 0.01 0 0.03 8.35)'; bad=0
def first(r,n,c,after=0): return next((x[0] for x in r if x[0]>=after and c(x[ix[n]])),None)
def say(ok,t):
    global bad; bad+=not ok; print(('ok    ' if ok else 'FAIL  ')+t)
top=lambda r,n,a=0,b=9:max(x[ix[n]] for x in r if a<=x[0]<=b); low=lambda r,n,a=0,b=9:min(x[ix[n]] for x in r if a<=x[0]<=b)
r=run(net(RAMP,0,'0','0'),'0.4',O); say(top(r,'vchg')<.05 and low(r,'v33',.2)>3.2 and top(r,'v5')<5.11,f'empty cell (0 V), coil arrives with up to 8.35 V: processor supply {low(r,"v33",.2):.2f} V, V5 at most {top(r,"v5"):.2f} V, charger supply {top(r,"vchg")*1e3:.0f} mV (off)')
r=run(net(RAMP,3.7,'0','0'),'0.4',O); say(low(r,'v33',.005)>3.1 and top(r,'vchg')<.05,f'cell 3.7 V, change-over to the pack: processor supply never below {low(r,"v33",.005):.2f} V, charger off')
r=run(net('pwl(0 5.3 0.2 5.3 0.2001 0)',3.7,'0','0',extra='Rrr vrect 0 1k'),'0.6',O); say(low(r,'v33',.1)>3.1,f'pack taken off: processor supply never below {low(r,"v33",.1):.2f} V')
A='pulse(0 3.3 0.15 10u 10u 1m 10)'
for n,h,a in (('latch set, no heartbeat','0',A),('heartbeat, latch not set',W(beat(.1,.6)),'0'),('latch set, heartbeat pin stuck high',W([(0,0),(.1,0),(.10001,3.3)]),A)):
    r=run(net(RAMP,3.7,h,a),'1.0',O); on=sum(x[ix['vchg']]>.5 for x in r)/len(r); z=top(r,'vchg',.6,1); say(z<.05,f'{n}: charger supply {z*1e3:.0f} mV after 0.6 s, on for {on*1000:.0f} ms before')
r=run(net(RAMP,3.7,W(beat(.1,.5)),A),'1.0',O); t=first(r,'vchg',lambda v:v<.5,.5); say(low(r,'vchg',.3,.49)>4.8 and t and t-.5<.2,f'heartbeat and latch: charger supply {low(r,"vchg",.3,.49):.2f} V. Heartbeat stops: off after {(t-.5)*1e3:.0f} ms')
r=run(net(RAMP,3.7,W(beat(.1,.9)),A,'pwl(0 0 0.5 0 0.50001 1 0.6 1 0.60001 0)'),'1.0',O); t=first(r,'vchg',lambda v:v<.5,.5); say(t and t-.5<.01 and top(r,'vchg',.55,1)<.05,f'heat trip for 0.1 s with the heartbeat running: off after {(t-.5)*1e3:.2f} ms and it stays off ({top(r,"vchg",.62,1)*1e3:.0f} mV) after the trip has gone')
r=run(net(RAMP,3.7,W(beat(.1,.9)),'pulse(0 3.3 0.15 10u 10u 2m 4m)','pwl(0 0 0.3 0 0.30001 1)'),'0.8',O); say(top(r,'vchg',.35,.8)<.05,f'trip still there, processor keeps sending ARM: {top(r,"vchg",.35,.8)*1e3:.0f} mV, stays off')
print('band power path: '+('pass' if not bad else f'{bad} FAILED')); sys.exit(bad>0)
