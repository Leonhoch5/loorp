"""25 readings a second, as the band has them. 5 s windows. Only features that do not depend on how the sensor is turned."""
import numpy as np,glob,re,os
FS=25; N=125
def band(x,fs): # to 25 Hz, 4 g, 1/512 g
    x=np.asarray(x,float); t=np.arange(0,(len(x)-2)/fs,1/FS)
    if fs>=50: k=(t*fs).astype(int); y=(x[k]+x[k+1])/2
    else: y=np.c_[[np.interp(t,np.arange(len(x))/fs,x[:,a]) for a in range(3)]].T
    return np.round(np.clip(y,-4,4)*512)/512
def ac(v,lo,hi): # normalised autocorrelation, highest true peak between two lags
    v=v-v.mean(0); e=(v*v).sum(); n=len(v)
    if e<1e-9: return 0.,0
    r=np.array([(v[:-k]*v[k:]).sum()/e*n/(n-k) if k else 1. for k in range(lo-1,hi+2)]); best=0.; at=0
    for i in range(1,len(r)-1):
        if r[i]>=r[i-1] and r[i]>=r[i+1] and r[i]>best: best=r[i]; at=lo-1+i
    return min(best,1.),at
NAMES=['dyn','mag','rough','step_r','step_lag','stride_r','stride_lag','rep_r','turn_in','turn','peak']
def windows(a):
    """one row per 5 s"""
    out=[]; prev=None
    for k in range(0,len(a)-N+1,N):
        w=a[k:k+N]; g=w.mean(0); d=w-g; m=np.linalg.norm(w,axis=1); mm=m-m.mean(); dyn=np.sqrt((d*d).sum()/N); mag=mm.std(); rough=np.sqrt(((w[2:]-w[:-2])**2).sum()/(N-2))/max(dyn,1e-3)
        sr,sl=ac(mm[:,None],6,20); tr,tl=ac(w,15,50); s=w.reshape(25,5,3).mean(1); lo=max(0,k+N-2*N); l=a[lo:k+N]; l=l[:len(l)//5*5].reshape(-1,5,3).mean(1); rr,_=ac(l,6,min(25,len(l)-8)) # 1.2 to 5 s, over 10 s
        q=w.reshape(5,25,3).mean(1); q/=np.linalg.norm(q,axis=1)[:,None]+1e-6; u=g/(np.linalg.norm(g)+1e-6); ti=np.degrees(np.arccos(np.clip(q@u,-1,1))).mean(); tu=0 if prev is None else np.degrees(np.arccos(np.clip(prev@u,-1,1))); prev=u
        out.append([dyn,mag,rough,sr,sl,tr,tl,rr,ti,tu,np.abs(mm).max()])
    return np.array(out).reshape(-1,len(NAMES))
def all_data():
    R=[] # person, kind, set, windows, raw 25 Hz
    for s,y,x in np.load('work/pamap.npy',allow_pickle=True):
        a=band(x,100); R.append((f'P{s}',['lying','sitting','standing','walking','running','cycling','nordic','stairs up','stairs down'][y],'pamap',a))
    for f in sorted(glob.glob('data/vik090_fitness-tracker-ml/data/raw/MetaMotion/*Accel*')):
        b=os.path.basename(f).split('_')[0].split('-'); x=np.genfromtxt(f,delimiter=',',skip_header=1,usecols=(3,4,5)); R.append((f'M{b[0]}','rest' if b[1]=='rest' else 'lift '+b[1],'gym',band(x,12.5)))
    for d in sorted(glob.glob('data/hmp/*/')):
        k=os.path.basename(d[:-1]); G={}
        for f in sorted(glob.glob(d+'*.txt')):
            p=re.search(r'-([fm]\d+)\.txt',f); p=p[1] if p else 'x'; G.setdefault(p,[]).append(-1.5+np.loadtxt(f)*3/63)
        for p,v in G.items(): R.append((f'H{p}','daily '+k.lower(),'hmp',band(np.vstack(v),32)))
    return R
if __name__=='__main__':
    R=all_data(); import pickle; W=[(p,k,s,windows(a)) for p,k,s,a in R]; pickle.dump((R,W),open('work/feat.pkl','wb')); K={}
    for p,k,s,w in W: K.setdefault(k,[]).append(w)
    print(f'{"":26s}'+' '.join(f'{n:>10s}' for n in NAMES))
    for k,v in K.items(): v=np.vstack(v); print(f'{k:22s}{len(v):4d}'+' '.join(f'{x:10.2f}' for x in np.median(v,0)))
