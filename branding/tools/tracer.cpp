// tracer.cpp: a small path tracer for the loorp product renders. No libraries. Reads a scene file made by scene.py, writes raw float pictures.
// g++ -O3 -march=native -ffast-math -std=c++17 -pthread tracer.cpp -o tracer
#include <immintrin.h>
#include <algorithm>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <thread>
#include <vector>
using namespace std; typedef float F; const F INF=1e30f, PI=3.14159265358979f;
struct V{F x,y,z; V(F a=0,F b=0,F c=0):x(a),y(b),z(c){} V operator+(V o)const{return{x+o.x,y+o.y,z+o.z};} V operator-(V o)const{return{x-o.x,y-o.y,z-o.z};} V operator*(F s)const{return{x*s,y*s,z*s};} V operator*(V o)const{return{x*o.x,y*o.y,z*o.z};} V operator-()const{return{-x,-y,-z};} void operator+=(V o){x+=o.x;y+=o.y;z+=o.z;} F operator[](int i)const{return (&x)[i];}};
F dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} V cross(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};} F len(V a){return sqrtf(dot(a,a));} V norm(V a){return a*(1/max(len(a),1e-20f));} F lum(V a){return .2126f*a.x+.7152f*a.y+.0722f*a.z;} F mx(V a){return max(a.x,max(a.y,a.z));}
struct Rng{uint64_t s; Rng(uint64_t a):s(a*0x9E3779B97F4A7C15ull+0x1234567){next();next();} uint32_t next(){uint64_t o=s; s=o*6364136223846793005ull+1442695040888963407ull; uint32_t x=((o>>18)^o)>>27,r=o>>59; return x>>r|x<<((-r)&31);} F f(){return (next()>>8)*(1.f/16777216.f);}};
void basis(V n,V&t,V&b){F s=n.z>=0?1:-1,a=-1/(s+n.z),c=n.x*n.y*a; t={1+s*n.x*n.x*a,s*c,-s*n.x}; b={c,s+n.y*n.y*a,-n.y};}
// materials. kind: 0 plastic (diffuse under a coat), 1 metal, 2 light, 3 clear or tinted resin, 4 woven nylon, 5 backdrop
struct Mat{int kind; F col[3],rough,ior,bump,scale,sheen,p0,p1,p2; F emit[3];};
struct Light{F p[3],u[3],v[3],e[3]; F two,vis;};   // rectangle: corner p, edges u v, shines along cross(u,v)
struct Tri{V a,e1,e2;};
vector<V> P,N; vector<F> UV; vector<uint32_t> I; vector<uint16_t> M; vector<Mat> mats; vector<Light> lights; uint32_t nT;
// ---- BVH, 8 wide
struct alignas(32) Node{F lo[3][8],hi[3][8]; uint32_t ch[8]; uint8_t cnt[8];}; vector<Node> nodes; struct alignas(32) T8{F v[9][8]; uint32_t id[8];}; vector<T8> leaves;
struct Box{V lo{INF,INF,INF},hi{-INF,-INF,-INF}; void add(V p){lo={min(lo.x,p.x),min(lo.y,p.y),min(lo.z,p.z)};hi={max(hi.x,p.x),max(hi.y,p.y),max(hi.z,p.z)};} void add(const Box&b){add(b.lo);add(b.hi);} F area()const{V d=hi-lo; return d.x<0?0:2*(d.x*d.y+d.y*d.z+d.z*d.x);}};
struct BN{Box b; uint32_t l,r,s,n;}; vector<BN> bn; vector<uint32_t> ord; vector<Box> tb; vector<V> tc;
uint32_t build(uint32_t s,uint32_t n){
    uint32_t me=bn.size(); bn.push_back({}); Box b,c; for(uint32_t i=s;i<s+n;i++){b.add(tb[ord[i]]);c.add(tc[ord[i]]);} bn[me].b=b; bn[me].s=s; bn[me].n=n; bn[me].l=bn[me].r=0; if(n<=6) return me;
    F best=INF; int ax=-1; F cut=0; const int B=24;
    for(int a=0;a<3;a++){ F lo=c.lo[a],w=c.hi[a]-lo; if(w<1e-9f) continue; Box bb[B]; int k[B]={0}; for(uint32_t i=s;i<s+n;i++){int q=min(B-1,int((tc[ord[i]][a]-lo)/w*B)); bb[q].add(tb[ord[i]]);k[q]++;}
        F rA[B]; int rk[B]; Box r; int kk=0; for(int i=B-1;i>0;i--){r.add(bb[i]);kk+=k[i];rA[i]=r.area();rk[i]=kk;} Box l; int lk=0; for(int i=0;i<B-1;i++){l.add(bb[i]);lk+=k[i]; if(!lk||!rk[i+1]) continue; F q=l.area()*((lk+7)/8)+rA[i+1]*((rk[i+1]+7)/8); if(q<best){best=q;ax=a;cut=lo+w*(i+1)/B;}} }
    uint32_t m; if(ax<0) m=s+n/2; else {m=partition(ord.begin()+s,ord.begin()+s+n,[&](uint32_t t){return tc[t][ax]<cut;})-ord.begin(); if(m==s||m==s+n) m=s+n/2;}
    uint32_t l=build(s,m-s),r=build(m,s+n-m); bn[me].l=l; bn[me].r=r; return me; }
uint32_t collapse(uint32_t b){
    uint32_t c[8]; int k=1; c[0]=b; while(k<8){int j=-1; F a=-1; for(int i=0;i<k;i++) if(bn[c[i]].l&&bn[c[i]].b.area()>a){a=bn[c[i]].b.area();j=i;} if(j<0) break; uint32_t q=c[j]; c[j]=bn[q].l; c[k++]=bn[q].r;}
    uint32_t me=nodes.size(); nodes.push_back({}); for(int i=0;i<8;i++) for(int a=0;a<3;a++){nodes[me].lo[a][i]=INF;nodes[me].hi[a][i]=-INF;}
    for(int i=0;i<k;i++){BN q=bn[c[i]]; for(int a=0;a<3;a++){nodes[me].lo[a][i]=q.b.lo[a]-1e-4f;nodes[me].hi[a][i]=q.b.hi[a]+1e-4f;} if(q.l){uint32_t x=collapse(c[i]); nodes[me].ch[i]=x;nodes[me].cnt[i]=0;} else {nodes[me].ch[i]=leaves.size();nodes[me].cnt[i]=1; T8 t; for(int j=0;j<8;j++){uint32_t id=ord[q.s+min<uint32_t>(j,q.n-1)]; V a=P[I[3*id]],e1=P[I[3*id+1]]-a,e2=P[I[3*id+2]]-a; F w[9]={a.x,a.y,a.z,e1.x,e1.y,e1.z,e2.x,e2.y,e2.z}; for(int z=0;z<9;z++) t.v[z][j]=w[z]; t.id[j]=id;} leaves.push_back(t);}}
    return me; }
struct Hit{F t=INF,u=0,v=0; uint32_t id=~0u;};
template<bool ANY> bool trace(V o,V d,Hit&h){
    auto s=[](F x){return fabsf(x)<1e-12f?(x<0?-1e-12f:1e-12f):x;}; V i{1/s(d.x),1/s(d.y),1/s(d.z)}; __m256 ox=_mm256_set1_ps(o.x),oy=_mm256_set1_ps(o.y),oz=_mm256_set1_ps(o.z),ix=_mm256_set1_ps(i.x),iy=_mm256_set1_ps(i.y),iz=_mm256_set1_ps(i.z),dx=_mm256_set1_ps(d.x),dy=_mm256_set1_ps(d.y),dz=_mm256_set1_ps(d.z);
    struct E{uint32_t c; F t; uint8_t leaf;} st[192]; int sp=0; st[sp++]={0,0,0}; bool any=false; int nx=i.x<0,ny=i.y<0,nz=i.z<0;
    while(sp){E e=st[--sp]; if(e.t>=h.t) continue;
        if(e.leaf){const T8&t=leaves[e.c]; __m256 e1x=_mm256_load_ps(t.v[3]),e1y=_mm256_load_ps(t.v[4]),e1z=_mm256_load_ps(t.v[5]),e2x=_mm256_load_ps(t.v[6]),e2y=_mm256_load_ps(t.v[7]),e2z=_mm256_load_ps(t.v[8]);
            __m256 px=_mm256_fmsub_ps(dy,e2z,_mm256_mul_ps(dz,e2y)),py=_mm256_fmsub_ps(dz,e2x,_mm256_mul_ps(dx,e2z)),pz=_mm256_fmsub_ps(dx,e2y,_mm256_mul_ps(dy,e2x)); __m256 det=_mm256_fmadd_ps(e1x,px,_mm256_fmadd_ps(e1y,py,_mm256_mul_ps(e1z,pz))),inv=_mm256_div_ps(_mm256_set1_ps(1),det);
            __m256 tx=_mm256_sub_ps(ox,_mm256_load_ps(t.v[0])),ty=_mm256_sub_ps(oy,_mm256_load_ps(t.v[1])),tz=_mm256_sub_ps(oz,_mm256_load_ps(t.v[2])); __m256 u=_mm256_mul_ps(inv,_mm256_fmadd_ps(tx,px,_mm256_fmadd_ps(ty,py,_mm256_mul_ps(tz,pz))));
            __m256 qx=_mm256_fmsub_ps(ty,e1z,_mm256_mul_ps(tz,e1y)),qy=_mm256_fmsub_ps(tz,e1x,_mm256_mul_ps(tx,e1z)),qz=_mm256_fmsub_ps(tx,e1y,_mm256_mul_ps(ty,e1x)); __m256 v=_mm256_mul_ps(inv,_mm256_fmadd_ps(dx,qx,_mm256_fmadd_ps(dy,qy,_mm256_mul_ps(dz,qz)))),T=_mm256_mul_ps(inv,_mm256_fmadd_ps(e2x,qx,_mm256_fmadd_ps(e2y,qy,_mm256_mul_ps(e2z,qz))));
            __m256 z=_mm256_setzero_ps(),m=_mm256_and_ps(_mm256_cmp_ps(u,z,_CMP_GE_OQ),_mm256_and_ps(_mm256_cmp_ps(v,z,_CMP_GE_OQ),_mm256_and_ps(_mm256_cmp_ps(_mm256_add_ps(u,v),_mm256_set1_ps(1),_CMP_LE_OQ),_mm256_and_ps(_mm256_cmp_ps(T,_mm256_set1_ps(1e-4f),_CMP_GT_OQ),_mm256_cmp_ps(T,_mm256_set1_ps(h.t),_CMP_LT_OQ))))); int k=_mm256_movemask_ps(m); if(!k) continue;
            alignas(32) F TT[8],U[8],W[8]; _mm256_store_ps(TT,T);_mm256_store_ps(U,u);_mm256_store_ps(W,v); if(ANY){while(k){int j=__builtin_ctz(k);k&=k-1; int q=mats[M[t.id[j]]].kind; if(q!=3&&q!=2) return true; h.id=t.id[j];} continue;} while(k){int j=__builtin_ctz(k);k&=k-1; if(TT[j]<h.t){h={TT[j],U[j],W[j],t.id[j]};any=true;}} continue;}
        const Node&n=nodes[e.c]; __m256 a=_mm256_mul_ps(_mm256_sub_ps(_mm256_load_ps(nx?n.hi[0]:n.lo[0]),ox),ix),b=_mm256_mul_ps(_mm256_sub_ps(_mm256_load_ps(ny?n.hi[1]:n.lo[1]),oy),iy),c=_mm256_mul_ps(_mm256_sub_ps(_mm256_load_ps(nz?n.hi[2]:n.lo[2]),oz),iz),A=_mm256_mul_ps(_mm256_sub_ps(_mm256_load_ps(nx?n.lo[0]:n.hi[0]),ox),ix),B=_mm256_mul_ps(_mm256_sub_ps(_mm256_load_ps(ny?n.lo[1]:n.hi[1]),oy),iy),C=_mm256_mul_ps(_mm256_sub_ps(_mm256_load_ps(nz?n.lo[2]:n.hi[2]),oz),iz);
        __m256 tn=_mm256_max_ps(_mm256_max_ps(a,b),_mm256_max_ps(c,_mm256_setzero_ps())),tf=_mm256_min_ps(_mm256_min_ps(A,B),_mm256_min_ps(C,_mm256_set1_ps(h.t))); int k=_mm256_movemask_ps(_mm256_cmp_ps(tn,tf,_CMP_LE_OQ)); if(!k) continue; alignas(32) F q[8]; _mm256_store_ps(q,tn); int s0=sp; while(k){int j=__builtin_ctz(k);k&=k-1; E x{n.ch[j],q[j],n.cnt[j]}; int p=sp++; while(p>s0&&st[p-1].t<x.t){st[p]=st[p-1];p--;} st[p]=x;} }
    return any; }
F hash3(int x,int y,int z){uint32_t h=x*374761393u+y*668265263u+z*2147483647u; h=(h^(h>>13))*1274126177u; return ((h^(h>>16))&0xffffff)*(1.f/16777216.f);}
F noise(V p){int x=floorf(p.x),y=floorf(p.y),z=floorf(p.z); F a=p.x-x,b=p.y-y,c=p.z-z; a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c); F r=0; for(int i=0;i<8;i++) r+=hash3(x+(i&1),y+(i>>1&1),z+(i>>2))*((i&1)?a:1-a)*((i>>1&1)?b:1-b)*((i>>2)?c:1-c); return r*2-1;}
F fres(F c,F ior){c=min(1.f,fabsf(c)); F g=ior*ior-1+c*c; if(g<0) return 1; g=sqrtf(g); F a=(g-c)/(g+c),b=(c*(g+c)-1)/(c*(g-c)+1); return .5f*a*a*(1+b*b);}
F D(F nh,F a){F q=nh*nh*(a*a-1)+1; return a*a/(PI*q*q);} F G1(F c,F a){return 2*c/(c+sqrtf(a*a+(1-a*a)*c*c));}
V sampleH(V wo,F a,Rng&r){V v=norm({a*wo.x,a*wo.y,wo.z}); F l=v.x*v.x+v.y*v.y; V t1=l>1e-9f?V(-v.y,v.x,0)*(1/sqrtf(l)):V(1,0,0),t2=cross(v,t1); F R=sqrtf(r.f()),p=2*PI*r.f(),x=R*cosf(p),y=R*sinf(p),s=.5f*(1+v.z); y=(1-s)*sqrtf(max(0.f,1-x*x))+s*y; V n=t1*x+t2*y+v*sqrtf(max(0.f,1-x*x-y*y)); return norm({a*n.x,a*n.y,max(1e-6f,n.z)});}
struct Surf{V p,n,g; V col; F rough,ior,sheen; int kind; const Mat*m; V t,b;};
V env0,env1; F envrot=0; V sky(V d){F t=.5f+.5f*d.z; return env0*(1-t)+env1*t;}
// value and pdf of all lobes. wo, wi in the frame of n
V evalB(const Surf&s,V wo,V wi,F&pdf){ pdf=0; if(wi.z<=0||wo.z<=0) return 0; V h=norm(wo+wi); F a=max(.002f,s.rough*s.rough),d=D(h.z,a),g=G1(wo.z,a)*G1(wi.z,a),hv=max(1e-5f,dot(wo,h)); F ps=d*G1(wo.z,a)*hv/(wo.z*4*hv);
    if(s.kind==1){F c=powf(1-hv,5); V f=s.col+(V(1,1,1)-s.col)*c; pdf=ps; return f*(d*g/(4*wo.z*wi.z));}
    F f=fres(hv,s.ior),fo=fres(wo.z,s.ior),fi=fres(wi.z,s.ior); F w=clamp(fo+.12f,.1f,.9f); if(s.kind==5) w=clamp(fo,.02f,.9f); pdf=w*ps+(1-w)*wi.z/PI; V r=s.col*((1-fo)*(1-fi)*1.05f/PI)+V(1,1,1)*(f*d*g/(4*wo.z*wi.z)); if(s.sheen>0){F q=powf(1-hv,3); F sh=s.sheen*(2+1/.35f)*powf(max(1e-4f,1-h.z*h.z),.5f/.35f)/(2*PI)/(4*(wo.z+wi.z-wo.z*wi.z)); r+=(s.col*.6f+V(.4f,.4f,.4f))*sh*(.6f+.4f*q);} return r; }
V sampB(const Surf&s,V wo,Rng&r){F a=max(.002f,s.rough*s.rough); F fo=fres(wo.z,s.ior),w=s.kind==1?1:s.kind==5?clamp(fo,.02f,.9f):clamp(fo+.12f,.1f,.9f); if(r.f()<w){V h=sampleH(wo,a,r); return h*(2*dot(wo,h))-wo;} F q=r.f(),p=2*PI*r.f(),R=sqrtf(q); return {R*cosf(p),R*sinf(p),sqrtf(1-q)};}
F fold(F x){return x-floorf(x);}
void shade(const Hit&h,V o,V d,Surf&s){ uint32_t a=I[3*h.id],b=I[3*h.id+1],c=I[3*h.id+2]; F w=1-h.u-h.v; s.p=o+d*h.t; s.g=norm(cross(P[b]-P[a],P[c]-P[a])); s.n=norm(N[a]*w+N[b]*h.u+N[c]*h.v); const Mat&m=mats[M[h.id]]; s.m=&m; s.kind=m.kind; s.col={m.col[0],m.col[1],m.col[2]}; s.rough=m.rough; s.ior=m.ior; s.sheen=m.sheen;
    if(dot(s.g,d)>0&&m.kind!=3){s.g=-s.g;} if(dot(s.n,s.g)<0) s.n=-s.n;
    if(m.kind==4){ // nylon: filaments along each yarn, from u (along the strap) and v (across), in yarn widths
        F u=UV[2*a]*w+UV[2*b]*h.u+UV[2*c]*h.v,v=UV[2*a+1]*w+UV[2*b+1]*h.u+UV[2*c+1]*h.v; V du=P[b]-P[a],dv=P[c]-P[a]; F u1=UV[2*b]-UV[2*a],v1=UV[2*b+1]-UV[2*a+1],u2=UV[2*c]-UV[2*a],v2=UV[2*c+1]-UV[2*a+1],q=u1*v2-u2*v1; V tu=1,tv={0,1,0}; if(fabsf(q)>1e-12f){tu=norm((du*v2-dv*v1)*(1/q));tv=norm((dv*u1-du*u2)*(1/q));}
        int iu=floorf(u),iv=floorf(v); bool warp=((iu+2*iv)&3)<2; F tone=.82f+.36f*hash3(warp?iv:iu,warp?iu/5:iv/5,warp); F f=warp?fold(v):fold(u); int fil=int(f*9); F ph=fold(f*9)-.5f, tw=(hash3(iu*9+fil,iv,7)-.5f)*.35f; V ac=warp?tv:tu,al=warp?tu:tv; s.n=norm(s.n+ac*(ph*1.05f*m.bump)+al*(tw*m.bump)+ac*(.18f*m.bump*noise({u*3,v*3,1.7f}))); s.col=s.col*(tone*(.72f+.28f*cosf(ph*PI))); }
    else if(m.bump>0){V q=s.p*m.scale; F e=.35f; F n0=noise(q)+.5f*noise(q*2.3f); V g{noise(q+V(e,0,0))+.5f*noise((q+V(e,0,0))*2.3f)-n0,noise(q+V(0,e,0))+.5f*noise((q+V(0,e,0))*2.3f)-n0,noise(q+V(0,0,e))+.5f*noise((q+V(0,0,e))*2.3f)-n0}; g=g-s.n*dot(g,s.n); s.n=norm(s.n-g*(m.bump/e)); s.rough=clamp(s.rough*(1+.10f*n0),.02f,1.f);}
    if(dot(s.n,d)>-.02f&&m.kind!=3) s.n=norm(s.n-d*(dot(s.n,d)+.03f)); basis(s.n,s.t,s.b); }
V through(V o,V d,F tmax,Rng&r){ // light reaching along a line, tinted by clear resin
    {Hit h; h.t=tmax*(1-1e-4f); if(trace<true>(o,d,h)) return 0; if(h.id==~0u) return V(1,1,1);}
    V T{1,1,1}; F t0=1e-3f; V p=o; F left=tmax; for(int i=0;i<12;i++){Hit h; h.t=left*(1-1e-4f); if(!trace<false>(p,d,h)) return T; const Mat&m=mats[M[h.id]]; if(m.kind==2){left-=h.t; p=p+d*(h.t+t0); continue;} if(m.kind!=3) return 0; V g=norm(cross(P[I[3*h.id+1]]-P[I[3*h.id]],P[I[3*h.id+2]]-P[I[3*h.id]])); F c=dot(d,g); if(c>0) T=T*V(expf(-m.col[0]*h.t),expf(-m.col[1]*h.t),expf(-m.col[2]*h.t)); T=T*(1-fres(c,m.ior)); p=p+d*(h.t+t0); left-=h.t+t0; if(left<=0) return T;} return 0; }
struct Pix{V c,a,n; F z; int paper=0,clear=0;};
V clampL(V c,F m){F l=mx(c); return l>m?c*(m/l):c;}
Pix radiance(V o,V d,Rng&r,int maxb){ Pix out{0,0,0,0}; V T{1,1,1},L; F pdfB=0; bool spec=true,first=true; int inside=0;
    for(int b=0;b<maxb;b++){ Hit h; bool ok=trace<false>(o,d,h); // visible lights
        for(auto&l:lights){V p(l.p[0],l.p[1],l.p[2]),u(l.u[0],l.u[1],l.u[2]),v(l.v[0],l.v[1],l.v[2]),n=cross(u,v); F ar=len(n); n=n*(1/ar); F c=dot(d,n); if(c>-1e-5f&&l.two<.5f||fabsf(c)<1e-6f) continue; F t=dot(p-o,n)/c; if(t<1e-3f||t>h.t) continue; V q=o+d*t-p; F a=dot(q,u)/dot(u,u),e=dot(q,v)/dot(v,v); if(a<0||a>1||e<0||e>1) continue; if(b==0&&l.vis<.5f) continue; F soft=min(1.f,min(min(a,1-a),min(e,1-e))*12+.25f); F w=1; if(!spec){F pl=t*t/(fabsf(c)*ar)/lights.size(); w=pdfB*pdfB/(pdfB*pdfB+pl*pl);} L+=clampL(T*V(l.e[0],l.e[1],l.e[2])*(w*soft),b?14.f:60.f);}
        if(!ok){V s=sky(d); L+=T*s; if(first){out.a=V(.5f,.5f,.5f);out.n=-d;out.z=1e4f;} break;}
        Surf s; shade(h,o,d,s); if(first){if(b==0){out.paper=s.kind==5; out.clear=s.kind==3;}out.n=s.n;out.z=h.t;out.a=s.kind==1?s.col:s.kind==3?V(.5f,.5f,.5f):s.col; }
        if(s.kind==2){L+=T*V(s.m->emit[0],s.m->emit[1],s.m->emit[2]); break;}
        if(s.kind==3){ bool in=dot(d,s.n)>0||dot(d,s.g)>0; V n=in?-s.n:s.n; if(dot(n,d)>0) n=-n; if(in) T=T*V(expf(-s.m->col[0]*h.t),expf(-s.m->col[1]*h.t),expf(-s.m->col[2]*h.t)); F e=in?s.ior:1/s.ior,c=-dot(d,n); F f=fres(c,in?1/s.ior:s.ior); V nd; F k=1-e*e*(1-c*c); if(k<0||r.f()<f) nd=d+n*(2*c); else nd=norm(d*e+n*(e*c-sqrtf(k))); if(s.rough>.02f){V t,q; basis(nd,t,q); F R=s.rough*s.rough*sqrtf(-log(max(1e-6f,r.f()))),p=2*PI*r.f(); nd=norm(nd+t*(R*cosf(p))+q*(R*sinf(p)));} o=s.p+nd*1e-3f; d=nd; spec=true; if(b>5&&mx(T)<.02f) break; continue; }
        first=false; V wo(dot(-d,s.t),dot(-d,s.b),dot(-d,s.n)); wo.z=max(wo.z,.01f);
        V po=s.p+s.g*1.2e-2f; /* 12 um: positions on very long thin triangles are not more exact than a few um */ if(!lights.empty()){ int li=min<int>(lights.size()-1,r.f()*lights.size()); auto&l=lights[li]; V p(l.p[0],l.p[1],l.p[2]),u(l.u[0],l.u[1],l.u[2]),v(l.v[0],l.v[1],l.v[2]),n=cross(u,v); F ar=len(n); n=n*(1/ar); F a=r.f(),e=r.f(); V q=p+u*a+v*e-po; F t2=dot(q,q),t=sqrtf(t2); q=q*(1/t); F c=-dot(q,n); if(l.two>.5f) c=fabsf(c); V wi(dot(q,s.t),dot(q,s.b),dot(q,s.n)); if(c>0&&wi.z>0&&dot(q,s.g)>0){F pb; V f=evalB(s,wo,wi,pb); if(mx(f)>0){F pl=t2/(c*ar)/lights.size(),w=pl*pl/(pl*pl+pb*pb),soft=min(1.f,min(min(a,1-a),min(e,1-e))*12+.25f); V vis=through(po,q,t,r); L+=clampL(T*f*V(l.e[0],l.e[1],l.e[2])*vis*(wi.z*w*soft/pl),b?8.f:60.f);}} }
        V wi=sampB(s,wo,r); F pb; V f=evalB(s,wo,wi,pb); if(pb<1e-8f||mx(f)<=0) break; V nd=s.t*wi.x+s.b*wi.y+s.n*wi.z; if(dot(nd,s.g)<=0) break; T=T*f*(wi.z/pb); pdfB=pb; spec=false; o=po; d=nd; if(b>1){F q=min(.90f,mx(T)*1.6f); if(r.f()>q) break; T=T*(1/q);} }
    out.c=L; return out; }
template<class T> void rd(FILE*f,vector<T>&v,size_t n){v.resize(n); if(n&&fread(v.data(),sizeof(T),n,f)!=n){puts("scene file too short");exit(1);}}
int main(int c,char**v){ // tracer scene.bin out.raw W H spp threads
    FILE*f=fopen(v[1],"rb"); uint32_t hd[4]; if(fread(hd,4,4,f)!=4) return 1; F cam[24]; if(fread(cam,4,24,f)!=24) return 1; rd(f,mats,hd[2]); rd(f,lights,hd[3]); vector<F> q; rd(f,q,hd[0]*3); P.resize(hd[0]); memcpy((void*)P.data(),q.data(),q.size()*4); rd(f,q,hd[0]*3); N.resize(hd[0]); memcpy((void*)N.data(),q.data(),q.size()*4); rd(f,UV,hd[0]*2); rd(f,I,hd[1]*3); rd(f,M,hd[1]); fclose(f); nT=hd[1];
    int W=atoi(v[3]),H=atoi(v[4]),S=atoi(v[5]),TH=c>6?atoi(v[6]):thread::hardware_concurrency(); auto t0=chrono::steady_clock::now(); auto sec=[&]{return chrono::duration<double>(chrono::steady_clock::now()-t0).count();};
    tb.resize(nT);tc.resize(nT);ord.resize(nT); for(uint32_t i=0;i<nT;i++){Box b; for(int k=0;k<3;k++) b.add(P[I[3*i+k]]); tb[i]=b; tc[i]=(b.lo+b.hi)*.5f; ord[i]=i;} bn.reserve(nT); build(0,nT); nodes.reserve(nT/8); leaves.reserve(nT/2); collapse(0); bn=vector<BN>(); tb=vector<Box>(); tc=vector<V>(); ord=vector<uint32_t>();
    printf("%u triangles, %zu nodes, built in %.1f s\n",nT,nodes.size(),sec()); fflush(stdout);
    V eye(cam[0],cam[1],cam[2]),look(cam[3],cam[4],cam[5]),up(cam[6],cam[7],cam[8]); F tanh=cam[9],focus=cam[10],ap=cam[11],sx=cam[18],sy=cam[19]; env0={cam[12],cam[13],cam[14]}; env1={cam[15],cam[16],cam[17]}; int maxb=cam[20]; F ortho=cam[21]; V fw=norm(look-eye),rt=norm(cross(fw,up)),u=cross(rt,fw);
    vector<F> img((size_t)W*H*13,0.f); atomic<int> row{0}; const int B=16; int BW=(W+B-1)/B,BH=(H+B-1)/B; atomic<int> done{0};
    auto work=[&]{ for(int k;(k=row++)<BW*BH;){ int bx=k%BW*B,by=k/BW*B; for(int y=by;y<min(H,by+B);y++) for(int x=bx;x<min(W,bx+B);x++){ Rng r((uint64_t)y*W+x+77); V C,A,Nn; F Z=0,m2=0; V hC[2]; int pap=0,clr=0,S1=S; for(int s=0;s<S1;s++){ if(s==8&&clr>=3) S1=S*24; // clear resin: mirror or window at random, needs many
            if(s==8&&pap==8) S1=max(16,S/3); // empty paper needs fewer samples
            // stratified inside the pixel, tent filter
            int g=max(1,(int)sqrtf(S1)); F a=((s%g)+r.f())/g,b=((s/g%g)+r.f())/g; auto tent=[](F q){return q<.5f?sqrtf(2*q)-1:1-sqrtf(2-2*q);}; F px=x+.5f+tent(a)*.9f,py=y+.5f+tent(b)*.9f; F X=((2*px/W-1)+sx)*tanh*W/H,Y=((1-2*py/H)+sy)*tanh; V d,o; if(ortho>0){d=fw;o=eye+rt*(X*ortho)+u*(Y*ortho);} else {d=fw+rt*X+u*Y; V fp=eye+d*focus; F R=sqrtf(r.f())*ap,p=2*PI*r.f(); o=eye+rt*(R*cosf(p))+u*(R*sinf(p)); d=norm(fp-o);}
            Pix q=radiance(o,d,r,maxb); if(!(lum(q.c)<1e6f)) q.c=0; pap+=q.paper; clr+=q.clear; C+=q.c; hC[s&1]+=q.c; A+=q.a; Nn+=q.n; Z+=q.z; F l=lum(q.c); m2+=l*l;} F i=1.f/S1; C=C*i; F l=lum(C); F*o=&img[((size_t)y*W+x)*13]; o[0]=C.x;o[1]=C.y;o[2]=C.z;o[3]=A.x*i;o[4]=A.y*i;o[5]=A.z*i;o[6]=Nn.x*i;o[7]=Nn.y*i;o[8]=Nn.z*i;o[9]=Z*i;o[10]=max(0.f,m2*i-l*l)*i;o[11]=lum(hC[0])*2*i;o[12]=lum(hC[1])*2*i;} int dn=++done; if(dn%(BW*BH/10+1)==0){printf("%d %% %.0f s\n",100*dn/(BW*BH),sec());fflush(stdout);} } };
    vector<thread> th; for(int i=0;i<TH;i++) th.emplace_back(work); for(auto&t:th) t.join(); FILE*g=fopen(v[2],"wb"); fwrite(img.data(),4,img.size(),g); fclose(g); printf("done %.1f s, %.2f M paths/s\n",sec(),(double)W*H*S/sec()/1e6); }
