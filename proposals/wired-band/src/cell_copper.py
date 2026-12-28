"""copper areas for the cell's own path (J3 > Q9, J4 > D10 and R42): it must outlast a short circuit until the fuse opens. Runs after routing. usage: cell_copper.py board.kicad_pcb (KiCad python)"""
import sys,pcbnew as pn
b=pn.LoadBoard(sys.argv[1]); mm=pn.FromMM; V=lambda x,y: pn.VECTOR2I(mm(100+x),mm(100+y))
for net,l,pts in (('BAT',pn.B_Cu,[(33.6,17.1),(41.45,17.1),(41.45,19.0),(33.6,19.0)]),('BAT',pn.F_Cu,[(33.4,17.9),(35.7,17.9),(35.7,19.5),(33.4,19.5)]),
  ('CELL_N',pn.B_Cu,[(35.9,14.2),(41.45,14.2),(41.45,16.9),(38.9,16.9),(35.9,16.9)]),('CELL_N',pn.F_Cu,[(36.0,15.3),(41.0,15.3),(41.0,16.9),(38.4,16.9),(38.4,21.2),(36.0,21.2)])):
    z=pn.ZONE(b); z.SetLayer(l); z.SetNet(b.FindNet(net)); z.Outline().NewOutline(); [z.Outline().Append(V(*p)) for p in pts]
    z.SetLocalClearance(mm(.13)); z.SetMinThickness(mm(.15)); z.SetAssignedPriority(5); z.SetPadConnection(pn.ZONE_CONNECTION_FULL); z.SetIslandRemovalMode(pn.ISLAND_REMOVAL_MODE_ALWAYS); z.SetZoneName(net); b.Add(z)
pn.ZONE_FILLER(b).Fill(b.Zones())
# more vias where the path changes sides, only where every layer has room and no pad is hit
other=lambda net,l:[t.GetEffectiveShape(l) for t in b.GetTracks() if t.IsOnLayer(l) and t.GetNetname()!=net]+[p.GetEffectiveShape(l) for f in b.GetFootprints() for p in f.Pads() if p.IsOnLayer(l) and p.GetNetname()!=net]
for net in ('BAT','CELL_N'):
    Z={l:[z for z in b.Zones() if z.GetZoneName()==net and z.IsOnLayer(l)][0].GetFilledPolysList(l) for l in (pn.F_Cu,pn.B_Cu)}; O={l:other(net,l) for l in (pn.F_Cu,pn.In1_Cu,pn.In2_Cu,pn.B_Cu)}; n=0
    holes=[t.GetPosition() for t in b.GetTracks() if t.GetClass()=='PCB_VIA']; pads=[p.GetEffectiveShape(l) for f in b.GetFootprints() for p in f.Pads() for l in (pn.F_Cu,pn.B_Cu) if p.IsOnLayer(l)]
    for i in range(0,170):
        for j in range(0,140):
            q=V(33.4+i*.05,14.2+j*.05); c=pn.SHAPE_CIRCLE(q,mm(.225))
            if n>=2 or any((q-h).EuclideanNorm()<mm(.62) for h in holes) or any(s.Collide(c,mm(.05)) for s in pads): continue
            if any(not Z[l].Collide(pn.VECTOR2I(q.x+dx,q.y+dy)) for l in Z for dx,dy in ((mm(.2),0),(-mm(.2),0),(0,mm(.2)),(0,-mm(.2)))): continue
            if any(s.Collide(c,mm(.14)) for l in O for s in O[l]): continue
            v=pn.PCB_VIA(b); v.SetPosition(q); r=[t for t in b.GetTracks() if t.GetClass()=='PCB_VIA'][0]; v.SetDrill(r.GetDrill()); v.SetWidth(r.GetWidth(pn.F_Cu)); v.SetNet(b.FindNet(net)); b.Add(v); holes.append(q); n+=1
    print(net,'extra vias',n)
from edge_copper import refill; refill(b); pn.SaveBoard(sys.argv[1],b); print('cell copper added')
