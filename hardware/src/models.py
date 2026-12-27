"""adds 3D models that KiCad's library lacks, for renders and the STEP file only"""
import sys,pcbnew as pn
b=pn.LoadBoard(sys.argv[1])
for f in b.GetFootprints():
    n=f.GetFPIDAsString()
    def setm(path,off=(0,0,0),rot=(0,0,0),sc=(1,1,1)):
        ms=f.Models(); ms.clear(); m=pn.FP_3DMODEL(); m.m_Filename=path; m.m_Offset=pn.VECTOR3D(*off); m.m_Rotation=pn.VECTOR3D(*rot); m.m_Scale=pn.VECTOR3D(*sc); ms.append(m)
    M='${KICAD10_3DMODEL_DIR}/'
    if 'QFN-48' in n: setm(M+'Package_DFN_QFN.3dshapes/UQFN-48-1EP_6x6mm_P0.4mm_EP4.45x4.45mm.step')
    if 'BPW34S' in n: setm('${KIPRJMOD}/../3d/PD70-01C.step',rot=(0,0,180))
    if 'TYPE-C-31-M-17' in n: setm('${KIPRJMOD}/../3d/USB-C-6P.step')
pn.SaveBoard(sys.argv[1],b)
