"""puts CAD meshes, the KiCad board and the strap into a scene file for tracer.cpp and develops the picture. usage: scene.py view width samples [height] (see VIEWS at the end)"""
import sys, os, json, struct, subprocess, math; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); sys.dont_write_bytecode=True
import numpy as np, numba as nb, cv2, strap
R='/tmp/loorp/r'; MESH=R+'/mesh'; D=json.load(open(MESH+'/dims.json')); lin=lambda *c: tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in c)
# ---- meshes
@nb.njit(cache=True)
def crease(v,t,order,start,cosl):
    fn=np.zeros((len(t),3),np.float64); 
    for i in range(len(t)):
        a=v[t[i,0]];b=v[t[i,1]]-a;c=v[t[i,2]]-a; fn[i,0]=b[1]*c[2]-b[2]*c[1];fn[i,1]=b[2]*c[0]-b[0]*c[2];fn[i,2]=b[0]*c[1]-b[1]*c[0]
    un=fn.copy()
    for i in range(len(t)):
        l=np.sqrt((fn[i]**2).sum()); un[i]/=max(l,1e-20)
    out=np.zeros((len(t)*3,3),np.float32)
    for g in range(len(start)-1):
        for x in range(start[g],start[g+1]):
            i=order[x]//3; s0=s1=s2=0.
            for y in range(start[g],start[g+1]):
                j=order[y]//3
                if un[i,0]*un[j,0]+un[i,1]*un[j,1]+un[i,2]*un[j,2]>cosl: s0+=fn[j,0];s1+=fn[j,1];s2+=fn[j,2]
            l=max(np.sqrt(s0*s0+s1*s1+s2*s2),1e-20); out[order[x]]=(s0/l,s1/l,s2/l)
    return out
def smooth_normals(v,t,deg=32):
    a,b,c=v[t[:,0]],v[t[:,1]],v[t[:,2]]; ok=np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-9; t=t[ok]; p=v[t].reshape(-1,3); k=np.round(p*2000).astype(np.int64); k=(k[:,0]*73856093)^(k[:,1]*19349663)^(k[:,2]*83492791); o=np.argsort(k,kind='stable'); s=np.r_[0,np.flatnonzero(np.diff(k[o]))+1,len(o)]
    return p.astype(np.float32),crease(v.astype(np.float64),t,o,s,math.cos(math.radians(deg))),np.arange(len(p),dtype=np.uint32).reshape(-1,3)
def cad(n,deg=32): q=np.load(f'{MESH}/{n}.npz'); return smooth_normals(q['v'],q['t'],deg)
def glb(path):
    """triangles of a KiCad GLB with colours: list of (v mm, t, colour, metal, rough, name)"""
    b=open(path,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[20+n+8:]; o=[]; 
    def acc(i): a=j['accessors'][i]; w=j['bufferViews'][a['bufferView']]; ty={5126:np.float32,5125:np.uint32,5123:np.uint16,5121:np.uint8}[a['componentType']]; k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; off=w.get('byteOffset',0)+a.get('byteOffset',0); st=w.get('byteStride',0); z=np.dtype(ty).itemsize*k; return np.frombuffer(B,ty,a['count']*k,off).reshape(-1,k) if not st or st==z else np.stack([np.frombuffer(B,ty,k,off+q*st) for q in range(a['count'])])
    def mat(q):
        if 'matrix' in q: return np.array(q['matrix']).reshape(4,4).T
        M=np.eye(4); x,y,z,w=q.get('rotation',(0,0,0,1)); M[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])@np.diag(q.get('scale',(1,1,1))); M[:3,3]=q.get('translation',(0,0,0)); return M
    def walk(i,M,name):
        q=j['nodes'][i]; M=M@mat(q); name=name+'/'+q.get('name','')
        if 'mesh' in q:
            for p in j['meshes'][q['mesh']]['primitives']: v=acc(p['attributes']['POSITION'])@M[:3,:3].T+M[:3,3]; m=j['materials'][p['material']]['pbrMetallicRoughness'] if 'material' in p else {}; c=m.get('baseColorFactor',(.5,.5,.5,1)); o.append((v*1000,acc(p['indices']).reshape(-1,3).astype(np.int64),c,m.get('metallicFactor',1),m.get('roughnessFactor',1),name))
        for c in q.get('children',[]): walk(c,M,name)
    for i in j['scenes'][j.get('scene',0)]['nodes']: walk(i,np.eye(4),'')
    return o
# ---- scene
class Scene:
    def __init__(s): s.V=[];s.N=[];s.U=[];s.I=[];s.M=[];s.n=0;s.mats=[];s.ix={};s.L=[]
    def mat(s,name,kind=0,col=(.5,.5,.5),rough=.4,ior=1.5,bump=0,scale=1,sheen=0,emit=(0,0,0)):
        if name not in s.ix: s.ix[name]=len(s.mats); s.mats.append(struct.pack('<i3f8f3f',kind,*col,rough,ior,bump,scale,sheen,0,0,0,*emit))
        return s.ix[name]
    def add(s,v,n,t,m,uv=None,X=None):
        v,n=np.asarray(v,np.float32),np.asarray(n,np.float32)
        if X is not None: v=(v@X[:3,:3].T+X[:3,3]).astype(np.float32); n=(n@X[:3,:3].T).astype(np.float32)
        s.V.append(v);s.N.append(n);s.U.append(np.zeros((len(v),2),np.float32) if uv is None else uv.astype(np.float32));s.I.append((t+s.n).astype(np.uint32));s.M.append(np.full(len(t),m,np.uint16));s.n+=len(v)
    def light(s,c,to,w,h,e,vis=0,two=0,col=(1,1,1),up=(0,0,1)):
        c,to=np.array(c,float),np.array(to,float); d=to-c; d/=np.linalg.norm(d); u=np.cross(d,up); u=u/np.linalg.norm(u) if np.linalg.norm(u)>1e-6 else np.array([1.,0,0]); v=np.cross(u,d); u,v=u*w,v*h
        if np.dot(np.cross(u,v),d)<0: u=-u
        s.L.append(struct.pack('<14f',*(c-u/2-v/2),*u,*v,*[e*q for q in col],two,vis))
    def write(s,f,cam):
        V=np.concatenate(s.V);I=np.concatenate(s.I)
        with open(f,'wb') as g: g.write(struct.pack('<4I',len(V),len(I),len(s.mats),len(s.L))+struct.pack('<24f',*cam,*[0]*(24-len(cam)))+b''.join(s.mats)+b''.join(s.L)); V.tofile(g); np.concatenate(s.N).astype(np.float32).tofile(g); np.concatenate(s.U).tofile(g); I.tofile(g); np.concatenate(s.M).tofile(g)
def T(x=0,y=0,z=0,rx=0,ry=0,rz=0,about=(0,0,0)):
    c,q=np.cos,np.sin; a,b,g=np.radians([rx,ry,rz]); Rm=np.array([[c(g),-q(g),0],[q(g),c(g),0],[0,0,1]])@np.array([[c(b),0,q(b)],[0,1,0],[-q(b),0,c(b)]])@np.array([[1,0,0],[0,c(a),-q(a)],[0,q(a),c(a)]]); M=np.eye(4); M[:3,:3]=Rm; p=np.array(about,float); M[:3,3]=p-Rm@p+np.array([x,y,z]); return M
def materials(S):
    S.mat('shell',0,lin(.115,.118,.125),.46,1.5,.055,5.5); S.mat('logo',0,lin(.80,.80,.79),.36,1.5,.03,7); S.mat('plate',0,lin(.075,.076,.082),.20,1.52,.006,4); S.mat('gold',1,(.98,.70,.31),.20,1.5,.004,9); S.mat('steel',1,(.62,.61,.60),.28)
    S.mat('window',3,(.012,.010,.010),0,1.51); S.mat('nylon',4,lin(.082,.083,.089),.50,1.5,1.15,1,.20); S.mat('head',0,lin(.86,.855,.84),.42,1.5,.05,5.5); S.mat('thread',0,lin(.12,.122,.13),.45,1.5,0,1,.15)
    S.mat('foil',1,(.66,.67,.69),.33,1.5,.10,1.1); S.mat('kapton',0,lin(.72,.42,.10),.22); S.mat('dark',0,lin(.06,.06,.065),.5); S.mat('film',0,lin(.62,.40,.12),.3)
def put(S,n,m,X=None,deg=32): v,nn,t=cad(n,deg); S.add(v,nn,t,S.ix[m],X=X)
def put_strap(S,line,X=None,tip=(3.2,3.2),res=(8,8)):
    v,n,uv,t,(c,s)=strap.band(line,tip=tip,res=res); S.add(v,n,t,S.ix['nylon'],uv,X); return c,s
def stitches(S,line,at,X=None,y0=8.6,step=1.9,side=1):
    """rows of stitches across the strap at the distances in at (mm from the start of the line)"""
    c,s=strap.even(line,.05); d=np.gradient(c,axis=0); d/=np.hypot(*d.T)[:,None]; N=np.c_[-d[:,1],d[:,0]]*side; ph=np.linspace(0,2*np.pi,9)[:-1]; r=.16
    for a in at:
        i=int(a/.05)
        for y in np.arange(-y0,y0,step):
            t=np.linspace(0,1,12); yy=y+t*step*.80; hh=.60+.16*np.sin(np.pi*t)**.5; V=[];M=[]
            for k in range(12):
                o=np.array([c[i,0],0,c[i,1]]); nn=np.array([N[i,0],0,N[i,1]]); dd=np.array([d[i,0],0,d[i,1]]); p=o+nn*hh[k]+np.array([0,yy[k],0]); q=dd[None]*np.cos(ph)[:,None]+nn[None]*np.sin(ph)[:,None]; V.append(p+q*r); M.append(q)
            V=np.concatenate(V);M=np.concatenate(M); F=[]
            for k in range(11):
                for u in range(8): w=(u+1)%8; F+=[(k*8+u,k*8+w,k*8+8+w),(k*8+u,k*8+8+w,k*8+8+u)]
            S.add(V,M,np.array(F),S.ix['thread'],X=X)
def put_board(S,X=None,only=None,file='band_full.glb',place=None):
    """the real board from KiCad, colours kept. X acts in pod coordinates"""
    A=np.eye(4); A[:3,:3]=np.array([[1,0,0],[0,0,-1],[0,1,0]]); C1=T(x=-100-D['PW']/2,y=100+D['PH']/2); C2=T(rx=180); C3=T(z=D['Z_B']); M=(C3@C2@C1 if place is None else place)@A; M=M if X is None else X@M
    for v,t,c,me,ro,name in glb(R+'/'+file):
        c=np.array(c[:4]); a=c[3]; c=c[:3]; h=v[t][:,:,1]; flat=np.ptp(h,axis=1)<1e-4; hm=h.mean(1); grey=np.ptp(c)<.01
        if np.allclose(c,(.7,.61,0),atol=.02) and me>.9:          # tracks, areas, vias: they lie under the mask. Only the outer face is drawn, as mask over copper, a little lighter
            q=flat&((abs(hm+.035)<1e-3)|(abs(hm-.745)<1e-3)); t=t[q]
            if not len(t): continue
            v=v.copy(); v[:,1]=np.where(v[:,1]<.35,-.056,.766); c=np.array([.010,.062,.031]); k,ro2=0,.28
        elif a<.99 and grey and c.mean()>.9: k,ro2,c=0,.5,np.array([.80,.80,.78])           # white print
        elif a<.99: k,ro2,c=0,.28,np.array([.004,.030,.017])                                # solder mask
        elif grey and abs(c.mean()-.5)<.02 and me>.9 and v[:,1].min()>-.06 and v[:,1].max()<.76: # solder pads, lifted over the drawn copper
            v=v.copy(); v[:,1]+=np.where(v[:,1]<.35,-.022,.022); k,ro2,c=1,.32,np.array([.66,.66,.64])
        elif me>.5 and c.mean()>.3: k,ro2=1,.32
        else: k,ro2=0,.42
        m=S.mat(f'b{k}_{c.round(3)}_{ro2}',k,tuple(float(q) for q in c),ro2); p,n,tt=smooth_normals(v,t,30); S.add(p,n,tt,m,X=M)
def put_box(S,x0,x1,y0,y1,z0,z1,m,X=None):
    p=np.array([[x,y,z] for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)],float); f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]; v,n,t=smooth_normals(p,np.array([q for a,b,c,d in f for q in((a,b,c),(a,c,d))]),20); c=p.mean(0); k=(n*(v-c)).sum(1)<0; n[k]*=-1; S.add(v,n,t,S.ix[m],X=X)
def studio(S,floor=0.,size=900,back=260,tone=.80,wall=True):
    """seamless paper: floor, a wide bend, wall behind (towards +y after the camera is set). Shape is turned with rot"""
    r=150.; a=np.linspace(0,np.pi/2,60); prof=np.vstack([[(-size,0)],np.c_[back-r+r*np.sin(a),r-r*np.cos(a)],[(back,900)]]); x=np.array([-1400.,1400.]); V=np.array([[X,p[0],p[1]+floor] for p in prof for X in x]); d=np.gradient(prof,axis=0); n=np.c_[-d[:,1],d[:,0]]; n/=np.linalg.norm(n,axis=1)[:,None]; n[0]=(0,1); Nn=np.array([[0,q[0],q[1]] for q in n for _ in x]); F=np.array([q for i in range(len(prof)-1) for q in((2*i,2*i+1,2*i+3),(2*i,2*i+3,2*i+2))]); S.mat('paper',5,lin(*([tone]*3)),.62,1.42); return V,Nn,F
def look(eye,to,fov,ap=0,focus=None,up=(0,0,1),sx=0,sy=0,env=(.30,.30,.31,.55,.56,.58),bounces=12):
    f=np.linalg.norm(np.array(to)-np.array(eye)) if focus is None else focus; return [*eye,*to,*up,math.tan(math.radians(fov/2)),f,ap,*env,sx,sy,bounces,0]
# ---- from light to picture
def render(S,cam,out,W,H,spp,exposure=1.,denoise=True,vig=.10,sat=1.):
    f=f'{R}/{out}.bin'; S.write(f,cam); subprocess.run([R+'/tracer',f,f'{R}/{out}.raw',str(W),str(H),str(spp)],check=True); os.remove(f); return develop(out,W,H,exposure,denoise,vig,sat)
def develop(out,W,H,exposure=1.,denoise=True,vig=.10,sat=1.):
    A=np.fromfile(f'{R}/{out}.raw',np.float32).reshape(H,W,13)
    if denoise: A[...,:3].tofile(f'{R}/dn_c.raw'); A.tofile(f'{R}/dn.raw'); subprocess.run([R+'/denoise',f'{R}/{out}.raw',f'{R}/{out}_dn.raw',str(W),str(H)],check=True); C=np.fromfile(f'{R}/{out}_dn.raw',np.float32).reshape(H,W,3)
    else: C=A[...,:3]
    C=C*exposure; y,x=np.mgrid[0:H,0:W]; r=((x/W-.5)**2*(W/H)**2+(y/H-.5)**2); C=C*(1-vig*np.clip(r/.8,0,1))[...,None].astype(np.float32)
    l=C@np.array([.2126,.7152,.0722],np.float32); C=l[...,None]+(C-l[...,None])*sat; a,b,c,d,e=2.43,.03,2.35,.58,.14; k=1.02; C=np.clip(C*.72,0,None); q=C*(a*C+b)/(C*(c*C+d)+e)*k; q=np.clip(q,0,1); q=np.where(q<=.0031308,12.92*q,1.055*q**(1/2.4)-.055); q=q+(np.random.default_rng(1).random((H,W,1),np.float32)-.5)/255; p=(np.clip(q,0,1)*255+.5).astype(np.uint8)[...,::-1]; cv2.imwrite(f'{R}/{out}.png',p); return p
