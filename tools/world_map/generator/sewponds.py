"""Reed ponds for towns whose streets had no sewer. Runs on world.pkl after limits.py; adds the ground, a hut, a way in and a line in gamedata's list of works (waterworks.json, 饮水和污水.json)."""
import pickle,sys,math,json,os,numpy as np,shapely
from shapely.geometry import *
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely import affinity
from PIL import Image
_live='SEWPONDS_W' in globals()
if _live: W=SEWPONDS_W                                   # called from joints.py, so that the ways in get their paving with all other ways
else: F=sys.argv[1] if len(sys.argv)>1 else '/tmp/h/world.pkl';W=pickle.load(open(F,'rb'));C9=pickle.load(open('/tmp/h/coast9.pkl','rb'))
def _round(p,n=3):
    for _ in range(n): p=[q for a,b in zip(p,p[1:]+p[:1]) for q in((a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75))]
    return p
a_=np.asarray(Image.open('/tmp/h/site/height.png')).astype(int);HH=(a_[...,0]*256+a_[...,1])/20.
hz=lambda x,y:float(HH[min(HH.shape[0]-1,max(0,round((y-9)/12))),min(HH.shape[1]-1,max(0,round((x-9)/12)))])
SOFT={'pasture','knoll','graze','longgrass','meadow','urban','heath','glade','hayfield','fallow','lawn','grass_p'}
obs=[b['g'].buffer(26) for b in W['blds']]+[r['l'].buffer(r['w']/2+5) for r in W['roads'] if r['c'] not in('ghost',)]+[r['l'].buffer(9) for r in W['rails']]+[a['g'].buffer(3) for a in W['areas'] if a['k'] not in SOFT]+[g.buffer(8) for g in C9['RIVS']];OT=STRtree(obs)
BT=STRtree([b['g'].centroid for b in W['blds']]);LAND=C9['LAND'];RD=[r for r in W['roads'] if r['c'] in('street','rural','lane','main') and not r.get('br') and not r.get('tn')];RT=STRtree([r['l'] for r in RD]);SEA=STRtree(getattr(LAND.boundary,'geoms',[LAND.boundary]))
D=[('森林小镇苔藓塘',(3450,7750),1100,(84,46),[[(-38,-4),(-30,-16),(-18,-14),(-14,-2),(-24,8),(-36,6)],[(-8,-18),(6,-20),(14,-10),(8,2),(-6,0)],[(-6,8),(8,6),(16,14),(6,20),(-8,18)],[(22,-14),(36,-12),(40,2),(32,14),(22,8)]],(-34,15,8,6,'grassroof','#7d6a4c'),'第一塘种芦苇，第二塘种灯心草，第三塘什么也没种，长满了苔藓。青蛙住最后一塘。',['森林小镇'],'林边的小溪'),
('灯河港芦苇滩净水塘',(23700,13250),1500,(120,60),[[(-56,-6),(-44,-20),(-28,-16),(-26,2),(-42,12)],[(-22,-22),(-2,-24),(6,-10),(-4,2),(-18,-2)],[(-20,8),(-2,8),(4,20),(-10,26),(-22,20)],[(12,-20),(34,-22),(42,-6),(28,4),(12,-4)],[(14,10),(36,8),(52,2),(56,16),(40,26),(18,24)]],(-54,20,12,7,'hip','#4f5a63'),'全港的脏水先走街下的管子，再走五个塘。守塘人每天在最后一塘养的鱼面前道早安。',['灯河港'],'港外的海里'),
('长桥镇菱角塘',(20920,7585),1100,(72,42),[[(-32,-10),(-18,-16),(-8,-6),(-16,6),(-30,4)],[(-2,-16),(14,-18),(20,-6),(10,2),(-2,-2)],[(-4,8),(12,8),(26,0),(32,10),(18,18),(-2,18)]],(-28,14,8,6,'gable','#6d7480'),'最后一塘的菱角长得最好，镇上的人都知道为什么，照样吃。',['长桥镇'],'桥下的海')]
out=[]
for n,(cx,cy),R,(w,d),P,hut,say,serve,to in D:
    if any(p['n']==n for p in W['pois']): continue
    c=[]
    for x in np.arange(cx-R,cx+R,34):
        for y in np.arange(cy-R,cy+R,34):
            if math.dist((x,y),(cx,cy))>R or hz(x,y)<=.6 or not LAND.contains(Point(x,y)): continue
            q=Point(x,y);nb=float(RT.geometries[int(RT.query_nearest(q)[0])].distance(q))
            if nb>150: continue
            z=[hz(x+u,y+v) for u in(-w/2,0,w/2) for v in(-d/2,0,d/2)]
            if max(z)-min(z)>7 or min(z)<=.3: continue
            sea=float(SEA.geometries[int(SEA.query_nearest(q)[0])].distance(q));near=len(BT.query(q,predicate='dwithin',distance=130))
            c.append((hz(x,y)*7+near*2.2+math.dist((x,y),(cx,cy))*.09+max(0,sea-400)*.05+nb*.3,x,y))
    done=None
    for v,x,y in sorted(c):
        for t in np.arange(0,math.pi,math.pi/8):
            g=affinity.translate(affinity.rotate(box(-w/2,-d/2,w/2,d/2),t,origin=(0,0),use_radians=True),x,y)
            if len(OT.query(g,predicate='intersects')) or not LAND.buffer(0).contains(g): continue
            done=(x,y,t,g);break
        if done: break
    if not done: print('no room',n,len(c));continue
    x,y,t,g=done;T=lambda p:(x+p[0]*math.cos(t)-p[1]*math.sin(t),y+p[0]*math.sin(t)+p[1]*math.cos(t))
    # the way in, to the nearest road, not through a house
    H=T((hut[0]+6,hut[1]-1));best=None;hb=[b['g'].buffer(1.5) for b in W['blds']] if best else None
    for j in RT.query(g,predicate='dwithin',distance=170):
        r=RD[int(j)];q=r['l'].interpolate(r['l'].project(Point(H)));L=LineString([H,(q.x,q.y)]);bad=sum(b.intersection(L).length for b in [obs[k] for k in OT.query(L,predicate='intersects')] if b.area<4000 and not b.contains(q))
        if best is None or L.length+bad*3<best[0]: best=(L.length+bad*3,L,r)
    if best is None: print('no way in',n);continue
    for i,p in enumerate(P): W['areas'].append(dict(k='water' if i==len(P)-1 else 'leachpond2' if i==0 else 'reedbed',g=Polygon([T(q) for q in _round([(u+1.6*math.sin(u*.7+v),v+1.2*math.sin(v*.9+u)) for u,v in p])]),a=t))
    hx,hy=T(hut[:2]);W['blds'].append(dict(parts=[(hx,hy,hut[2],hut[3],t,hut[4],hut[5])],k='ware',n=None,a=None,h=1,public=1,use='三格地下池，脏水先在里面沉三天',g=affinity.translate(affinity.rotate(box(-hut[2]/2,-hut[3]/2,hut[2]/2,hut[3]/2),t,origin=(0,0),use_radians=True),hx,hy)))
    e=T(P[-1][0]);W['pts'].append(('egret',e[0]+2,e[1]+2,0,1.));W['pts'].append(('board',*T((hut[0]+6,hut[1]+2)),t,1.))
    l=best[1];q=l.interpolate(max(0,l.length-best[2]['w']/2+.4));W['roads'].append(dict(c='path',n=None,l=LineString([l.coords[0],(q.x,q.y)]),w=3.2,br=[],tn=[],bt=[],ov=[],oa=[],un=[]))
    W['pois'].append(dict(i='drop',n=n,x=round(x),y=round(y),d=say,lv=1,set=1));out.append(dict(名=n,x=round(x),y=round(y),收=serve,怎么处理='地下沉淀池和芦苇塘',放到=to));print(n,round(x),round(y),'height',round(hz(x,y),1),'way in',round(best[1].length))
# the high line ends inside the yard of the substation, without a hook
SUBS=[(d['x'],d['y']) for d in json.load(open('/tmp/h/gamedata/电力.json'))['来源'] if d.get('类')=='变电站' and d.get('x')];nh=0
for l in W['lines']:
    if l['k']!='hv': continue
    c=[tuple(p[:2]) for p in l['l'].coords]
    for rev in(0,1):
        if rev: c=c[::-1]
        s=min(SUBS,key=lambda s:math.dist(s,c[-1]))
        if 5<math.dist(s,c[-1])<90:
            nh+=1
            while len(c)>2 and math.dist(c[-1],s)<90: c.pop()
            c.append(s)
        if rev: c=c[::-1]
    l['l']=LineString(c)
print('high lines led into the substation',nh)
for f in('/tmp/h/waterworks.json','/tmp/h/gamedata/饮水和污水.json'):
    if os.path.exists(f):
        j=json.load(open(f));j['污水']=[d for d in j['污水'] if d['名'] not in {o['名'] for o in out}];j['污水'][-2:-2]=out;json.dump(j,open(f,'w'),ensure_ascii=False,indent=1)
if not _live: pickle.dump(W,open(F,'wb'))
