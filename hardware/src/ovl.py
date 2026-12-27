import sys,pcbnew as pn
b=pn.LoadBoard(sys.argv[1]); F=list(b.GetFootprints()); fm=lambda v:round(v/1e6-100,2)
import itertools
def geo(f,l): 
    return f.GetCourtyard(l)
e=b.GetBoardEdgesBoundingBox()
n=0
for a,c in itertools.combinations(F,2):
    if a.GetLayer()!=c.GetLayer(): continue
    # pad to pad distance and pad vs body
    m=9e9; L=a.GetLayer()
    for p in a.Pads():
        for q in c.Pads():
            if p.GetNetname()==q.GetNetname() and p.GetNetname(): lim=.05
            else: lim=.2
            s=p.GetEffectiveShape(L); 
            if s.Collide(q.GetEffectiveShape(L),pn.FromMM(lim)): m=min(m,0)
    l=pn.F_CrtYd if a.GetLayer()==pn.F_Cu else pn.B_CrtYd
    A=pn.SHAPE_POLY_SET(geo(a,l)); B=geo(c,l); A.BooleanIntersection(B); ar=A.Area()/1e12
    small=lambda f:f.GetReference()[0] in 'RCL' and 'LED' not in f.GetReference()
    if m==0 or ar>.35 : n+=1; print(a.GetReference(),c.GetReference(),'PADS' if m==0 else '',round(ar,2),(fm(a.GetPosition().x),fm(a.GetPosition().y)),(fm(c.GetPosition().x),fm(c.GetPosition().y)))
for f in F:
    for p in f.Pads():
        bb=p.GetBoundingBox()
        if fm(bb.GetLeft())<.3 or fm(bb.GetTop())<.3 or fm(bb.GetRight())>fm(e.GetRight())-.3 or fm(bb.GetBottom())>fm(e.GetBottom())-.3: print('EDGE',f.GetReference(),p.GetNumber())
print(n,'problems')
