import sys;sys.path.insert(0,"/tmp/lv");import safe
# 院子里的水池：院子整平以后，水面要跟着院子
import json,sys,os,numpy as np,shapely as sh,shapely.geometry as s
T=0
for nm in sys.argv[1:]:
    f=f'data/{nm}/整平.json'
    if not os.path.exists(f):continue
    J=json.load(open(f));H=json.load(open(f'data/{nm}/房子轮廓.json'));hs=sh.STRtree([s.Polygon(x).buffer(.05) for v in H.values() for x in v]);al=sh.STRtree([s.Polygon(o['外圈']).buffer(.05) for k in('平台','车位','空地','门口的地') for o in J[k]]+[s.Polygon(c['外圈']).buffer(.05) for o in J['墙'] for c in o['轮廓'] if len(c['外圈'])>3]);o_=[]
    for o in J['平台']:
        for h in o.get('洞',[]):
            q=s.Polygon(h).buffer(0)
            for t in(hs,):
                k=t.query(q,'intersects');q=q.difference(sh.union_all(t.geometries[k])) if len(k) else q
            k=[j for j in al.query(q,'intersects') if al.geometries[j].area<s.Polygon(o['外圈']).area*.98 or not al.geometries[j].contains(q)];q=q.difference(sh.union_all(al.geometries[k])) if k else q
            for t in sh.get_parts(q.buffer(-.3).buffer(.3)):
                if t.geom_type!='Polygon' or t.area<1.5:continue
                c=sh.get_coordinates(t.exterior);z=(o['高']+(c[:,0]-o['中心'][0])*o['斜向东']+(c[:,1]-o['中心'][1])*o['斜向南']).min()
                o_.append(dict(家=o['家'],外圈=np.round(c[:-1],2).tolist(),院子高=round(float(z),2),水面=round(float(z)-.12,2)))
    J['院子里的水池']=o_;json.dump(J,open(f,'w'),ensure_ascii=False,separators=(',',':'));T+=len(o_)
    if o_:print(nm,len(o_),[(q['家'],round(s.Polygon(q['外圈']).area,1),q['水面']) for q in o_][:6])
print(T)
