"""builds the trial board with the project's own board builder (hardware/src/pcb.py, unchanged). Run with KiCad's python."""
import sys, os, re, textwrap
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path[:0]=[HERE,os.path.join(HERE,'../../../hardware/src')]; sys.dont_write_bytecode=True
import wband, pcb, pcbnew as pn, proj
from pcb import *
src=open(os.path.join(HERE,'../../../hardware/src/pcb.py')).read(); i=src.rindex('    def ex(b,zone,V):'); j=src.rindex("    build('band'")
ex_src=textwrap.dedent(src[i:j]); assert '10+(j-1)*1.4' in ex_src
cut="; track(b,'LED_RS',[P['R18','1'],P['R19','1']],.3)"; assert cut in ex_src      # R19 is gone
exec(ex_src.replace('10+(j-1)*1.4','10.75+(j-1)*1.0').replace(cut,''))   # the pads of the memory chip lie behind the upper row of vias     # radio, crystal and ground tracks exactly as on today's board
_ex=ex
def ex(b,zone,V):
    _ex(b,zone,V); P={(f.GetReference(),q.GetNumber()):(q.GetPosition().x/1e6-100,q.GetPosition().y/1e6-100) for f in b.GetFootprints() for q in f.Pads()}
    cx,cy=P['U8','15']                                  # latch: its ground pins go to the pad under the chip, two vias there
    for n in ('7','11','12'):
        x,y=P['U8',n]; track(b,'GND',[(x,y),(cx+(.35 if x>cx+1 else -.35 if x<cx-1 else 0),cy+max(-.55,min(.55,y-cy)))],.2)
    via(b,'GND',cx,cy-.4); via(b,'GND',cx,cy+.4)
    track(b,'GND',[(15.4,15.08),(15.4,14.7)],.25)       # the ground of C11 and C14 hung on a neck of 0.05 mm
_ex2=ex
def ex(b,zone,V):
    """neighbouring ground pads are joined, so that they share one way down"""
    _ex2(b,zone,V); g=[q for f in b.GetFootprints() for q in f.Pads() if q.GetNetname()=='GND' and q.IsOnLayer(pn.F_Cu) and not q.HasHole() and max(q.GetSize().x,q.GetSize().y)<1.2e6 and f.GetReference() not in('U1','U8')]
    allp=[q for f in b.GetFootprints() for q in f.Pads() if q.IsOnLayer(pn.F_Cu)]+[t for t in b.GetTracks() if t.IsOnLayer(pn.F_Cu)]; n=0
    for i,p in enumerate(g):
        for q in g[i+1:]:
            if p.GetParentFootprint()==q.GetParentFootprint() or (p.GetPosition()-q.GetPosition()).EuclideanNorm()>1.15e6: continue
            sh=pn.SHAPE_SEGMENT(p.GetPosition(),q.GetPosition(),mm(.25))
            if any(z.GetNetname()!='GND' and z.GetEffectiveShape(pn.F_Cu).Collide(sh,mm(.14)) for z in allp): continue
            track(b,'GND',[(p.GetPosition().x/1e6-100,p.GetPosition().y/1e6-100),(q.GetPosition().x/1e6-100,q.GetPosition().y/1e6-100)],.25); n+=1
    print('ground pads joined:',n)
_ex3=ex
def ex(b,zone,V):
    """clear marks for the assembly: a dot beside pin 1 of U8 and U6 (their own marks are partly cut off by neighbours), K = cathode of the light sensors"""
    _ex3(b,zone,V)
    for x,y in((32.29,2.44),(25.62,16.11)):
        q=pn.PCB_SHAPE(b); q.SetShape(pn.SHAPE_T_CIRCLE); q.SetCenter(V2(x,y)); q.SetEnd(V2(x+.11,y)); q.SetFilled(True); q.SetWidth(mm(.1)); q.SetLayer(pn.F_SilkS); b.Add(q)
V2=lambda x,y: pn.VECTOR2I(mm(100+x),mm(100+y))
OUT='../board/loorp_wired_band.kicad_pcb'
_w=proj.write; proj.write=lambda d,n: _w(d,n,power=('VBAT','VIN','VF','VP','VSYS','VCHG','MOT_N','LG','LED_COM','BAT','CELL_N'))
build('wband',OUT,42,22,3.5,1.0,4,[(0,0),(5.85,0),(5.85,22),(0,22)],extra=ex)
t=open('../board/fp-lib-table').read(); open('../board/fp-lib-table','w').write(t.replace('  (lib (name "loorp")','  (lib (name "Fuse")(type "KiCad")(uri "${KICAD10_FOOTPRINT_DIR}/Fuse.pretty")(options "")(descr ""))\n  (lib (name "loorp")'))
t=open('../board/sym-lib-table').read(); open('../board/sym-lib-table','w').write(t.replace('  (lib (name "loorp")',''.join(f'  (lib (name "{l}")(type "KiCad")(uri "${{KICAD10_SYMBOL_DIR}}/{l}.kicad_symdir")(options "")(descr ""))\n' for l in ('Comparator','Diode'))+'  (lib (name "loorp")'))
