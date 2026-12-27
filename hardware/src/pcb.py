"""builds the KiCad board from the part list: outline, placement, planes, keep-outs. Run with KiCad's python."""
import sys,os,importlib,json
import pcbnew as pn
FP=os.environ.get('KICAD10_FOOTPRINT_DIR','/opt/lt/squashfs-root/share/kicad/footprints')
mm=pn.FromMM; V=lambda x,y: pn.VECTOR2I(mm(x+100),mm(y+100))
def add_net(b,n):
    q=b.FindNet(n)
    if q is None: q=pn.NETINFO_ITEM(b,n); b.Add(q)
    return b.FindNet(n)
def build(mod,out,W,H,rad,thick,layers=4,keep=None,holes=(),extra=None):
    m=importlib.import_module(mod); 
    if os.path.exists(out): os.remove(out)
    b=pn.CreateEmptyBoard(); b.SetCopperLayerCount(layers)
    ds=b.GetDesignSettings(); ds.SetBoardThickness(mm(thick)); ds.m_SolderMaskMinWidth=0
    # outline
    def seg(x1,y1,x2,y2):
        s=pn.PCB_SHAPE(b,pn.SHAPE_T_SEGMENT); s.SetStart(V(x1,y1)); s.SetEnd(V(x2,y2)); s.SetLayer(pn.Edge_Cuts); s.SetWidth(mm(.05)); b.Add(s)
    def arc(x1,y1,xm,ym,x2,y2):
        s=pn.PCB_SHAPE(b,pn.SHAPE_T_ARC); s.SetArcGeometry(V(x1,y1),V(xm,ym),V(x2,y2)); s.SetLayer(pn.Edge_Cuts); s.SetWidth(mm(.05)); b.Add(s)
    k=rad*(1-2**-.5); r=rad
    seg(r,0,W-r,0);seg(W,r,W,H-r);seg(W-r,H,r,H);seg(0,H-r,0,r)
    arc(0,r,k,k,r,0);arc(W-r,0,W-k,k,W,r);arc(W,H-r,W-k,H-k,W-r,H);arc(r,H,k,H-k,0,H-r)
    import subprocess,re
    sch=out.replace('.kicad_pcb','.kicad_sch'); subprocess.run([os.environ['K'],'sch','export','netlist',sch,'-o','/tmp/loorp/n.net','--format','kicadsexpr'],check=True,capture_output=True)
    NCN={}
    for blk in re.split(r'\(net\s*\(code',open('/tmp/loorp/n.net').read())[1:]:
        nm=re.search(r'\(name "([^"]*)"',blk)[1]
        if nm.startswith('unconnected'):
            for r_,p_ in re.findall(r'\(node\s*\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)',blk): NCN[r_,p_]=nm
    from schgen import U
    for p in m.P:
        lib,n=p['fp'].split(':'); f=pn.FootprintLoad(f"{'../lib' if lib=='loorp' else FP}/{lib}.pretty",n)
        if f is None: raise SystemExit('no footprint '+p['fp'])
        f.SetFPID(pn.LIB_ID(lib,n)); f.SetReference(p['ref']); f.SetValue(p['val']); x,y,*a=p['pcb']; a=a[0] if a else 0
        f.SetPath(pn.KIID_PATH('/'+U(m.sheet().name,p['ref'],1)))
        b.Add(f); f.SetPosition(V(x,y))
        if p.get('side')=='B': f.Flip(V(x,y),pn.FLIP_DIRECTION_TOP_BOTTOM)
        f.SetOrientationDegrees(a)
        for q in f.Pads():
            net=p['nets'].get(q.GetNumber())
            if q.GetNumber()=='': continue
            if net: q.SetNet(add_net(b,net))
            else:
                nm=NCN.get((p['ref'],q.GetNumber()));
                if nm: q.SetNet(add_net(b,nm))
        f.Reference().SetVisible(False); f.Value().SetVisible(False)
        for it in f.GraphicalItems():
            if it.GetLayer() in (pn.F_SilkS,pn.B_SilkS) and p['ref'][0] in 'RCL' and p['ref'][:3]!='LED': pass
        if p.get('dnp'): f.SetDNP(True)
        f.SetExcludedFromBOM(p.get('bom',True) is False or bool(p.get('dnp'))); f.SetExcludedFromPosFiles(p.get('bom',True) is False or bool(p.get('dnp')))
        f.SetField('LCSC',p.get('lcsc','')); f.SetField('MPN',p.get('mpn','')); f.SetField('Datasheet','')
        for fl in f.GetFields():
            if fl.GetName() not in('Reference','Value'): fl.SetVisible(False)
    def zone(net,layer,pts,prio=0,clr=.2,rule=False,name=''):
        z=pn.ZONE(b); 
        if rule:
            z.SetIsRuleArea(True); z.SetDoNotAllowZoneFills(True); z.SetDoNotAllowTracks(False); z.SetDoNotAllowVias(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
            ls=pn.LSET(); [ls.addLayer(l) for l in layer]; z.SetLayerSet(ls)
        else: z.SetLayer(layer); z.SetNet(add_net(b,net))
        z.Outline().NewOutline(); [z.Outline().Append(V(*p)) for p in pts]
        z.SetLocalClearance(mm(clr)); z.SetMinThickness(mm(.15)); z.SetAssignedPriority(prio); z.SetThermalReliefGap(mm(.2)); z.SetThermalReliefSpokeWidth(mm(.25)); z.SetIslandRemovalMode(pn.ISLAND_REMOVAL_MODE_ALWAYS)
        if name: z.SetZoneName(name)
        b.Add(z); return z
    full=[(.3,.3),(W-.3,.3),(W-.3,H-.3),(.3,H-.3)]
    cu=[pn.F_Cu,pn.In1_Cu,pn.In2_Cu,pn.B_Cu] if layers==4 else [pn.F_Cu,pn.B_Cu]
    if keep: zone('',cu,keep,rule=True,name='antenna')
    for t,x,y,sz,side,*a in getattr(m,'SILK',[]):
        q=pn.PCB_TEXT(b); q.SetText(t); q.SetPosition(V(x,y)); q.SetTextSize(pn.VECTOR2I(mm(sz),mm(sz))); q.SetTextThickness(mm(max(.1,sz*.15))); q.SetLayer(pn.B_SilkS if side=='B' else pn.F_SilkS); q.SetMirrored(side=='B'); q.SetTextAngleDegrees(a[0] if a else 0); b.Add(q)
    b._zone=zone; b._full=full; b._cu=cu
    if extra: extra(b,zone,V)
    zone('GND',cu[1] if layers==4 else cu[-1],full,name='GND')
    pn.SaveBoard(out,b)
    import proj; proj.write(os.path.dirname(out),os.path.basename(out)[:-10])
    return b
def track(b,net,pts,w,layer=None):
    layer=pn.F_Cu if layer is None else layer
    for p,q in zip(pts[:-1],pts[1:]):
        t=pn.PCB_TRACK(b); t.SetStart(V(*p)); t.SetEnd(V(*q)); t.SetWidth(mm(w)); t.SetLayer(layer); t.SetNet(add_net(b,net)); t.SetLocked(True); b.Add(t)
def via(b,net,x,y,d=.45,h=.3):
    v=pn.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetWidth(mm(d)); v.SetDrill(mm(h)); v.SetNet(add_net(b,net)); v.SetLocked(True); b.Add(v)
if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='pack':
    def ex2(b,zone,V):
        for i in (-1,0,1):
            for j in (-1,0,1): via(b,'GND',16.5+i*.75,14.0+j*1.15,.6,.3)
    build('pack','../pack/loorp_pack.kicad_pcb',43,27,3,1.6,2,extra=ex2)
    sys.exit()
if __name__=='__main__':
    def ex(b,zone,V):
        for i in range(3):
            for j in range(3): via(b,'GND',13.6+(i-1)*1.4,10+(j-1)*1.4)
        P={(f.GetReference(),q.GetNumber()):(q.GetPosition().x/1e6-100,q.GetPosition().y/1e6-100) for f in b.GetFootprints() for q in f.Pads()}
        g1=P['U1','45']; g2=P['U1','31']; track(b,'GND',[g1,(g1[0],12.0)],.2); track(b,'GND',[g2,(12.0,g2[1])],.2)   # ground pins straight to the pad under the chip
        a=P['U1','30']; l1=P['L1','1']; l2=P['L1','2']; c=P['C20','1']; r1=P['R7','1']; r2=P['R7','2']
        track(b,'ANT',[a,(l1[0],a[1]),l1],.25)
        track(b,'RF1',[l2,(c[0],l2[1]),c],.34); track(b,'RF1',[(c[0],l2[1]),(r1[0]+.1,r1[1])],.34)
        c1=P['C21','1']; track(b,'RF1',[c1,(c1[0],l2[1])],.25)
        c2=P['C22','1']; fx,fy=P['AE1','1']
        track(b,'RF2',[r2,(r2[0],fy),(c2[0],fy+.25),c2],.34); via(b,'RF2',r2[0],fy); track(b,'RF2',[(r2[0],fy),(fx,fy)],.5,pn.B_Cu)
        for x,y in ((P['C20','2'][0]-.65,P['C20','2'][1]+.0),(P['C21','2'][0]+.55,P['C21','2'][1]),(P['C22','2'][0]+.55,P['C22','2'][1])): via(b,'GND',x,y)
        track(b,'GND',[P['C20','2'],(P['C20','2'][0]-.65,P['C20','2'][1]+.0)],.3)
        track(b,'GND',[P['C21','2'],(P['C21','2'][0]+.55,P['C21','2'][1])],.3); track(b,'GND',[P['C22','2'],(P['C22','2'][0]+.55,P['C22','2'][1])],.3)
        track(b,'GND',[P['AE1','2'],(7.0,P['AE1','2'][1])],.5,pn.B_Cu)
        track(b,'+3V3',[P['U1','36'],(P['C13','1'][0],P['U1','36'][1]),P['C13','1']],.2); track(b,'LED_RS',[P['R18','1'],P['R19','1']],.3)
        x1,x2=P['Y1','1'],P['Y1','3']; a,c=P['U1','34'],P['U1','35']; k=P['C16','1']; k2=P['C17','1']
        track(b,'XC1',[a,(a[0]-.6,11.5),(x1[0],11.5),x1],.15); track(b,'XC1',[(x1[0],11.5),(k[0]+.3,11.5),k],.15)
        track(b,'XC2',[c,(c[0]-.72,c[1]),(c[0]-.72,x2[1]-.8),x2],.15); track(b,'XC2',[x2,(x2[0],k2[1]-.2),k2],.15)
    build('band','../band/loorp_band.kicad_pcb',36,22,3.5,.8,4,[(0,0),(5.85,0),(5.85,22),(0,22)],extra=ex)
