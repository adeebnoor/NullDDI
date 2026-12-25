#include <cstdint>
#include <cstring>
#pragma pack(push,1)
struct Bin {double g,h; uint32_t n;};
#pragma pack(pop)
static_assert(sizeof(Bin)==20);
extern "C" void binary_hist(const int32_t *offset,const int32_t *one,const float *g,const float *h,const uint32_t *rows,int n,int p,Bin *out){
  double s=0,t=0;
  memset(out,0,sizeof(Bin)*3*p);
  for (int r=0;r<n;r++){
    auto i=rows[r];double a=g[i],b=h[i];
    s+=a;t+=b;
    for(int j=offset[i];j<offset[i+1];j++){
      Bin &x=out[3*one[j]+1];
      x.g+=a; x.h+=b; x.n++;
    }
  }
  for(int k=0;k<p;k++){
    Bin &x=out[3*k+1];
    out[3*k]={s-x.g,t-x.h,uint32_t(n)-x.n};
  }
}
