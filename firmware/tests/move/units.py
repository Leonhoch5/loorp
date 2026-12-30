import sys; sys.path.insert(0,'.')
from load import *
def flat(): # windows back to one stream per person and activity run
    out=[]
    for s in range(8):
        z,y=Z[s],Y[s]; k=0
        while k<len(z):
            j=k; b=[z[k]]
            while j+1<len(z) and y[j+1]==y[k] and np.allclose(z[j,64:],z[j+1,:64],atol=1e-4): j+=1; b.append(z[j,64:])
            out.append((s,int(y[k]),np.vstack(b))); k=j+1
    return out
# mean and spread used for person s come from all others: fixed point, then one scale and shift per axis from gravity
allz=[Z[s].reshape(-1,3) for s in range(9)]; n=np.array([len(a) for a in allz],float); m=np.array([a.mean(0) for a in allz]); q=np.array([(a**2).mean(0) for a in allz]); mu=np.zeros((9,3)); sd=np.ones((9,3))
for it in range(3000):
    M=m*sd+mu; Q=q*sd**2+2*m*sd*mu+mu**2; M2=np.array([(n[np.arange(9)!=s,None]*M[np.arange(9)!=s]).sum(0)/n[np.arange(9)!=s].sum() for s in range(9)]); Q2=np.array([(n[np.arange(9)!=s,None]*Q[np.arange(9)!=s]).sum(0)/n[np.arange(9)!=s].sum() for s in range(9)]); sn=np.sqrt(Q2-M2**2); c=sn[0]; d=M2[0]; mu2=(M2-d)/c; sn=sn/c; e=abs(mu2-mu).max()+abs(sn-sd).max(); mu,sd=.5*mu+.5*mu2,.5*sd+.5*sn
print('fixed point rest',e)
P=[]
for s in range(8):
    x=Z[s]*sd[s]+mu[s]; st=x.std(1).max(1)<.03; P.append(x[st].mean(1))
P=np.vstack(P); print('still windows',len(P))
w=np.ones(len(P))
for _ in range(20):
    A=np.c_[P**2,P]; c,*_=np.linalg.lstsq(A*w[:,None],np.ones(len(P))*w,rcond=None); a2,b=c[:3],c[3:]; ctr=-b/(2*a2); k=1+(a2*ctr**2).sum(); sc=np.sqrt(a2/k); r=np.linalg.norm((P-ctr)*sc,axis=1); w=1/(1+((r-1)/.02)**2)
print('scale to g',sc.round(3),'centre',ctr.round(3),'| still windows in g: 5, 50, 95 %',np.percentile(r,[5,50,95]).round(3))
S=[(s,y,(x*sd[s]+mu[s]-ctr)*sc) for s,y,x in flat()]
np.save('work/pamap.npy',np.array(S,dtype=object),allow_pickle=True)
for k in range(9):
    v=[x for s,y,x in S if y==k]; mag=np.concatenate([np.linalg.norm(x,axis=1) for x in v]); print(f'{ACT[k]:12s} runs {len(v):3d} minutes {len(mag)/6000:5.1f} mean {mag.mean():.2f} g, spread {mag.std():.2f}, 99.9 % {np.percentile(mag,99.9):.1f}')
