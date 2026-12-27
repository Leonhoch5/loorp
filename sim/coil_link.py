"""loorp wireless charging link: coil inductances by numeric Neumann integrals, then a time-domain simulation.
Half bridge from the pack's cell -> C1 -> TX coil ~ strap ~ RX coil -> C2 -> 4 Schottky diodes -> C -> clamp + charger."""
import numpy as np
from numba import njit
MU0=4e-7*np.pi
def rrect(w,h,r,n=30):
    """closed rounded rectangle as points"""
    pts=[]
    for cx,cy,a0 in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for a in np.linspace(a0,a0+90,8): pts.append((cx+r*np.cos(np.radians(a)),cy+r*np.sin(np.radians(a))))
    pts=np.array(pts+[pts[0]]); out=[]
    for a,b in zip(pts[:-1],pts[1:]):
        L=np.hypot(*(b-a)); k=max(1,int(np.ceil(L/0.5)))
        for i in range(k): out.append(a+(b-a)*i/k)
    out.append(pts[0]); return np.array(out)*1e-3
def segs(p,z):
    m=(p[1:]+p[:-1])/2; d=p[1:]-p[:-1]
    return np.c_[m,np.full(len(m),z)],np.c_[d,np.zeros(len(d))]
@njit(cache=True)
def neu(m1,d1,m2,d2,a):
    s=0.
    for i in range(len(m1)):
        for j in range(len(m2)):
            dot=d1[i,0]*d2[j,0]+d1[i,1]*d2[j,1]
            r=((m1[i,0]-m2[j,0])**2+(m1[i,1]-m2[j,1])**2+(m1[i,2]-m2[j,2])**2+a*a)**.5
            s+=dot/r
    return s*1e-7
def coil(w,h,r,pitch,turns,layers,z,lz):
    c=[]
    for l in range(layers):
        for t in range(turns):
            o=2*pitch*t; c.append(segs(rrect(w-o,h-o,max(r-pitch*t,.6)),(z+lz*l)*1e-3))
    return c
def L_of(c,wire_d):
    a=wire_d/2*1e-3*np.exp(-.25); return sum(neu(*x,*y,a if i==j else 0.) for i,x in enumerate(c) for j,y in enumerate(c))
def M_of(c1,c2): return sum(neu(*x,*y,0.) for x in c1 for y in c2)
def length(c): return sum(np.hypot(d[:,0],d[:,1]).sum() for _,d in c)
RHO=1.72e-8*1.12  # copper at ~55 C
def rdc(c,d): return RHO*length(c)/(np.pi*(d*.5e-3)**2)
def image(c,zp): return [(np.c_[m[:,:2],2*zp*1e-3-m[:,2]],d) for m,d in c]

@njit(cache=True)
def link(Vb,f,L1,R1,C1,L2,R2,C2,M,Iload,Vclamp,Cout,ncyc=700,spc=400,Vd=0.28,Rd=.6,Rfet=.16):
    dt=1/f/spc; D=L1*L2-M*M
    i1=i2=v1=v2=0.; vo=4.5
    acc=np.zeros(8); n0=int(ncyc*.85)*spc; k=0; Iin=0.;pk1=0.;pkc=0.
    for n in range(ncyc*spc):
        vs=Vb if (n%spc)<spc//2 else 0.
        # rectifier: smooth diode bridge
        x=i2/2e-3
        vr=(vo+2*Vd)*np.tanh(x)+2*Rd*i2
        e1=vs-(R1+Rfet)*i1-v1; e2=-R2*i2-v2-vr
        i1+=dt*(L2*e1-M*e2)/D; i2+=dt*(L1*e2-M*e1)/D
        v1+=dt*i1/C1; v2+=dt*i2/C2
        ic=(vo-Vclamp)/8. if vo>Vclamp else 0.
        il=Iload if vo>3.2 else 0.
        vo+=dt*(abs(i2)-il-ic)/Cout
        if vo<0: vo=0.
        if n>=n0:
            k+=1; acc[0]+=vs*i1; acc[1]+=i1*i1; acc[2]+=i2*i2; acc[3]+=vo; acc[4]+=vo*ic; acc[5]+=vo*il; acc[6]+=vr*i2-vo*abs(i2)
            pk1=max(pk1,abs(i1)); pkc=max(pkc,abs(v1))
    a=acc/k
    return a[0],a[1]**.5,a[2]**.5,a[3],a[4],a[5],a[6],pk1,pkc

@njit(cache=True)
def linkp(Vb,f,D,L1,R1,C1,L2,R2,C2,M,Iload,Vclamp,Cout,ncyc=300,spc=800,Vd=0.27,Rd=.8,Rfet=.12):
    """same, with the band's capacitor in parallel with its coil. D = duty of the half bridge"""
    dt=1/f/spc; De=L1*L2-M*M
    i1=i2=v1=v2=0.; vo=4.5; acc=np.zeros(8); n0=int(ncyc*.8)*spc; k=0; pk1=0.; pkc=0.; pk2=0.
    for n in range(ncyc*spc):
        vs=Vb if (n%spc)<D*spc else 0.
        ir=0.
        a=abs(v2)-vo-2*Vd
        if a>0: ir=a/(2*Rd)
        irs=ir if v2>0 else -ir
        e1=vs-(R1+Rfet)*i1-v1; e2=-R2*i2-v2
        i1+=dt*(L2*e1-M*e2)/De; i2+=dt*(L1*e2-M*e1)/De
        v1+=dt*i1/C1; v2+=dt*(i2-irs)/C2
        ic=(vo-Vclamp)/8. if vo>Vclamp else 0.
        il=Iload if vo>3.2 else 0.
        vo+=dt*(ir-il-ic)/Cout
        if n>=n0:
            k+=1; acc[0]+=vs*i1; acc[1]+=i1*i1; acc[2]+=i2*i2; acc[3]+=vo; acc[4]+=vo*ic; acc[5]+=vo*il; acc[6]+=2*ir*(Vd+Rd*ir)
            pk1=max(pk1,abs(i1)); pkc=max(pkc,abs(v1)); pk2=max(pk2,abs(v2))
    a=acc/k
    return a[0],a[1]**.5,a[2]**.5,a[3],a[4],a[5],a[6],pk1,pkc,pk2
