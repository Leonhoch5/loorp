"""gives every ground pad a short way down to the ground plane, then ties loose ground islands together with vias"""
import sys,math,pcbnew as pn
f=sys.argv[1]; MODE=sys.argv[2]; b=pn.LoadBoard(f); mm=pn.FromMM; CL=mm(.13); VR=mm(.225); HR=mm(.15); TW=mm(.2)
net=b.FindNet('GND'); layers=[l for l in (pn.F_Cu,pn.In1_Cu,pn.In2_Cu,pn.B_Cu) if b.IsLayerEnabled(l)]
edge=pn.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(edge,True)
rules=[z for z in b.Zones() if z.GetIsRuleArea()]
def items():
    out=[]
    for t in b.GetTracks(): out.append(t)
    for p in b.GetPads(): out.append(p)
    for fp in b.GetFootprints():
        for g in fp.GraphicalItems():
            if g.IsOnCopperLayer(): out.append(g)
    return out
IT=items()
def on(i,l): return i.IsOnLayer(l) 
def free(shape,l,rad_hole=None,pos=None):
    for i in IT:
        if on(i,l):
            same= hasattr(i,'GetNetCode') and i.GetNetCode()==net.GetNetCode()
            s=i.GetEffectiveShape(l)
            if not same and s.Collide(shape,CL): return False
        if pos is not None and i.GetClass()in('PCB_VIA','PAD') and i.HasHole():
            h=i.GetDrillValue()/2 if i.GetClass()=='PCB_VIA' else max(i.GetDrillSize().x,i.GetDrillSize().y)/2
            if (i.GetPosition()-pos).EuclideanNorm()<h+HR+mm(.26): return False
        if pos is not None and i.GetClass()=='PAD' and i.IsOnLayer(pn.F_Cu) and not i.HasHole() and i.GetNetCode()==net.GetNetCode():
            if i.GetEffectiveShape(pn.F_Cu).Collide(pn.SHAPE_CIRCLE(pos,HR),mm(.05)) and i.GetBoundingBox().GetWidth()<mm(3): return False   # no open hole in a small pad
    return True
def okvia(p):
    if not edge.Contains(p): return False
    if edge.Outline(0).Distance(p,True)<VR+mm(.3): return False
    for z in rules:
        if z.Outline().Collide(p,VR): return False
    c=pn.SHAPE_CIRCLE(p,VR)
    return all(free(c,l,HR,p) for l in layers)
def addvia(p):
    v=pn.PCB_VIA(b); v.SetPosition(p); v.SetWidth(2*VR); v.SetDrill(2*HR); v.SetNet(net); v.SetLocked(MODE=='pre'); b.Add(v); IT.append(v)
def addtrk(a,c,l,w=TW):
    t=pn.PCB_TRACK(b); t.SetStart(a); t.SetEnd(c); t.SetWidth(w); t.SetLayer(l); t.SetNet(net); t.SetLocked(MODE=='pre'); b.Add(t); IT.append(t)
def fill(): pn.ZONE_FILLER(b).Fill(b.Zones()); b.BuildConnectivity()
def connected(pad):
    """does this pad reach the In1 plane / main cluster"""
    return root(pad)
fill()
def clusters():
    c=b.GetConnectivity(); seen={}; 
    def key(i): return i.m_Uuid.AsString()
    adj={}
    ref=None
    vias=[t for t in b.GetTracks() if t.GetClass()=='PCB_VIA' and t.GetNetCode()==net.GetNetCode()]
    good=set(); st=list(vias[:1]) if False else []
    # everything that touches a GND via or a plated GND hole reaches the plane
    st=vias+[p for p in b.GetPads() if p.HasHole() and p.GetNetCode()==net.GetNetCode()]
    while st:
        i=st.pop(); k=key(i)
        if k in good: continue
        if i.GetClass()=='ZONE': continue
        good.add(k)
        for j in c.GetConnectedItems(i):
            if j.GetClass()!='ZONE' and j.GetNetCode()==net.GetNetCode() and key(j) not in good: st.append(j)
    return good
n=0;fail=[]
for rnd in range(2):
    good=clusters(); fail=[]
    for p in b.GetPads():
        if MODE=='pre' and p.GetParentFootprint().GetReference() not in sys.argv[3].split(','): continue
        if p.GetNetCode()!=net.GetNetCode() or p.HasHole() or p.m_Uuid.AsString() in good: continue
        # zone contact with a via-tied island counts too, but a private via is better: try one
        l=pn.F_Cu if p.IsOnLayer(pn.F_Cu) else pn.B_Cu; c=p.GetPosition(); best=None
        bb=p.GetBoundingBox(); 
        for r in [x*.05 for x in range(8,46)]:
            for a in range(0,360,10):
                q=pn.VECTOR2I(int(c.x+mm(r)*math.cos(math.radians(a))),int(c.y+mm(r)*math.sin(math.radians(a))))
                if not free(pn.SHAPE_SEGMENT(c,q,TW),l): continue
                if okvia(q): best=q; break
            if best: break
        if best: addvia(best); addtrk(c,best,l); n+=1; good=clusters() if False else good
        else: fail.append((p.GetParentFootprint().GetReference(),p.GetNumber()))
    fill()
# stitch grid
m=0
bb=b.GetBoardEdgesBoundingBox(); y=bb.GetTop()
while MODE!='pre' and y<bb.GetBottom():
    x=bb.GetLeft()
    while x<bb.GetRight():
        q=pn.VECTOR2I(int(x),int(y))
        if okvia(q): addvia(q); m+=1
        x+=mm(1.7)
    y+=mm(1.7)
fill(); pn.SaveBoard(f,b); print('pad vias',n,'grid vias',m,'no way out for',fail)
