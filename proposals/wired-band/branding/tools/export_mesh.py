"""tessellates the engineering CAD (case/wired_case.py, unchanged) for the renders. /opt/lt/cq/bin/python3.12 export_mesh.py out_folder"""
import sys, os, json; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE+'/../../case'); sys.dont_write_bytecode=True
import numpy as np, wired_case as W, cadquery as cq; from wired_case import *
O=sys.argv[1]; os.makedirs(O,exist_ok=True); P=W.solids(); Q=W.headparts(); comp=lambda s: s.vals()[0] if len(s.vals())==1 else cq.Compound.makeCompound(s.vals())
S={'shell':W.shell(),'logo':W.logo(),'plate':W.plate(),'contact_p':P['contact +'],'contact_n':P['contact -'],'magnet_1':P['magnet N'],'magnet_2':P['magnet S'],'motor':P['motor 8 x 3'],'cover':W.cover(),
 'head_bottom':Q['head bottom'],'head_top':Q['head top'],'pin_p':W.pin(CX[0]),'pin_n':W.pin(CX[1]),'pin_p_in':Q['pin +'],'pin_n_in':Q['pin -'],'usb':Q['USB-C socket'],
 'cell':cq.Workplane('XY').newObject([box(px(15.3),px(37.3),-10.0,10.0,C.Z_CELL,C.Z_CELL+4.0).edges('|X').fillet(1.5).val()]),'sensor_1':P['film sensor 1 (J7)'],'sensor_2':P['film sensor 2 (J9)']}
# the clear resin in the three windows, flush with the skin side (README, "Light path"): the CAD holds only the openings
d=2.0; w=[(20.25+d,11,4.0,5.0),(28.75+d,11,4.0,5.0),(24.5+d,10.75,2.3,8.6)]; s=None
for x,y,a,b in w: q=cq.Workplane('XY',origin=(px(x),py(y),.0)).rect(a-.02,b-.02).extrude(C.T_PLATE).edges('|Z').fillet(.6); s=q if s is None else s.union(q)
S['windows']=s
for n,b in S.items():
    v,t=comp(b).tessellate(.008,.06); np.savez(f'{O}/{n}.npz',v=np.array([p.toTuple() for p in v],np.float32),t=np.array(t,np.int32)); print(n,len(t))
json.dump(dict(OW=OW,OH=OH,Z_TOP=Z_TOP,L=OW+2*C.LUG,SLOT=C.SLOT,SW=C.SW,RELIEF=W.RELIEF,PW=PW,PH=PH,Z_B=Z_B,Y0=Y0,XC=XC,base=h.base,z_board=h.z_board,front=h.front,hb=h.board),open(f'{O}/dims.json','w'))
