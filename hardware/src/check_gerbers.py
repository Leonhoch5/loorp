"""Independent check of the exported files. It reads the Gerber and drill files with its own small reader (no KiCad), draws the copper at 10 um per pixel,
finds which copper hangs together through the drill holes, and compares that with the net list of the SCHEMATIC.
usage: check_gerbers.py folder_with_zip name netlist.net pads.json W H    (pads.json: only place and number of each pad, from dump_pads.py)"""
import sys,os,re,json,zipfile,csv,collections
import numpy as np,cv2
from scipy import ndimage as nd
D,N,NET,PADS,W,H=sys.argv[1:7]; W=float(W);H=float(H); S=100; SH=4; F=1<<SH; M=20; bad=[]
z=zipfile.ZipFile(f'{D}/loorp_{N}_gerbers.zip'); files={n.split('-',1)[1].rsplit('.',1)[0]:z.read(n).decode() for n in z.namelist()}
px=lambda x,y:(int(round(((x-100)*S+M)*F)),int(round(((-y-100)*S+M)*F)))      # Gerber y points up, the board starts at 100/100
shape=(int(H*S)+2*M,int(W*S)+2*M)
def read(t):
    """returns [(kind, dark, geometry)] in mm"""
    ap={};out=[];cur=None;mode='1';x=y=0.;dark=True;reg=None;t=re.sub(r'G04[^*]*\*','',t);t=re.sub(r'%AM.*?%','',t,flags=re.S)
    for c in re.findall(r'%[^%]*%|[^*%]+\*',t):
        c=c.strip()
        if c.startswith('%'):
            m=re.match(r'%ADD(\d+)(\w+),([^*]*)\*%',c)
            if m: ap[int(m[1])]=(m[2],[float(v) for v in m[3].split('X')])
            elif c.startswith('%LP'): dark=c[3]=='D'
            elif not re.match(r'%(FSLAX46Y46|MOMM|T[FAOD]|LN)',c): raise SystemExit('unknown '+c)
            continue
        c=c.rstrip('*')
        if c=='G36': reg=[];continue
        if c=='G37': [out.append(('poly',dark,p)) for p in reg if len(p)>2]; reg=None;continue
        if re.fullmatch(r'D\d\d+',c): cur=int(c[1:]);continue
        if c=='G01': mode='1';continue
        if c in('G75','M02'): continue
        if c in('G02','G03'): mode=c[2];continue
        m=re.fullmatch(r'(?:G0?([123]))?(?:X(-?\d+))?(?:Y(-?\d+))?(?:I(-?\d+))?(?:J(-?\d+))?D0([123])',c)
        if not m: raise SystemExit('unknown '+c)
        nx=int(m[2])/1e6 if m[2] else x; ny=int(m[3])/1e6 if m[3] else y; d=m[6]
        if d=='1':
            pts=[(x,y),(nx,ny)]
            g=m[1] or mode; mode=g
            if g in '23':
                cx,cy=x+int(m[4] or 0)/1e6,y+int(m[5] or 0)/1e6; a0,a1=np.arctan2(y-cy,x-cx),np.arctan2(ny-cy,nx-cx); r=np.hypot(x-cx,y-cy)
                if g=='3' and a1<=a0: a1+=2*np.pi
                if g=='2' and a1>=a0: a1-=2*np.pi
                pts=[(cx+r*np.cos(a),cy+r*np.sin(a)) for a in np.linspace(a0,a1,33)]
            if reg is not None: reg[-1]+=pts[1:]
            else: out+=[('line',dark,(p,q,ap[cur])) for p,q in zip(pts,pts[1:])]
        elif d=='2':
            if reg is not None: reg.append([(nx,ny)])
        else: out.append(('flash',dark,(nx,ny,ap[cur])))
        x,y=nx,ny
    return out
def poly(img,p,v): cv2.fillPoly(img,[np.array([px(*q) for q in p],np.int32)],v,cv2.LINE_8,SH)
def disc(img,x,y,d,v): cv2.circle(img,px(x,y),int(round(d/2*S*F)),v,-1,cv2.LINE_8,SH)
def line(img,p,q,d,v):
    disc(img,*p,d,v);disc(img,*q,d,v); L=np.hypot(q[0]-p[0],q[1]-p[1])
    if L>0: nx,ny=-(q[1]-p[1])/L*d/2,(q[0]-p[0])/L*d/2; poly(img,[(p[0]+nx,p[1]+ny),(q[0]+nx,q[1]+ny),(q[0]-nx,q[1]-ny),(p[0]-nx,p[1]-ny)],v)
def flash(img,x,y,a,v):
    k,p=a
    if k=='C': disc(img,x,y,p[0],v)
    elif k=='R': poly(img,[(x-p[0]/2,y-p[1]/2),(x+p[0]/2,y-p[1]/2),(x+p[0]/2,y+p[1]/2),(x-p[0]/2,y+p[1]/2)],v)
    elif k=='O': w,h=p[:2]; d=min(w,h); e=(max(w,h)-d)/2; line(img,(x-e*(w>h),y-e*(h>w)),(x+e*(w>h),y+e*(h>w)),d,v)
    elif k=='RoundRect':
        c=[(x+p[i],y+p[i+1]) for i in(1,3,5,7)]; poly(img,c,v)
        for i in range(4): line(img,c[i],c[(i+1)%4],2*p[0],v)
    else: raise SystemExit('unknown aperture '+k)
def draw(t):
    img=np.zeros(shape,np.uint8)
    for k,dark,g in read(t):
        v=255 if dark else 0
        if k=='poly': poly(img,g,v)
        elif k=='flash': flash(img,*g,v)
        else:
            assert g[2][0]=='C',g[2]; line(img,g[0],g[1],g[2][1][0],v)
    return img
def drills(t):
    T={int(a):float(b) for a,b in re.findall(r'^T(\d+)C([\d.]+)',t,re.M)};o=[];c=None;x=y=0
    for l in t.split('%',1)[1].split('\n'):
        m=re.fullmatch(r'T(\d+)',l)
        if m: c=int(m[1]);continue
        m=re.fullmatch(r'X([-\d.]+)Y([-\d.]+)(?:G85X([-\d.]+)Y([-\d.]+))?',l)
        if m: a=[float(v) if v else None for v in m.groups()]; o.append((T[c],a[0],a[1],a[2] if a[2] is not None else a[0],a[3] if a[3] is not None else a[1]))
        elif l and l[0]=='X': raise SystemExit('unknown drill '+l)
    return o
if __name__=='__main__':
    LY=[l for l in('F_Cu','In1_Cu','In2_Cu','B_Cu') if l in files]; cu={l:draw(files[l]) for l in LY}; ER=int(os.environ.get('THIN','0'))
    if ER: cu={l:np.where(cv2.distanceTransform((v>0).astype(np.uint8),cv2.DIST_L2,5)>ER,v,0).astype(np.uint8) for l,v in cu.items()}      # copper made thinner by ER x 0.01 mm on every side: does everything still hang together?
    lab={};off=0
    for l in LY: a,n=nd.label(cu[l]>0); lab[l]=np.where(a>0,a+off,0); off+=n
    P=list(range(off+1))
    def find(a):
        while P[a]!=a: P[a]=P[P[a]];a=P[a]
        return a
    pth=drills(files['PTH']); npth=drills(files['NPTH']); ring=9
    for d,x,y,x2,y2 in pth:
        m=np.zeros(shape,np.uint8); line(m,(x,y),(x2,y2),d+.02,255); hit=set()
        for l in LY:
            v=set(np.unique(lab[l][m>0]))-{0}; hit|=v
        hit=[find(v) for v in hit]
        for v in hit[1:]: P[v]=hit[0] if v!=hit[0] else v
        for l in(LY[0],LY[-1]):                                               # ring of copper round the hole on the outer layers
            dt=cv2.distanceTransform(cu[l],cv2.DIST_L2,5) if (l,'dt') not in lab else lab[l,'dt']; lab[l,'dt']=dt; a,b=px(x,y); ring=min(ring,dt[b>>SH,a>>SH]/S-d/2)
    s=open(NET).read(); nets={}
    for m in re.split(r'\n\t*\s*\(net\s',s[s.index('(nets'):])[1:]:
        for a,b in re.findall(r'\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)',m): nets[a,b]=re.search(r'\(name "([^"]*)"\)',m)[1]
    by=collections.defaultdict(set); n=0; seen=set()
    masks={'F':draw(files['F_Mask']),'B':draw(files['B_Mask'])}; paste=draw(files['F_Paste'])
    fitted={r['Designator'] for r in csv.DictReader(open(f'{D}/loorp_{N}_CPL.csv'))}
    for ref,num,side,x,y,th in json.load(open(PADS)):
        if (ref,num) not in nets: bad.append(f'pad {ref}.{num} is not in the schematic'); continue
        a,b=px(x,-y); a>>=SH;b>>=SH; l='F_Cu' if side=='F' else 'B_Cu'; v=0 if th else lab[l][b,a]
        if th: # plated hole: take the copper beside it
            for r in range(5,90):
                q=[lab[l][min(shape[0]-1,max(0,b+dy)),min(shape[1]-1,max(0,a+dx))] for dx,dy in((r,0),(-r,0),(0,r),(0,-r))]; q=[k for k in q if k]
                if q: v=q[0];break
        seen.add((ref,num))
        if not v: bad.append(f'no copper under {ref}.{num}'); continue
        by[nets[ref,num]].add(find(v)); n+=1
        if not th and not masks[side][b,a]: bad.append(f'pad {ref}.{num} is covered by solder mask')
        if ref in fitted and side=='F' and not th and not paste[max(0,b-30):b+31,max(0,a-30):a+31].any(): bad.append(f'no solder paste on {ref}.{num}')
    own=collections.defaultdict(set)
    for k,v in by.items():
        if len(v)>1: bad.append(f'OPEN: net {k} is in {len(v)} pieces')
        for i in v: own[i].add(k)
    for i,k in own.items():
        if len(k)>1: bad.append('SHORT: '+' + '.join(sorted(k)))
    # the printed antenna AE1 joins its feed RF2 with ground and lies under solder mask, both on purpose
    ANT=[f for f in('SHORT: GND + RF2','pad AE1.1 is covered by solder mask') if f in bad]; bad=[f for f in bad if f not in ANT]
    miss=[k for k in nets if k not in seen]; 
    if miss: bad.append(f'schematic pins without a pad: {miss}')
    # smallest distance between different copper, narrowest place, distance to the edge
    gap=9
    for l in LY:
        r=np.zeros(off+1,np.int32); 
        for i in range(1,off+1): r[i]=find(i)
        a=r[lab[l]]; d,ix=nd.distance_transform_edt(a==0,return_indices=True); near=a[tuple(ix)]
        e=(near[:,1:]!=near[:,:-1])&(near[:,1:]>0)&(near[:,:-1]>0); g=(d[:,1:]+d[:,:-1])[e]; e2=(near[1:]!=near[:-1])&(near[1:]>0)&(near[:-1]>0); g2=(d[1:]+d[:-1])[e2]
        gap=min([gap]+[x.min()/S for x in(g,g2) if len(x)])
    E=[p for k,_,g in read(files['Edge_Cuts']) for p in g[:2]]; ex=[p[0] for p in E]; ey=[-p[1] for p in E]
    o=np.zeros(shape,np.uint8)
    for k,_,g in read(files['Edge_Cuts']): line(o,g[0],g[1],.02,255)
    fl=o.copy(); cv2.floodFill(fl,None,(0,0),255); inside=(fl==0); de=cv2.distanceTransform(inside.astype(np.uint8),cv2.DIST_L2,5); edge={l:de[cu[l]>0].min()/S for l in LY}
    print(f'{N}: {len(LY)} copper layers, outline {max(ex)-min(ex):.2f} x {max(ey)-min(ey):.2f} mm, plated holes {len(pth)} (smallest {min(d[0] for d in pth)} mm), other holes {len(npth)}')
    print(f'   {n} pads found, {len(by)} nets of the schematic compared')
    vias=[(x,y) for d,x,y,a,b in pth if d<=.3]; op=[sum(masks[k][px(x,y)[1]>>SH,px(x,y)[0]>>SH]>0 for x,y in vias) for k in 'FB']; print(f'   vias {len(vias)}, not covered by solder mask: parts side {op[0]} (heat pads under chips), other side {op[1]}')
    print(f'   smallest gap between different copper {gap:.3f} mm, smallest ring round a hole {ring:.3f} mm (reading accuracy 0.02)')
    print('   copper to board edge: '+', '.join(f'{l} {v:.2f}' for l,v in edge.items()),'mm')
    print('   expected because of the printed antenna:',ANT) if ANT else None
    print('   RESULT:','no open, no short, every pad free of mask and with paste' if not bad else 'PROBLEMS'); [print('     ',b) for b in bad]; sys.exit(bool(bad))
