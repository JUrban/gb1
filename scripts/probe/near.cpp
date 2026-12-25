// nearest key: min over keys of  dist(query,key) + mu*pen[key]; keys sorted by descending word probability, so ties go to the likeliest word
// g++ -O3 -march=native -shared -fPIC near.cpp -o near.so
#include <cstdint>
#include <cstring>
#include <algorithm>
extern "C" void nearest(int nk,const uint8_t*s,const int*off,const float*pen,const uint8_t*q,int m,int nmu,const float*mu,int*best,float*score,int*dist){
  uint64_t peq[256];memset(peq,0,sizeof peq);
  if(m>63)m=63;
  for(int i=0;i<m;i++)peq[q[i]]|=1ull<<i;
  for(int j=0;j<nmu;j++){score[j]=1e9;best[j]=-1;dist[j]=99;}
  for(int k=0;k<nk;k++){
    int n=off[k+1]-off[k];const uint8_t*t=s+off[k];
    int lb=std::abs(n-m);bool any=false;
    for(int j=0;j<nmu;j++)if(lb+mu[j]*pen[k]<score[j])any=true;
    if(!any)continue;
    uint64_t pv=~0ull,mv=0;int d=m;
    if(m==0)d=n;else{uint64_t hi=1ull<<(m-1);
    for(int i=0;i<n;i++){uint64_t eq=peq[t[i]],xv=eq|mv,xh=(((eq&pv)+pv)^pv)|eq,ph=mv|~(xh|pv),mh=pv&xh;
      if(ph&hi)d++;if(mh&hi)d--;ph=(ph<<1)|1;mh<<=1;pv=mh|~(xv|ph);mv=ph&xv;}}
    for(int j=0;j<nmu;j++){float c=d+mu[j]*pen[k];if(c<score[j]){score[j]=c;best[j]=k;dist[j]=d;}}
  }}
