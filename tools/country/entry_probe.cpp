// Exterior passage test. Clip each real triangle to the height and travel
// interval of a walking capsule. Measure nearest lateral intrusion on both
// sides. The swept AABB includes the capsule's rounded ends, conservatively.
#include <cmath>
#include <algorithm>
#include <vector>

#if defined(_WIN32)
#define API extern "C" __declspec(dllexport)
#else
#define API extern "C"
#endif

struct Point { double a[3]; };
static int crop(Point *v,int n,int k,double b,double sign) {
    if(!n)return 0;
    Point out[12];
    int w=0;
    auto a=v[n-1];
    double d=(a.a[k]-b)*sign;
    for(int i=0;i<n;i++) {
        auto c=v[i];
        double e=(c.a[k]-b)*sign;
        if((d<0)!=(e<0)) {
            double t=d/(d-e);
            for(int j=0;j<3;j++)out[w].a[j]=a.a[j]+(c.a[j]-a.a[j])*t;
            ++w;
        }
        if(e>=0)out[w++]=c;
        a=c;d=e;
    }
    std::copy_n(out,w,v);
    return w;
}

// Result per opening: left/right clearance, hit triangles, lateral/depth
// interval and vertical interval of the obstructions.
API void inspect(const float *mesh,int n,const double *gates,int m,double *out) {
    if(!n)return;
    double x0=1e8,x1=-1e8,z0=1e8,z1=-1e8,y0=1e8,y1=-1e8;
    for(int i=0;i<3*n;i++) {
        auto q=mesh+3*i;
        x0=std::min(x0,(double)q[0]); x1=std::max(x1,(double)q[0]);
        y0=std::min(y0,(double)q[1]); y1=std::max(y1,(double)q[1]);
        z0=std::min(z0,(double)q[2]); z1=std::max(z1,(double)q[2]);
    }
    for(int j=0;j<m;j++) {
        auto g=gates+j*5;
        double x=g[0],y=g[1],z=g[2],c=g[3],s=g[4];
        if(x<x0-1.67||x>x1+1.67||z<z0-1.67||z>z1+1.67||y+1.601<y0||y+.331>y1)continue;
        auto r=out+j*9;
        for(int k=0;k<n;k++) {
            auto tri=mesh+9*k;
            int mask=63;
            for(int i=0;i<3;i++){
                auto p=tri+3*i;
                mask&=(p[0]<x-1.67)|((p[0]>x+1.67)<<1)|((p[2]<z-1.67)<<2)|
                      ((p[2]>z+1.67)<<3)|((p[1]<y+.331)<<4)|((p[1]>y+1.601)<<5);
            }
            if(mask)continue;
            Point v[12];
            for(int i=0;i<3;i++){
                auto p=tri+3*i;
                v[i]={{(p[0]-x)*c+(p[2]-z)*s,p[1]-y,(p[0]-x)*s-(p[2]-z)*c}};
            }
            int cnt=crop(v,3,1,.331,1);
            cnt=crop(v,cnt,1,1.601,-1);
            cnt=crop(v,cnt,2,-1.31,1);
            cnt=crop(v,cnt,2,.945,-1);
            if(!cnt)continue;
            double lo=1e6,hi=-1e6;
            for(int i=0;i<cnt;i++) {lo=std::min(lo,v[i].a[0]);hi=std::max(hi,v[i].a[0]);}
            if(lo<=0)r[0]=std::min(r[0],std::max(0.,-hi));
            if(hi>=0)r[1]=std::min(r[1],std::max(0.,lo));
            if(lo>.185||hi<-.185)continue;
            ++r[2];
            for(int i=0;i<cnt;i++)for(int l=0;l<3;l++){
                r[3+2*l]=std::min(r[3+2*l],v[i].a[l]);
                r[4+2*l]=std::max(r[4+2*l],v[i].a[l]);
            }
        }
    }
}
