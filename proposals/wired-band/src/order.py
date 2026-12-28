"""order files for the two trial boards. Writes only in ../order. Run with KiCad's python, K set by hardware/env.sh. The production files in hardware/ are not read or changed."""
import csv,glob,json,math,os,subprocess,zipfile,collections
import pcbnew as pn
os.chdir(os.path.dirname(os.path.abspath(__file__))); K=os.environ['K']; O='../order'; T='/tmp/loorp/order'
# JLCPCB places its own library shape. Its zero angle and centre differ from KiCad's, part number by part number. jlc_footprints.json holds the pads of that
# shape for each part number, with the source. solve() turns and shifts the shape until its pads lie on ours. Nothing is guessed here.
LIB=json.load(open('jlc_footprints.json')); IDS={v['id']:k for k,v in LIB.items()}
SAME={'R_0402_1005Metric':'fafd024f554e426eb74cf4a204aa88b0','C_0402_1005Metric':'0821ed6ea50c44f4909e4be7610e4198'}      # library ID that all plain 0402 parts share (checked for every one of ours)
NOPROOF={'C965886':'LED5: no copy of the library shape found. Angle as for the other 0603 LEDs. CHECK','C516070':'fuse, works both ways round','C59461':'capacitor without polarity','C25271':'resistor'}
def solve(p,l):
    """returns turn, shift, largest pad error, error of the next best angle"""
    if l not in LIB: return 0,0.,0.,None,None
    L=LIB[l]; c=p.GetPosition(); r0=p.GetOrientationDegrees(); B=[(q.GetNumber(),(q.GetPosition().x-c.x)/1e6,(q.GetPosition().y-c.y)/1e6) for q in p.Pads() if q.GetNumber()]
    P=[(L['map'].get(n,n),x,y) for n,x,y in L['pads']]; P=[q for q in P if any(b[0]==q[0] for b in B)]; o=[]
    for a in (0,90,180,270):
        w=math.radians(-(r0+a)); G=[(n,x*math.cos(w)-y*math.sin(w),x*math.sin(w)+y*math.cos(w)) for n,x,y in P]; use=[g for g in G if g[0]=='SH'] or G      # plated holes decide when there are any
        near=lambda g,dx,dy: min(((b[1]-g[1]-dx,b[2]-g[2]-dy) for b in B if b[0]==g[0]),key=lambda v:math.hypot(*v))
        dx=dy=0.
        for _ in range(4): e=[near(g,dx,dy) for g in use]; dx+=sum(v[0] for v in e)/len(e); dy+=sum(v[1] for v in e)/len(e)
        o.append((max(math.hypot(*near(g,dx,dy)) for g in G),a,dx,dy))
    o.sort(); return o[0][1],o[0][2],o[0][3],o[0][0],o[1][0]
DOT={'D1','D2'}   # bidirectional or not, the bar is drawn at pad 1
def svg(b,refs,f,W,H):
    s=40; o=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W*s} {H*s+60}" font-family="DejaVu Sans" font-weight="bold"><rect width="100%" height="100%" fill="#fff"/><g transform="translate(0,0)"><rect x="2" y="2" width="{W*s-4}" height="{H*s-4}" rx="{3*s if W>30 else 1.5*s}" fill="#e9f2ec" stroke="#456" stroke-width="3"/>']
    lab=[]
    for p in b.GetFootprints():
        if p.IsFlipped(): continue
        r=p.GetReference(); hot=r in refs
        for q in p.Pads():
            if not q.IsOnLayer(pn.F_Cu) or not q.GetNumber(): continue
            P=q.GetEffectivePolygon(pn.F_Cu,pn.ERROR_INSIDE).Outline(0); pts=' '.join(f'{(P.CPoint(i).x/1e6-100)*s:.0f},{(P.CPoint(i).y/1e6-100)*s:.0f}' for i in range(P.PointCount()))
            o.append(f'<polygon points="{pts}" fill="{"#9aa7b0" if hot else "#d3dcd7"}"/>')
        if hot:
            one=[q for q in p.Pads() if q.GetNumber() in('1','A12')][0].GetPosition(); c=p.GetPosition()
            lab.append((r,(one.x/1e6-100)*s,(one.y/1e6-100)*s,(c.x/1e6-100)*s,(c.y/1e6-100)*s))
    for r,x,y,cx,cy in lab:
        if r!='J1': o.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="9" fill="#e00000" stroke="#fff" stroke-width="2"/>')
        fs=17; w=len(r)*12+8
        o.append(f'<rect x="{cx-w/2:.0f}" y="{cy-11:.0f}" width="{w}" height="22" rx="4" fill="#fff" fill-opacity=".88" stroke="#456"/><text x="{cx:.0f}" y="{cy+6:.0f}" font-size="{fs}" text-anchor="middle" fill="#123">{r}</text>')
    o.append(f'</g><text x="10" y="{H*s+40}" font-size="22" fill="#123">Red dot = pin 1. For diodes, LEDs and light sensors: cathode (minus).</text></svg>')
    open('/tmp/loorp/p.svg','w').write('\n'.join(o)); subprocess.run(['rsvg-convert','-w',str(W*s if W>30 else W*s*2),'/tmp/loorp/p.svg','-o',f],check=True)
def drawing(b,n,W,H,rows,f,note):
    """assembly drawing, two or more pages A4: every part with its name and pin 1, then the list"""
    s=720/W if W>30 else 30; o=['<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 842 595" font-family="DejaVu Sans"><rect width="842" height="595" fill="#fff"/>',f'<text x="40" y="34" font-size="15" font-weight="bold">{n}: assembly drawing, parts side (F.Cu), seen from above</text><text x="40" y="52" font-size="9">{note}</text><g transform="translate({(842-W*s)/2:.1f},{68})"><rect width="{W*s:.1f}" height="{H*s:.1f}" rx="{(3.5 if W>30 else 1.5)*s:.1f}" fill="#fafcfa" stroke="#000"/>']
    X=lambda v:(v/1e6-100)*s; lab=[]; fit={r[0] for r in rows}
    for p in b.GetFootprints():
        if p.IsFlipped() : continue
        r=p.GetReference(); xs=[];ys=[]
        for q in p.Pads():
            if not q.IsOnLayer(pn.F_Cu) or not q.GetNumber(): continue
            P=q.GetEffectivePolygon(pn.F_Cu,pn.ERROR_INSIDE).Outline(0); o.append('<polygon points="'+' '.join(f'{X(P.CPoint(i).x):.1f},{X(P.CPoint(i).y):.1f}' for i in range(P.PointCount()))+f'" fill="{"#c9d3dc" if r in fit else "#efe3c8"}"/>')
        for g in p.GraphicalItems():
            if g.GetLayer()==pn.F_Fab and g.GetClass()=='PCB_SHAPE' and g.GetShape()==pn.SHAPE_T_SEGMENT: a,c=g.GetStart(),g.GetEnd(); o.append(f'<line x1="{X(a.x):.1f}" y1="{X(a.y):.1f}" x2="{X(c.x):.1f}" y2="{X(c.y):.1f}" stroke="#334" stroke-width=".6"/>')
        if r not in fit: continue
        one=[q for q in p.Pads() if q.GetNumber() in('1','A12')][0].GetPosition(); c=p.GetPosition(); big=len(list(p.Pads()))>2 or r[0] in 'DYP' or r.startswith('LED')
        if big and r not in('J1','Y2'): o.append(f'<circle cx="{X(one.x):.1f}" cy="{X(one.y):.1f}" r="2.6" fill="#d00000"/>')
        w=[q.GetPosition() for q in p.Pads()]; tall=max(q.y for q in w)-min(q.y for q in w)>max(q.x for q in w)-min(q.x for q in w); lab.append(f'<text transform="translate({X(c.x):.1f},{X(c.y):.1f}) rotate({-90 if tall and not big else 0})" y="2" font-size="{7.5 if big else 5.6}" font-weight="bold" text-anchor="middle" stroke="#fff" stroke-width="1.6" paint-order="stroke">{r}</text>')
    o+=lab; o.append(f'</g><text x="40" y="{68+H*s+22:.0f}" font-size="9">Red dot = pin 1; for diodes, LEDs and light sensors = cathode. Board {W} x {H} mm. Yellowish pads stay empty.</text></svg>'); fs=['/tmp/loorp/a0.svg']; open(fs[0],'w').write(''.join(o))
    L=[rows[i:i+44] for i in range(0,len(rows),44)]
    for k in range(0,len(L),2):
        o=['<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 842 595" font-family="DejaVu Sans"><rect width="842" height="595" fill="#fff"/>',f'<text x="40" y="34" font-size="13" font-weight="bold">{n}: parts, page {k//2+1}</text>']
        for j,c in enumerate(L[k:k+2]):
            for i,r in enumerate([['Part','Value','JLCPCB no.','x mm','y mm','Angle in KiCad']]+c): o+=[f'<text x="{40+j*395+dx}" y="{54+i*11.6:.1f}" font-size="7.6" font-weight="{"bold" if i==0 else "normal"}">{v}</text>' for dx,v in zip((0,42,140,215,260,305),r)]
        o.append('</svg>'); fs.append(f'/tmp/loorp/a{len(fs)}.svg'); open(fs[-1],'w').write(''.join(o))
    subprocess.run(['rsvg-convert','-f','pdf','-o',f,*fs],check=True)
def go(n,pcb,bom,layers,W,H,note):
    D=f'{O}/{n}'; g=f'{T}/{n}'; subprocess.run(['rm','-rf',g]); os.makedirs(g); os.makedirs(D,exist_ok=True); run=lambda *a: subprocess.run([K,*a],check=True,capture_output=True)
    run('pcb','export','gerbers',pcb,'-o',g+'/','-l',layers,'--subtract-soldermask','--no-x2'); run('pcb','export','drill',pcb,'-o',g+'/','--excellon-separate-th')
    fs=[f for f in sorted(glob.glob(g+'/*')) if not f.endswith('.gbrjob')]
    with zipfile.ZipFile(f'{D}/loorp_{n}_gerbers.zip','w',zipfile.ZIP_DEFLATED) as z:
        for f in fs: z.writestr(zipfile.ZipInfo(os.path.basename(f),(2026,12,28,0,0,0)),open(f,'rb').read(),zipfile.ZIP_DEFLATED)
    run('pcb','export','pos',pcb,'-o',T+'/pos.csv','--format','csv','--units','mm','--side','front')
    pos={r['Ref']:r for r in csv.DictReader(open(T+'/pos.csv'))}; parts=collections.OrderedDict(); L={}
    for r in csv.DictReader(open(bom)):
        if r['Fitted by']!='JLCPCB': continue
        l,m=r['LCSC'],r['MPN']; e=parts.setdefault(l,[r['Value'],[],r['Footprint'],m])
        for x in r['Reference'].split(): e[1].append(x); L[x]=l
    with open(f'{D}/loorp_{n}_BOM.csv','w',newline='') as f: csv.writer(f).writerows([['Comment','Designator','Footprint','JLCPCB Part #','MPN']]+[[v,','.join(sorted(r)),fp,l,m] for l,(v,r,fp,m) in parts.items()])
    b=pn.LoadBoard(pcb); rows=[]; A=[]
    for x in sorted(L):
        l=L[x]; q=b.FindFootprintByReference(x); t,dx,dy,e,e2=solve(q,l); dx,dy=(dx,dy) if math.hypot(dx,dy)>.1 else (0.,0.); px,py=float(pos[x]['PosX'])+dx,float(pos[x]['PosY'])-dy
        rows.append([x,f'{px:.3f}mm',f'{py:.3f}mm','Top',f"{(float(pos[x]['Rot'])+t)%360:g}"]); A.append((x,l,parts[l][0],parts[l][3],parts[l][2],float(pos[x]['Rot']),t,dx,dy,e,e2,(float(pos[x]['Rot'])+t)%360))
    json.dump(A,open(f'{T}/{n}_angles.json','w'))
    with open(f'{D}/loorp_{n}_CPL.csv','w',newline='') as f: csv.writer(f).writerows([['Designator','Mid X','Mid Y','Layer','Rotation']]+rows)
    on={p.GetReference() for p in b.GetFootprints() if not p.IsFlipped() and not p.IsExcludedFromBOM()}
    hot={x for x in L if x[0] in 'UQDYJP' or x.startswith('LED')}; svg(b,hot,f'{D}/check_directions.png',W,H)
    V={x:v for l,(v,r,fp,m) in parts.items() for x in r}; key=lambda x:(x.rstrip('0123456789'),int(x[len(x.rstrip('0123456789')):]))
    drawing(b,n,W,H,[[x,V[x],L[x],f"{float(pos[x]['PosX'])-100:.2f}",f"{-float(pos[x]['PosY'])-100:.2f}",f"{float(pos[x]['Rot']):g}"] for x in sorted(L,key=key)],f'{D}/loorp_{n}_assembly.pdf',note)
    print(n,'layers in zip',len(fs),'| parts',len(rows),'kinds',len(parts),'| on the board but not in the list:',sorted(on-set(L)))
if __name__=='__main__':
    c='F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts'
    go('wired_band','../board/loorp_wired_band.kicad_pcb','../bom_band.csv',c,38,22,'All parts on one side. U4 (memory chip, other side) is left out on purpose. 4 layers, 0.8 mm, green, lead-free HASL.')
    go('charging_head','../head/loorp_charging_head.kicad_pcb','../bom_head.csv',c.replace('In1.Cu,In2.Cu,',''),22,13,'All parts on one side. 2 layers, 1.0 mm, green, lead-free HASL. The two square pads take the spring pins later, by hand.')
