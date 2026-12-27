/* pulse, variability and sleep code on made-up signals */
#include "../core/lp0_health.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
static double u(void){return (rand()+1.0)/(RAND_MAX+2.0);} static double gs(void){return sqrt(-2*log(u()))*cos(6.28318530718*u());}
static double hump(double x,double c,double w){x=(x-c)/w;return exp(-.5*x*x);}
static double wave(double ph){return hump(ph,.20,.09)+.35*hump(ph,.50,.12);}
static lp0_ppg_t W; static lp0_hrv_t H;
int main(void){
  int fail=0; double worst_hr=0,worst_r=0;
  for(int bpm=42;bpm<=118;bpm+=11) for(int v=0;v<4;v++) for(int nz=0;nz<2;nz++){
    srand((unsigned)(bpm*100+v*10+nz)); lp0_ppg_init(&W); lp0_hrv_restart(&H); H.rate=0; double sd=(double[]){4,12,30,55}[v];
    if(sd>60000./bpm*.05) continue;
    double tb=0,rr=60000./bpm,next=rr; double rs=0,prev=0; int nr=0; double sum=0; int m=0; double eh=0,er=0; int got=0;
    double acc_r=0; int k=0; double beats[400]; int nb=0; int t0=0;
    for(int i=0;i<25*60*6;i++){ double t=i*40.;
      while(t>=tb+next){ if(nb<400) beats[nb++]=next; tb+=next; next=rr+sd*gs(); if(next<350) next=350; }
      double sig=200000-1500*((wave((t-tb)/rr)+wave((t-tb+next)/rr))+(nz?.08:.02)*gs());
      bool f=lp0_ppg_push(&W,(float)sig); (void)f;
      if(lp0_hrv_push(&H,(float)sig,true,W.conf>.45f?W.hr:0)){
        double d2=0; int c=0; double hs=0; for(int q=1;q<nb;q++){ d2+=(beats[q]-beats[q-1])*(beats[q]-beats[q-1]); c++; } for(int q=0;q<nb;q++) hs+=beats[q];
        double tr=sqrt(d2/c), th=60000./(hs/nb); nb=0;
        if(i>25*70){ if(H.rmssd>0){ got++; eh+=fabs(H.hr-th); er+=H.rmssd-tr; acc_r+=tr; } k++; }
      }}
    (void)rs;(void)prev;(void)nr;(void)sum;(void)m;(void)t0;
    if(!got){ printf("bpm %d sd %.0f noise %d: no result in %d minutes\n",bpm,sd,nz,k); fail+=!nz&&bpm<100; continue; } /* fast pulse and little variability: no honest number, so none */
    eh/=got; er/=got; acc_r/=got; if(eh>worst_hr) worst_hr=eh; double tol= 7; if(fabs(er)>worst_r) worst_r=fabs(er);
    if(eh>1.5||fabs(er)>tol+.1*acc_r){ printf("bpm %d sd %.0f noise %d: %d/%d, HR off %.2f, RMSSD %.1f true, off %.1f  <-- \n",bpm,sd,nz,got,k,eh,acc_r,er); fail++; }
  }
  /* too noisy: no number at all. Lost samples and movement: nothing wild. */
  for(int c=0;c<3;c++){ srand(9); lp0_ppg_init(&W); lp0_hrv_restart(&H); H.rate=0; double rr=1000,tb=0,next=rr,far=0; int n=0;
    for(int i=0;i<25*60*30;i++){ double t=i*40.; while(t>=tb+next){tb+=next;next=rr+15*gs();} bool shake=c==2&&i%1500>700&&i%1500<760; double sig=200000-1500*(wave((t-tb)/rr)+wave((t-tb+next)/rr)+(c==0?.2:.03)*gs()+(shake?3*sin(i*.9):0)); static float held; bool drop=c==1&&i%1500==600; if(!drop)held=(float)sig;
      lp0_ppg_push(&W,held); if(lp0_hrv_push(&H,held,!drop&&!shake,W.conf>.45f?W.hr:0)&&H.rmssd>0){ n++; if(fabs(H.rmssd-21.2)>far)far=fabs(H.rmssd-21.2);} }
    printf("%-34s %2d of 30 minutes give a number, furthest off %.1f ms\n",(const char*[]){"noise 20 % of the pulse","a sample replaced every minute","2.4 s of shaking every minute"}[c],n,far); fail+= c==0? n>0 : (n<20||far>9); }
  printf("worst: HR %.2f bpm, RMSSD %.1f ms. sizeof hrv %zu, raw %zu, ppg %zu\n",worst_hr,worst_r,sizeof H,sizeof(lp0_raw_t),sizeof W); printf(fail?"FAIL %d\n":"variability: pass\n",fail); return fail!=0; }
