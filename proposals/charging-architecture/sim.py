"""ngspice check of the second cut-off in the wired input (simple models: SIMULATED, shows logic and timing only).  python3 sim.py > sim.txt"""
import os, sys
sys.dont_write_bytecode=True; s=open(os.path.dirname(os.path.abspath(__file__))+'/../bq21040/sim.py').read(); exec(s[:s.index('def net(')])
def net(vin,trip='0',vbat=3.7):
    return f'''
Vin src 0 {vin}
Rs src vinp 0.3
R33 vinp 0 10k
F1 vinp vf 0 
Mq6 vp rpg vf vp pm
R34 rpg 0 100k
R1 vp 0 430k
Mq7 vchg swg vp vp pm
R35 vp swg 100k
Mq8 swg en 0 0 nm
C3 vchg 0 1u
Bbq vchg 0 i=v(vchg)>4.3?0.055*min(1,(v(vchg)-4.3)*5):0
Rlk vbat vchg 10meg
Rbq vchg 0 20k
Vb vbat 0 {vbat}
R37 vp vt 12k
R38 vt 0 10k
C33 vt 0 100n
R39 vt tr 100k
Vtr t 0 {trip}
S1 tr 0 t 0 sw
R40 vt set 100k
C34 set 0 100n
Ba qa 0 v=v(vt)<1.2?0:(v(tr)<0.45*v(vt)?0:(v(set)<0.45*v(vt)?v(vt):(v(q)>0.6*v(vt)?v(vt):0)))
Rq qa q 100
Cq q 0 1n
Rq2 q en 1
R41 en 0 100k
.model pm pmos(level=1 vto=-0.9 kp=8 rd=0.02 rs=0.02 cgso=1u cgdo=1u is=1e-12)
.model nm nmos(level=1 vto=1.0 kp=20 rd=0.02 rs=0.02 cgso=1u cgdo=1u is=1e-12)
.model sw sw(vt=0.5 vh=0.1 ron=60 roff=1e9)
'''.replace('F1 vinp vf 0 ','Rf vinp vf 2')
O=['vinp','vp','vchg','vt','tr','q']; ix={n:i+1 for i,n in enumerate(O)}; bad=0
def at(r,n,t): return min(r,key=lambda x:abs(x[0]-t))[ix[n]]
def say(ok,t):
    global bad; bad+=not ok; print(('ok    ' if ok else 'FAIL  ')+t)
P='pwl(0 0 0.05 0 0.0501 5)'
r=run(net(P),'0.4',O); say(at(r,'vchg',.3)>4.6,f'plugged in, cool: charger gets {at(r,"vchg",.3):.2f} V')
r=run(net(P,vbat=0),'0.4',O); say(at(r,'vchg',.3)>4.6,f'empty cell (0 V): charger gets {at(r,"vchg",.3):.2f} V without any firmware; the thermistor input of U2 decides')
r=run(net(P,'pwl(0 0 .2 0 .20001 1 .3 1 .30001 0)'),'0.8',O); t=next(x[0] for x in r if x[0]>.2 and x[ix['vchg']]<4.3); say(at(r,'vchg',.7)<.05,f'over 50 C for 0.1 s: off after {(t-.2)*1e3:.1f} ms, still off 0.4 s after it cooled ({at(r,"vchg",.7)*1e3:.0f} mV)')
r=run(net('pwl(0 0 0.05 0 0.0501 5 .4 5 .4001 0 .7 0 .7001 5)','pwl(0 0 .2 0 .20001 1 .3 1 .30001 0)'),'1.0',O); say(at(r,'vchg',.95)>4.6,'unplugged and plugged in again, now cool: charges again')
r=run(net(P,'pwl(0 1 1 1)'),'0.5',O); mx=sum(x[ix['vchg']]>.5 for x in r)/len(r)*.5; say(at(r,'vchg',.4)<.05 and mx<.002,f'plugged in while hot: stays off (on for {mx*1e3:.0f} ms)')
r=run(net('pwl(0 0 0.05 0 0.0501 -5)'),'0.3',O); say(abs(at(r,'vp',.25))<.1,f'plus and minus swapped, -5 V: inside {at(r,"vp",.25)*1e3:.0f} mV')
r=run(net('pwl(0 5 .1 5 .1001 0)').replace('Rs src vinp 0.3','S9 src vinp c 0 sw\nVc c 0 pwl(0 1 .1 1 .1001 0)'),'0.5',O); say(at(r,'vinp',.45)<.02,f'cable off, cell 3.7 V: bare contacts at {at(r,"vinp",.45)*1e3:.1f} mV')
print('wired input: '+('pass' if not bad else f'{bad} FAILED')); sys.exit(bad>0)
