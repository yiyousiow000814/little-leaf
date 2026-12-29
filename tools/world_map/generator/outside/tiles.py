# tiles.py : everything outside the 57 places, cut into squares of 2004 m, for the 3D world
import os,json,csv,shutil,collections,math
src=open('/tmp/x/packs.py').read();exec(src[:src.index('def pack(')])
exec(open('/tmp/cw/frames.py').read())
from shapely import set_precision,prepare,STRtree
from shapely.geometry import LineString
O='/tmp/cw/out/城外/';shutil.rmtree('/tmp/cw/out',ignore_errors=True);os.makedirs(O+'格子');os.makedirs(O+'全图')
S=2004;X=28008;Y=17604;prepare(FU);dump=lambda o,n:json.dump(o,open(n,'w'),ensure_ascii=False,separators=(',',':'))
r2=lambda g:json.loads(json.dumps(mapping(g)),parse_float=lambda s:round(float(s),2))
sea=[shape(q['geometry']) for q in F['海岸线'][0]];sea=[g if g.is_valid else g.buffer(0) for g in sea]
from shapely.ops import unary_union
land=unary_union(sea);free=land.difference(FU);print('land',round(land.area/1e6,1),'outside',round(free.area/1e6,1))
geo={n:[shape(q['geometry']) for q in F[n][0]] for n in('路面','地块','线状物','小物件','房子')}
geo={n:[g if g.is_valid or g.geom_type!='Polygon' else g.buffer(0) for g in v] for n,v in geo.items()};TR={n:STRtree(v) for n,v in geo.items()}
railg=[(LineString([p[:2] for p in q['线形']]),q) for q in LV['铁路分段'] if len(q['线形'])>1]
info={};tot=collections.Counter()
for r in range(9):
    for c in range(14):
        b=[c*S,r*S,min((c+1)*S,X),min((r+1)*S,Y)];B=box(*b);A=B.difference(FU);fl=free.intersection(B).area;km=sum(g.intersection(A).length for g,q in railg)
        if fl<400 and km<5 and not land.intersects(A): continue
        nm=chr(65+c)+str(r+1);o={}
        prepare(A);D=O+'格子/'+nm+'/'
        for n in geo:
            z=[]
            for i in sorted(TR[n].query(B,'intersects')):
                g=geo[n][i];q=F[n][0][i];k=q['properties'].get('kind')
                if n in('路面','地块'):
                    if A.contains(g): z.append(q);continue
                    u=g.intersection(A);u=set_precision(u,.01)
                    for w in getattr(u,'geoms',[u]):
                        if w.geom_type=='Polygon' and w.area>.05: z.append({**q,'geometry':r2(w)})
                elif n=='线状物':
                    if A.contains(g): z.append(q);continue
                    u=g.intersection(A)
                    for w in getattr(u,'geoms',[u]):
                        if w.geom_type=='LineString' and w.length>.1: z.append({**q,'geometry':r2(w)})
                else:
                    p=g if n=='小物件' else g.representative_point()
                    if n=='小物件' and p.geom_type!='Point': p=p.representative_point()
                    if b[0]<=p.x<b[2] and b[1]<=p.y<b[3] and not FU.contains(p): z.append(q)
            if z: o[n]=z
        T=[t for t in wild([b[0],b[1],b[2]-6,b[3]-6]) if b[0]<=t[0]<b[2] and b[1]<=t[1]<b[3] and not FU.contains(Point(t[0],t[1]))]
        if not o and not T and km<5 and fl<400: continue
        os.makedirs(D)
        for n,z in o.items(): dump({'type':'FeatureCollection','features':z},D+n+'.geojson');tot[n]+=len(z)
        if '房子' in o:
            ids={int(q['properties']['id']) for q in o['房子']};dump({**{k:v for k,v in HH.items() if k!='房子'},'房子':[q for q in HH['房子'] if q[0] in ids]},D+'房子高度.json')
        if T:
            z=open(D+'野树.csv','w',encoding='utf-8-sig',newline='');csv.writer(z).writerows([('x','y','种类','树冠半径','地面海拔'),*T]);z.close();tot['野树']+=len(T)
        info[nm]={'范围':b,'城外的陆地平方公里':round(fl/1e6,2),'铁路米':round(km),'野树':len(T),**{n:len(z) for n,z in o.items()},'里面的地区':[k for k,f in FR.items() if f.intersection(B).area>3e4]}
        print(nm,info[nm],flush=True)
dump(info,'/tmp/cw/info.json');print(tot,len(info))
