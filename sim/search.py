from coil_link import *
import itertools
def geo(N1,N2,d1,gap,ff,pt=None):
    rx=coil(29,19,4,.235,N2,1,0,0); tx=coil(29,19.5,4,pt or d1*1.12,N1,1,gap,0)
    L2=L_of(rx,.2);L1=L_of(tx,d1);M=M_of(tx,rx); zr,zt=-.35,gap+.4
    def wf(a,b): return sum(M_of(a,im) for im in (image(b,zr),image(b,zt),image(image(b,zr),zt),image(image(b,zt),zr)))
    return L1+ff*wf(tx,tx),rdc(tx,d1),L2+ff*wf(rx,rx),rdc(rx,.2),M+ff*wf(tx,rx)
f=48e6/376
E6=[100,150,220,330,470,680,1000]
res=[]
for N1,d1,pt in ((4,.5,.9),(5,.5,.75),(6,.5,.6),(7,.4,.5),(8,.4,.45),(9,.4,.45)):
    G=[geo(N1,13,d1,g,ff,pt) for g,ff in ((3.4,.6),(4.2,.35),(3.0,.85))]
    for c1,c2 in itertools.product((100,150,220,330,440,470,680,940,1000,1500),(47,68,100,150,220,330,470,1000)):
        ok=[]
        for g,Vb in ((G[0],3.7),(G[1],3.3),(G[2],4.2)):
            r=link(Vb,f,g[0],g[1]+.03,c1*1e-9,g[2],g[3],c2*1e-9,g[4],.055,8.2,10e-6,250,160); ok.append(r)
        n,w,h=ok; 
        if w[3]<4.9 or n[3]<4.9: continue
        eta=lambda r:(r[5])/max(r[0],1e-9)
        res.append((min(eta(n),eta(w)),N1,c1,c2,[round(r[3],2) for r in ok],[round(eta(r),2) for r in ok],[round(r[1],2) for r in ok],[round(1e6*g[0],2) for g in G],round(G[0][2]*1e6,1),round(G[0][4]/np.sqrt(G[0][0]*G[0][2]),2)))
res.sort(key=lambda r:-r[0])
for r in res[:25]: print(r)
