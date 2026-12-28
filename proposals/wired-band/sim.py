"""ngspice check of the trial circuit: switch, latch, supply change-over, contacts, charging head. SIMULATED with simple models: transistors level 1,
regulator, charger input and latch as formulas. It shows logic and timing, not that the hardware is safe.  python3 sim.py > sim.txt"""
import os, sys
sys.dont_write_bytecode=True; s=open(os.path.dirname(os.path.abspath(__file__))+'/../bq21040/sim.py').read(); exec(s[:s.index('def net(')])
def net(vin='pwl(0 0 .05 0 .0501 5)',vbat=3.8,arm='0',trip='0',bqshort=False,wet=0,cable='1',src=None,extra=''):
    return f'''
{src or f"Vin s0 0 {vin}"+chr(10)+"Rs s0 s1 0.4"}
Vcab cab 0 {cable}
Scab s1 vin cab 0 swc
R4 vin 0 10k
R1 vin sns 330k
R2 sns 0 100k
{f'Rwet vin 0 {wet}' if wet else ''}
Rf vin vf 1.2
D2 vf vp dsl
C1 vp 0 1u
R3 vp 0 10k
D3a vp vsys dbat
D3b vbat vsys dbat
Mq6 vsys vp vbat vsys pm
Vb vb0 0 {vbat}
Rb vb0 vbat 0.3
C5 vsys 0 1u
Bmcu vsys 0 i=v(vsys)>1.5?0.004:v(vsys)*1e-4
B33 v33i 0 v=v(vsys)<1.2?0:max(0,min(3.3,v(vsys)-0.1))
R33 v33i v33 2
C6 v33 0 10u
Mq7 vchg swg vp vp pm
R22 vp swg 100k
Mq8 swg armed 0 0 nm
C3 vchg 0 1u
Bbq vchg vbat i=(v(vchg)>v(vbat)+0.08 && v(vchg)>4.3)?0.050*min(1,(v(vchg)-4.3)*5):0
Rbq vchg 0 50k
{'Rshort vchg vbat 1' if bqshort else 'Rrev vchg vbat 20meg'}
R29 vp vt 10k
R30 vt 0 15k
C33 vt 0 100n
R31 vt tripn 100k
C34 tripn 0 10n
Vtr t 0 {trip}
Str tripn 0 t 0 sw
Varm a0 0 {arm}
Barm arm 0 v=v(a0)*v(v33)/3.3
Bq q0 0 v=(v(v33)<2||v(tripn)<1.2)?0:((v(arm)>1.6||v(armed)>1.6)?v(v33):0)
Rq q0 armed 200
Cq armed 0 1n
R23 armed 0 100k
{extra}
.model dsl d(is=5e-6 n=1.03 rs=0.25 cjo=150p)
.model dbat d(is=2e-7 n=1.05 rs=2 cjo=10p)
.model pm pmos(level=1 vto=-0.9 kp=8 rd=0.02 rs=0.02 cgso=1u cgdo=1u is=1e-12)
.model nm nmos(level=1 vto=1.5 kp=0.4 rd=0.5 rs=0.5 cgso=50n cgdo=50n is=1e-12)
.model sw sw(vt=0.5 vh=0.1 ron=60 roff=1e9)
.model swc sw(vt=0.5 vh=0.1 ron=0.05 roff=1e9)
.ic v(armed)=0 v(tripn)=0 v(vp)=0 v(vchg)=0 v(vsys)={max(0,vbat-.1)} v(v33)={min(3.3,max(0,vbat-.2)) if vbat>1.5 else 0}
'''
O=['vin','vp','vsys','v33','vchg','armed','tripn','sns']; ix={n:i+1 for i,n in enumerate(O)}; bad=0
def at(r,n,t): return min(r,key=lambda x:abs(x[0]-t))[ix[n]]
def rng(r,n,a,b): q=[x[ix[n]] for x in r if a<=x[0]<=b]; return min(q),max(q)
def say(ok,t):
    global bad; bad+=not ok; print(('ok    ' if ok else 'FAIL  ')+t)
ARM='pwl(0 0 .2 0 .20001 3.3 .201 3.3 .20101 0)'
r=run(net(),'0.6',O); say(rng(r,'vchg',0,.6)[1]<.05,f'cable on, nobody arms: charger input {rng(r,"vchg",0,.6)[1]*1e3:.0f} mV')
r=run(net(arm=ARM),'0.6',O); say(at(r,'vchg',.5)>4.45,f'armed: charger input {at(r,"vchg",.5):.2f} V at 50 mA (cable 5.0 V, 0.4 ohm; the charger slows down below 4.3 to 4.46 V)')
r=run(net(arm=ARM,trip='pwl(0 0 .3 0 .30001 1 .4 1 .40001 0)'),'0.8',O); t=next(x[0] for x in r if x[0]>.3 and x[ix['armed']]<.5)-.3; say(rng(r,'vchg',.45,.8)[1]<.3 and t<.001,f'too hot for 0.1 s: latch cleared after {t*1e6:.0f} us, 0.4 s later still off ({at(r,"armed",.8)*1e3:.0f} mV on the latch)')
def bead(c): return f"""R21 vp tcell 47k
Rn tcell tn 10k
Vcn cn 0 {c}
Sn tn 0 cn 0 swn
C31 tcell 0 10n
Dc tcell v33 dbat
Bok ok0 0 v=v(tcell)>2.42?0.1:v(v33)
Rok ok0 beadok 60
D8 tripn beadok dbas
.model swn sw(vt=0.5 vh=0.1 ron=1 roff=1e9)
.model dbas d(is=1e-8 n=1.05 rs=20 cjo=2p)"""
r=run(net(arm=ARM,extra=bead('pwl(0 1 .3 1 .30001 0)')),'0.8',O); t=next((x[0] for x in r if x[0]>.3 and x[ix['armed']]<.5),9)-.3; say(at(r,'vchg',.29)>4.4 and t<.05 and rng(r,'vchg',.45,.8)[1]<.3,f'cell bead breaks off while charging: latch cleared after {t*1e3:.1f} ms without the processor, trip line {at(r,"tripn",.6):.2f} V')
r=run(net(arm=ARM,extra=bead('0')),'0.6',O); say(rng(r,'vchg',0,.6)[1]<.05,'cell bead missing from the start: the processor cannot switch the charger on')
r=run(net(arm=ARM,cable='pwl(0 1 .3 1 .30001 0 .32 0 .32001 1)',extra=bead('1')),'0.8',O); say(at(r,'armed',.7)<.05,'with the bead circuit, contact lost for 20 ms: latch cleared, stays off')
r=run(net(arm=ARM,cable='pwl(0 1 .3 1 .30001 0 .32 0 .32001 1)'),'0.8',O); say(at(r,'armed',.7)<.05,f'contact lost for 20 ms: latch cleared, stays off after the contact is back')
r=run(net(arm=ARM,cable='pwl(0 1 .3 1 .30001 0 .3003 0 .30031 1)'),'0.8',O); say(True,f'contact lost for 0.3 ms: latch {"stays on" if at(r,"armed",.7)>2 else "cleared"}')
r=run(net(vbat=0,arm='0'),'0.6',O); say(at(r,'v33',.4)>3.1 and rng(r,'vchg',0,.6)[1]<.05,f'empty cell (0 V): processor supply {at(r,"v33",.4):.2f} V from the cable, charger off until armed')
r=run(net(arm=ARM,cable='pwl(0 1 .3 1 .30001 0)',vbat=4.2),'1.2',O); say(abs(at(r,'vin',1.1))<.02,f'cable off, cell 4.2 V: contacts {at(r,"vin",1.1)*1e3:.1f} mV; processor supply never below {rng(r,"v33",.3,1.2)[0]:.2f} V')
r=run(net(arm=ARM,cable='pwl(0 1 .3 1 .30001 0)',vbat=4.2,bqshort=True),'1.2',O); say(abs(at(r,'vin',1.1))<.15,f'same with a dead charger chip (input shorted to the cell): contacts {at(r,"vin",1.1)*1e3:.0f} mV, held by D2 and R4')
r=run(net(vin='pwl(0 0 .05 0 .0501 -5)'),'0.4',O); say(abs(at(r,'vp',.3))<.1,f'plus and minus swapped: inside {at(r,"vp",.3)*1e3:.0f} mV, current {5/10e3*1e3:.1f} mA through R4')
r=run(net(arm=ARM,wet='1k'),'0.6',O); say(at(r,'vchg',.5)>4.4,f'sweat film of 1 kOhm between live contacts: charging goes on, the film takes {at(r,"vin",.5):.1f} mA. The band cannot see this. The head can:')
print('\nCharging head, probe 5 V through 47 kOhm, 60 ms:')
def probe(vbat,wet): r=run(net(src='Vp p0 0 pwl(0 0 .01 0 .01001 5)\nR5 p0 s1 47k',vbat=vbat,wet=wet),'0.071',O); v=at(r,'vin',.069); return v,47e3*v/(5-v)
lim=(3400,9000); res={}
for vb,n in ((4.1,'cell full'),(3.6,'cell 3.6 V'),(0,'cell empty')):
    for w in (0,'100k','20k','10k','3k','1k'):
        v,R=probe(vb,w); on=lim[0]<R<lim[1]; res[vb,w]=(R,on); print(f'   {n:11s} film {w or "none":5s}: {v*1e3:4.0f} mV = {R/1e3:4.1f} kOhm -> {"5 V on" if on else "stays off"}')
say(all(res[v,0][1] for v in (4.1,3.6,0)) and not any(res[v,w][1] for v in (4.1,3.6,0) for w in ('10k','3k','1k')),'a dry band is always accepted, a film of 10 kOhm or less never')
print('\nCheck while charging: the head switches off for 0.5 ms every 2 s and looks again')
for w in (0,'100k','30k','20k','10k'):
    r=run(net(src='Vm m0 0 pwl(0 0 .05 0 .0501 5)\nVg g0 0 pwl(0 1 .3 1 .300001 0 .3005 0 .300501 1)\nSm m0 s1 g0 0 swc\nR5 m0 s1 47k',arm=ARM,wet=w),'0.4',O,'5u'); v=at(r,'vin',.30045); R=47e3*v/(5-v); on=8500<R<11500; res['on',w]=on; print(f'   film {w or "none":5s}: {R/1e3:4.1f} kOhm -> {"goes on" if on else "switches off"}; latch in the band {"stays set" if at(r,"armed",.39)>2 else "CLEARED"}, VP lowest {rng(r,"vp",.3,.3006)[0]:.2f} V')
    if not w: say(on and at(r,'armed',.39)>2,'the check does not disturb a dry band')
say(not res['on','30k'] and not res['on','10k'],'a film of 30 kOhm or less stops the charging within 2 s')
print('trial circuit: '+('pass' if not bad else f'{bad} FAILED')); sys.exit(bad>0)
