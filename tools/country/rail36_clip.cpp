// CPU-only narrow phase for rail36_scene.gd. Triangle/box clipping in double precision.
// Compile with cl /O2 /std:c++17 /EHsc or c++ -O3 -std=c++17.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <vector>
#include <tuple>
#include <string>
using namespace std;
using V = array<double,3>;
using Matrix = array<float,12>;
V operator+(V a, V b){for(int i=0;i<3;i++)a[i]+=b[i];return a;}
V operator-(V a, V b){for(int i=0;i<3;i++)a[i]-=b[i];return a;}
V operator*(V a,double s){for(double& x:a)x*=s;return a;}
double dot(V a,V b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
V apply_frame(const Matrix& m,V p){
    V q;
    for(int i=0;i<3;i++)q[i]=m[4*i+3]+m[4*i]*p[0]+m[4*i+1]*p[1]+m[4*i+2]*p[2];
    return q;
}
struct Pose{
    double route,chainage,shift;
    V p,side,up,axis;
    V local(V v)const{
        v=v-p;
        return {dot(v,side), dot(v,up), dot(v,axis)};
    }
};
V low={-1.8,0,-9.8}, high={1.8,4.6,9.8};
struct Hit{
    int n=0,tri=-1,inst=-1;
    double low=100,high=-100,depth=-1,start=1e10,stop=-1,s=0,shift=0;
    V point{};
    void record(const Pose& pose, V p,int id,int entry) {
        ++n;
        start=min(start,pose.chainage);stop=max(stop,pose.chainage);
        low=min(low,p[1]);high=max(high,p[1]);
        double score=min({1.8-abs(p[0]),p[1]-::low[1],::high[1]-p[1],9.8-abs(p[2])});
        if(score>depth){
            tri=id;inst=entry;depth=score;s=pose.chainage;shift=pose.shift;
            point=pose.p+pose.side*p[0]+pose.up*p[1]+pose.axis*p[2];
        }
    }
};
using Hits=map<tuple<int,int,int>,Hit>;

void clip(V a,V b,V c,const Pose& box,Hits& hits,int id,int entry){
    V data[2][12];
    V* in=data[0];V* out=data[1];
    in[0]=box.local(a);in[1]=box.local(b);in[2]=box.local(c);
    for(int k=0;k<3;k++){
        if(max({in[0][k],in[1][k],in[2][k]})<=low[k] ||
            min({in[0][k],in[1][k],in[2][k]})>=high[k])return;
    }
    int n=3;
    for(int k=0;k<3;k++)for(double sign:{1.,-1.}){
        double bound=sign>0?high[k]:low[k];
        int m=0;V prev=in[n-1];double d=(prev[k]-bound)*sign;
        for(int j=0;j<n;j++){
            V cur=in[j];double e=(cur[k]-bound)*sign;
            if((e<0)!=(d<0))out[m++]=prev+(cur-prev)*(d/(d-e));
            if(e<0)out[m++]=cur;
            d=e;prev=cur;
        }
        if(m==0)return;
        swap(in,out);n=m;
    }
    V centre={0,0,0};double top=0,base=100;
    for(int i=0;i<n;i++){centre=centre+in[i];top=max(top,in[i][1]);base=min(base,in[i][1]);}
    // Report contacts confined to the bottom 15 cm separately (flangeway,
    // rail head cant, end stops). Do not silently omit those hits.
    Hit& h=hits[{int(box.route),int(box.chainage/20.),top<=.15?0:(base>=4.45?2:1)}];
    for(int i=0;i<n;i++)h.record(box,in[i],id,entry);
    h.record(box,centre*(1./n),id,entry);
}
template<typename T> bool get(ifstream& f,T& x){ return bool(f.read((char*)&x,sizeof(x))); }
int tile(double x){return int(floor(x/12.));}
int main(int argc,char**argv){
    bool overhead=argc==3 && string(argv[2])=="--overhead";
    if(argc!=2 && !overhead)return 1;
    if(overhead){low[1]=4.60;high[1]=5.80;}
    string prefix=string(argv[1])+"/";
    ifstream path(prefix+"poses.bin",ios::binary), f(prefix+"objects.bin",ios::binary);
    ofstream out(prefix+(overhead?"overhead.tsv":"contacts.tsv"));
    if(!path||!f||!out)return 2;
    out.precision(10);
    out<<"route\tpart\tband\tstart\tend\tx\ty\tz\tdepth\tlow\thigh\ts\tshift\ttri\tinstance\tmesh\n";
    vector<Pose> poses;
    Pose q;
    while(get(path,q))poses.push_back(q);
    map<int,vector<int>> cells;
    for(int i=0;i<(int)poses.size();i++)cells[tile(poses[i].p[0])*5000+tile(poses[i].p[2])].push_back(i);
    long long triangles=0,hits=0;
    uint32_t len;
    while(get(f,len)){
        if(!len||len>65536)return 3;
        string label(len,' ');f.read(label.data(),len);
        uint32_t v,i,m; Matrix frame;
        get(f,v);get(f,i);get(f,m);get(f,frame);
        vector<array<float,3>> raw(v);
        vector<uint32_t> ids(i);
        vector<Matrix> instances(m);
        f.read((char*)raw.data(),v*12);f.read((char*)ids.data(),i*4);f.read((char*)instances.data(),m*48);
        if(!f)return 4;
        if(!i){for(uint32_t j=0;j<v;j++)ids.push_back(j);i=v;}
        vector<V> world(v);
        Hits overlaps;
        for(uint32_t j=0;j<max(m,1u);j++){
            for(uint32_t k=0;k<v;k++){
                auto& r=raw[k];V local={r[0],r[1],r[2]};
                if(m)local=apply_frame(instances[j],local);
                world[k]=apply_frame(frame,local);
            }
            for(uint32_t k=0;k+2<i;k+=3){
                V a=world[ids[k]],b=world[ids[k+1]],c=world[ids[k+2]];
                ++triangles;
                double x0=min({a[0],b[0],c[0]})-12.,x1=max({a[0],b[0],c[0]})+12.;
                double z0=min({a[2],b[2],c[2]})-12.,z1=max({a[2],b[2],c[2]})+12.;
                double y0=min({a[1],b[1],c[1]})-12.,y1=max({a[1],b[1],c[1]})+12.;
                for(int u=tile(x0);u<=tile(x1);u++)for(int w=tile(z0);w<=tile(z1);w++){
                    auto r=cells.find(u*5000+w);
                    if(r==cells.end())continue;
                    for(int n:r->second){
                        auto& box=poses[n]; const V& p=box.p;
                        if(p[0]<x0||p[0]>x1||p[1]<y0||p[1]>y1||p[2]<z0||p[2]>z1)continue;
                        clip(a,b,c,box,overlaps,k/3,m?int(j):-1);
                    }
                }
            }
        }
        for(auto& pair:overlaps){
            auto [route,part,band]=pair.first;
            auto& h=pair.second;
            out<<route<<'\t'<<part<<'\t'<<band<<'\t'<<h.start<<'\t'<<h.stop;
            for(auto val:h.point)out<<'\t'<<val;
            out<<'\t'<<h.depth<<'\t'<<h.low<<'\t'<<h.high<<'\t'<<h.s<<'\t'<<h.shift<<'\t'<<h.tri<<'\t'<<h.inst<<'\t'<<label<<'\n';
            hits++;
        }
    }
    cout<<poses.size()<<" poses "<<triangles<<" triangles "<<hits<<" contact bins\n";
}
