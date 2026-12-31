"""loorp case: pod with two charging contacts, charging head, contact cover. All mm. z = 0 is the skin, x runs along the strap, +y is the side with the contacts.
Run with a Python that has CadQuery: case.py [board.step]. Writes step/ and stl/ and looks for collisions, with the real board when its STEP file is given (hardware/src/case_board.sh)"""
import os, sys, math, itertools, json
HERE=os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode=True
import cadquery as cq
class C:                                      # the pod
    PW,PH=42.0,22.0; GAP=.25; WALL=1.3; LUG=4.4; SLOT=2.1; SW=20.8; RAB=.65; T_PLATE=1.0; T_TOP=.9        # board; gap round it; wall; strap bars, slot and width; rim and thickness of the skin plate; lid
    Z_BOARD=2.9; T_BOARD=1.0                  # 1.0 mm board: the shop's economic assembly line refuses 4 layers at 0.8
    T_CELL=5.5                                # room for the cell: cell 4.3 at most, film sensor 0.6, swelling 0.4, foam 0.2 when squeezed
C.IW=C.PW+2*C.GAP; C.IH=C.PH+2*C.GAP; C.OW=C.IW+2*C.WALL; C.OH=C.IH+2*C.WALL; C.Z_CELL=C.Z_BOARD+C.T_BOARD+.15; C.Z_TOP=C.Z_CELL+C.T_CELL+C.T_TOP
def rr(w,h,r,z0,z1): return cq.Workplane('XY',origin=(0,0,z0)).rect(w,h).extrude(z1-z0).edges('|Z').fillet(r)
def box(x0,x1,y0,y1,z0,z1): return cq.Workplane('XY',origin=((x0+x1)/2,(y0+y1)/2,z0)).box(x1-x0,y1-y0,z1-z0,centered=(True,True,False))
PW,PH,IW,IH,OW,OH,Z_TOP=C.PW,C.PH,C.IW,C.IH,C.OW,C.OH,C.Z_TOP; px=lambda x:x-PW/2; py=lambda y:y-PH/2; Z_B=C.Z_BOARD+C.T_BOARD
# ---- the interface: one set of numbers for band, head and drawings
D=dict(xc=0.0, zc=4.6,                       # middle of the interface on the pod (x = board 21.0)
 pitch=4.4, mag=6.9, mag_d=4.0, mag_h=2.0, skin=.35,   # contacts +-2.2, magnets +-6.9, closed plastic in front of the magnets
 boss_l=20.4, boss_h=5.8, boss_t=1.3,         # raised field on the side wall
 pock_l=9.4, pock_h=4.4, pock_d=1.4,          # pocket that takes the nose
 dome_d=2.4, dome_h=1.1, fl_d=3.2, fl_t=.4, floor=.5, drain=1.6,  # contact: dome in the pocket, flange behind the floor
 nose_l=9.0, nose_h=4.0, nose_t=1.3, well_d=3.0, tip=.5, play=.1, # head: nose, wells, tip lies 0.5 below the nose, 0.1 play
 pin_d=2.0, pin_l=6.5, tip_d=1.2, stroke=1.0)
g=type('G',(),D); YF=OH/2+g.boss_t; ZC=g.zc; XC=g.xc
CX=(XC-g.pitch/2,XC+g.pitch/2); MX=(XC-g.mag,XC+g.mag)
cyl=lambda x,z,d,y0,y1: cq.Workplane('XZ',origin=(x,y1,z)).circle(d/2).extrude(y1-y0)
def field(l,h,y0,y1,r): return cq.Workplane('XZ',origin=(XC,y1,ZC)).rect(l,h).extrude(y1-y0).edges('|Y').fillet(r)
def contact(x): # turned part, soldered wire at the back
    y=YF-g.pock_d; s=cyl(x,ZC,g.dome_d,y-g.floor-.01,y+g.dome_h).faces('>Y').edges().fillet(.35); return s.union(cyl(x,ZC,g.fl_d,y-g.floor-g.fl_t,y-g.floor))
def magnet(x,y0=None): y=YF-g.skin if y0 is None else y0; return cyl(x,ZC,g.mag_d,y-g.mag_h,y)
RELIEF=1.3      # the strap is sewn round the bars: its lower layer lies in this recess, not between plate and skin
LOGO=.3         # the symbol stands out of the lid by this much. Nothing is cut away, the lid keeps its 0.9 mm
def logo(height=9.0):
    """the L symbol in its version for small sizes (slit 0.7 mm), upright along the strap, in the middle of the lid. Outlines from branding/logo/make_logo.py"""
    sys.path.insert(0,os.path.join(HERE,'../branding/logo')); import make_logo as M; k=height/M.H; s=None
    for q in M.points(6.5):
        w=cq.Workplane('XY',origin=(0,0,Z_TOP-.1)).polyline([((M.H/2-y)*k,(M.F/2-x)*k) for x,y in q]).close().extrude(LOGO+.1); s=w if s is None else s.union(w)
    return s
def corner(p,u,v,r,sx,width):
    """what must go so that a sharp edge at p (x, z) between the directions u and v gets the radius r"""
    n=lambda a: (a[0]/math.hypot(*a),a[1]/math.hypot(*a)); u,v=n(u),n(v); t=math.acos(u[0]*v[0]+u[1]*v[1])/2; b=n((u[0]+v[0],u[1]+v[1])); m=(p[0]+b[0]*r/math.sin(t),p[1]+b[1]*r/math.sin(t)); a=r/math.tan(t); o=(p[0]-b[0]*.05,p[1]-b[1]*.05)
    q=[o,(p[0]+u[0]*a,p[1]+u[1]*a),m,(p[0]+v[0]*a,p[1]+v[1]*a)]; f=lambda: cq.Workplane('XZ',origin=(0,width/2,0))
    return f().polyline([(sx*x,z) for x,z in q]).close().extrude(width).cut(f().center(sx*m[0],m[1]).circle(r).extrude(width))
def shell():
    L=OW+2*C.LUG; SLOT,SW=C.SLOT,C.SW
    s=rr(L,OH,6.2,0,Z_TOP).faces('>Z').edges().fillet(2.2).faces('<Z').edges().fillet(.7)
    for sx in (1,-1): s=s.cut(cq.Workplane('XZ',origin=(0,OH/2+1,0)).polyline([(sx*(OW/2+.2),Z_TOP+.01),(sx*(L/2+.1),Z_TOP+.01),(sx*(L/2+.1),Z_TOP-3.9)]).close().extrude(OH+2))
    s=s.union(field(g.boss_l,g.boss_h,OH/2-1.0,YF,1.4).faces('>Y').edges().chamfer(.3))
    s=s.cut(rr(IW,IH,3.75,-.1,Z_TOP-C.T_TOP)).cut(rr(IW+2*C.RAB,IH+2*C.RAB,4.3,-.1,C.T_PLATE+.05))
    for sx in (1,-1): x=sx*(OW/2+SLOT/2+.05); s=s.cut(box(x-SLOT/2,x+SLOT/2,-SW/2,SW/2,-1,Z_TOP+1))
    for sx in (1,-1):                                # recess for the strap under each bar, bar edges rounded so that they do not cut the nylon
        a,b=sorted((sx*(OW/2+.05),sx*(L/2+1))); s=s.cut(box(a,b,-SW/2,SW/2,-1,RELIEF))
        i=OW/2+.05+SLOT; k=3.9/(L/2+.1-OW/2-.2); top=Z_TOP-k*(i-OW/2-.2); end=Z_TOP-k*(L/2-OW/2-.2)
        for p,u,v,r in (((i,RELIEF),(0,1),(1,0),.6),((L/2,RELIEF),(0,1),(-1,0),.6),((i,top),(0,-1),(1,-k),.7),((L/2,end),(0,-1),(-1,k),.8),((OW/2+.05,Z_TOP),(0,-1),(-1,0),.4)): s=s.cut(corner(p,u,v,r,sx,SW))
    for a,b in itertools.product((1,-1),(1,-1)):   # four corners carry the board
        s=s.union(cq.Workplane('XY',origin=(a*(IW/2-1.1),b*(IH/2-1.1),Z_B)).box(3.4,3.4,Z_TOP-C.T_TOP-Z_B+.2,centered=(True,True,False)).cut(box(px(14.6),px(40.6),-10.45,10.45,Z_B,Z_TOP)).intersect(rr(IW+.4,IH+.4,3.9,0,Z_TOP)))
    s=s.cut(box(px(12.4),px(18.4),-OH/2-1,-IH/2+.2,1.75,2.95))                       # side lights, as today
    yp=YF-g.pock_d; s=s.cut(field(g.pock_l,g.pock_h,yp,YF+1,1.6))                      # pocket
    for x in CX: s=s.cut(cyl(x,ZC,g.dome_d+.1,yp-g.floor-.1,yp+.1)).cut(cyl(x,ZC,g.fl_d+.2,IH/2-.2,yp-g.floor)).cut(box(x-g.drain/2,x+g.drain/2,yp,YF+1,ZC-g.boss_h/2-.1,ZC))   # contact seat and drain
    for x in MX: s=s.cut(cyl(x,ZC,g.mag_d+.1,IH/2-.2,YF-g.skin))                         # magnets go in from inside, the front stays closed
    return s
def plate():
    d=2.0                                    # the light front end sits 2 mm further from the antenna
    p=rr(IW+2*C.RAB-.3,IH+2*C.RAB-.3,4.15,0,C.T_PLATE).faces('<Z').edges().fillet(.5); T=C.T_PLATE; ZB=C.Z_BOARD; top=ZB-.08; win=[(20.25+d,11,4.0,5.0),(28.75+d,11,4.0,5.0),(24.5+d,10.75,2.3,8.6)]
    w=box(px(17.95+d),px(31.0+d),py(7.65),py(14.35),T-.1,ZB-1.45).cut(box(px(18.35+d),px(30.5+d),py(8.15),py(13.85),0,5))
    for x in (24.42,28.06): w=w.union(box(px(x),px(x+.52),py(6.95),py(15.0),T-.1,top))      # light walls: 0.14 mm to the lamps, 0.17 to the sensors
    w=w.union(box(px(22.35+d),px(26.65+d),py(6.95),py(7.2),T-.1,top-.95)).union(box(px(22.35+d),px(26.65+d),py(14.95),py(15.2),T-.1,top-.95)); p=p.union(w)
    for x,y,a,b in win: p=p.cut(cq.Workplane('XY',origin=(px(x),py(y),-.1)).rect(a,b).extrude(T+.2 if a>3 else ZB).edges('|Z').fillet(.6))
    for x,y in ((2.6,2.6),(2.6,19.4)): p=p.union(cq.Workplane('XY',origin=(px(x),py(y),T-.1)).circle(1.1).extrude(ZB-T+.05))
    p=p.cut(box(px(25.5),px(32.1),py(15.9),py(21.3),T-.25,T+.2))                          # U6 is the tallest part: a shallow pocket gives it 0.4 mm instead of 0.15
    return p.union(box(px(12.45),px(15.75),py(2.1),py(4.6),T-.1,ZB-1.25))                # heat bridge under TH3 and D7, 0.15 mm for thermal paste
# ---- charging head: lies on the table like the band. Board flat, pins lie on it, USB-C at the back
H=dict(l=29.4,h=9.1,t=25.8,base=6.2,tray=.1,wall=1.5,front=2.9,board=(26.0,21.0),t_board=1.0,z_board=2.6); h=type('H',(),H); Y0=YF+g.play; ZHB=h.z_board+h.t_board
def head():
    s=cq.Workplane('XY',origin=(XC,Y0+h.t/2,0)).box(h.l,h.t,h.h,centered=(True,True,False)).edges('|Z').fillet(2.5).edges('>Z or <Z').fillet(.6)
    # the base goes on under the whole pod. The pins can only touch when 6 mm of hard plastic lie where the wrist would be: no charging while worn, without any electronics
    b=box(XC-h.l/2,XC+h.l/2,-OH/2,Y0+h.t,-h.base,-h.tray).union(box(XC-h.l/2,XC+h.l/2,Y0,Y0+h.t,-1,2.6)).edges('|Z').fillet(2.5).faces('<Z').edges().fillet(.6); s=s.union(b)
    n=field(g.nose_l,g.nose_h,Y0-g.nose_t,Y0+.5,1.4); s=s.union(n)
    s=s.cut(box(XC-h.board[0]/2-.2,XC+h.board[0]/2+.2,Y0+h.front,Y0+h.t-h.wall,h.z_board,h.h-1.2))
    for x in CX: s=s.cut(cyl(x,ZC,g.well_d,Y0-g.nose_t-.1,Y0+.3)).cut(cyl(x,ZC,g.pin_d+.1,Y0,Y0+h.front+.1))
    for x in MX: s=s.cut(cyl(x,ZC,g.mag_d+.1,Y0+g.skin,Y0+h.front+.1))
    return s.cut(cq.Workplane('XZ',origin=(XC,Y0+h.t+1,ZHB+1.63)).rect(9.4,3.7).extrude(h.wall+2).edges('|Y').fillet(1.6))
COV=1.7
def cover():
    """closes the contacts while the band is worn: a plug held by the band's own magnets. Print in TPU. Two magnets 4 x 1 mm go in from outside, glued"""
    s=field(g.boss_l,g.boss_h,YF,YF+COV,1.4).faces('>Y').edges().fillet(.7).union(field(g.nose_l+.2,g.nose_h+.2,YF-1.3,YF+.2,1.5))
    for x in CX: s=s.cut(cyl(x,ZC,g.well_d,YF-1.4,YF-.1))      # room for the contacts: nothing presses on them
    for x in MX: s=s.cut(cyl(x,ZC,g.mag_d+.05,YF+.4,YF+COV+.1))
    return s
def split(): s=head(); z=5.6; return s.intersect(box(-60,60,-60,90,-15,z)), s.intersect(box(-60,60,-60,90,z,30))
def pin(x,push=0.):    # tip at rest 0.5 behind the nose face
    y=Y0-g.nose_t+g.tip+push; back=Y0-g.nose_t+g.tip+g.pin_l; return cyl(x,ZC,g.tip_d,y,y+2).union(cyl(x,ZC,g.pin_d,Y0+.35,back))
push=(YF-g.pock_d+g.dome_h)-(Y0-g.nose_t+g.tip)   # how far the contact pushes the pin back
def solids(): return {'pod shell':shell().union(logo()),'skin plate':plate(),'contact +':contact(CX[0]),'contact -':contact(CX[1]),'magnet N':magnet(MX[0]),'magnet S':magnet(MX[1]),
  'cell 402020 with protection board, largest 23.0 x 20.5 x 4.3':box(px(15.3),px(38.3),-10.25,10.25,C.Z_CELL,C.Z_CELL+4.3),'room for the cell wires, 3.7 mm':box(px(38.3),px(42.0),-8.3,8.3,C.Z_CELL,C.Z_CELL+4.3),
  'film sensor 1 (J7)':box(px(24.0),px(33.0),-2.3,2.3,C.Z_CELL+4.3,C.Z_CELL+4.9),'film sensor 2 (J9)':box(px(15.8),px(22.8),4.0,8.6,C.Z_CELL+4.3,C.Z_CELL+4.9),'motor 8 x 3':cq.Workplane('XY',origin=(px(10.6),py(13.5),C.Z_CELL)).circle(4.0).extrude(3.0)}
def on_wrist():
    """how deep would the head have to press into the arm to reach the contacts of a worn band? The arm is taken as flat, just under the pod, along y. Every tilt the nose allows in its pocket, and more"""
    P=[(-OH/2,-h.base),(-OH/2,-h.tray),(Y0,-h.tray),(Y0+h.t,-h.base),(Y0+h.t,h.h)]; o=[]
    for t in range(-20,21):
        a=math.radians(t); o.append((max(-(ZC+(y-YF)*math.sin(a)+(z-ZC)*math.cos(a)) for y,z in P),t))
    return min(o)
def headparts():
    a,b=split(); return {'head bottom':a,'head top':b,'pin +':pin(CX[0],push),'pin -':pin(CX[1],push),'head magnet S':magnet(MX[0],Y0+g.skin+g.mag_h),'head magnet N':magnet(MX[1],Y0+g.skin+g.mag_h),
  'head board':box(XC-h.board[0]/2,XC+h.board[0]/2,Y0+h.front+.2,Y0+h.front+.2+h.board[1],h.z_board,ZHB),'USB-C socket':box(XC-4.5,XC+4.5,Y0+h.t-h.wall-6.6,Y0+h.t-h.wall+.2,ZHB,ZHB+3.2).edges('|Y').fillet(1.3)}
if __name__=='__main__':
    P=solids(); Q=headparts(); A={**P,**Q}; bad=0; K=cover()
    for n,b in P.items():
        v=sum(q.Volume() for q in K.intersect(b).solids().vals()); bad+=v>2e-3; print(f'COLLISION cover / {n}: {v:.3f} mm3') if v>2e-3 else None
    st=sys.argv[1] if len(sys.argv)>1 else ''
    if os.path.exists(st):
        c=cq.Compound.makeCompound(cq.importers.importStep(st).vals()).translate(cq.Vector(-100-PW/2,100+PH/2,0)).rotate(cq.Vector(0,0,0),cq.Vector(1,0,0),180).translate(cq.Vector(0,0,Z_B)); A['band board']=cq.Workplane('XY').newObject([c]); bb=c.BoundingBox(); print(f'board with parts: x {bb.xmin:.2f} to {bb.xmax:.2f}, y {bb.ymin:.2f} to {bb.ymax:.2f}, z {bb.zmin:.2f} to {bb.zmax:.2f}')
    print(f'pod {OW:.1f} x {OH:.1f} mm, {Z_TOP:.2f} mm thick; with the contact field {OH+g.boss_t:.1f} mm wide, with the strap bars {OW+2*C.LUG:.1f} mm long\nhead {h.l} x {h.t} x {h.h} mm plus a nose of {g.nose_t} mm\npin pushed back by {push:.2f} mm of {g.stroke} mm; contact lies {g.pock_d-g.dome_h:.2f} mm below the surface; tip lies {g.tip} mm below the nose')
    V=lambda a,b: sum(s.Volume() for s in a.intersect(b).Solids())
    ok={('contact +','pin +'),('contact -','pin -')}
    for (n,a),(m,b) in itertools.combinations(A.items(),2):
        x,y=a.val().BoundingBox() if len(a.vals())==1 else cq.Compound.makeCompound(a.vals()).BoundingBox(), b.val().BoundingBox() if len(b.vals())==1 else cq.Compound.makeCompound(b.vals()).BoundingBox()
        if x.xmin>y.xmax or y.xmin>x.xmax or x.ymin>y.ymax or y.ymin>x.ymax or x.zmin>y.zmax or y.zmin>x.zmax: continue
        v=V(cq.Compound.makeCompound(a.vals()),cq.Compound.makeCompound(b.vals()))
        if v>2e-3: q=cq.Compound.makeCompound(a.vals()).intersect(cq.Compound.makeCompound(b.vals())).BoundingBox(); print(f'COLLISION {n} / {m}: {v:.3f} mm3 at x {q.xmin:.1f}..{q.xmax:.1f} y {q.ymin:.1f}..{q.ymax:.1f} z {q.zmin:.2f}..{q.zmax:.2f}'); bad+=1
    import re; F=open(HERE+'/../hardware/head/loorp_charging_head.kicad_pcb').read()      # does + of the head meet + of the pod? The head board lies parts up, its pin edge towards the pod: seen in the pod's axes it is turned by 180 degrees
    at=lambda r: float(next(re.search(r'\n\t\t\(at ([\d.]+) ',q)[1] for q in F.split('\n\t(footprint ')[1:] if f'"Reference" "{r}"' in q))-100
    xp={r:XC+h.board[0]/2-at(r) for r in('J2','J3')}; good=abs(xp['J2']-CX[0])<.01 and abs(xp['J3']-CX[1])<.01; bad+=not good; print(f"polarity: pin + of the head at x {xp['J2']:.1f}, contact + of the pod at x {CX[0]:.1f}: {'match' if good else 'WRONG'}")
    d,t=on_wrist(); bad+=d<5; print(f'band on the wrist: the pins reach the contacts only when the base sinks {d:.1f} mm into the arm (best tilt {t} degrees). The band would have to be lifted that far off the skin')
    print('collisions:',bad)
    for n,s in {**P,'contact cover':K,**Q}.items(): print(f'   {n}: valid {all(v.isValid() for v in s.vals())}, {sum(v.Volume() for v in s.vals())/1000:.2f} cm3')
    os.makedirs(HERE+'/step',exist_ok=True); S={'pod_shell':P['pod shell'],'pod_skin_plate':P['skin plate'],'contact':P['contact +'],'contact_cover':K,'head_bottom':Q['head bottom'],'head_top':Q['head top']}
    for n,s in S.items(): cq.exporters.export(s,f'{HERE}/step/{n}.step')
    os.makedirs(HERE+'/stl',exist_ok=True)
    for n,s in S.items():
        if n!='contact': cq.exporters.export(s if len(s.vals())==1 else cq.Workplane('XY').newObject([cq.Compound.makeCompound(s.vals())]),f'{HERE}/stl/{n}.stl',tolerance=.02,angularTolerance=.12)
    json.dump(D,open(HERE+'/interface.json','w'),indent=1)
