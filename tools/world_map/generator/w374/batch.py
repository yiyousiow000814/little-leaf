import pickle,sys,json,math,time,shapely,numpy as np,collections,os
sys.path[:0]=['/tmp/h','/tmp/bt','/tmp/xk']
from shapely.geometry import *;from shapely.strtree import STRtree;from shapely.ops import unary_union
import random
C='/home/user/little-leaf/docs/design/world/codex/'
W=pickle.load(open('/tmp/bt/w373.pkl','rb'))
BL,AR,PT,LN,RD=W['blds'],W['areas'],W['pts'],W['lines'],W['roads'];S=W['surf']
import move374;move374.apply(W)
places=[p for p in sys.argv[1].split(',')];out=sys.argv[2]
big={'枫林城','小叶镇','星川','旧城区','白鹤城','海边小镇','樱花小镇','灯河港','云端城市','沙漠绿洲','热带岛屿','雪山村庄','森林小镇','长桥镇','贝壳岛','鹿鸣原'}
import glob
BIGID={f['properties']['id'] for p in big for f in json.load(open(C+p+'/地图/房子.geojson'))['features']} if 1 else set()
sw=STRtree(S['w']);bt=STRtree([b['g'] for b in BL]);R=[];T=[];allv=[]
for g in sorted(glob.glob(C+'*/地图/房子.geojson')):
    p=g.split('/')[-3]
    if p in big or (places!=['all'] and p not in places):continue
    try:pk=[(q['x'],q['y'],q['停在']) for q in json.load(open(g.replace('房子.geojson','停车和过马路.json')))['停车']]
    except Exception:pk=[]
    pkt=STRtree([Point(a[:2]) for a in pk]) if pk else None
    for f in json.load(open(g))['features']:
        i=f['properties']['id'];b=BL[i]
        if i in BIGID: continue
        if b.get('use') or b.get('n') or not b.get('dr') or not b.get('door') or b['g'].geom_type!='Polygon':continue
        D=Point(b['door'][:2]);h=b['g'];k=sw.query_nearest(D);dw=S['w'][int(k[0])].distance(D)
        a=b['dr'][0];ray=LineString([(D.x+.05*math.cos(a),D.y+.05*math.sin(a)),(D.x+30*math.cos(a),D.y+30*math.sin(a))])
        fd=min([S['w'][int(q)].distance(D) if S['w'][int(q)].distance(D)<.06 else Point(ray.coords[0]).distance(S['w'][int(q)].intersection(ray))+.05 for q in sw.query(ray,predicate='intersects')]or[99])
        att=any(int(q)!=i and BL[int(q)]['g'].distance(h)<.25 and BL[int(q)]['k'] not in('shed','canopy','greenhouse') for q in bt.query(h,'dwithin',distance=.25))
        own=''
        if pkt is not None:
            j=pkt.query_nearest(h);own=pk[int(j[0])][2] if len(j) and pkt.geometries[int(j[0])].distance(h)<2 else ''
        r=dict(i=i,pa=0,pc=0,own=own if own in('自己的车位','屋里的车库') else '',z='村',t=p,dw=dw,fd=fd,fence=False,att=att,k=b['k'],h=b['h'],x=h.centroid.x,y=h.centroid.y)
        R.append(r)
        if dw<1:T.append(i);
print('homes',len(R),'targets',len(T),'attached',sum(r['att'] for r in R if r['i'] in set(T)))
# fields and loose gardens directly behind a home give up the strip the house needs
from shapely.affinity import translate
_FREED=json.load(open('/tmp/xk/freed.json')) if os.path.exists('/tmp/xk/freed.json') else []
def _free():
    at=STRtree([q['g'] for q in AR]);n=0
    for i in _FREED:
        if i not in T: continue
        h=BL[i]['g'];a=BL[i]['dr'][0];f=(math.cos(a),math.sin(a));sw_=unary_union([translate(h,-f[0]*k,-f[1]*k) for k in(0,1.5,3,4.5,6.2)]).convex_hull.buffer(.9,join_style=2)
        for k in at.query(sw_,predicate='intersects'):
            A=AR[int(k)]
            if A['k'] not in('farm','garden','jgarden'):continue
            if A['k']!='farm':
                o=[int(q) for q in bt.query(A['g'],'dwithin',distance=.6) if int(q)!=i and BL[int(q)]['k'] not in('shed','canopy','greenhouse')]
                if any(BL[q]['g'].intersection(sw_).area>3 for q in o):continue
            g=A['g'].difference(sw_).buffer(-.4).buffer(.4,join_style=2).intersection(A['g'])
            ps=[q for q in getattr(g,'geoms',[g]) if q.area>6 and q.geom_type=='Polygon']
            if not ps:continue
            A['g']=max(ps,key=lambda q:q.area);n+=1
            for q in sorted(ps,key=lambda q:-q.area)[1:]:AR.append(dict(A,g=q))
    print('freed areas',n)
before={'b':{i:(BL[i]['g'],BL[i]['door'][:2]) for i in T},'a':[(a['k'],a['g'].wkb) for a in AR],'l':[(l['k'],l['l'].wkb) for l in LN],'p':[tuple(p) for p in PT],'w':[g.wkb for g in S['w']]}
_free()
json.dump(R,open('/tmp/xk/homes374.json','w'))
from PIL import Image
Image.open(C+'城外/全图/高度图_16位.png').save('/tmp/xk/h374.png')
from scipy.ndimage import map_coordinates
_HN=np.load('/tmp/x/h_new.npy');_FL={}
for g in glob.glob(C+'*/地图/房子高度.json'):
    for r in json.load(open(g))['房子']:_FL[r[0]]=r[1]
def _sides(i,g):
    a=BL[i]['dr'][0];c=g.centroid;P=np.array(g.exterior.coords)-[c.x,c.y];o=[]
    for k in(1,2,3):
        u=np.array([math.cos(a+k*math.pi/2),math.sin(a+k*math.pi/2)]);b=np.array([-u[1],u[0]]);e=(P@u).max();w=P@b;t=np.linspace(w.min(),w.max(),5)
        X=c.x+u[0]*(e+4)+b[0]*t;Z=c.y+u[1]*(e+4)+b[1]*t;o.append(_FL[i]-float(np.median(map_coordinates(_HN,[(Z-3)/6,(X-3)/6],order=1,mode='nearest'))))
    return o
def _okg(i,g0,g):
    return all(q<=max(3.,p+.3) and q>=min(-2.,p-.3) for p,q in zip(_sides(i,g0),_sides(i,g)))
src=open('/tmp/h/list313.py').read()
def rep(a,b,n=1):
    global src
    assert src.count(a)>=1,a;src=src.replace(a,b)
rep('/tmp/h/homes313.json','/tmp/xk/homes374.json');rep('/tmp/rr/h_live.png','/tmp/xk/h374.png')
rep("_order=sorted(_J,","_order=sorted([r_ for r_ in _J if r_['i'] in _TG],")
rep("max(1.3,hs0+.35)","max(2.2,hs0+1.0)")
rep("if _fixed(n) or _hs(n)>max(2.2,hs0+1.0)","if not _okg(i,h0,n) or _hs(n)>max(2.2,hs0+1.0)")
i=src.index("def _fixed(g):");j=src.index("\n_FK=");src=src[:i]+"def _fixed(g): return False"+src[j:]
for a in('moved313.json','made313.json','plot313.pkl'):src=src.replace('/tmp/bt/'+a,'/tmp/xk/'+a.replace('313','374'))
rep("len(c)==1 or c[0][0]>1.8*c[1][0]","len(c)==1 or c[0][0]>1.8*c[1][0] or (c[0][1] in _TG and c[0][0]>1.15*c[1][0])")
i=src.index("        best=0;s_=.5;why=''");j=src.index("        d=best if best>=.75 else 0");body=src[i:j]
b2=body.replace("n=_tr(h0,-f[0]*s_,-f[1]*s_)","n=_tr(h0,-f[0]*s_+v[0]*lt_,-f[1]*s_+v[1]*lt_)")
lines_=b2.split("\n");head,rest=lines_[0],lines_[1:]
new="        opt_=[];dbg_=None\n        for lt_ in(0,.7,-.7,1.4,-1.4,2.1,-2.1,2.8,-2.8,3.5,-3.5,4.5,-4.5):\n"+"    "+head+"\n"+"\n".join(("    "+l) if l.strip() else l for l in rest)+"\n            if lt_==0: dbg_=(best,str(why),round(_hs(_tr(h0,-f[0]*s_,-f[1]*s_)),1),round(hs0,1))\n            if best>=.75: opt_.append((best-.3*abs(lt_),best,lt_))\n        _DBG[i]=(want,side,dbg_,opt_[:1])\n        best,lat_=max(opt_)[1:] if opt_ else (0,0)\n"
src=src[:i]+new+src[j:]
rep("    d=0;hs0=","    lat_=0;d=0;hs0=")
rep("dx,dy=-f[0]*d,-f[1]*d;h=","lat_=lat_ if d else 0;dx,dy=-f[0]*d+v[0]*lat_,-f[1]*d+v[1]*lat_;h=")
i=src.index("# the fences that stay follow their street too");j=src.index("LN[:]=[l for j,l in enumerate(LN) if j not in _dead]");src=src[:i]+src[j:]
G=dict(globals());G['_DBG']={};G['_JF']=1;G['_TG']=set(T);G['src']=None
exec(compile(src,'list374',"exec"),G)
print('why not',G['_WHY'],G['_WX'][:60])
from hand import hand;hand(AR,PT,LN,BL)
moved=[i for i in T if BL[i]['g'].distance(before['b'][i][0])>=0 and BL[i]['door'][:2]!=before['b'][i][1]]
pickle.dump((G['_DBG'],G['_JI']),open('/tmp/xk/dbg.pkl','wb'));print('moved',len(moved),'of',len(T));sw=STRtree(S['w']);pl=G['PLOT']
rows=[]
for i in T:
    D=Point(BL[i]['door'][:2]);r=next(x for x in R if x['i']==i)
    rows.append((r['t'],i,round(r['dw'],1),round(S['w'][int(sw.query_nearest(D)[0])].distance(D),1),r['att'],i in pl,r['own']))
print(collections.Counter((r[0],'moved' if r[1] in moved else 'attached' if r[4] else 'stay') for r in rows))
pickle.dump(dict(W=dict(blds={i:BL[i] for i in range(len(BL)) if 1} ,areas=AR,pts=PT,lines=LN,surf=S,roads=RD,rails=W['rails'],pois=W['pois']),before=before,T=T,moved=moved,rows=rows,plot=pl,R=R),open(out,'wb'))
