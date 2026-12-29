// takes the grain out of a path traced picture: weighted averages over like pixels, guided by surface colour, normal and depth, and by how noisy each pixel is
// g++ -O3 -march=native -ffast-math -std=c++17 -pthread denoise.cpp -o denoise
#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <thread>
#include <vector>
using namespace std; typedef float F;
int main(int c,char**v){int W=atoi(v[3]),H=atoi(v[4]); vector<F> a((size_t)W*H*13); FILE*f=fopen(v[1],"rb"); if(fread(a.data(),4,a.size(),f)!=a.size()) return 1; fclose(f);
    size_t n=(size_t)W*H; vector<F> col(n*3),var(n),out(n*3); auto L=[](const F*p){return .2126f*p[0]+.7152f*p[1]+.0722f*p[2];};
    // split off the surface colour, so that texture stays sharp
    vector<F> alb(n*3); for(size_t i=0;i<n;i++){for(int k=0;k<3;k++){alb[3*i+k]=max(a[13*i+3+k],.015f);col[3*i+k]=a[13*i+k]/alb[3*i+k];} F l=L(&alb[3*i]); var[i]=a[13*i+10]/(l*l);}
    // variance is noisy too: smooth it 5 x 5
    vector<F> sv(n); for(int y=0;y<H;y++) for(int x=0;x<W;x++){F s=0,w=0; for(int j=-2;j<=2;j++) for(int i=-2;i<=2;i++){int X=min(W-1,max(0,x+i)),Y=min(H-1,max(0,y+j)); s+=var[(size_t)Y*W+X];w++;} sv[(size_t)y*W+x]=s/w;}
    const int R=7,Pp=2; const F kc=.55f; atomic<int> row{0}; auto work=[&]{for(int y;(y=row++)<H;) for(int x=0;x<W;x++){size_t p=(size_t)y*W+x; const F*A=&a[13*p]; F s[3]={0,0,0},sw=0; 
        for(int j=-R;j<=R;j++){int Y=y+j; if(Y<0||Y>=H) continue; for(int i=-R;i<=R;i++){int X=x+i; if(X<0||X>=W) continue; size_t q=(size_t)Y*W+X; const F*B=&a[13*q]; F dn=0,da=0; for(int k=6;k<9;k++) dn+=(A[k]-B[k])*(A[k]-B[k]); for(int k=3;k<6;k++){F t=(A[k]-B[k])/(A[k]+B[k]+.02f); da+=t*t;} F dz=(A[9]-B[9])/(A[9]*.004f*(abs(i)+abs(j)+1)+.05f); F g=dn*14.f+da*6.f+dz*dz*.25f; if(g>6) continue;
            F d=0; int m=0; for(int t=-Pp;t<=Pp;t++){int y1=y+t,y2=Y+t; if(y1<0||y2<0||y1>=H||y2>=H) continue; for(int u=-Pp;u<=Pp;u++){int x1=x+u,x2=X+u; if(x1<0||x2<0||x1>=W||x2>=W) continue; size_t P=(size_t)y1*W+x1,Q=(size_t)y2*W+x2; F vp=sv[P],vq=sv[Q],vm=min(vp,vq); for(int k=0;k<3;k++){F e=col[3*P+k]-col[3*Q+k]; d+=(e*e-(vp+vm))/(1e-7f+kc*kc*2*(vp+vq));} m+=3;}} F w=exp(-max(0.f,d/m)-g); s[0]+=w*col[3*q];s[1]+=w*col[3*q+1];s[2]+=w*col[3*q+2];sw+=w;}} for(int k=0;k<3;k++) out[3*p+k]=s[k]/sw*alb[3*p+k];}}; vector<thread> th; for(unsigned i=0;i<max(1u,thread::hardware_concurrency());i++) th.emplace_back(work); for(auto&t:th) t.join();
    f=fopen(v[2],"wb"); fwrite(out.data(),4,out.size(),f); fclose(f);}
