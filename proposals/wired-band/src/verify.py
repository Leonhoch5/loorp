"""measures the finished board: antenna, cell, motor, contacts, assembly, current paths. Run with KiCad's python: verify.py > ../board/verify.txt"""
import sys, pcbnew as pn, itertools, math, os
b=pn.LoadBoard(sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'../board/loorp_wired_band.kicad_pcb')); M=1e6; X=lambda p:(p.x/M-100,p.y/M-100)
CELL=(15.3,.75,40.3,21.25); MOTOR=(10.6,13.5,4.05); L={pn.F_Cu:'top (skin side)',pn.In1_Cu:'inner 1',pn.In2_Cu:'inner 2',pn.B_Cu:'cell side'}
bb=b.GetBoardEdgesBoundingBox(); print(f'BOARD {bb.GetWidth()/M-.05:.1f} x {bb.GetHeight()/M-.05:.1f} mm, {b.GetCopperLayerCount()} layers, {b.GetDesignSettings().GetBoardThickness()/M:.1f} mm thick')
F=list(b.GetFootprints()); fit=[f for f in F if not f.IsExcludedFromBOM() and not f.IsDNP()]; print(f'{len(fit)} parts to fit; on the cell side by hand: {[f.GetReference() for f in fit if f.IsFlipped()]}')
ae=b.FindFootprintByReference('AE1'); acu=[(g,l) for g in list(ae.GraphicalItems())+list(ae.Pads()) for l in L if g.IsOnLayer(l)]
print('\nANTENNA'); bad=0; near={}
def shapes():
    for t in b.GetTracks():
        for l in L:
            if t.IsOnLayer(l): yield t.GetNetname(),('via' if t.GetClass()=='PCB_VIA' else 'track'),l,t.GetEffectiveShape(l),t
    for f in F:
        if f.GetReference()=='AE1': continue
        for p in f.Pads():
            for l in L:
                if p.IsOnLayer(l): yield p.GetNetname(),f.GetReference()+'.'+p.GetNumber(),l,p.GetEffectiveShape(l),p
S=list(shapes()); ax=max(g.GetBoundingBox().GetRight() for g,l in acu)/M-100; print(f'   antenna copper reaches x = {ax:.2f} mm; keep-out for ground up to x = 5.85 mm')
def bbx(o): r=o.GetBoundingBox(); return r.GetLeft()/M-100
for n,w,l,s,o in S:
    if w!='track' and bbx(o)<5.85 and n not in('RF2',): bad+=1; print('   IN THE KEEP-OUT:',w,n,L[l],round(bbx(o),2))
    if w=='track' and bbx(o)<5.85 and n not in('RF2','GND'): bad+=1; print('   TRACK IN THE KEEP-OUT:',n,L[l],round(bbx(o),2))
for z in b.Zones():
    if z.GetIsRuleArea(): continue
    for l in L:
        if z.IsOnLayer(l) and z.HasFilledPolysForLayer(l):
            q=z.GetFilledPolysList(l).BBox(); 
            if q.GetLeft()/M-100<5.8: bad+=1; print('   PLANE IN THE KEEP-OUT',L[l],round(q.GetLeft()/M-100,2))
print('   copper of other nets in the keep-out:',bad)
def gap(p,q): return max(0,max(p[0]-q[2],q[0]-p[2],0)**2+max(p[1]-q[3],q[1]-p[3],0)**2)**.5
A=(.53,4.08,6.57,19.67)
for n,r in (('memory chip U4, body and legs',(8.4,.35,14.0,9.25)),('motor',(6.55,9.45,14.65,17.55)),('nearest charging magnet (steel-like)',(12.1,22.5,16.1,24.5)),('nearest contact',(17.6,22.5,20.0,24.5)),('cell',CELL)): print(f'   {n}: {gap(A,r):.1f} mm from the antenna outline')
print('\nCELL (board area x %.1f to %.1f, y %.1f to %.1f; free height 5.5 mm)'%(CELL[0],CELL[2],CELL[1],CELL[3]))
u=[f.GetReference() for f in F if f.IsFlipped() and f.GetReference()!='AE1' and any(CELL[0]<X(p.GetPosition())[0]<CELL[2] for p in f.Pads())]; print('   parts or bare pads of the cell side under the cell:',u or 'none')
print('   vias under the cell (must be covered with solder mask, plus one layer of polyimide tape):',sum(1 for t in b.GetTracks() if t.GetClass()=='PCB_VIA' and CELL[0]<X(t.GetPosition())[0]<CELL[2]))
th=[f.GetReference() for f in F for p in f.Pads() if p.HasHole() and CELL[0]<X(p.GetPosition())[0]<CELL[2]]; print('   plated holes with pins that could poke into the cell:',sorted(set(th)) or 'none')
print('\nMOTOR'); print('   pads under the motor (only test pads, used before it is glued):',[f.GetReference() for f in F if f.IsFlipped() and f.GetReference()[0] in 'TJ' and any(math.hypot(X(p.GetPosition())[0]-MOTOR[0],X(p.GetPosition())[1]-MOTOR[1])<MOTOR[2]+.5 for p in f.Pads())])
print('\nASSEMBLY'); top=[(f.GetReference(),p) for f in fit if not f.IsFlipped() for p in f.Pads() if p.IsOnLayer(pn.F_Cu)]; g=[]
for (r,p),(s,q) in itertools.combinations(top,2):
    if r==s or (p.GetPosition()-q.GetPosition()).EuclideanNorm()>4*M: continue
    a,c=p.GetEffectivePolygon(pn.F_Cu,pn.ERROR_INSIDE),q.GetEffectivePolygon(pn.F_Cu,pn.ERROR_INSIDE)
    d=min(a.Outline(0).Distance(c.Outline(0).CPoint(i)) for i in range(c.Outline(0).PointCount())); d=min(d,min(c.Outline(0).Distance(a.Outline(0).CPoint(i)) for i in range(a.Outline(0).PointCount()))); g.append((d/M,r,s))
g.sort(); print('   smallest pad gaps between two parts (mm):',[(round(d,2),r,s) for d,r,s in g[:8]]); print('   pairs closer than 0.20 mm:',sum(d<.2 for d,_,_ in g))
e=[(min(X(p.GetPosition())[0]-p.GetBoundingBox().GetWidth()/2/M, X(p.GetPosition())[1]-p.GetBoundingBox().GetHeight()/2/M, bb.GetWidth()/M-X(p.GetPosition())[0]-p.GetBoundingBox().GetWidth()/2/M, bb.GetHeight()/M-X(p.GetPosition())[1]-p.GetBoundingBox().GetHeight()/2/M),r) for r,p in top]; print('   pad nearest to the board edge:',min(e)[1],round(min(e)[0],2),'mm')
print('\nCURRENT PATHS (33 mA charging, 120 mA short peaks from the cell; BAT and CELL_N also have copper areas, src/cell_copper.py)')
for n in ('VIN','VF','VP','VCHG','VBAT','BAT','CELL_N','VSYS'):
    w=[t.GetWidth()/M for t in b.GetTracks() if t.GetNetname()==n and t.GetClass()!='PCB_VIA']; le=sum(t.GetLength()/M for t in b.GetTracks() if t.GetNetname()==n and t.GetClass()!='PCB_VIA'); print(f'   {n}: {le:.0f} mm of track, narrowest {min(w):.2f} mm' if w else f'   {n}: no track')
print('   0.15 mm wide, 35 um thick copper: about 3.3 mOhm per mm; 33 mA over 30 mm drops 3 mV')
P=lambda r:X(b.FindFootprintByReference(r).GetPosition()); d=lambda a,c:math.dist(P(a),P(c))
print('\nHEAT SENSORS'); print(f"   U7 (board, 50 C) to charger U2 {d('U7','U2'):.1f} mm, to diode D2 {d('U7','D2'):.1f} mm, to switch Q7 {d('U7','Q7'):.1f} mm\n   TH3 (skin side) to D7 (skin sensor of the processor) {d('TH3','D7'):.1f} mm, to U2 {d('TH3','U2'):.1f} mm")
print(f'\nTracks {sum(1 for t in b.GetTracks() if t.GetClass()!="PCB_VIA")}, vias {sum(1 for t in b.GetTracks() if t.GetClass()=="PCB_VIA")}')
