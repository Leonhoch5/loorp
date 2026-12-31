"""place and number of every pad with a number, for check_gerbers.py. usage: dump_pads.py board.kicad_pcb out.json (KiCad's python)"""
import pcbnew as pn,json,sys
b=pn.LoadBoard(sys.argv[1]);o=[]
for f in b.GetFootprints():
    for p in f.Pads():
        if not p.GetNumber(): continue
        c=p.GetPosition(); s='F' if p.IsOnLayer(pn.F_Cu) else 'B'; o.append([f.GetReference(),p.GetNumber(),s,c.x/1e6,c.y/1e6,p.HasHole()])
json.dump(o,open(sys.argv[2],'w'))
