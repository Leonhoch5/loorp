"""every pair of parts against JLCPCB's own table (help page "Minimum Spacing Requirements for SMD Components", updated 9 Sep 2026), measured between the bodies.
The page shows how it measures only in a picture that could not be read; body to body is my reading of "component-to-component spacing". usage: spacing.py board.kicad_pcb (KiCad python)"""
import pcbnew as pn,sys,itertools,math,re
b=pn.LoadBoard(sys.argv[1]); B={}; K={}; PAD={}
def kind(f):
    n=str(f.GetFPID().GetLibItemName())
    return 'QFN' if re.search('QFN|QFAA|WSON|DFN',n) else 'SOP' if 'SOIC' in n else 'SOT' if re.search('SOT|SOD',n) else 'chip' if re.search(r'_0402|_0603|_0805|LED|Fuse',n) else 'other'
for f in b.GetFootprints():
    if f.IsFlipped() or f.IsExcludedFromBOM() and False: continue
    xs=[];ys=[]
    for g in f.GraphicalItems():
        if g.GetLayer()==pn.F_Fab and g.GetClass()=='PCB_SHAPE':
            s=g.GetShape(); P=[g.GetPolyShape().Outline(0).CPoint(i) for i in range(g.GetPolyShape().Outline(0).PointCount())] if s==pn.SHAPE_T_POLY else g.GetRectCorners() if s==pn.SHAPE_T_RECT else [g.GetStart(),g.GetEnd()]
            for p in P: xs.append(p.x/1e6-100);ys.append(p.y/1e6-100)
    if xs: r=f.GetReference(); B[r]=(min(xs),min(ys),max(xs),max(ys)); K[r]=kind(f); PAD[r]=[(p.GetNetname(),p.GetEffectivePolygon(pn.F_Cu,pn.ERROR_INSIDE).Outline(0)) for p in f.Pads() if p.IsOnLayer(pn.F_Cu) and p.GetNumber()]
T={('chip','chip'):.15,('SOT','chip'):.2,('SOT','SOT'):.4,('SOP','chip'):.4,('SOP','SOT'):.4,('SOP','SOP'):.5,('QFN','chip'):1.,('QFN','SOT'):1.,('QFN','SOP'):1.,('QFN','QFN'):1.}
def padgap(a,c): # copper between different nets
    v=[9.]
    for n,A in PAD[a]:
        for m,C in PAD[c]:
            if n!=m: v+= [A.Distance(C.CPoint(i))/1e6 for i in range(C.PointCount())]+[C.Distance(A.CPoint(i))/1e6 for i in range(A.PointCount())]
    return min(v)
def closest(a,c):
    """the two pads that come closest, whatever their nets: distance, pad, pad, net, net"""
    b=(9.,)
    for n,A,p in PN[a]:
        for m,C,q in PN[c]: d=min([A.Distance(C.CPoint(i))/1e6 for i in range(C.PointCount())]+[C.Distance(A.CPoint(i))/1e6 for i in range(A.PointCount())]); b=min(b,(d,p,q,n,m))
    return b
PN={f.GetReference():[(p.GetNetname(),p.GetEffectivePolygon(pn.F_Cu,pn.ERROR_INSIDE).Outline(0),p.GetNumber()) for p in f.Pads() if p.IsOnLayer(pn.F_Cu) and p.GetNumber()] for f in b.GetFootprints() if f.GetReference() in B}
o=[]
for a,c in itertools.combinations(sorted(B),2):
    t=T.get(tuple(sorted((K[a],K[c]))),.3); A,C=B[a],B[c]; dx=max(A[0]-C[2],C[0]-A[2]); dy=max(A[1]-C[3],C[1]-A[3]); g=max(dx,dy) if min(dx,dy)<0 else math.hypot(dx,dy)
    if g<t-.0005: q=closest(a,c); o.append((g/t,a,c,K[a],K[c],round(g,2),t,round(padgap(a,c),2),round(q[0],2),*q[1:]))
if __name__=='__main__':
    for q in sorted(o): print(q[1:])
    print(len(o),'pairs under the table;',len(B),'parts;','without a leadless chip:',sum('QFN' not in q[3:5] for q in o))
