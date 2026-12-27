/* A study, not a test with pass or fail: how far off is the variability on six made-up pulse shapes, with breathing and partly slow noise?
 * make shapes */
#include "lp0_health.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
static double u(void){return (rand()+1.0)/(RAND_MAX+2.0);} static double gs(void){return sqrt(-2*log(u()))*cos(6.28318530718*u());}
static double g(double x,double c,double w){x=(x-c)/w;return exp(-.5*x*x);}
/* s = seconds since the beat, rr = its length. All about 1 high */
static double shape(int k,double s,double rr){ switch(k){
 case 0: return g(s/rr,.2,.09)+.35*g(s/rr,.5,.12);                          /* the one V0.2 was tuned on */
 case 1: return g(s,.17,.07)+.35*g(s,.42,.10);                              /* fixed length, does not stretch with the beat */
 case 2: return s<0?0: 1.9*(1-exp(-s/.06))*exp(-s/.22);                     /* fast rise, slow fall */
 case 3: return g(s,.13,.045)+.55*g(s,.30,.06)+.30*g(s,.48,.07);            /* young artery: sharp, clear notch */
 case 4: return g(s,.24,.11)+.75*g(s,.44,.13);                              /* old or cold: broad double hump */
 default: return g(s,.20,.13); } }                                          /* round */
static const char*N[]={"tuned on this","fixed length","fast rise","sharp, notch","broad, double","round"};
static lp0_ppg_t W; static lp0_hrv_t H;
int main(int ac,char**av){ int det=ac>1; for(int k=0;k<6;k++) for(int m=0;m<3;m++){ double nz=(double[]){.02,.05,.08}[m]; double wb=0,wr=0; int use=0,all=0,big=0; double lo=0,hi=0;
  for(int bpm=45;bpm<=75;bpm+=10) for(int v=0;v<4;v++){ double sd=(double[]){10,20,40,60}[v]/1.0; srand(bpm*10+v); lp0_ppg_init(&W); lp0_hrv_restart(&H); H.rate=0; double base=60./bpm,tb=0,b[4000],rr=base,prr=base,brown=0; int nb=0,ok=0; double e=0,ee=0,tr0=0;
    for(int i=0;i<25*60*31;i++){ double t=i*.04; while(t>=tb+rr){ b[nb++]=rr*1000; tb+=rr; prr=rr; double resp=sin(6.2832*.23*tb); rr=base+sd*.001*(.9*resp+.45*gs()); if(rr<.4)rr=.4; }
      brown=.98*brown+.2*gs(); double nn=nz*(.8*gs()+.6*brown*.7); /* partly slow noise */ double x=shape(k,t-tb,rr)+shape(k,t-tb+prr,prr)+shape(k,t-tb-rr,rr); double s=200000-1500*(x*(1+.12*sin(6.2832*.23*t))+nn+.5*sin(6.2832*.23*t)); s=floor(s/16)*16;
      lp0_ppg_push(&W,(float)s); if(lp0_hrv_push(&H,(float)s,true,W.conf>.45f?W.hr:0)){ double d=0;int c=0; for(int q=1;q<nb;q++){d+=(b[q]-b[q-1])*(b[q]-b[q-1]);c++;} double tr=sqrt(d/c); nb=0; if(i>25*70){ all++; if(H.rmssd>0){ use++; ok++; double er=H.rmssd-tr; e+=er; ee+=er*er; tr0+=tr; big+=fabs(er)>10; } } } }
    if(det&&!ok) printf("   %s bpm %d sd %.0f noise %.2f: NONE used; last hr %.1f good %d noise %.2f\n",N[k],bpm,sd,nz,H.hr,H.good_pct,H.noise);
    if(ok){ double bi=e/ok; wb+=bi; if(bi<lo)lo=bi; if(bi>hi)hi=bi; wr+=ee/ok; if(det) printf("   %s bpm %d true %.0f noise %.2f: used %d, bias %+.1f rms %.1f\n",N[k],bpm,tr0/ok,nz,ok,bi,sqrt(ee/ok)); } }
  printf("%-15s noise %.2f: %3d %% of minutes used, mean error %+5.1f to %+5.1f ms, rms %4.1f, over 10 ms off: %d of %d\n",N[k],nz,100*use/all,lo,hi,sqrt(wr/16),big,use); } }
