"""smallest gaps between the pads of different parts, to be run before routing. usage: pad_gaps.py board.kicad_pcb limit (KiCad python)"""
import sys,itertools,pcbnew as pn
b=pn.LoadBoard(sys.argv[1]); L=[(f.GetReference(),p) for f in b.GetFootprints() for p in f.Pads() if p.IsOnLayer(pn.F_Cu) and p.GetNumber()]
for (r,p),(s,q) in itertools.combinations(L,2):
    if r==s or (p.GetPosition()-q.GetPosition()).EuclideanNorm()>5e6: continue
    A,B=p.GetEffectivePolygon(pn.F_Cu,pn.ERROR_INSIDE).Outline(0),q.GetEffectivePolygon(pn.F_Cu,pn.ERROR_INSIDE).Outline(0)
    d=min([A.Distance(B.CPoint(i)) for i in range(B.PointCount())]+[B.Distance(A.CPoint(i)) for i in range(A.PointCount())])/1e6
    if d<float(sys.argv[2]): print(f'{d:.3f} {r}.{p.GetNumber()} {s}.{q.GetNumber()} {p.GetNetname()} {q.GetNetname()}')
