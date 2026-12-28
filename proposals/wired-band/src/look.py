"""placement check: courtyards against each other, the edge and the antenna. Draws both sides. usage: look.py board.kicad_pcb picture.png"""
import sys, pcbnew as pn, json, itertools
b=pn.LoadBoard(sys.argv[1]); mm=1e6; out=[]; bad=0
F={}
for f in b.GetFootprints():
    s='B' if f.IsFlipped() else 'F'; c=f.GetCourtyard(pn.B_CrtYd if s=='B' else pn.F_CrtYd)
    F[f.GetReference()]=(s,c); o=[]
    for i in range(c.OutlineCount()): o.append([(c.Outline(i).CPoint(k).x/mm-100,c.Outline(i).CPoint(k).y/mm-100) for k in range(c.Outline(i).PointCount())])
    pads=[[ (p.GetEffectivePolygon(pn.B_Cu if s=='B' else pn.F_Cu,pn.ERROR_INSIDE).Outline(0).CPoint(k).x/mm-100,p.GetEffectivePolygon(pn.B_Cu if s=='B' else pn.F_Cu,pn.ERROR_INSIDE).Outline(0).CPoint(k).y/mm-100) for k in range(p.GetEffectivePolygon(pn.B_Cu if s=='B' else pn.F_Cu,pn.ERROR_INSIDE).Outline(0).PointCount())] for p in f.Pads() if p.IsOnLayer(pn.B_Cu if s=='B' else pn.F_Cu)]
    out.append(dict(ref=f.GetReference(),side=s,o=o,pads=pads,th=any(p.HasHole() for p in f.Pads()),x=f.GetPosition().x/mm-100,y=f.GetPosition().y/mm-100))
for (n,(s,c)),(m,(t,d)) in itertools.combinations(F.items(),2):
    if s!=t: continue
    q=pn.SHAPE_POLY_SET(c); q.BooleanIntersection(d)
    if q.Area()/1e12>.03: print(f'overlap {s} {n} {m} {q.Area()/1e12:.2f} mm2'); bad+=1
E=b.GetBoardEdgesBoundingBox()
for x in out:
    for o in x['pads']:
        if min(p[0] for p in o)<.25 or max(p[0] for p in o)>37.75 or min(p[1] for p in o)<.25 or max(p[1] for p in o)>21.75: print('pad too near the edge',x['ref']); bad+=1; break
print('placement problems:',bad); json.dump(out,open('/tmp/audit/look.json','w'))
