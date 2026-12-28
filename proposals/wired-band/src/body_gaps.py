"""distance between part bodies, from the outline layer. usage: body_gaps.py board.kicad_pcb number (KiCad python)"""
import pcbnew as pn,sys,itertools,math
b=pn.LoadBoard(sys.argv[1]);B={}
for f in b.GetFootprints():
    if f.IsFlipped(): continue
    xs=[];ys=[]
    for g in f.GraphicalItems():
        if g.GetLayer()==pn.F_Fab and g.GetClass()=='PCB_SHAPE':
            s=g.GetShape()
            if s==pn.SHAPE_T_POLY: P=[g.GetPolyShape().Outline(0).CPoint(i) for i in range(g.GetPolyShape().Outline(0).PointCount())]
            elif s==pn.SHAPE_T_RECT: P=g.GetRectCorners()
            else: P=[g.GetStart(),g.GetEnd()]
            for p in P: xs.append(p.x/1e6-100);ys.append(p.y/1e6-100)
    if xs: B[f.GetReference()]=(min(xs),min(ys),max(xs),max(ys))
o=[]
for a,c in itertools.combinations(B,2):
    A,C=B[a],B[c];dx=max(A[0]-C[2],C[0]-A[2]);dy=max(A[1]-C[3],C[1]-A[3]);g=max(dx,dy) if min(dx,dy)<0 else math.hypot(dx,dy);o.append((round(g,3),a,c))
for x in sorted(o)[:int(sys.argv[2])]: print(x,[round(v,2) for v in B[x[1]]],[round(v,2) for v in B[x[2]]])
