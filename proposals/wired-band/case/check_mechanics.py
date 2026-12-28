"""measures the closed pod and the pod on its head from the CAD solids, the exported board model and the board file. All mm. CALCULATED, nothing printed or worn.
/opt/lt/cq/bin/python3.12 check_mechanics.py board.step parts.json > mechanics.txt   (parts.json: src/part_positions.py with KiCad's python)"""
import sys, os, json, math; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); sys.dont_write_bytecode=True
import wired_case as W, cadquery as cq; from wired_case import *
P=W.solids(); Q=W.headparts(); PP=json.load(open(sys.argv[2])); bad=0
comp=lambda s: s.vals()[0] if len(s.vals())==1 else cq.Compound.makeCompound(s.vals())
def say(ok,t):
    global bad; bad+=not ok; print(('ok    ' if ok else 'FAIL  ')+t)
c=cq.Compound.makeCompound(cq.importers.importStep(sys.argv[1]).vals()).translate(cq.Vector(-100-PW/2,100+PH/2,0)).rotate(cq.Vector(0,0,0),cq.Vector(1,0,0),180).translate(cq.Vector(0,0,Z_B)); S=c.Solids(); B=max(S,key=lambda s:s.BoundingBox().xlen); parts=[s for s in S if s is not B]
gap=lambda a,b: a.distance(b)
print('1  INSIDE THE POD')
sh,pl=comp(P['pod shell']),comp(P['skin plate']); front=[s for s in parts if s.BoundingBox().zmin<C.Z_BOARD-.05]; back=[s for s in parts if s.BoundingBox().zmax>Z_B+.05 and s not in front]
bb=B.BoundingBox(); say(True,f'board edge to the wall: {(IW-bb.xlen)/2:.2f} each side in length, {(IH-bb.ylen)/2:.2f} in width. The shop cuts boards to about 0.2, a resin print shrinks by 0.1 to 0.2: file one edge if it is tight')
fc=cq.Compound.makeCompound(front); say(gap(fc,pl)>.1,f'parts to the skin plate with its light walls: {gap(fc,pl):.2f}; tallest part ends {C.Z_BOARD-fc.BoundingBox().zmin:.2f} below the board, the plate begins {C.Z_BOARD-C.T_PLATE:.2f} below')
say(gap(fc,sh)>.1,f'parts to the shell: {gap(fc,sh):.2f}')
ce=comp(P['cell 402020 with protection board, largest 23.0 x 20.5 x 4.3']); say(gap(ce,B)>.14,f'cell to the board: {gap(ce,B):.2f} (one layer of tape 0.05 to 0.1)')
say(True,f'largest cell to the lid: {Z_TOP-C.T_TOP-ce.BoundingBox().zmax:.2f}, of this 0.6 for the film sensors, 0.4 for swelling, 0.2 foam')
say(gap(ce,sh)>.2,f'cell to the walls: {gap(ce,sh):.2f}; to the motor {gap(ce,comp(P["motor 8 x 3"])):.2f}; to the contacts {min(gap(ce,comp(P[k])) for k in("contact +","contact -")):.2f}')
if back: bc=cq.Compound.makeCompound(back); say(gap(bc,ce)>.2,f'memory chip on the cell side: {gap(bc,ce):.2f} to the cell, {gap(bc,comp(P["motor 8 x 3"])):.2f} to the motor')
print('\n2  LIGHT, SKIN, MOTION'); zs={p[0]:p for p in PP}; d=2.0; win={'PD1':(20.25+d,11,4.,5.),'PD2':(28.75+d,11,4.,5.),'LED1':(24.5+d,10.75,2.3,8.6),'LED2':(24.5+d,10.75,2.3,8.6),'LED3':(24.5+d,10.75,2.3,8.6),'LED4':(24.5+d,10.75,2.3,8.6),'LED5':(24.5+d,10.75,2.3,8.6)}
for r,(x,y,a,b) in win.items(): q=zs[r]; hx,hy=(q[4]-q[2])/2,(q[5]-q[3])/2; cx,cy=(q[2]+q[4])/2,(q[3]+q[5])/2; act=(1.33,1.33) if r[0]=='P' else (min(hx,.5),min(hy,.4)); say(abs(cx-x)+act[0]<=a/2+.02 and abs(cy-y)+act[1]<=b/2+.02,f'{r}: middle {cx-x:+.2f}, {cy-y:+.2f} from the middle of its window ({a} x {b}); its active face lies inside')
f=next(q for q in PP if q[0]=='TH3'); g2=next(q for q in PP if q[0]=='D7'); say(12.45<=f[6]<=15.75 and 2.1<=f[7]<=4.6 and 12.45<=g2[6]<=15.75 and 2.1<=g2[7]<=4.6,'skin thermistor TH3 and diode D7 sit over the heat bridge of the plate')
say(all(12.4<=zs[r][6]<=18.4 for r in('LED6','LED7')),'side lights LED6 and LED7 sit behind their slot')
u=zs['U5']; print(f'      motion sensor U5 at x {u[6]:.1f}, y {u[7]:.1f}, turned {u[8]:.0f} degrees, parts side towards the skin: its Z axis points INTO the arm. The program uses the length of the vector and its changes, so no axis is mixed up')
print(f'      skin plate: {OW:.1f} x {OH:.1f}, flat, edges {0.5}; an arm of 55 mm width bends away {(OW/2)**2/2/27.5:.1f} at the ends and touches in the middle, where the light is')
print('\n3  ANTENNA'); ax=px(6.40); K={**{k:comp(P[k]) for k in ('magnet N','magnet S','contact +','contact -','motor 8 x 3','cell 402020 with protection board, largest 23.0 x 20.5 x 4.3')}}
for n,b in K.items(): x=b.BoundingBox().xmin-ax; say(x>=-.01 if 'motor' in n else x>5,f'{n.split(",")[0]}: {x:.1f} from the antenna copper')
print('      motor and antenna stand edge to edge: this costs range, how much shows test D5')
print('\n4  STRAP BARS'); L=OW+2*C.LUG
for name,F in (('strap pulled with 50 N (test C5)',50),('worn snugly, 5 N',5)):
    sec=sh.intersect(cq.Solid.makeBox(C.LUG,.02,30,cq.Vector(OW/2+C.SLOT+.1,-.01,-1))); v=sec.Volume()/.02; bx=sec.BoundingBox(); w,hh=bx.xlen,bx.zlen; Wb=hh*w*w/6; s=C.SW; M1=F*s/12; print(f'      {name}: bar {w:.2f} x {hh:.2f}, section {v:.1f} mm2, bending {M1/Wb:.0f} MPa along the strap (both ends fixed). Tough resin breaks at about 40 to 60 MPa (A)') if F==50 else None
say(M1*10/Wb<30,'factor of two or more against breaking at 50 N, before any aging')
print(f'      slot {C.SLOT} x {C.SW}: takes one layer of nylon up to 1.5 thick, 20 wide'); rel=getattr(W,'RELIEF',0); say(rel>=1.2,f'room for the strap layer under the bar: {rel} mm' if rel else 'no room for the strap layer under the bar: a strap sewn round the bar would lift the plate off a flat arm by its thickness')
print('\n5  HEAD ON THE POD'); hb={r:p for r,*p in json.load(open(sys.argv[2].replace('.json','_head.json')))}
for j,k,xc,n in (('J2','pin +',CX[0],'contact +'),('J3','pin -',CX[1],'contact -')):
    x=XC+h.board[0]/2-hb[j][5]; say(abs(x-xc)<.01,f'{j} on the head board file lies at x {x:+.2f}, {n} of the pod at {xc:+.2f}: same axis, same polarity')
say(abs(gap(comp(Q['head bottom']),sh)-0)<.35,f'head to pod when closed: {gap(comp(Q["head bottom"]),sh):.2f}'); say(.2<=W.push<=g.stroke-.25,f'pins pushed in by {W.push:.2f} of {g.stroke}; with 0.25 of printing error still {W.push-.25:.2f} to {W.push+.25:.2f}')
say(gap(comp(Q['head bottom']),comp(P['skin plate']))<.3,f'pod rests on the base: {gap(comp(Q["head bottom"]),comp(P["skin plate"])):.2f} below the skin plate, nose has {g.pock_h-g.nose_h:.1f} play in height')
dd,t=W.on_wrist(); say(dd>5,f'flat arm, every tilt up to 20 degrees: the base must sink at least {dd:.1f} into the arm')
# search again, harder: soft arm, band lifted, head pushed in as little as the pins allow, all tilts and turns
best=9
for tilt in range(-30,31,2):
    for roll in range(-12,13,4):
        for lift in (0,1,2,3):
            a,b=math.radians(tilt),math.radians(roll); R=[(x,y,z) for x in(-h.l/2,h.l/2) for y,z in((-OH/2,-h.base),(-OH/2,-h.tray),(Y0+h.t,-h.base))]; dz=max(-(ZC+(y-YF)*math.sin(a)+(z-ZC)*math.cos(a)*math.cos(b)+x*math.sin(b)) for x,y,z in R)-lift; best=min(best,dz)
            if lift==3 and tilt==0 and roll==0: print(f'      strap so loose that the pod lifts 3 mm: still {dz:.1f} into the arm')
print(f'      worst found with 3 mm of lift, 30 degrees of tilt and 12 of turn: {best:.1f}'); say(best>2,'no pose found in which the pins touch while the pod lies on an arm, or up to 3 mm above it')
k=comp(W.cover()); say(gap(k,comp(P['contact +']))>.05,f'cover: {gap(k,comp(P["contact +"])):.2f} above the contacts, nothing metal reachable')
if hasattr(W,'logo'): lo=comp(W.logo()); z=lo.BoundingBox(); print('\n6  SYMBOL ON THE LID'); say(z.zmin>=Z_TOP-.11 and z.zmax<=Z_TOP+.31,f'raised {z.zmax-Z_TOP:.2f} on the outside, {z.xlen:.1f} x {z.ylen:.1f}; the lid keeps its full {C.T_TOP} mm, nothing changes inside')
print('\nmechanics on paper: '+('pass' if not bad else f'{bad} FAILED')); sys.exit(bad>0)
