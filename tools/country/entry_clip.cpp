// Clip only triangles intersecting a surveyed gate. Keep all original
// attributes, including tinted panes. No engine or file access required.
#include <algorithm>
#include <cmath>
#include <cstring>
#include <vector>

#ifdef _WIN32
#define EXPORTED extern "C" __declspec(dllexport)
#else
#define EXPORTED extern "C"
#endif

struct Vertex {
    double p[10], t[3];
    Vertex lerp(const Vertex& b,double f)const {
        Vertex v;
        for(int i=0;i<10;i++)v.p[i]=p[i]+(b.p[i]-p[i])*f;
        for(int i=0;i<3;i++)v.t[i]=t[i]+(b.t[i]-t[i])*f;
        return v;
    }
};

using Poly=std::vector<Vertex>;
struct Tri { Vertex p[3]; };
static void add(std::vector<Tri>& dst,const Poly& p) {
    for(int i=2;i<int(p.size());++i) {
        auto &a=p[0],&b=p[i-1],&c=p[i];
        double area=0.;
        for(int k=0;k<3;k++){
            int j=(k+1)%3;
            double d=(b.t[k]-a.t[k])*(c.t[j]-a.t[j])-(b.t[j]-a.t[j])*(c.t[k]-a.t[k]);
            area+=d*d;
        }
        if(area>1.e-13) dst.push_back({a,b,c});
    }
}
static int part(Poly& p,int k,double bound,double sign,std::vector<Tri>& outside) {
    Poly kept,cut;
    auto a=p.back();
    double d=(a.t[k]-bound)*sign;
    for(auto& b:p) {
        double e=(b.t[k]-bound)*sign;
        if((d<0)!=(e<0)){
            auto newv=a.lerp(b,d/(d-e));
            kept.push_back(newv);
            cut.push_back(newv);
        }
        (e<0?cut:kept).push_back(b);
        a=b;d=e;
    }
    add(outside,cut);
    p.swap(kept);
    return int(p.size());
}
// Gate record = absolute x,elevation,z, right.x,right.z,width,height,front,back.
EXPORTED int clip(int count,const float* pos,const float* norm,const float* col,
                  int n,const double* gates,int* owner,int maxtri,float* output,int* tags) {
    int size=0;
    for(int k=0;k<count;k++){
        std::vector<Tri> rest;
        bool changed=false;
        for(int j=0;j<n;j++){
            auto g=gates+j*9;
            double w=g[5]*.5-.015;
            const double lo[3]={-w,.031,g[7]},hi[3]={w,g[6]-.036,g[8]};
            if(!changed){
                double r=w+1.5;
                int out=63;
                for(int l=3*k;l<3*k+3;l++) {
                    auto p=pos+3*l;
                    out&=((p[0]<g[0]-r)|((p[0]>g[0]+r)<<1)|
                         ((p[2]<g[2]-r)<<2)|((p[2]>g[2]+r)<<3)|
                         ((p[1]<g[1]+lo[1])<<4)|((p[1]>g[1]+hi[1])<<5));
                }
                if(out)continue;
                Tri first;
                for(int l=0;l<3;l++){
                    auto p=first.p[l].p;
                    std::copy_n(pos+3*(3*k+l),3,p);
                    std::copy_n(norm+3*(3*k+l),3,p+3);
                    std::copy_n(col+4*(3*k+l),4,p+6);
                }
                rest.clear();
                rest.push_back(first);
            }
            std::vector<Tri> next;
            for(auto& tri:rest){
                int out=63,any=0;
                for(auto& p:tri.p){
                    double x=p.p[0]-g[0],z=p.p[2]-g[2];
                    p.t[0]=x*g[3]+z*g[4];
                    p.t[1]=p.p[1]-g[1];
                    p.t[2]=x*g[4]-z*g[3];
                    int code=0;
                    for(int i=0;i<3;i++)code|=((p.t[i]<lo[i])|((p.t[i]>hi[i])<<1))<<(2*i);
                    out&=code;any|=code;
                }
                if(out){ next.push_back(tri);continue; }
                Poly p(tri.p,tri.p+3);
                auto previous=next.size();
                for(int i=0;i<3 && p.size()>=3;i++){
                    if(any&(1<<(i*2))) part(p,i,lo[i],1,next);
                    if(p.size()>=3 && any&(2<<(i*2)))part(p,i,hi[i],-1,next);
                }
                if(p.size()<3){next.resize(previous);next.push_back(tri);continue;}
                changed=true;
                owner[k]=1;
                std::vector<Tri> panel;
                add(panel,p);
                for(auto& t:panel){
                    if(size>=maxtri)return -1;
                    for(int q=0;q<3;q++)std::copy_n(t.p[q].p,10,output+size*30+q*10);
                    tags[size++]=j+1;
                }
            }
            rest.swap(next);
        }
        if(!changed)continue;
        for(auto& t:rest) {
            if(size>=maxtri)return -1;
            for(int q=0;q<3;q++)std::copy_n(t.p[q].p,10,output+size*30+q*10);
            tags[size++]=0;
        }
    }
    return size;
}
