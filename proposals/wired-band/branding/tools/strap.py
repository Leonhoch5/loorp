"""the strap: one piece of woven black nylon, 20 x 1.3 mm. Each end comes up through the slot, folds over the bar and lies back on itself, held by hook and loop. Made as real yarns, not as a picture on a flat band"""
import numpy as np
T,WI=1.3,20.0; PU,PV=.5,20/36          # thickness, width; yarn spacing along and across
def spline(P,n=60):
    P=np.asarray(P,float); A=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(A)-2):
        a,b,c,d=A[i-1:i+3]; ta,tb,tc=np.hypot(*(b-a))**.5,np.hypot(*(c-b))**.5,np.hypot(*(d-c))**.5; m1=(c-b)+tb*((b-a)/ta-(c-a)/(ta+tb)); m2=(c-b)+tb*((d-c)/tc-(d-b)/(tb+tc))       # centripetal, no overshoot
        t=np.linspace(0,1,n,endpoint=False)[:,None]; o.append((2*b-2*c+m1+m2)*t**3+(-3*b+3*c-2*m1-m2)*t**2+m1*t+b)
    return np.vstack(o+[P[-1:]])
def even(X,step):
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(X,axis=0).T))]; n=int(round(s[-1]/step)); q=np.linspace(0,s[-1],n+1); return np.c_[np.interp(q,s,X[:,0]),np.interp(q,s,X[:,1])],q
def offset(X,d): D=np.gradient(X,axis=0); N=np.c_[-D[:,1],D[:,0]]/np.hypot(*D.T)[:,None]; return X+N*d
def height(u,v):
    """yarn surface over the middle of the cloth, 0 to 1. u along, v across, in yarns"""
    iu,iv=np.floor(u).astype(int),np.floor(v).astype(int); fu,fv=u-iu,v-iv; k=(iu+2*iv)&3; warp=k<2
    a=np.sqrt(np.clip(1-(2*fv-1)**2*.92,0,1))*(.30+.70*np.sin(np.pi*((k&1)+fu)/2)); b=np.sqrt(np.clip(1-(2*fu-1)**2*.92,0,1))*(.18+.62*np.sin(np.pi*fv)); return np.where(warp,a,b)
def band(X,amp=.17,tip=(0,0),res=(8,8),seed=1):
    """cloth along the line X (x, z). tip = length in mm at start and end that is pressed flat and sealed. Returns vertices, uv, triangles"""
    X,s=even(X,PU/res[0]); D=np.gradient(X,axis=0); D/=np.hypot(*D.T)[:,None]; N=np.c_[-D[:,1],D[:,0]]; nv=int(round(WI/PV*res[1])); y=(np.arange(nv+1)/nv-.5)*WI; e=np.linspace(0,np.pi,11)[1:-1]
    # once round the edge of the cloth: outside, edge, inside, edge
    r=T/2-.10; yy=np.r_[y,WI/2+r*.8*np.sin(e),y[::-1],-WI/2-r*.8*np.sin(e)]; hh=np.r_[np.full(nv+1,r),r*np.cos(e),np.full(nv+1,-r),-r*np.cos(e)]; vv=np.r_[(y+WI/2)/PV,WI/PV+np.arange(1,10)*.17,(y[::-1]+WI/2)/PV+40,40-np.arange(1,10)*.17]
    U,Vv=np.meshgrid(s/PU,vv,indexing='ij'); H=height(U,Vv); rng=np.random.default_rng(seed); H*=(.93+.14*rng.random(4096))[(np.floor(U).astype(int)*7+np.floor(Vv).astype(int)*131)%4096]
    flat=np.ones(len(s)); 
    for q,w in ((s,tip[0]),(s[-1]-s,tip[1])):
        if w: flat*=np.clip((q-w)/.6,.12,1)
    thin=np.ones(len(s)); 
    for q,w in ((s,tip[0]),(s[-1]-s,tip[1])):
        if w: thin*=np.where(q<w,.62+.38*np.clip(q/w,0,1)**4*0+0,1); thin=np.where(q<.8,thin*np.sqrt(np.clip(q/.8,.0,1))*.999+.001,thin)
    dirn=np.r_[np.ones(nv+1),np.cos(e),-np.ones(nv+1),-np.cos(e)]; diry=np.r_[np.zeros(nv+1),np.sin(e),np.zeros(nv+1),-np.sin(e)]; am=np.r_[np.full(nv+1,1.),np.full(9,.8),np.full(nv+1,1.),np.full(9,.8)]
    off=(hh[None]*thin[:,None]+H*amp*flat[:,None]*dirn[None]*am[None]*thin[:,None]); Y=yy[None]+H*amp*.9*diry[None]*am[None]; V=np.stack([X[:,None,0]+N[:,None,0]*off,Y,X[:,None,1]+N[:,None,1]*off],-1).astype(np.float32)
    n,m=V.shape[:2]; i=np.arange(n-1)[:,None]*m+np.arange(m)[None]; j=np.arange(n-1)[:,None]*m+(np.arange(m)[None]+1)%m; F=np.concatenate([np.stack([i,j,j+m],-1).reshape(-1,3),np.stack([i,j+m,i+m],-1).reshape(-1,3)])
    d1=np.gradient(V,axis=0); d2=np.roll(V,-1,1)-np.roll(V,1,1); nn=np.cross(d1,d2); nn/=np.maximum(np.linalg.norm(nn,axis=-1,keepdims=True),1e-12); c=np.stack([X[:,None,0]-V[...,0],-V[...,1]*0,X[:,None,1]-V[...,2]],-1); nn*=np.where((nn*c).sum(-1).mean()>0,-1,1)
    # flat caps at both ends
    uv=np.stack([U,Vv],-1).astype(np.float32); return V.reshape(-1,3),nn.reshape(-1,3).astype(np.float32),uv.reshape(-1,2),F.astype(np.uint32),(X,s)
# ---- lines. Right side of the pod; bar from 24.70 to 26.95, slot from 22.60. Measured from case/wired_case.py
OVER=[(24.0,3.2),(24.0,7.3),(24.42,8.72),(25.25,8.95),(26.15,8.10),(27.15,7.05),(27.66,5.9),(27.78,3.4)]                 # up the slot, over the bar, down outside
UNDER=[(26.55,-.95),(25.6,.12),(24.80,.46),(24.08,1.60)]                                                                # through the recess under the bar
def loop(arm=((28.6,-4.2),(29.9,-12),(29.6,-21),(25.2,-31.0),(15.5,-37.6),(0,-40.0)),tail=34.):
    """closed round an arm. Returns the three lines: right tail, band, left tail as one line"""
    a=list(arm); out=spline([(27.78,3.4),*a,(-a[-2][0],a[-2][1])]); out=out[:len(out)-60]; q,s=even(out,.05); inner=offset(q,-1.42) ; inner=inner[(s>7.5)]          # the band itself runs inside of the tail
    t=q[s<=tail]
    # band from the middle below to the right, under the bar, up, over, down as tail
    b=np.vstack([inner[::-1]]); return np.vstack([b,spline([tuple(b[-1]),(27.25,-2.6),*UNDER,*OVER])[1:],t[1:]])
def smooth(X,w=.5,step=.05):
    X,_=even(X,step); n=int(3*w/step); k=np.exp(-.5*(np.arange(-n,n+1)*step/w)**2); k/=k.sum(); A=np.vstack([2*X[0]-X[n:0:-1],X,2*X[-1]-X[-2:-n-2:-1]]); return np.c_[np.convolve(A[:,0],k,'valid'),np.convolve(A[:,1],k,'valid')]
def closed(**k):
    h=loop(**k); m=h*np.array([-1,1]); return smooth(np.vstack([m[::-1],h[1:]]))
def side(out,back):
    """one side only, laid open: from the far end of the band along out to the recess, round the bar, and the tail along back"""
    return np.vstack([spline([*out[::-1],*UNDER])[:-1],spline([UNDER[-1],*OVER[:-2],*back])])
# pod lying on its lid (the floor is at z = 10.75): the band runs away to one side, the tail between band and floor
OPEN_UNDER=smooth(side([(27.3,.30),(29.0,2.2),(31.5,5.0),(36,7.05),(45,8.42),(58,8.46),(64,8.9),(71,9.75),(80,9.88),(110,9.9),(150,9.9),(178,9.9)],[(27.5,6.55),(29.2,6.55),(32,7.55),(37,8.9),(45,9.86),(56,9.9)]))
# exploded view: both sides straight out, a little lower at the ends
OPEN_OUT=smooth(side([(27.3,-.55),(30,-1.0),(40,-1.9),(60,-3.4),(95,-6.0)],[(27.66,5.6),(28.3,3.2),(30.5,1.25),(36,.10),(45,-.75),(60,-1.98)]))
def on_head(): return closed(arm=((28.5,.7),(31.5,-1.0),(42,-1.5),(52,-1.75),(57.0,-2.9),(57.4,-5.3),(53,-6.8),(40,-6.98),(20,-6.98),(0,-6.98)),tail=26.)
