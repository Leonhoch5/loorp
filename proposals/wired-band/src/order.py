"""order files for the two trial boards. Writes only in ../order. Run with KiCad's python, K set by hardware/env.sh. The production files in hardware/ are not read or changed."""
import csv,glob,math,os,subprocess,zipfile,collections
import pcbnew as pn
os.chdir(os.path.dirname(os.path.abspath(__file__))); K=os.environ['K']; O='../order'; T='/tmp/loorp/order'
# light sensor: PD70-01C's drawing could not be read. BPW34S-Z is the part this footprint was drawn for, cathode = wide lead = pad 1
SWAP={'C131196':('C67891','BPW34S-Z')}
# turn between KiCad's zero and JLCPCB's zero, per part number. R = somebody reported it for this very part or family, G = guess. All must be compared with the preview
TURN={'C15127':(180,'R'),'C7420339':(180,'G'),'C5446':(180,'G'),'C202311':(180,'G'),'C22392482':(180,'G'),'C7420322':(180,'G'),
      'C7377':(-90,'R'),'C2052951':(-90,'R'),'C77540':(-90,'R'),'C11360':(-90,'G'),'C2919014':(-90,'G'),'C2866191':(-90,'G'),'C2877557':(0,'G'),
      'C2965582':(0,'G'),'C67891':(0,'G'),'C283540':(0,'G')}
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
def go(n,pcb,bom,layers,W,H):
    D=f'{O}/{n}'; g=f'{T}/{n}'; subprocess.run(['rm','-rf',g]); os.makedirs(g); os.makedirs(D,exist_ok=True); run=lambda *a: subprocess.run([K,*a],check=True,capture_output=True)
    run('pcb','export','gerbers',pcb,'-o',g+'/','-l',layers,'--subtract-soldermask','--no-x2'); run('pcb','export','drill',pcb,'-o',g+'/','--excellon-separate-th')
    fs=[f for f in sorted(glob.glob(g+'/*')) if not f.endswith('.gbrjob')]
    with zipfile.ZipFile(f'{D}/loorp_{n}_gerbers.zip','w',zipfile.ZIP_DEFLATED) as z:
        for f in fs: z.writestr(zipfile.ZipInfo(os.path.basename(f),(2026,12,28,0,0,0)),open(f,'rb').read(),zipfile.ZIP_DEFLATED)
    run('pcb','export','pos',pcb,'-o',T+'/pos.csv','--format','csv','--units','mm','--side','front')
    pos={r['Ref']:r for r in csv.DictReader(open(T+'/pos.csv'))}; parts=collections.OrderedDict(); L={}
    for r in csv.DictReader(open(bom)):
        if r['Fitted by']!='JLCPCB': continue
        l,m=SWAP.get(r['LCSC'],(r['LCSC'],r['MPN'])); e=parts.setdefault(l,[r['Value'] if l==r['LCSC'] else m,[],r['Footprint'],m])
        for x in r['Reference'].split(): e[1].append(x); L[x]=l
    with open(f'{D}/loorp_{n}_BOM.csv','w',newline='') as f: csv.writer(f).writerows([['Comment','Designator','Footprint','JLCPCB Part #','MPN']]+[[v,','.join(sorted(r)),fp,l,m] for l,(v,r,fp,m) in parts.items()])
    rows=[[x,f"{float(pos[x]['PosX']):.3f}mm",f"{float(pos[x]['PosY']):.3f}mm",'Top',f"{(float(pos[x]['Rot'])+TURN.get(L[x],(0,))[0])%360:g}"] for x in sorted(L)]
    with open(f'{D}/loorp_{n}_CPL.csv','w',newline='') as f: csv.writer(f).writerows([['Designator','Mid X','Mid Y','Layer','Rotation']]+rows)
    b=pn.LoadBoard(pcb); on={p.GetReference() for p in b.GetFootprints() if not p.IsFlipped() and not p.IsExcludedFromBOM()}
    hot={x for x in L if L[x] in TURN or x[0]=='D' or x.startswith('LED')}; svg(b,hot,f'{D}/check_directions.png',W,H)
    print(n,'layers in zip',len(fs),'| parts',len(rows),'kinds',len(parts),'| on the board but not in the list:',sorted(on-set(L)))
if __name__=='__main__':
    c='F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts'
    go('wired_band','../board/loorp_wired_band.kicad_pcb','../bom_band.csv',c,38,22)
    go('charging_head','../head/loorp_charging_head.kicad_pcb','../bom_head.csv',c.replace('In1.Cu,In2.Cu,',''),22,13)
