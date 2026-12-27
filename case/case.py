"""loorp case, all sizes in mm. z = 0 is the skin, x runs along the arm strap, pod in the middle. Run with CadQuery."""
import cadquery as cq, os, sys, math
OUT=os.path.dirname(os.path.abspath(__file__))
# ---- the pod
PW,PH=36.0,22.0                      # board
GAP=.25; WALL=1.3
IW,IH=PW+2*GAP,PH+2*GAP; OW,OH=IW+2*WALL,IH+2*WALL
Z_BOARD=2.9; T_BOARD=.8; Z_CELL=Z_BOARD+T_BOARD+.15; T_CELL=4.35; Z_FER=Z_CELL+T_CELL; T_FER=.3; T_COIL=.55; T_TOP=.9
Z_TOP=Z_FER+T_FER+T_COIL+T_TOP       # outside of the pod
px=lambda x:x-PW/2; py=lambda y:y-PH/2
def rr(w,h,r,z0,z1): return cq.Workplane('XY',origin=(0,0,z0)).rect(w,h).extrude(z1-z0).edges('|Z').fillet(r)
def box(x0,x1,y0,y1,z0,z1): return cq.Workplane('XY',origin=((x0+x1)/2,(y0+y1)/2,z0)).box(x1-x0,y1-y0,z1-z0,centered=(True,True,False))
LUG=4.4; SLOT=2.1; SW=20.8; RAB=.65; T_PLATE=1.0
def shell():
    L=OW+2*LUG
    s=rr(L,OH,6.2,0,Z_TOP).faces('>Z').edges().fillet(2.2).faces('<Z').edges().fillet(.7)
    # the ends slope down so that the strap bends gently
    for sx in (1,-1):
        cut=cq.Workplane('XZ',origin=(0,OH/2+1,0)).polyline([(sx*(OW/2+.2),Z_TOP+.01),(sx*(L/2+.1),Z_TOP+.01),(sx*(L/2+.1),Z_TOP-3.9)]).close().extrude(OH+2)
        s=s.cut(cut)
    s=s.cut(rr(IW,IH,3.75,-.1,Z_TOP-T_TOP))
    s=s.cut(rr(IW+2*RAB,IH+2*RAB,4.3,-.1,T_PLATE+.05))
    for sx in (1,-1):        # strap slots
        x=sx*(OW/2+SLOT/2+.05); s=s.cut(box(x-SLOT/2,x+SLOT/2,-SW/2,SW/2,-1,Z_TOP+1))
    # shelves that carry the board
    for a,b in ((1,1),(1,-1),(-1,1),(-1,-1)):
        q=cq.Workplane('XY',origin=(a*(IW/2-1.1),b*(IH/2-1.1),Z_BOARD+T_BOARD)).box(3.4,3.4,Z_TOP-T_TOP-Z_BOARD-T_BOARD+.2,centered=(True,True,False))
        if a==1: q=box(3,9.5,min(b*(IH/2-.85),b*(IH/2+.3)),max(b*(IH/2-.85),b*(IH/2+.3)),Z_BOARD+T_BOARD,Z_TOP-T_TOP+.2)   # beside the cell only a narrow ledge
        s=s.union(q.intersect(rr(IW+.4,IH+.4,3.9,0,Z_TOP)))
    # rails for the pack: 45 degree flanks, a stop at one end, a click near it
    for b in (1,-1):
        r=cq.Workplane('YZ',origin=(-15.5,0,0)).polyline([(b*(OH/2-.3),5.1),(b*OH/2,5.1),(b*(OH/2+.75),5.85),(b*(OH/2+.75),6.6),(b*OH/2,7.35),(b*(OH/2-.3),7.35)]).close().extrude(31)
        s=s.union(r)
        s=s.union(cq.Workplane('XY',origin=(15.5,b*(OH/2+.2),3.7)).box(1.4,1.2,3.6,centered=(False,True,False)).edges('|Z').fillet(.25))
        s=s.union(cq.Workplane('XZ',origin=(11.6,b*OH/2,0)).circle(.001).extrude(.001)) if False else s
        s=s.cut(cq.Workplane('XZ',origin=(10.5,b*(OH/2+.95),6.22)).polyline([(-.9,0),(0,.0),(.9,0),(.9,.6),(-.9,.6)]).close().extrude(.001)) if False else s
        s=s.cut(cq.Workplane('XY',origin=(11.0,b*(OH/2+.95),4.9)).circle(.65).extrude(2.6))      # the notch the pack's bump falls into
    # light slot in the side, next to the two side lights
    s=s.cut(box(px(12.4),px(18.4),-OH/2-1,-IH/2+.2,1.75,2.95))
    return s
FLASH=(25.15,3.35)
def plate():
    p=rr(IW+2*RAB-.3,IH+2*RAB-.3,4.15,0,T_PLATE).faces('<Z').edges().fillet(.5)
    p=p.cut(box(px(FLASH[0]-3.2),px(FLASH[0]+3.2),py(FLASH[1]-3.0),py(FLASH[1]+3.1),.55,2))
    # walls around the three light windows, up to the board
    top=Z_BOARD-.08; win=[(20.25,11,4.0,5.0),(28.75,11,4.0,5.0),(24.5,10.75,2.3,8.6)]
    w=box(px(17.55),px(31.0),py(7.65),py(14.35),T_PLATE-.1,Z_BOARD-1.3)                                   # a low collar round everything
    w=w.cut(box(px(18.05),px(30.5),py(8.15),py(13.85),0,5))
    for x in (22.35,25.95): w=w.union(box(px(x),px(x+.7),py(6.5),py(15.0),T_PLATE-.1,top))               # the light walls
    w=w.union(box(px(22.35),px(26.65),py(6.3),py(6.75),T_PLATE-.1,top-.95)).union(box(px(22.35),px(26.65),py(14.75),py(15.2),T_PLATE-.1,top-.95))
    p=p.union(w)
    for x,y,a,b in win: p=p.cut(cq.Workplane('XY',origin=(px(x),py(y),-.1)).rect(a,b).extrude(T_PLATE+.2 if a>3 else Z_BOARD).edges('|Z').fillet(.6))
    # posts that press the board home, and a bridge for heat to the diode D7
    for x,y in ((2.6,2.6),(2.6,19.4)): p=p.union(cq.Workplane('XY',origin=(px(x),py(y),T_PLATE-.1)).circle(1.1).extrude(Z_BOARD-T_PLATE+.05))
    p=p.union(box(px(12.9),px(15.6),py(3.0),py(4.6),T_PLATE-.1,Z_BOARD-1.2))
    return p
# ---- the pack
STRAP=1.2
KW,KH=43.0,27.0; KI=(KW+.6,KH+.6); KWALL=1.6
Z_K=Z_TOP+STRAP-.05; FLOOR=.8; Z_KC=Z_K+FLOOR; T_TX=.4; Z_KB=Z_KC+T_TX+T_FER+.1; T_KB=1.6; Z_KP=Z_KB+T_KB; Z_KTOP=Z_KP+1.95+5.2+.1; T_LID=1.2
COILX=px(20.8)
KO=(KI[0]+2*KWALL,max(KI[1]+2*KWALL,OH+2*(.75+.3+1.9)))
def pack_base():
    b=rr(KO[0],KO[1],5,Z_K,Z_KTOP).edges('>Z').fillet(.01) if False else rr(KO[0],KO[1],5,Z_K,Z_KTOP)
    b=b.cut(rr(KI[0],KI[1],3.2,Z_KB,Z_KTOP+1))
    b=b.cut(cq.Workplane('XY',origin=(COILX,0,Z_KC)).rect(30.2,20.6).extrude(5).edges('|Z').fillet(3))     # room for coil and ferrite
    b=b.cut(box(COILX+8,KI[0]/2,-3,3,Z_KC,Z_KB+.1)).cut(box(KI[0]/2-3.4,KI[0]/2,-12,12,Z_KB-.6,Z_KB+.1))  # the wires
    # arms that hold the rails of the pod
    for s in (1,-1):
        y0,y1=sorted((s*(OH/2+1.05),s*KO[1]/2)); d=Z_K-4.0
        arm=cq.Workplane('XZ',origin=(0,y1,0)).polyline([(-16.5-.7*d,Z_K+.1),(-16.5,4.0),(15.2,4.0),(15.2+.7*d,Z_K+.1)]).close().extrude(y1-y0)
        arm=arm.edges('|Y').edges('<Z').fillet(1.2)
        lip=cq.Workplane('YZ',origin=(-15.6,0,0)).polyline([(s*(OH/2+1.1),3.95),(s*(OH/2+.25),3.95),(s*(OH/2+.25),4.75),(s*(OH/2+1.1),5.6)]).close().extrude(30.0)
        bump=cq.Workplane('XY',origin=(11.0,s*(OH/2+1.27),4.9)).circle(.62).extrude(2.2)
        # a cut behind the bump lets that part of the arm give way
        b=b.union(arm).union(lip).union(bump.intersect(box(8,14,-30,30,0,30)))
        b=b.cut(box(5.5,6.3,min(s*(OH/2-1),s*20),max(s*(OH/2-1),s*20),3,Z_K-.6))
    for s in (1,-1): b=b.edges(cq.selectors.BoxSelector((-17.5,s*(KO[1]/2-.1),3.5),(-15.5,s*(KO[1]/2+.1),Z_K-1))).chamfer(.4) if False else b
    b=b.cut(cq.Workplane('YZ',origin=(-KO[0]/2-1,0,Z_KP+1.62)).rect(9.5,3.7).extrude(3.6).edges('|X').fillet(1.6))  # USB-C
    for s in (1,-1): b=b.cut(cq.Workplane('XY',origin=(0,s*KI[1]/2,Z_KTOP-1.3)).box(16,.7,.8,centered=(True,True,True)))        # the lid clicks in here
    return b
kx=lambda x:x-KW/2; ky=lambda y:KH/2-y   # the pack's parts look up: y turns round
def pack_lid():
    l=rr(KO[0],KO[1],5,Z_KTOP,Z_KTOP+T_LID).faces('>Z').edges().fillet(.9)
    sk=rr(KI[0]-.2,KI[1]-.2,3.1,Z_KTOP-2.0,Z_KTOP+.1).cut(rr(KI[0]-2.2,KI[1]-2.2,2.2,Z_KTOP-3,Z_KTOP+.1)); sk=sk.cut(box(-40,kx(8.3),-7,7,Z_KTOP-3,Z_KTOP-.01)).cut(box(10,40,-12.55,12.55,Z_KTOP-3,Z_KTOP-.01))
    l=l.union(sk)
    for s in (1,-1): l=l.union(cq.Workplane('XY',origin=(0,s*(KI[1]/2-.1),Z_KTOP-1.3)).box(14,.6,.55,centered=(True,True,True)))
    # button: a tongue with a pin down to the switch
    x,y=kx(3.6),ky(4.2)
    ring=box(x-2.6,x+7,y-2.6,y+2.6,Z_KTOP-.1,Z_KTOP+T_LID+.1).cut(box(x-2.1,x+7.1,y-2.1,y+2.1,Z_KTOP-1,Z_KTOP+T_LID+1)); l=l.cut(ring).cut(box(x+3.6,x+7,y-2.2,y+2.2,Z_KTOP-.1,Z_KTOP+.45))
    l=l.union(cq.Workplane('XY',origin=(x,y,Z_KP+2.15)).circle(1.2).extrude(Z_KTOP-Z_KP-2.0))
    for yy in (19.6,21.4,23.2,25.0):    # light tubes over the four level lights
        c=(kx(4.2),ky(yy)); l=l.union(cq.Workplane('XY',origin=(c[0],c[1],Z_KP+1.2)).rect(2.6,1.8).extrude(Z_KTOP-Z_KP-1.1))
    for yy in (19.6,21.4,23.2,25.0): l=l.cut(cq.Workplane('XY',origin=(kx(4.2),ky(yy),Z_KP)).circle(.65).extrude(20))
    l=l.cut(rr(KI[0]+.01,60,.001,0,0.001)) if False else l
    return l
# ---- winding tools: turn the wire in the groove, fix it with thin glue, take it off
def jig(core_w,core_h,r,depth,wire):
    b=cq.Workplane('XY').rect(40,30).extrude(3).edges('|Z').fillet(4)
    b=b.union(cq.Workplane('XY',origin=(0,0,3)).rect(core_w,core_h).extrude(depth).edges('|Z').fillet(r))
    b=b.cut(cq.Workplane('XY').circle(1.7).extrude(20)); b=b.cut(box(core_w/2-1,21,-.35,.35,2.2,3.01)).cut(box(-21,-core_w/2+1,-.35,.35,2.2,3.01))
    for a in (0,90,180,270): b=b.cut(cq.Workplane('XY').transformed(rotate=(0,0,a+45)).center(12.5,0).rect(9,2.2).extrude(20))
    return b
def jig_cover():
    b=cq.Workplane('XY').rect(40,30).extrude(3).edges('|Z').fillet(4).cut(cq.Workplane('XY').circle(1.7).extrude(20))
    for a in (0,90,180,270): b=b.cut(cq.Workplane('XY').transformed(rotate=(0,0,a+45)).center(12.5,0).rect(9,2.2).extrude(20))
    return b
PARTS={'pod_shell':shell,'pod_skin_plate':plate,'pack_base':pack_base,'pack_lid':pack_lid,
 'coil_tool_band':lambda:jig(22.8,12.8,1.2,.5,.2),'coil_tool_pack':lambda:jig(20.7,11.2,1.2,.36,.3),'coil_tool_cover':jig_cover}
# how each part should lie on the print bed: (rotation about x, )
BED={'pod_shell':180,'pod_skin_plate':0,'pack_base':180 if False else 0,'pack_lid':180,'coil_tool_band':0,'coil_tool_pack':0,'coil_tool_cover':0}
if __name__=='__main__':
    os.makedirs(OUT+'/stl',exist_ok=True); os.makedirs(OUT+'/step',exist_ok=True)
    print('pod %.1f x %.1f x %.1f, with strap bars %.1f; pack %.1f x %.1f x %.1f'%(OW,OH,Z_TOP,OW+2*LUG,KO[0],KO[1],Z_KTOP+T_LID-Z_K))
    for n,f in PARTS.items():
        s=f(); v=s.val(); sol=s.solids().vals()
        print(f'{n:16s} solids {len(sol)} valid {all(x.isValid() for x in sol)} volume {sum(x.Volume() for x in sol)/1000:.2f} cm3')
        cq.exporters.export(s,f'{OUT}/step/{n}.step')
        q=s.rotate((0,0,0),(1,0,0),BED[n]); bb=q.val().BoundingBox() if len(sol)==1 else q.combine().val().BoundingBox(); q=q.translate((0,0,-bb.zmin))
        cq.exporters.export(q,f'{OUT}/stl/{n}.stl',tolerance=.03,angularTolerance=.15)
