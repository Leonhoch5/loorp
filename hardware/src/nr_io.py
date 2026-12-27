"""board <-> router. usage (KiCad python): nr_io.py out board.kicad_pcb geo.json | nr_io.py in board.kicad_pcb routes.json out.kicad_pcb"""
import sys,json,shutil,pcbnew as pn
mm=pn.FromMM; b=pn.LoadBoard(sys.argv[2]); L4=b.GetCopperLayerCount()==4
LAY=[pn.F_Cu,pn.In2_Cu,pn.B_Cu] if L4 else [pn.F_Cu,pn.B_Cu]
def polys(ps): return [[(ps.Outline(i).CPoint(k).x/1e6-100,ps.Outline(i).CPoint(k).y/1e6-100) for k in range(ps.Outline(i).PointCount())] for i in range(ps.OutlineCount())]
if sys.argv[1]=='out':
    CL=.13; TW=.15; VD=.45; HD=.3
    out={'W':b.GetBoardEdgesBoundingBox().GetWidth()/1e6,'H':b.GetBoardEdgesBoundingBox().GetHeight()/1e6,'layers':len(LAY),'items':[],'keep':[]}
    def add(it,net,kind,hole=None,ref=''):
        for li,l in enumerate(LAY):
            if not it.IsOnLayer(l): continue
            r={}
            for nm,inf in (('raw',-.03),('t',CL+TW/2),('v',CL+VD/2)):
                ps=pn.SHAPE_POLY_SET(); it.TransformShapeToPolygon(ps,l,mm(inf) if inf>0 else 0,mm(.005),pn.ERROR_OUTSIDE)
                ps.Simplify()
                if nm=='raw': r['cop']=polys(ps)
                if nm=='raw' and kind=='pad': ps.Deflate(mm(.05),pn.CORNER_STRATEGY_CHAMFER_ALL_CORNERS,mm(.005))
                r[nm]=polys(ps)
            out['items'].append(dict(net=net,layer=li,kind=kind,ref=ref,**r))
        if hole: out.setdefault('holes',[]).append(hole)
    for p in b.GetPads():
        h=None
        if p.HasHole(): h=(p.GetPosition().x/1e6-100,p.GetPosition().y/1e6-100,p.GetDrillSize().x/2e6)
        if p.GetNumber()=='' and not p.IsOnCopperLayer(): continue
        add(p,p.GetNetname(),'pad',h,p.GetParentFootprint().GetReference()+'.'+p.GetNumber())
    for t in b.GetTracks():
        h=(t.GetPosition().x/1e6-100,t.GetPosition().y/1e6-100,t.GetDrillValue()/2e6) if t.GetClass()=='PCB_VIA' else None
        add(t,t.GetNetname(),'via' if h else 'track',h)
    for f in b.GetFootprints():
        for g in f.GraphicalItems():
            if g.IsOnCopperLayer(): add(g,'#keep','gfx')
    for z in b.Zones():
        if z.GetIsRuleArea(): out['keep'].append(dict(name=z.GetZoneName(),poly=polys(z.Outline()),notrack=z.GetDoNotAllowTracks()))
    e=pn.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(e,True); out['edge']=polys(e)
    json.dump(out,open(sys.argv[3],'w'))
else:
    R=json.load(open(sys.argv[3])); V=lambda x,y: pn.VECTOR2I(mm(round(x,4)+100),mm(round(y,4)+100))
    for net,x1,y1,x2,y2,l,w in R['tracks']:
        t=pn.PCB_TRACK(b); t.SetStart(V(x1,y1)); t.SetEnd(V(x2,y2)); t.SetWidth(mm(w)); t.SetLayer(LAY[l]); t.SetNet(b.FindNet(net)); b.Add(t)
    for net,x,y in R['vias']:
        v=pn.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetWidth(mm(.45)); v.SetDrill(mm(.3)); v.SetNet(b.FindNet(net)); b.Add(v)
    z0=[z for z in b.Zones() if not z.GetIsRuleArea()][0]; have=z0.GetLayer()
    for l in ([pn.F_Cu,pn.In1_Cu,pn.In2_Cu,pn.B_Cu] if L4 else [pn.F_Cu,pn.B_Cu]):
        if l!=have: z=z0.Duplicate(False).Cast(); z.SetLayer(l); b.Add(z)
    pn.ZONE_FILLER(b).Fill(b.Zones()); pn.SaveBoard(sys.argv[4],b); shutil.copy(sys.argv[2][:-4]+'_pro',sys.argv[4][:-4]+'_pro')
