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
      double sig=200000-1500*((wave((t-tb)/rr)+wave((t-tb+next)/rr))+(nz?.12:.02)*gs());
      bool f=lp0_ppg_push(&W,(float)sig); (void)f;
      if(lp0_hrv_push(&H,(float)sig,true,W.conf>.45f?W.hr:0)){
        double d2=0; int c=0; double hs=0; for(int q=1;q<nb;q++){ d2+=(beats[q]-beats[q-1])*(beats[q]-beats[q-1]); c++; } for(int q=0;q<nb;q++) hs+=beats[q];
        double tr=sqrt(d2/c), th=60000./(hs/nb); nb=0;
        if(i>25*70){ if(H.hr>0){ got++; eh+=fabs(H.hr-th); er+=H.rmssd-tr; acc_r+=tr; } k++; }
      }}
    (void)rs;(void)prev;(void)nr;(void)sum;(void)m;(void)t0;
    if(!got){ printf("bpm %d sd %.0f noise %d: no result in %d minutes\n",bpm,sd,nz,k); fail+=!nz; continue; }
    eh/=got; er/=got; acc_r/=got; if(eh>worst_hr) worst_hr=eh; double tol= nz? 22: 6; if(fabs(er)>worst_r) worst_r=fabs(er);
    if(eh>1.5||fabs(er)>tol+.1*acc_r){ printf("bpm %d sd %.0f noise %d: %d/%d, HR off %.2f, RMSSD %.1f true, off %.1f  <-- \n",bpm,sd,nz,got,k,eh,acc_r,er); fail++; }
  }
  printf("worst: HR %.2f bpm, RMSSD %.1f ms. sizeof hrv %zu, raw %zu, ppg %zu\n",worst_hr,worst_r,sizeof H,sizeof(lp0_raw_t),sizeof W); printf(fail?"FAIL %d\n":"variability: pass\n",fail); return fail!=0; }
