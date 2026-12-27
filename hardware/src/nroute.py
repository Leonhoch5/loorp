"""negotiated-congestion board router. Nets may share space at first; shared space gets dearer every round until nobody shares."""
import json,sys,math,random,numpy as np,cv2,time
from numba import njit
from numba.typed import List
geo=json.load(open(sys.argv[1])); OUT=sys.argv[2]; SEED=int(sys.argv[3]) if len(sys.argv)>3 else 0; ROUNDS=int(sys.argv[4]) if len(sys.argv)>4 else 60
G=.05; NX=int(geo['W']/G)+1; NY=int(geo['H']/G)+1; NL=geo['layers']; random.seed(SEED)
nets=sorted({i['net'] for i in geo['items'] if i['net'] and i['net'][0]!='#' and not i['net'].startswith('unconnected')}); nid={n:k+1 for k,n in enumerate(nets)}; GND=nid['GND']
SH=6
def ras(polys,img=None):
    m=np.zeros((NY,NX),np.uint8) if img is None else img
    for p in polys: cv2.fillPoly(m,[np.round(np.array(p)/G*(1<<SH)).astype(np.int32)],1,shift=SH)
    return m.astype(bool)
allowT=np.zeros((NL,NY,NX),np.int16); allowV=np.zeros((NY,NX),np.int16)   # 0 free, k only net k, -1 nobody
def merge(a,m,k):
    a[m&(a==0)]=k if k else -1; a[m&(a!=0)&(a!=(k if k else -1))]=-1
for it in geo['items']:
    k=nid.get(it['net'],-1); merge(allowT[it['layer']],ras(it['t']),k); merge(allowV,ras(it['v']),k)
yy,xx=np.mgrid[0:NY,0:NX]*G
for x,y,r in geo.get('holes',[]): allowV[(xx-x)**2+(yy-y)**2<(r+.15+.27)**2]=-1
edge=ras(geo['edge']); edist=cv2.distanceTransform(np.pad(edge,1).astype(np.uint8),cv2.DIST_L2,5)[1:-1,1:-1]*G
allowT[:,edist<.27+.11]=-1; allowV[edist<.27+.28]=-1
for k in geo['keep']:
    m=ras(k['poly'])
    if k['name']=='antenna': allowT[:,m]=-1; allowV[cv2.dilate(m.astype(np.uint8),np.ones((11,11),np.uint8)).astype(bool)]=-1
# no open via holes inside small pads
for it in geo['items']:
    if it['kind']=='pad': 
        m=cv2.dilate(ras(it['raw']).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11))).astype(bool); allowV[m]=-1
# pins, grouped when they touch
pins={}
for it in geo['items']:
    k=nid.get(it['net'])
    if not k: continue
    m=ras(it['raw']); pins.setdefault(k,[]).append([it['layer'],m,it['ref'],it['kind']])
groups={}
for k,ps in pins.items():
    gs=[]
    for l,m,ref,kind in ps:
        cells=np.zeros((NL,NY,NX),bool); cells[l]=m; hit=[g for g in gs if (g[0]&cells).any() or (ref and ref in g[1] and ref!='')]
        for g in hit: cells|=g[0]; gs=[x for x in gs if x is not g]
        names=set([ref]) if ref else set()
        for g in hit: names|=g[1]
        via=kind=='via' or any(g[2] for g in hit) or (kind=='pad' and False)
        gs.append((cells,names,via))
    groups[k]=[(np.flatnonzero(c),n,v) for c,n,v in gs]
def disc(r): 
    n=int(math.ceil(r/G)); return np.array([(a,b) for a in range(-n,n+1) for b in range(-n,n+1) if (a*a+b*b)*G*G<r*r-1e-9],np.int32)
dTT=disc(.15+.13+.002); dTV=disc(.075+.225+.13+.002); dVV=disc(max(.45+.13,.3+.26)+.002)
occT=np.zeros((NL,NY,NX),np.int16); occV=np.zeros((NY,NX),np.int16); histT=np.zeros((NL,NY,NX),np.float32); histV=np.zeros((NY,NX),np.float32)
@njit(cache=True)
def stamp(occ,ys,xs,d,s):
    H,W=occ.shape
    seen=set()
    for i in range(len(ys)):
        for j in range(len(d)):
            y=ys[i]+d[j,0];x=xs[i]+d[j,1]
            if 0<=y<H and 0<=x<W:
                q=y*W+x
                if q not in seen: seen.add(q); occ[y,x]+=s
@njit(cache=True)
def astar(src,dst,anyvia,k,allowT,allowV,occT,occV,histT,histV,pf,viac,lc,NL,NY,NX,bias):
    """multi source to any dst cell (or, if anyvia, to any legal via). returns path of node ids"""
    N=NL*NY*NX; best=np.full(N+0,np.float32(1e9)); prev=np.full(N,np.int32(-1)); 
    import_heap=[(np.float32(0.),np.int32(0))]; import_heap.pop()
    isd=np.zeros(N,np.uint8)
    y0=NY;y1=0;x0=NX;x1=0
    for q in dst:
        isd[q]=1; r=q%(NY*NX); y=r//NX; x=r%NX; y0=min(y0,y);y1=max(y1,y);x0=min(x0,x);x1=max(x1,x)
    for q in src:
        best[q]=0.; heappush(import_heap,(np.float32(0.),np.int32(q)))
    A=NY*NX
    while import_heap:
        f,q=heappop(import_heap); g=best[q]; l=q//A; r=q%A; y=r//NX; x=r%NX
        h=0.
        if not anyvia:
            dy=max(y0-y,0,y-y1); dx=max(x0-x,0,x-x1); h=(max(dx,dy)+.414*min(dx,dy))*bias
        if f>g+h+1e-3: continue
        if anyvia:
            if allowV[y,x]==0 or allowV[y,x]==k:
                if occV[y,x]==0 or pf<30: 
                    # cost of the via itself decides: push a virtual end
                    c=g+occV[y,x]*pf*4+histV[y,x]
                    if c<=g+1e-6 or f>=c-1e-3: 
                        e=q; break
        elif isd[q]: e=q; break
        for a in (-1,0,1):
            for b in (-1,0,1):
                if a==0 and b==0: continue
                yy=y+a;xx=x+b
                if yy<0 or xx<0 or yy>=NY or xx>=NX: continue
                w=allowT[l,yy,xx]; n=l*A+yy*NX+xx
                if w!=0 and w!=k: continue
                st=1.414 if a and b else 1.
                c=g+st*(lc[l]+occT[l,yy,xx]*pf+histT[l,yy,xx])
                if c<best[n]-1e-4:
                    best[n]=c; prev[n]=q
                    h=0.
                    if not anyvia:
                        dy=max(y0-yy,0,yy-y1); dx=max(x0-xx,0,xx-x1); h=(max(dx,dy)+.414*min(dx,dy))*bias
                    heappush(import_heap,(np.float32(c+h),np.int32(n)))
        w=allowV[y,x]
        if (w==0 or w==k) and not anyvia:
            for m in range(NL):
                if m==l: continue
                wt=allowT[m,y,x]
                if wt!=0 and wt!=k: continue
                n=m*A+y*NX+x; c=g+viac+(occV[y,x]*pf+histV[y,x])*4+occT[m,y,x]*pf+histT[m,y,x]
                if c<best[n]-1e-4:
                    best[n]=c; prev[n]=q; h=0.
                    dy=max(y0-y,0,y-y1); dx=max(x0-x,0,x-x1); h=(max(dx,dy)+.414*min(dx,dy))*bias
                    heappush(import_heap,(np.float32(c+h),np.int32(n)))
    else: return np.empty(0,np.int32)
    out=[e]
    while prev[out[-1]]>=0: out.append(prev[out[-1]])
    return np.array(out[::-1],np.int32)
from heapq import heappush,heappop
A=NY*NX
class Net:
    def __init__(s,name,k,gs,gnd=False): s.name=name;s.k=k;s.gs=gs;s.gnd=gnd;s.paths=[];s.T=[];s.V=[]
def tracks_of(paths):
    T=[set() for _ in range(NL)];V=set()
    for p in paths:
        for q in p: T[q//A].add(q%A)
        for a,b in zip(p[:-1],p[1:]):
            if a//A!=b//A: V.add(a%A)
    return T,V
def apply(n,s):
    for l in range(NL):
        if n.T[l]:
            q=np.fromiter(n.T[l],np.int64); stamp(occT[l],q//NX,q%NX,dTT,s); 
            stamp(occV,q//NX,q%NX,dTV,s)
    if n.V:
        q=np.fromiter(n.V,np.int64)
        for l in range(NL): stamp(occT[l],q//NX,q%NX,dTV,s)
        stamp(occV,q//NX,q%NX,dVV,s)
jobs=[]
for k,gs in groups.items():
    nm=nets[k-1]
    if k==GND:
        for g in gs:
            if not g[2] and not any(x.split('.')[0][0]=='J' or x.startswith('AE') for x in g[1]) : jobs.append(Net('GND',k,[g],True))
    elif len(gs)>1: jobs.append(Net(nm,k,gs))
def span(n):
    if n.gnd: return 0
    q=np.concatenate([g[0] for g in n.gs])%A; return (q%NX).max()-(q%NX).min()+(q//NX).max()-(q//NX).min()
LC=np.array([1.,1.,1.05][:NL] if NL==3 else [1.,1.05],np.float32)
FONLY={'PDK','VREF'}
def route(n,pf):
    if n.gnd:
        p=astar(n.gs[0][0].astype(np.int64),np.empty(0,np.int64),True,n.k,allowT,allowV,occT,occV,histT,histV,pf,0.,LC,NL,NY,NX,1.)
        n.paths=[list(p)] if len(p) else []; n.T,n.V=tracks_of(n.paths)
        if len(p): n.V.add(int(p[-1])%A)
        return len(p)>0
    left=list(n.gs); c0=max(range(len(left)),key=lambda i:len(left[i][0])); tree=[left.pop(c0)[0].astype(np.int64)]; n.paths=[]; ok=True
    lc=LC.copy(); vc=22.
    if n.name in FONLY: lc=np.array([1.]+[3.]*(NL-1),np.float32); vc=80.
    while left:
        dst=np.concatenate([g[0] for g in left]).astype(np.int64)
        p=astar(np.concatenate(tree),dst,False,n.k,allowT,allowV,occT,occV,histT,histV,pf,vc,lc,NL,NY,NX,1.)
        if len(p)==0: ok=False; break
        e=p[-1]; hit=[i for i,g in enumerate(left) if (g[0]==e).any()][0]; g=left.pop(hit); tree+= [g[0].astype(np.int64),p.astype(np.int64)]; n.paths.append(list(map(int,p)))
    n.T,n.V=tracks_of(n.paths); return ok
def conflicts(n):
    """how many of this net's cells sit in somebody else's space (own stamp must be removed)"""
    c=0
    for l in range(NL):
        if n.T[l]: q=np.fromiter(n.T[l],np.int64); c+=int((occT[l].ravel()[q]>0).sum())
    if n.V: q=np.fromiter(n.V,np.int64); c+=int((occV.ravel()[q]>0).sum())
    return c
order=sorted(jobs,key=lambda n:(span(n)+random.random()*40)); t0=time.time(); pf=.6; bad=[]
for n in order:
    if not route(n,pf): bad.append(n.name)
    apply(n,1)
if bad: print('cannot reach at all:',bad)
bestc=None
for rnd in range(ROUNDS):
    pf=min(pf*1.35,40.); tot=0; todo=[]
    for n in order:
        apply(n,-1); c=conflicts(n)
        if c: todo.append(n)
        apply(n,1)
    if not todo: print('SOLVED in round',rnd,round(time.time()-t0),'s'); break
    for n in todo:   # remember where the crowd is
        apply(n,-1)
        for l in range(NL):
            if n.T[l]:
                q=np.fromiter(n.T[l],np.int64); h=histT[l].ravel(); h[q[occT[l].ravel()[q]>0]]+=.8
        if n.V: q=np.fromiter(n.V,np.int64); h=histV.ravel(); h[q[occV.ravel()[q]>0]]+=1.5
        apply(n,1)
    random.shuffle(todo)
    for n in todo: apply(n,-1); route(n,pf); apply(n,1)
    if rnd%5==0: print('round',rnd,'nets in conflict',len(todo),[n.name for n in todo][:9],round(time.time()-t0),'s',flush=True)
else: print('NOT solved, left:',[n.name for n in todo]); sys.exit()
# ---- tidy: reroute every net once more against fixed others with a straight-line preference, keeps it legal
for n in order:
    apply(n,-1); old=(n.paths,n.T,n.V); route(n,1e4) 
    if conflicts(n) : n.paths,n.T,n.V=old
    apply(n,1)
res={'tracks':[],'vias':[],'solved':not todo if 'todo' in dir() else True}
WIDE={'VBAT':.35,'VRECT':.35,'RXA':.35,'RXB':.35,'MOT_N':.35,'LG':.3,'LED_COM':.35,'LED_RS':.3,'GND':.3,'+3V3':.25,'BATP':.6,'CELLP':.6,'CELLN':.6,'SW':.8,'TXA':.8,'TXB':.8,'VUSB':.6,'SNS':.8}
if NL==2: WIDE.update({'VBAT':.8,'GND':.6,'+3V3':.4,'PG':.3,'NG':.3}); WIDE={k:v for k,v in WIDE.items()}
def widen(n,pts,l):
    """largest width up to the wish that keeps the clearance along this segment"""
    want=WIDE.get(n.name,.15); 
    return want
fixed=[]
for n in order:
    for p in n.paths:
        i=0
        while i<len(p)-1:
            if p[i]//A!=p[i+1]//A: i+=1; continue
            j=i+1; d=(p[j]%A//NX-p[i]%A//NX,p[j]%A%NX-p[i]%A%NX)
            while j+1<len(p) and p[j+1]//A==p[j]//A and (p[j+1]%A//NX-p[j]%A//NX,p[j+1]%A%NX-p[j]%A%NX)==d: j+=1
            a,b=p[i],p[j]; res['tracks'].append([n.name,a%A%NX*G,a%A//NX*G,b%A%NX*G,b%A//NX*G,int(a//A),.15]); i=j
    for v in n.V: res['vias'].append([n.name,v%NX*G,v//NX*G])
# widen power tracks where there is room, checked on rasters
def seg(m,t,w,val): cv2.line(m,(int(round(t[1]/G*64)),int(round(t[2]/G*64))),(int(round(t[3]/G*64)),int(round(t[4]/G*64))),val,max(1,int(round(w/G))),cv2.LINE_8,6)
own=np.zeros((NL,NY,NX),np.int16)
for it in geo['items']: own[it['layer']][ras(it['cop'])]=nid.get(it['net'],999)
for t in res['tracks']: m=np.zeros((NY,NX),np.uint8); seg(m,t,t[6],1); own[t[5]][m>0]=nid[t[0]]
for nm,x,y in res['vias']: own[:,(xx-x)**2+(yy-y)**2<=.225**2]=nid[nm]
for t in res['tracks']:
    for w in (.8,.6,.5,.4,.35,.3,.25,.2):
        if w>WIDE.get(t[0],.25 if NL==2 else .15): continue
        m=np.zeros((NY,NX),np.uint8); seg(m,t,w+2*.13+.06,1); o=own[t[5]][m>0]
        if ((o!=0)&(o!=nid[t[0]])).any(): continue
        m[:]=0; seg(m,t,w,1)
        if (edist[m>0]<.27).any() or (allowT[t[5]][m>0]==-1).any() and w>.25: continue
        t[6]=w; own[t[5]][m>0]=nid[t[0]]; break
json.dump(res,open(OUT,'w')); print('tracks',len(res['tracks']),'vias',len(res['vias']),'length mm',round(sum(math.hypot(t[1]-t[3],t[2]-t[4]) for t in res['tracks'])))
