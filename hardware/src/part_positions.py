"""positions of all parts from a board file, in board coordinates. usage: part_positions.py board.kicad_pcb out.json (KiCad python). Each line: name, side, body xmin ymin xmax ymax, x, y, angle"""
import pcbnew as pn,sys,json
b=pn.LoadBoard(sys.argv[1]); o=[]
for f in b.GetFootprints():
    xs=[];ys=[]
    for g in f.GraphicalItems():
        if g.GetLayer() in(pn.F_Fab,pn.B_Fab) and g.GetClass()=='PCB_SHAPE': r=g.GetBoundingBox(); w=g.GetWidth()/2; xs+=[r.GetLeft()+w,r.GetRight()-w]; ys+=[r.GetTop()+w,r.GetBottom()-w]
    p=f.GetPosition(); q=[p.x,p.y,p.x,p.y] if not xs else [min(xs),min(ys),max(xs),max(ys)]; o.append((f.GetReference(),'B' if f.IsFlipped() else 'F',*[round(v/1e6-100,3) for v in q],round(p.x/1e6-100,3),round(p.y/1e6-100,3),f.GetOrientationDegrees()))
json.dump(o,open(sys.argv[2],'w'))
