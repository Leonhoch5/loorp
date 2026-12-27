from coil_link import *
import itertools
def geo(n1,l1,d1,p1,n2,l2,d2,gap,ff):
    p2=d2+.035; rx=coil(29,19,4,p2,n2,l2,0,-p2); tx=coil(29,19.5,4,p1,n1,l1,gap,p1)
    L2=L_of(rx,d2);L1=L_of(tx,d1);M=M_of(tx,rx); zr,zt=-.15-p2*l2,gap+.15+p1*l1
    def wf(a,b): return sum(M_of(a,im) for im in (image(b,zr),image(b,zt),image(image(b,zr),zt),image(image(b,zt),zr)))
    return L1+ff*wf(tx,tx),rdc(tx,d1),L2+ff*wf(rx,rx),rdc(rx,d2),M+ff*wf(tx,rx)
CN=((3.4,.6),(4.2,.35),(3.0,.85))
f=48e6/376; Cs=(10,15,22,33,47,68,100,150,220,330)
if __name__=='__main__':
  res=[]
  for (n1,l1,d1,p1),(n2,l2,d2) in itertools.product(((8,2,.4,.45),(10,2,.3,.34),(12,2,.25,.29),(9,1,.4,.45),(12,1,.3,.34)),((12,2,.2),(13,2,.2),(10,2,.25),(18,1,.15))):
    G=[geo(n1,l1,d1,p1,n2,l2,d2,g,ff) for g,ff in CN]
    for c1,c2 in itertools.product(Cs,Cs[:8]):
        ok=[]
        for g,Vb in zip(G,(3.7,3.35,4.1)):
            best=None
            r=linkp(Vb,f,.5,g[0],g[1]+.03,c1*1e-9,g[2],g[3],c2*1e-9,g[4],.055,8.2,10e-6,150,400)
            if r[3]<4.8: break
            lo,hi=.02,.5
            for _ in range(7):
                m=(lo+hi)/2; r=linkp(Vb,f,m,g[0],g[1]+.03,c1*1e-9,g[2],g[3],c2*1e-9,g[4],.055,8.2,10e-6,150,400)
                if r[3]<4.9: lo=m
                else: hi=m
            r=linkp(Vb,f,hi,g[0],g[1]+.03,c1*1e-9,g[2],g[3],c2*1e-9,g[4],.055,8.2,10e-6,200,400); ok.append((r,hi))
        if len(ok)<3: continue
        e=[r[5]/r[0] for r,_ in ok]
        res.append((round(min(e),3),(n1,l1,d1),(n2,l2,d2),c1,c2,[round(x,2) for x in e],[round(h,2) for _,h in ok],[round(r[1],2) for r,_ in ok],[round(r[8]) for r,_ in ok],[round(1e6*x,1) for x in (G[0][0],G[0][2])],round(G[0][1],2),round(G[0][3],2)))
  res.sort(key=lambda r:-r[0]-.3*np.mean(r[5]))
  for r in res[:22]: print(r)
