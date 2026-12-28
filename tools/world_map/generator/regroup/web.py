# scene json for v2.html
import pickle,json,math,numpy as np,statistics as S,random,sys
from shapely.geometry import *
from shapely.strtree import STRtree
def polys(x):return [x] if x.geom_type=='Polygon' else [p for p in getattr(x,'geoms',[]) if p.geom_type=='Polygon' and p.area>1]
WW=dict(trunk=12,primary=9,secondary=8,tertiary=7,unclassified=5.5,residential=5.5,living_street=5,service=3.6,pedestrian=5,track=3,footway=1.8,path=1.5,steps=2.4,cycleway=2)
def zat(z,x,y):
    N=len(z);O=N*3;u=min(max((x+O)/6-.5,0),N-1.001);v=min(max((y+O)/6-.5,0),N-1.001);i,j=int(u),int(v);a,b=u-i,v-j
    return (z[j,i]*(1-a)+z[j,i+1]*a)*(1-b)+(z[j+1,i]*(1-a)+z[j+1,i+1]*a)*b
def bl(p,fl,z,H,kind=0):
    p=p.simplify(.25);c=[(round(x,2),round(y,2)) for x,y in p.exterior.coords[:-1]];h=[zat(z,x,y) for x,y in c]
    if len(c)<3:return None
    m=p.minimum_rotated_rectangle;q=[(round(x,2),round(y,2)) for x,y in m.exterior.coords[:-1]];r=p.area/max(m.area,.1)
    return dict(r=c,z0=round(min(h),2),z1=round(S.median(h)+fl*3+.2,2),q=q if r>.8 and p.area<420 else None,k=kind)
from shapely.ops import unary_union
from shapely.prepared import prep
def canopy(f,H,no=None,st=6,th=3):
    a=np.load(f+'.npy');rnd=random.Random(5);o=[];pn=prep(no) if no is not None else None
    for y in np.arange(0,2*H-st,st):
        for x in np.arange(0,2*H-st,st):
            w=a[int(y):int(y+st),int(x):int(x+st)]
            if (w>th).mean()>.4:
                X,Y=x-H+st*rnd.uniform(.25,.75),y-H+st*rnd.uniform(.25,.75)
                if pn is None or not pn.contains(Point(X,Y)):o.append([round(X,1),round(Y,1),round(min(5,2.2+float(w.max())*.13),1)])
    return o
def scene(n,H=300,default=2):
    import m
    real=n in m.RE;o=(m.RE if real else m.OU)[n];z=np.maximum(o['z'],-.4) if n in('positano','海边小镇') else o['z'];B=box(-H,-H,H,H)
    if n=='positano':
        from scipy import ndimage as ndi;l,k=ndi.label(z>1.2);z=np.where(l==np.argmax(np.bincount(l.ravel())[1:])+1,z,-1.5)
    out=dict(H=H,b=[],g=[],t=[])
    out['z']=[[round(float(v),2) for v in r] for r in z];out['sea']=n in('positano','海边小镇')
    if real:
        kn=[(g.centroid,l) for g,l,k in o['b'] if l];random.seed(3)
        for g,l,k in o['b']:
            if not g.centroid.within(B) or k in('roof','ruins'):continue
            if not l:
                l=default
                if len(kn)>60:l=S.median(v for _,v in sorted(((g.centroid.distance(a),v) for a,v in kn),key=lambda t:t[0])[:5])
                if g.area<45:l=1
            for q in polys(g.buffer(0).intersection(B)):out['b'].append(bl(q,l,z,H))
        rd=[(g,t['highway'],WW.get(t['highway'],0)) for g,t in o['road'] if not t.get('tunnel') and t['highway'] in WW]
        ar=[(g,'water' if t.get('natural')=='water' or t.get('waterway') else 'green') for g,t in o['area'] if t.get('natural') in('water','wood','scrub','grassland') or t.get('landuse') in('grass','meadow','forest','allotments','recreation_ground','cemetery') or t.get('leisure') in('park','garden','pitch') or t.get('waterway')]
        out['t']=canopy('t_'+n,H,unary_union([g.buffer(1) for g,l,k in o['b'] if g.centroid.within(B)]+[g.buffer(WW.get(t['highway'],0)/2+1) for g,t in o['road'] if t['highway'] in WW]))
    else:
        for x in o['b']:
            if x[0].centroid.within(B):
                for q in polys(x[0]):out['b'].append(bl(q,x[1] or 1,z,H))
        rd=[(g,p['kind'],p['width']) for g,p in o['road'] if p['kind'] not in('trail',)]
        ar=[(g,'water' if p['kind']=='water' else 'green') for g,p in o['area'] if p['kind'] in('water','park','lawn','green')]+[(g,'water') for g,p in o['water'] if p['kind'] in('river','lake')]
        import wild;c=o['c'];T=[(x,y) for x,y,r,t in wild.trees(c[0]-H,c[1]-H,c[0]+H,c[1]+H)]+[(g.x+c[0],g.y+c[1]) for g,p in o['pt'] if p['kind'] in wild.TK]
        out['t']=[[round(x-c[0],1),round(y-c[1],1)] for x,y in T if abs(x-c[0])<H and abs(y-c[1])<H]
    for g,c in ar:
        for q in polys(g.buffer(0).intersection(B)):out['g'].append(dict(r=[[round(x,1),round(y,1)] for x,y in q.exterior.coords[:-1]],c=c))
    for g,k,w in rd:
        for l in getattr(g.intersection(B),'geoms',[g.intersection(B)]):
            if l.geom_type=='LineString' and l.length>1:
                n_=max(1,int(l.length/5));pt=[l.interpolate(i/n_,normalized=True) for i in range(n_+1)];out['g'].append(dict(l=[[round(p.x,2),round(p.y,2)] for p in pt],w=w,c='steps' if k=='steps' else 'path' if k in('path','footway','trail','track') else 'road'))
    out['b']=[b for b in out['b'] if b]
    return out
if __name__=='__main__':
    for n,k,d in(('nordlingen','a1',2),('旧城区','a2',2),('positano','b1',3),('海边小镇','b2',2),('totnes','c1',2),('小叶镇','c2',2),('kingham','d1',2),('麦丘','d2',2)):
        s=scene(n,default=d);json.dump(s,open(f's_{k}.json','w'));print(n,len(s['b']),len(s['t']))
