"""ngspice check of the complete hardware protection: charging head WITHOUT a processor and band, joined by the contacts. SIMULATED with simple models
(transistors level 1, comparators, latches, limiter and charger as formulas). It shows logic and timing, not that the hardware is safe.  python3 charging.py > charging.txt"""
# needs libngspice (LIBNGSPICE=path)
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
def comp(n,p,m,out,vcc,off=0.):     # open collector comparator
    return f"B{n}c {n}c 0 v=0.5-0.5*tanh((v({p})+{off}-v({m}))*3000)\nR{n}c {n}c {n}d 1k\nC{n}c {n}d 0 1n\nB{n}e {n}e 0 v=(v({n}d)>0.5&&v({vcc})>1.8)?1:0\nS{n} {out} 0 {n}e 0 oc"
def ff(n,d,clk,clr,pre,vcc,q,qn,vt=.5):  # D latch pair with asynchronous inputs, Schmitt inputs simplified to vt*vcc, smooth edges for the solver. Both inputs low: both outputs high, as in the data sheet
    H=lambda x:f"(0.5+0.5*tanh((v({x})-{vt}*v({vcc}))*40))"; V=f"v({vcc})"; c,p,k,D=H(clr),H(pre),H(clk),H(d)
    return f"""B{n}m 0 {n}m i=((1-{p})*({V}-v({n}m))+{p}*((1-{k})*({D}*{V}-v({n}m))+{k}*(1-{c})*(-v({n}m))))*1e-3
C{n}m {n}m 0 1n
R{n}m {n}m 0 1e13
B{n}s 0 {n}s i=((1-{c})*(-v({n}s))+{c}*((1-{p})*({V}-v({n}s))+{p}*{k}*(v({n}m)-v({n}s))))*1e-3
C{n}s {n}s 0 1n
R{n}s {n}s 0 1e13
B{n}q {n}q0 0 v={V}*max({H(n+'s')},(1-{c})*(1-{p}))
R{n}q {n}q0 {q} 100
C{n}q {q} 0 20p
B{n}n {n}n0 0 v={V}*max(1-{H(n+'s')},(1-{c})*(1-{p}))
R{n}n {n}n0 {qn} 100
C{n}n {qn} 0 20p"""
MOD=""".options method=gear reltol=0.005 abstol=1e-9 vntol=1e-5
.model dsl d(is=5e-6 n=1.03 rs=0.25 cjo=150p)
.model dhb d(is=8e-7 n=1.05 rs=0.4 cjo=60p)
.model dbat d(is=2e-7 n=1.05 rs=2 cjo=10p)
.model dsk d(is=3e-6 n=1.05 rs=0.1 cjo=100p)
.model dsi d(is=3e-9 n=1.8 rs=0.6 cjo=4p)
.model pm pmos(level=1 vto=-0.9 kp=8 rd=0.02 rs=0.02 cgso=1u cgdo=1u is=1e-12)
.model nm nmos(level=1 vto=1.6 kp=0.4 rd=0.5 rs=0.5 cgso=50n cgdo=50n is=1e-12)
.model oc sw(vt=0.5 vh=0.1 ron=40 roff=1e9)
.model swc sw(vt=0.5 vh=0.1 ron=0.05 roff=1e9)"""
LO,MID,TOP,RP,R4='2k','4.7k','47k','47k','2.4k'
def head(usb='pwl(0 0 .02 0 .0201 5)',oscdead='0',lim=.126,pmshort=False,tpin='6.5k',offs=(0,0)):
    return f"""
Vusb u0 0 {usb}
Ru u0 vf 0.55
C1 vf 0 1u
Blim vf v5 i={lim}*tanh((v(vf)-v(v5))*10/{lim})*max(0,min(1,(7.6-v(vf))*20))
Bol ol 0 v=0.5+0.5*tanh((v(vf)-v(v5)-0.1)*100)
Rol ol olt 8k
Col olt 0 1u
Bfs fs 0 v=v(olt)>0.63?1:0
Sfs flt 0 fs 0 oc
C2 v5 0 1.1u
D21 v5 vl dbat
C21 vl 0 15u
Bld vl 0 i=v(vl)>1.5?0.0013:0
Mq1 out g1 v5 v5 pm
{'Rq1 v5 out 0.1' if pmshort else ''}
R3 v5 g1 10k
Mq2 g1 en 0 0 nm
R20 q1 enx 220
C20 enx en 1u
R21 en 0 1meg
D20 0 en dsi
Rp vl out {RP}
C10 out 0 10n
Rs out ws 10k
Cs ws 0 1n
Ra vl refhi {TOP}
Rb refhi reflo {MID}
Rc reflo 0 {LO}
R22 vl dry 10k
{comp('cl','ws','reflo','dry','vl',offs[0])}
{comp('ch','refhi','ws','dry','vl',offs[1])}
R30 vl thp 100k
R31 thp 0 47k
R32 thp osc 100k
R33 vl osc 4.7k
R34 osc cap 330k
R35 cap capd 510
D35 capd osc dsi
C35 cap 0 1u
{comp('co','thp','cap','osc','vl')}
Vdead dd 0 {oscdead}
Sdead osc 0 dd 0 oc
R36 osc clk 10k
C36 clk 0 1n
{ff('f1','dry','clk','osc','vl','vl','q1','q1n')}
D40 osc bn dbat
D41 osc por dbat
R42 vl por 100k
C42 por 0 1u
R43 vl flt 10k
Vg0 gnd0 0 0
{ff('f2','gnd0','gnd0','por','flt','vl','blk','bn')}
R50 vl tn 10k
Rntc tn 0 {tpin}
R51 vl tr 10k
R52 tr 0 3.3k
{comp('ct','tn','tr','flt','vl')}
"""
# U8 with stuck outputs. on = latch says charge, mem = memory never sees a fault, dead = both, off = no supply, all outputs float
_on,_mem='Ru81 v33 armed 60','Ru82 fault 0 60\nRu83 v33 fn 60'; _a,_m='Ru81 arq armed 1','Ru82 faq fault 1\nRu83 fnq fn 1'
U8F={'':'','on':_on+'\n'+_m,'mem':_a+'\n'+_mem,'dead':_on+'\n'+_mem,'off':'Ru81 armed 0 1e9\nRu82 fault 0 1e9\nRu83 fn 0 1e9','low':'Ru81 armed 0 60\n'+_m,'crow':_a+'\nRu82 v33 fault 60\nRu83 fn 0 60'}
def band(vbat=3.8,cell='ok',arm='pulse(0 1 .6 1u 1u .08 .16)',rc='0.05',cab='1',wet=0,tcell='10k',tskin='10k',extra='',q7short=False,stop=None,load=0,v0=None,ich=.0285,rs=1,u8='',indep=True):
    v0=(3.3 if vbat>3.4 else max(0,vbat-.1)) if v0 is None else v0
    return f"""
Vcab cab 0 {cab}
Scab outx vin cab 0 swc
Rcon out outx {rc}
{f'Rwet vin 0 {wet}' if wet else ''}
R4 vin 0 {R4}
R1 vin sns 330k
R2 sns 0 100k
Mq10 crow fault 0 0 nm
R37 vin crow 1k
Rf vin vfb 1.2
D2 vfb vp dhb
C1b vp 0 3.5u
Blm vp 0 i=v(vp)>1.5?0.0008:0
D3a vp vsys dbat
D3b vbat vsys dbat
Mq6 vsys vp vbat vsys pm
Mq9 batw 0 vbat vbat pm
Vcell vb0 cn {vbat}
R42 cn 0 {rs}
D10 0 cn dsk
R45 cn ic 10k
C44 ic 0 100n
R43 v33 wr 100k
R46 wr ir 8.2k
R44 ir 0 1.5k
C45 ir 0 100n
{comp('b5','ir','ic','heat','vp')}
Rcell vb0 batw 0.3
C4 vbat 0 5u
C5 vsys 0 1u
Bmcu vsys 0 i=v(vsys)>1.5?0.004:v(vsys)*1e-4
B33 v33i 0 v=v(vsys)<1.2?0:max(0,min(3.3,v(vsys)-0.1))
R33b v33i v33 2
C6 v33 0 10u
Mq7 vchg swg vp vp pm
{'Rq7 vp vchg 0.1' if q7short else ''}
R22b vp swg 100k
R47 armed armg 10k
R23 armg 0 100k
Mq8 swg armg 0 0 nm
{comp('b6','heat','bref','armg','vp') if indep else ''}
C3 vchg 0 1u
Bbq vchg vbat i=(v(vbat)<0.8?0.015:v(vbat)<2.5?0.005:{ich})*max(0,min(1,(v(vchg)-4.3)*5))*max(0,min(1,(v(vchg)-v(vbat)-0.03)*20))
Rbq vchg 0 50k
R29 vp vt 10k
R30a vt bref 2.4k
R30b bref 0 12k
C33 vt 0 100n
R31 vt trip 100k
C34 trip 0 10n
R38 v33 heat 100k
C38 heat 0 1n
R33a vp refc 100k
R34b refc refs 1k
R35b refs 0 5.6k
C40 refc 0 100n
R21b vp tc 100k
Rtc tc 0 {tcell}
C31 tc 0 10n
R32b vp ts 100k
Rts ts 0 {tskin}
C37 ts 0 10n
{comp('b1','tc','refc','heat','vp')}
{comp('b2','ts','refs','heat','vp')}
{comp('b3','bref','tc','heat','vp')}
{comp('b4','wd','wr','trip','vp')}
Varm a0 0 {arm}
Barm arm 0 v={'v(a0)' if stop is None else f'(time<1.5?v(a0):{stop})'}*(v(v33)>1.8?v(v33):0)
Rarm arm armx 400
C41 armx pu 1u
D41b pu wd dbat
D42b 0 pu dbat
C42b wd 0 1u
R39 wd 0 470k
R40 v33 fclr 100k
C43 fclr 0 100n
Vz z 0 0
{ff('l1','v33','armx','trip','v33','v33','armed' if not u8 else 'arq','arn')}
{ff('l2','z','z','fclr','heat','v33','fault' if not u8 else 'faq','fn' if not u8 else 'fnq')}
{U8F[u8]}
D8 trip fn dbat
{f'Rload vp 0 {load}' if load else ''}
{extra}
.ic v(armed)=0 v(trip)=0 v(vp)=0 v(vchg)=0 v(heat)={v0} v(fclr)={v0} v(l1s)=0 v(l1m)=0 v(l2s)=0 v(l2m)=0 v(vsys)={max(0,vbat-.1)} v(v33)={v0} v(vbat)={vbat if vbat>0 else 0} v(f1s)=0 v(f1m)=0
"""
def small(R):    # band reduced to its signature and a faulty resistor that appears at 1 s: enough for the limiter
    return f"R4 out 0 {R4}\nVov oc 0 pwl(0 0 1 0 1.0001 1)\nSov out ox oc 0 swc\nRov ox 0 {R}\nRd1 vp 0 1k\nRd2 v33 0 1k\nRd3 vchg 0 1k\nRd4 armed 0 1k\nRd5 trip 0 1k\nRd6 fault 0 1k\nRd7 wd 0 1k\nRd8 vbat 0 1k\nRd9 cn 0 1k\n"
O=['out','vp','v33','vchg','armed','trip','fault','wd','osc','q1','blk','v5','vbat','ws','reflo','cn']; ix={n:i+1 for i,n in enumerate(O)}; bad=0
pre=lambda t: '\n'.join(l if not l or l[0] in '.*' else l[0]+'_b'+l[1:] for l in t.split('\n'))     # own names for the parts of the band
def sim(h,b,t='2',step='50u',out=None):      # every run in its own process, with a time limit; when it does not settle, again with other step sizes
    import pickle, signal
    for st,op in ((step,''),('50u','.options reltol=0.01\n'),('20u','.options reltol=0.003 itl4=60\n'),('20u',''),('10u','.options reltol=0.02 itl4=200 gmin=1e-10\n'),('7u','.options reltol=0.02 itl4=200 gmin=1e-10\n'),('40u','.options reltol=0.001\n'),('15u','.options reltol=0.01 trtol=3\n'),('3u','.options reltol=0.02 itl4=200\n'),('33u','.options abstol=1e-7 vntol=1e-4\n'),('47u','.options cshunt=1e-12\n'),('21u','.options cshunt=1e-12 reltol=0.01\n'),('50u','.options cshunt=2e-11\n')):
        r,w=os.pipe(); pid=os.fork()
        if not pid:
            os.close(r); os.dup2(os.open(os.devnull,1),1); os.dup2(1,2); signal.alarm(90 if float(t)>2.2 else 40); f=os.fdopen(w,'wb'); f.write(pickle.dumps(run(h+pre(b)+MOD+op,t,out or O,st))); f.close(); os._exit(0)
        os.close(w); d=os.fdopen(r,'rb').read(); os.waitpid(pid,0)
        if d:
            q=pickle.loads(d)
            if q[-1][0]>float(t)*.99: return q
    raise SystemExit('no solution')
def at(r,n,t): return min(r,key=lambda x:abs(x[0]-t))[ix[n]]
def rng(r,n,a,b): q=[x[ix[n]] for x in r if a<=x[0]<=b]; return min(q),max(q)
def last(r,n,th): return max([x[0] for x in r if x[ix[n]]>th],default=0)
def say(ok,t):
    global bad; bad+=not ok; print(('ok    ' if ok else 'FAIL  ')+t,flush=True)
if __name__=='__main__':
    print('Head without processor + band. "dry" = nothing between the contacts.\n')
    for v,t in ((3.8,'cell 3.8 V'),(4.15,'cell 4.15 V'),(0,'cell empty, 0 V')):
        r=sim(head(),band(vbat=v),'2'); on=next((x[0] for x in r if x[0]>.05 and x[ix['q1']]>2),None); ar=next((x[0] for x in r if x[ix['armed']]>1.6),9)
        blip=sum(b[0]-c[0] for c,b in zip(r,r[1:]) if c[0]>.1 and c[ix['fault']]>.1)   # while the supply rises both inputs of the memory are low for a moment: output high, nothing stored
        w=[x for x in r if x[0]>.1 and x[ix['osc']]<.5 and x[ix['out']]<1]; d=[a[ix['ws']] for a,b in zip(w,w[1:]) if b[0]-a[0]>.01]
        say(on is not None and ar<1.9 and blip<1e-3 and (v>4 or v==0 and at(r,'armed',1.95)>2 or rng(r,'vchg',1.85,1.99)[1]>4.2),f'{t}, dry: 5 V on after {on or 9:.2f} s, processor arms, charger on after {ar:.2f} s, no false fault{"" if blip==0 else f" stored (output high for {blip*1e3:.1f} ms while the supply rises)"}; signature {min(d)*1e3:.0f} to {max(d)*1e3:.0f} mV, accepted {at(r,'reflo',1.9)*1e3:.0f} to {at(r,'reflo',1.9)*3350:.0f}' if d else t+' NO WINDOW')
        if v==3.8: say(rng(r,'vp',1.2,1.99)[0]>3.3 and rng(r,'armed',1.2,1.99)[0]>1.6,f'the 1 ms checks, 4 a second, do not disturb: VP lowest {rng(r,"vp",1.2,1.99)[0]:.2f} V, latch stays set')
    print()
    r=sim(head(),band(cab='0'),'1'); say(rng(r,'q1',0,1)[1]<.5,'no band: never 5 V, only the probe through 47 kOhm')
    for w in ('1meg','100k','30k','5k','3k','500','1'):      # 15k lies in the grey zone of limits.txt, part 1: either answer is right
        r=sim(head(),band(wet=w),'1'); on=rng(r,'q1',.1,1)[1]>2; say(on if w in('1meg','100k','30k') else not on if w in('5k','3k','500','1') else True,f'film or short of {w:>4s}Ohm across the contacts before the start: {"5 V on" if on else "never 5 V"}')
    for w in ('30k','5k','1k'):
        r=sim(head(),band(extra=f'Vw wc 0 pwl(0 0 1 0 1.0001 1)\nSw vin wx wc 0 swc\nRw wx 0 {w}'),'2'); t=last(r,'q1',2)-1; say((t>.9) if w=='30k' else t<.3,f'gets wet while charging, film {w}Ohm: '+('charging goes on' if t>.9 else f'5 V off after {t*1e3:.0f} ms, stays off'))
    print()
    r=sim(head(),band(arm='0'),'1.5'); say(rng(r,'vchg',0,1.5)[1]<.5,'band processor never starts: charger stays off')
    r=sim(head(),band(arm='pwl(0 0 .6 0 .6001 1)'),'1.5'); say(rng(r,'vchg',0,1.5)[1]<.5,'band processor hangs with its pin high from the start: charger stays off')
    for a,t in (('0','low'),('1','high')):
        r=sim(head(),band(stop=a),'6'); q=last(r,'armed',1.6)-1.5; say(0<q<4,f'band processor hangs while charging, pin stays {t}: charger off after {q:.1f} s')
    for d,t in (('pwl(0 0 1 0 1.0001 1)','stuck low'),):
        r=sim(head(oscdead=d),band(),'2'); q=last(r,'q1',2)-1; say(q<.01,f'head clock {t}: 5 V off after {q*1e3:.1f} ms')
    h=head().replace('R35 cap capd 510','R35 cap capd 510\nVst st 0 pwl(0 0 1 0 1.0001 1)\nSst osc vl st 0 oc'); r=sim(h,band(),'3'); q=next((x[0] for x in r if x[0]>1.1 and x[ix['out']]<1),9)-1; say(q<3,f'head clock stuck high: 5 V off after {q:.2f} s (its store runs empty)')
    print()
    for R in ('120','60','33','15','1'):
        r=sim(head(),small(R),'1.4'); q=last(r,'q1',2)-1; m=max(x[ix['out']]/float(R) for x in r if x[0]>1.002); lk=at(r,'blk',1.39)>2; say(0<q<.3 and m<.2,f'fault of {R:>3s} Ohm behind the contacts ({5e3/float(R):.0f} mA without limit): at most {m*1e3:.0f} mA after 2 ms, 5 V off after {q*1e3:.0f} ms, stays off'+(', LOCKED until the cable is pulled' if lk else ''))
    r=sim(head(pmshort=True),small('10'),'1.5'); i=at(r,'out',1.4)/10; say(i<.2,f'same with a dead head switch Q1 (always on): the limiter U1 alone holds {i*1e3:.0f} mA')
    r=sim(head(tpin='pwl(0 0 1 0)' if 0 else '3k'),band(),'1'); say(rng(r,'q1',.12,1)[1]<.5 and at(r,'blk',.9)>2,'contact pins above 57 C: never 5 V, locked')
    print()
    hot='Vh ho 0 pwl(0 0 1.2 0 1.2001 1 1.21 1 1.2101 0)\nSh {n} 0 ho 0 swc'
    for n,t in (('tc','cell bead too hot or shorted'),('ts','skin side too hot'),('heat','board switch U7 trips')):
        r=sim(head(),band(extra=hot.format(n=n)),'2.5'); q=last(r,'armed',1.6)-1.2; p=last(r,'q1',2)-1.2; say(q<.002 and at(r,'fault',2.4)>2 and p<.3 and at(r,'armed',2.4)<.3,f'{t} for only 10 ms: charger off after {max(q,0)*1e6:.0f} us, fault LOCKED although the processor keeps asking, head off after {max(p,0)*1e3:.0f} ms and stays off')
    r=sim(head(),band(q7short=True,extra=hot.format(n='tc')),'2.5'); p=last(r,'q1',2)-1.2; say(p<.3 and at(r,'vchg',2.4)<1,f'the same with a dead charger switch Q7 (always on): the head still cuts the power after {max(p,0)*1e3:.0f} ms')
    r=sim(head(),band(tcell='1e9'),'2'); say(rng(r,'vchg',0,2)[1]<.5 and at(r,'fault',1.9)>2,'cell bead missing or torn off: never charges, locked')
    r=sim(head(),band(extra='Vcb cb 0 pwl(0 1 1.2 1 1.2001 0)\nScb tc tcq cb 0 swc\nRcb tcq 0 10k\n'.replace('Rcb','Rcb'),tcell='1e9'),'2'); say(at(r,'vchg',1.1)>4 and at(r,'vchg',1.9)<1,'cell bead breaks while charging: off, locked')
    r=sim(head(),band(extra='Vfc fc 0 pwl(0 0 1.2 0 1.2001 1 1.21 1 1.2101 0 1.6 0 1.6001 2 1.61 2 1.6101 0)\nBfh hz 0 v=(v(fc)>0.5&&v(fc)<1.5)?1:0\nSfh heat 0 hz 0 swc\nBfc fz 0 v=v(fc)>1.5?1:0\nSfc fclr 0 fz 0 swc'),'3.2'); say(at(r,'fault',1.55)>2 and at(r,'fault',3.1)<.3 and at(r,'armed',3.1)>2,'fault released by the processor on purpose: charging starts again')
    print()
    ok=sim(head(),band(),'2'); i=rng(ok,'cn',1.3,2)[1]*1e3; say(20<i<37 and at(ok,'fault',1.95)<.1,f'normal charge: {i:.0f} mA into the cell, measured across R42, no false trip')
    def cut(r,t0,name):
        x=[(q[0],q[ix['cn']]*1e3) for q in r if q[0]>t0]; m=max(v for _,v in x); e=max([t for t,v in x if v>38],default=t0)-t0; say(e<.02 and at(r,'fault',2.4)>2 and at(r,'q1',2.4)<.5,f'{name}: up to {m:.0f} mA for {e*1e3:.1f} ms, then the cell gets {rng(r,"cn",t0+.05,2.5)[1]*1e3:.0f} mA, fault LOCKED, head off')
    su='Vsu su 0 pwl(0 0 1.2 0 1.2001 1)\nSsu {a} {b} su 0 swc'
    for l in (.126,.164): cut(sim(head(lim=l),band(vbat=3.3,extra=su.format(a='vchg',b='vbat')),'2.5'),1.2,f'charger U2 shorted from input to output, limiter of the head at {l*1e3:.0f} mA')
    cut(sim(head(lim=1.5),band(vbat=3.3,extra=su.format(a='vchg',b='vbat')),'2.5'),1.2,'the same and the limiter in the head shorted as well (two faults)')
    cut(sim(head(),band(vbat=3.3,q7short=True,extra=su.format(a='vchg',b='vbat')),'2.5'),1.2,'the same with switch Q7 shorted as well (two faults): the head cuts')
    cut(sim(head(),band(vbat=3.3,extra='Vsu su 0 pwl(0 0 1.2 0 1.2001 1)\nBsu vchg vbat i=v(su)*0.066*max(0,min(1,(v(vchg)-v(vbat)-0.03)*20))'),'2.5'),1.2,'current setting R25 wrong, charger gives 100 mA')
    cut2=sim(head(lim=.164),band(vbat=3.3,extra=su.format(a='vsys',b='vbat')),'2.5'); x=[(q[0],q[ix['cn']]*1e3) for q in cut2 if q[0]>1.2]; m=max(v for t,v in x if t>1.2002); e=max([t for t,v in x if v>38],default=1.2)-1.2; say(e<.35 and at(cut2,'fault',2.4)>2 and at(cut2,'q1',2.4)<.5,f'change-over D3 or Q6 shorted (a way round charger and Q7): up to {m:.0f} mA for {e*1e3:.0f} ms, then {rng(cut2,"cn",1.6,2.5)[1]*1e3:.0f} mA, fault LOCKED, head off')
    r=sim(head(),band(rs='1meg'),'2'); say(rng(r,'cn',1.7,2)[1]*1e3<1e9 and at(r,'fault',1.9)>2 and rng(r,'vchg',1.9,2)[1]<1,'R42 broken: never charges, locked')
    print()
    long='Vh ho 0 pwl(0 0 1.2 0 1.2001 1 1.7 1 1.7001 0)\nSh {n} 0 ho 0 swc'
    for u,t in (('dead','U8 dead as a whole, outputs stuck at "charge" and "no fault"'),('on','only the latch in U8 stuck at "charge"'),('mem','only the memory in U8 stuck at "no fault"')):
        for n,w in (('tc','cell sensor'),('ts','skin side'),('heat','board switch or current trip')):
            r=sim(head(),band(u8=u,extra=long.format(n=n)),'2'); a0=rng(r,'vchg',1.1,1.19)[0]; m=rng(r,'cn',1.21,1.69)[1]*1e3; say(a0>3.5 and m<2,f'{t}, trip by the {w}: cell current {rng(r,"cn",1.1,1.19)[1]*1e3:.0f} mA before, {max(m,0):.0f} mA from 10 ms after the trip on')
    r=sim(head(),band(u8='dead',indep=False,extra=long.format(n='tc')),'2'); say(rng(r,'cn',1.21,1.69)[1]>.02,f'for comparison, prototype 3 as it was, U8 dead, cell sensor trips: the cell still gets {rng(r,"cn",1.21,1.69)[1]*1e3:.0f} mA')
    r=sim(head(lim=.164),band(vbat=3.3,u8='dead',extra=su.format(a='vchg',b='vbat')),'1.26'); q=[(x[0],x[ix['cn']]*1e3) for x in r if x[0]>1.21]; av=sum((b[0]-a[0])*(a[1]+b[1])/2 for a,b in zip(q,q[1:]))/(q[-1][0]-q[0][0]); say(av<60,f'two faults, U8 dead and charger U2 shorted: the trip works again and again, {av:.0f} mA on average, {max(v for _,v in q):.0f} mA at most')
    avg=lambda r,a,b:(lambda q:sum((y[0]-x[0])*(x[1]+y[1])/2 for x,y in zip(q,q[1:]))/(q[-1][0]-q[0][0])*1e3)([(x[0],x[ix['cn']]) for x in r if a<x[0]<b])
    for ind,t in ((False,'for comparison, prototype 3 as it was'),(True,'now')):
        r=sim(head(),band(indep=ind,extra=long.format(n='tc')+'\nRfs fclr 0 1'),'2'); m=avg(r,1.21,1.69); say(m<2 or not ind,f'release line of the fault memory stuck low (C43 shorted or a stuck processor pin), cell sensor trips, {t}: {max(m,0):.0f} mA on average'+('' if ind else ', the head cuts and tries again without end'))
    for u,t in (('off','U8 without supply, outputs float'),('low','latch output stuck low'),('crow','memory stuck at "fault"')):
        r=sim(head(),band(u8=u),'2'); say(rng(r,'vchg',.3,2)[1]<.6,f'{t}: never charges')
    print()
    r=sim(head(),band(cab='pwl(0 1 1.2 1 1.2001 0)'),'2'); say(last(r,'armed',1.6)-1.2<.06,f'head pulled off: charger latch off after {(last(r,"armed",1.6)-1.2)*1e3:.1f} ms; false fault afterwards: {"yes, the processor must release it" if at(r,"fault",1.9)>2 else "no"}')
    say(rng(r,'out',1.3,2)[1]>4.5 and rng(r,'q1',1.5,2)[1]<.5,'open pins of the head after that: no 5 V, probe only')
    r=sim(head(),band(vbat=-3.7,v0=0),'2'); say(rng(r,'vbat',1,2)[0]>-.3 and rng(r,'armed',0,2)[1]<9,f'cell wires swapped, head on: supply of the band {rng(r,"vbat",1,2)[0]:.2f} to {rng(r,"vbat",1,2)[1]:.2f} V, no reverse voltage')
    r=sim(head(usb='0'),band(vbat=-3.7,v0=0),'0.5'); say(abs(at(r,'vbat',.45))<.1,f'cell wires swapped, no head: {at(r,"vbat",.45)*1e3:.0f} mV reach the band')
    r=sim(head(usb='pwl(0 0 .02 0 .0201 5 1 5 1.001 9)'),band(),'1.5'); say(rng(r,'out',1.02,1.5)[1]<.5 or rng(r,'v5',1.05,1.5)[1]<1,f'USB source jumps to 9 V: limiter shuts, contacts at {rng(r,"out",1.1,1.5)[1]:.1f} V')
    print('\ncomplete protection: '+('pass' if not bad else f'{bad} FAILED')); sys.exit(bad>0)
