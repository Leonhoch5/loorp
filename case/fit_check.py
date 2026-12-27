"""puts the real boards (KiCad STEP), cells, motor and coils into the case and looks for collisions"""
import sys,itertools; from case import *
def load(f,dx,dy,z0,flip):
    s=cq.importers.importStep(f); 
    if flip: s=s.rotate((0,0,0),(1,0,0),180)
    bb=s.val().BoundingBox() if len(s.vals())==1 else cq.Compound.makeCompound(s.vals()).BoundingBox()
    return s,bb
def place(path,flip,w,h,zref):
    v=cq.importers.importStep(path).vals(); c=cq.Compound.makeCompound(v)
    # page origin: board corner at (100,-100); board top copper at z = thickness
    c=c.translate(cq.Vector(-100-w/2,100+h/2,0))
    if flip: c=c.rotate(cq.Vector(0,0,0),cq.Vector(1,0,0),180)
    return c.translate(cq.Vector(0,0,zref))
band=place('/tmp/loorp/band.step',True,PW,PH,Z_BOARD+T_BOARD)
# seen from the skin side the pack is mirrored: its board lies with parts up, y turns round
pk=place('/tmp/loorp/pack.step',False,KW,KH,Z_KB)
B=band.BoundingBox(); print('band board x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f'%(B.xmin,B.xmax,B.ymin,B.ymax,B.zmin,B.zmax)); B=pk.BoundingBox(); print('pack board x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f'%(B.xmin,B.xmax,B.ymin,B.ymax,B.zmin,B.zmax))
C=lambda w:w.val()
parts={'band board':band,'pod_shell':C(shell()),'pod_skin_plate':C(plate()),
 'band cell':C(box(px(14.9),px(35.2),-10.1,10.1,Z_CELL,Z_CELL+4.0)),'motor':C(cq.Workplane('XY',origin=(px(10.6),0,Z_CELL)).circle(4.05).extrude(3.0)),
 'band ferrite+coil':C(rr(29.4,19.4,3.5,Z_FER,Z_FER+T_FER+T_COIL-.05).translate((COILX,0,0)))}
pack={'pack board':pk,'pack_base':C(pack_base()),'pack_lid':C(pack_lid()),'pack cell':C(box(kx(9.5),kx(40.0),-12.6,12.6,Z_KP+1.95,Z_KP+1.95+5.0)),'pack coil+ferrite':C(rr(29.6,20.0,3,Z_KC,Z_KC+T_TX+T_FER).translate((COILX,0,0)))}
strap=C(box(-OW/2,OW/2,-10,10,Z_TOP,Z_TOP+STRAP-.05))
def vol(a,b):
    try:
        i=a.intersect(b); return sum(s.Volume() for s in i.Solids())
    except Exception as e: return -1
bad=0
allp={**parts,**pack,'strap':strap}
for (n,a),(m,b) in itertools.combinations(allp.items(),2):
    A,Bb=a.BoundingBox(),b.BoundingBox()
    if A.xmin>Bb.xmax or Bb.xmin>A.xmax or A.ymin>Bb.ymax or Bb.ymin>A.ymax or A.zmin>Bb.zmax or Bb.zmin>A.zmax: continue
    v=vol(a,b)
    if abs(v)>1e-3:
        i=a.intersect(b); q=i.BoundingBox(); print(f'COLLISION {n} / {m}: {v:.3f} mm3 at x {q.xmin:.1f}..{q.xmax:.1f} y {q.ymin:.1f}..{q.ymax:.1f} z {q.zmin:.2f}..{q.zmax:.2f}'); bad+=1
print('collisions',bad)
# sliding on, from -x to 0
for d in (-32,-26,-20,-12,-6,-3,-1.5,0):
    print('slide %6.1f mm: pack base against pod %.3f mm3'%(d,vol(parts['pod_shell'],pack['pack_base'].translate(cq.Vector(d,0,0)))))
lift=pack['pack_base'].translate(cq.Vector(0,0,.8)); print('pulled up by 0.8 mm: rails hold, overlap %.2f mm3'%vol(parts['pod_shell'],lift))
print('coil to coil centres: %.2f mm'%(Z_KC+T_TX/2-(Z_FER+T_FER+T_COIL/2)))
