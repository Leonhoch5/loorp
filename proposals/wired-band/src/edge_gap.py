"""how far parts stay from the board edge. usage: edge_gap.py board.kicad_pcb (KiCad python). Distance between the outline of each body (fab layer) and the board outline, and between solder pads and the outline"""
import pcbnew as pn,sys,math
b=pn.LoadBoard(sys.argv[1]); E=pn.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(E,True) if b.GetBoardPolygonOutlines.__doc__ and 'aInferOutlineIfNecessary' in b.GetBoardPolygonOutlines.__doc__ else b.GetBoardPolygonOutlines(E)
L=E.Outline(0); O=[(L.CPoint(i).x/1e6,L.CPoint(i).y/1e6) for i in range(L.PointCount())]; O=list(zip(O,O[1:]+O[:1]))
def dist(p):
    r=9e9; n=0
    for (ax,ay),(bx,by) in O:
        dx,dy=bx-ax,by-ay; q=dx*dx+dy*dy; t=max(0,min(1,((p[0]-ax)*dx+(p[1]-ay)*dy)/q)) if q else 0; r=min(r,math.hypot(p[0]-ax-t*dx,p[1]-ay-t*dy)); n^=((ay>p[1])!=(by>p[1])) and p[0]<(bx-ax)*(p[1]-ay)/(by-ay+1e-15)+ax
    return r if n else -r
def pts(s):
    k=s.GetShape()
    if k==pn.SHAPE_T_POLY: c=s.GetPolyShape().Outline(0); return [(c.CPoint(i).x/1e6,c.CPoint(i).y/1e6) for i in range(c.PointCount())]
    if k==pn.SHAPE_T_RECT: return [(p.x/1e6,p.y/1e6) for p in s.GetRectCorners()]
    if k==pn.SHAPE_T_CIRCLE: c,r=s.GetCenter(),s.GetRadius()/1e6; return [(c.x/1e6+r*math.cos(a/8*math.pi),c.y/1e6+r*math.sin(a/8*math.pi)) for a in range(16)]
    return [(s.GetStart().x/1e6,s.GetStart().y/1e6),(s.GetEnd().x/1e6,s.GetEnd().y/1e6)]
B=[];P=[]
for f in b.GetFootprints():
    v=[p for g in f.GraphicalItems() if g.GetLayer() in(pn.F_Fab,pn.B_Fab) and g.GetClass()=='PCB_SHAPE' for p in pts(g)]
    if v: B.append((round(min(map(dist,v)),3),f.GetReference()))
    for p in f.Pads():
        s=pn.SHAPE_POLY_SET(); p.TransformShapeToPolygon(s,pn.F_Cu if p.IsOnLayer(pn.F_Cu) else pn.B_Cu,0,5000,pn.ERROR_INSIDE); c=s.Outline(0); P.append((round(min(dist((c.CPoint(i).x/1e6,c.CPoint(i).y/1e6)) for i in range(c.PointCount())),3),f.GetReference()+'.'+p.GetNumber()))
print('bodies:',', '.join(f'{r} {v:.2f}' for v,r in sorted(B)[:10])); print('pads:  ',', '.join(f'{r} {v:.2f}' for v,r in sorted(P)[:10]))
