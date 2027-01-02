# clear the pavement: python3 pave374.py in.pkl out.pkl
import pickle,json,math,sys,collections
import shapely;from shapely.geometry import *;from shapely.strtree import STRtree;from shapely.ops import unary_union,nearest_points
SZ=json.load(open('/home/user/little-leaf/docs/design/world/codex/共用/小物件名称和大小.json'))['物件']
SZ={k:[*v[:2],v[2] or .8,v[3] or v[2] or .8] for k,v in SZ.items()}
K=set('cafeset planter pottedtree basket tableset board crate table barrel sacks jars trestles pot potrow rug rug_b stump washtub fishbox bush vending bike psign umbrella sawhorse toro ropecoil tyre flowerbox blooms herbs greens st_cloth st_sweet st_fruit st_spice'.split())
def pave(W,skip=()):
    PT=W['pts'];w=[g.buffer(0) for g in W['surf']['w']];wt=STRtree(w);rd=[g for v in W['surf']['m'].values() for g in v];rt=STRtree(rd)
    bi=list(W['blds']);BG=[W['blds'][i]['g'] for i in bi];bt=STRtree(BG);ag=[a['g'] for a in W['areas']];at=STRtree(ag);pg=[Point(q[1:3]) for q in PT];pt=STRtree(pg)
    st=collections.Counter();strip={};gone=[];moved=[]
    for k,q in enumerate(PT):
        if q[0] not in K:continue
        c=pg[k];hit=wt.query(c,predicate='within')
        if not len(hit):continue
        L,D=(list(SZ.get(q[0],['','',.8,.8]))[2:4]+[.8,.8])[:2];sc=q[4] if isinstance(q[4],(int,float)) and q[4] else 1;L,D=max(L,D)*sc,min(L,D)*sc
        r=int(rt.query_nearest(c)[0]);kp=nearest_points(rd[r],c)[0];dr=kp.distance(c)
        if dr>9 or dr<.02:st['no road beside']+=1;continue
        n=((c.x-kp.x)/dr,(c.y-kp.y)/dr);b=int(bt.query_nearest(c)[0])
        if bi[b] in skip:continue
        ray=LineString([(kp.x,kp.y),(kp.x+n[0]*16,kp.y+n[1]*16)]);bs=[BG[int(z)].intersection(ray).distance(kp) for z in bt.query(ray,predicate='intersects')];hb=min(bs) if bs else 99
        pv=unary_union([w[int(z)] for z in wt.query(ray,predicate='intersects')]).buffer(.03).intersection(ray);seg=[g for g in getattr(pv,'geoms',[pv]) if g.length>.2 and g.distance(kp)<1]
        if not seg:st['no pavement across']+=1;continue
        pw=max(kp.distance(Point(p)) for p in seg[0].coords)
        if q[0]=='flowerbox' and BG[b].distance(c)<.45:st['on the wall']+=1;continue
        ph=q[3] or 0;tilt=abs(math.cos(ph)*n[0]+math.sin(ph)*n[1]);dep=L*tilt+D*math.sqrt(max(0,1-tilt*tilt))
        if L-D<.2:dep=max(L,D)
        put=None;tables=q[0] in('cafeset','tableset','table','trestles','umbrella') or q[0][:3]=='st_'
        if hb-pw>=dep+.05 or hb>90 and dep<1.6:put=pw+dep/2+.04;how='own ground'
        elif hb<90 and hb-dep>=(2.0 if tables else 1.9) and dep<=2.1:put=hb-dep/2-.03;how='shop strip'
        elif hb<90 and hb-dep>=1.5 and not tables and dep<=.7:put=hb-dep/2-.02;how='shop strip'
        if put is None:gone.append(k);st['no room, taken in']+=1;st['gone '+q[0]]+=1;continue
        p=Point(kp.x+n[0]*put,kp.y+n[1]*put)
        if how=='own ground' and (rt.geometries[int(rt.query_nearest(p)[0])].distance(p)<.2 or any(W['areas'][int(z)]['k'] in('water','asphalt','parking') for z in at.query(p,predicate='within')) or len(wt.query(p,predicate='within'))):gone.append(k);st['no room, taken in']+=1;continue
        moved.append((k,(q[0],round(p.x,2),round(p.y,2),*q[3:])));st[how]+=1
        if how=='shop strip':
            i=bi[b];strip[i]=max(strip.get(i,0),round(dep+.1,1))
    # doors stay free
    pairs=[];dr_=STRtree([Point(W['blds'][i]['door'][:2]) for i in bi if W['blds'][i].get('door')]);seen=[]
    for k,q in moved:
        p=Point(q[1:3]);L=max((list(SZ.get(q[0],['','',.8,.8]))[2:4]+[.8])[:2])/2
        z=dr_.geometries[int(dr_.query_nearest(p)[0])]
        if z.distance(p)<min(L,.9)+.45 or any(math.dist(q[1:3],a[0])<.45*(L+a[1]) for a in seen[-40:]):gone.append(k);st['in a doorway or on another, taken in']+=1;continue
        seen.append((q[1:3],L));pairs.append((PT[k],q));PT[k]=q
    g=set(gone);pairs+=[(PT[k],None) for k in g];PT[:]=[q for k,q in enumerate(PT) if k not in g]
    return st,strip,pairs
if __name__=='__main__':
    d=pickle.load(open(sys.argv[1],'rb'));C_='/home/user/little-leaf/docs/design/world/codex/';sk={f['properties']['id'] for p in('小叶镇','贝壳岛') for f in json.load(open(C_+p+'/地图/房子.geojson'))['features']};st,strip,m=pave(d['W'],sk);d['pairs']=m;print({k:v for k,v in st.items() if k[:5]!='gone '});print({k:v for k,v in st.items() if k[:5]=='gone '});print(len(strip),collections.Counter(strip.values()).most_common(9));d['strip']=strip;pickle.dump(d,open(sys.argv[2],'wb'))
