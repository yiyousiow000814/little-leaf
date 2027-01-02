import math,collections,json,sys,shapely,random,time,numpy as np
import shapely.affinity
from shapely.geometry import *;from shapely.ops import unary_union,substring,nearest_points
from shapely import STRtree
poly=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and not u.is_empty]
exec(open('/tmp/h/sitefix.py').read().split('# ------------------------------------------------ 小叶镇')[0],globals())      # the small helpers: rd, ar, bl, pt, fix
# every field, orchard and vineyard can be reached with a cart: from the nearest way a field track runs along the gaps between the plots until no plot lies far from it.
# exec'd in joints.py after deadend.py (needs RD AR BL LN W)
from skimage.graph import MCP_Geometric
from PIL import Image as _Im, ImageDraw as _Id
_FC=2.5;_CROP=('veg','wheat','vine','fallow','bean','flower','olive','lav');_nf=collections.Counter()
_iscrop=lambda k: k in _CROP or k.startswith('fr_')
def _fieldways():
    big=[a for a in AR if a['k']=='farm' and a['g'].area>9000];CR=[a for a in AR if _iscrop(a['k']) and a['g'].area>300]
    bodies=[u for u in poly(unary_union([a['g'].buffer(7) for a in big+CR]).buffer(-6)) if u.area>9000]
    CT=STRtree([a['g'] for a in CR]);WY=[r for r in RD if r['c'] not in('ghost','trail','steps','ramp') and not r.get('hwy') and not r.get('tn')];WT_=STRtree([r['l'] for r in WY])
    hard=[(a['g'],'w') for a in AR if a['k']=='water']+[(a['g'],'x') for a in AR if a['k'] in('yard','court','court_d','plaza','garden','jgarden','parking','asphalt','quay','schoolyard','cemetery','site','platform','pond','paddyw','paddyg','teab')]+[(b['g'].buffer(2.5),'x') for b in BL]+[(r['l'].buffer(5),'r') for r in W['rails']]+[(W['hwy']['l'].buffer(22),'r')]
    HT_=STRtree([g for g,_ in hard]);HD=[l['l'] for l in LN if l['k'] in('hedge','stonewall','fence','lowwall')];HDT=STRtree(HD);log=[]
    for B in bodies:
        x0,y0,x1,y1=B.buffer(26).bounds;w,h=int((x1-x0)/_FC)+1,int((y1-y0)/_FC)+1
        def ras(gs,im,v):
            d=_Id.Draw(im)
            for g in gs:
                for u in poly(g):
                    d.polygon([((x-x0)/_FC,(y-y0)/_FC) for x,y in u.exterior.coords],fill=v)
        z=box(x0,y0,x1,y1);im=_Im.new('F',(w,h),2.2);ras([B],im,1.);mine=[CR[i] for i in CT.query(z,predicate='intersects')];mine=[a for a in mine if a['g'].intersection(B).area>.5*a['g'].area]
        ras([a['g'].buffer(-1.2) for a in mine if not a['k'].startswith(('fr_','vine'))],im,3.4);ras([a['g'].buffer(-.6) for a in mine if a['k'].startswith(('fr_','vine'))],im,6.)
        C=np.asarray(im).copy();q=[HD[i] for i in HDT.query(z,predicate='intersects')]
        if q: hm=_Im.new('L',(w,h),0);d=_Id.Draw(hm);[d.line([((x-x0)/_FC,(y-y0)/_FC) for x,y in u.coords],fill=1,width=1) for l in q for u in getattr(l,'geoms',[l])];C[np.asarray(hm)>0]+=5
        wm=_Im.new('L',(w,h),0);xm=_Im.new('L',(w,h),0)
        for i in HT_.query(z,predicate='intersects'): ras([hard[i][0]],wm if hard[i][1]=='w' else xm,1)
        C[np.asarray(wm)>0]=22;C[np.asarray(xm)>0]=-1
        ways=[WY[i] for i in WT_.query(z,predicate='intersects')]
        if not ways: _nf['farm far from any way']+=1;log.append(('no way near',round((x0+x1)/2),round((y0+y1)/2)));continue
        rm=_Im.new('L',(w,h),0);d=_Id.Draw(rm)
        for r in ways: d.line([((x-x0)/_FC,(y-y0)/_FC) for x,y in r['l'].coords],fill=1,width=1)
        S=np.asarray(rm)>0;S&=C>0;new=[]
        for _ in range(14):
            net=[r['l'] for r in ways]+new;NTR=STRtree(net);far=[a for a in mine if net[NTR.nearest(a['g'])].distance(a['g'])>(26 if a['g'].area>2500 else 45)]
            if sum(a['g'].area for a in far)<4500 or not S.any(): break
            m=MCP_Geometric(np.where(C>0,C,-1));D,_t=m.find_costs(list(zip(*np.nonzero(S))));best=None
            for a in far:                                   # the farthest plot first: its track serves the others on the way
                p=shapely.shortest_line(net[NTR.nearest(a['g'])],a['g'].buffer(3)).coords[1];i,j=int((p[1]-y0)/_FC),int((p[0]-x0)/_FC)
                if not(0<=i<h and 0<=j<w): continue
                w_=D[max(0,i-1):i+2,max(0,j-1):j+2];
                if not np.isfinite(w_).any(): continue
                k=np.unravel_index(np.where(np.isfinite(w_),w_,1e18).argmin(),w_.shape);v=w_[k];c=(max(0,i-1)+int(k[0]),max(0,j-1)+int(k[1]))
                if best is None or v>best[0]: best=(v,c,a)
            if best is None: _nf['plots shut in']+=len(far);break
            t=m.traceback(best[1]);P=[(x0+(j+.5)*_FC,y0+(i+.5)*_FC) for i,j in t]
            if len(P)<6: S[best[1]]=1;_nf['short']+=1;mine=[a for a in mine if a is not best[2]];continue
            s=Point(P[0]);n=net[NTR.nearest(s)];P[0]=n.interpolate(n.project(s)).coords[0];l=LineString(P).simplify(2.6);c=list(l.coords)
            for _k in range(2): c=[c[0]]+[q for a_,b_ in zip(c,c[1:]) for q in((a_[0]*.75+b_[0]*.25,a_[1]*.75+b_[1]*.25),(a_[0]*.25+b_[0]*.75,a_[1]*.25+b_[1]*.75))]+[c[-1]]
            l=LineString(c).simplify(.25);new.append(l);x=rd('track',l,None,3.);x['fw']=1;_nf['field ways']+=1;_nf['metres']+=int(l.length);log.append((round(c[-1][0]),round(c[-1][1]),round(l.length)))
            for i,j in t: S[i,j]=True
        if new:
            u=unary_union([l.buffer(2.7) for l in new])     # plots give way, hedges get a gate, streams a small bridge
            for a in mine:
                if a['g'].intersects(u):
                    q=[v for v in poly(a['g'].difference(u)) if v.area>60]
                    if q: a['g']=q[0];AR.extend({**a,'g':v} for v in q[1:])
            o=unary_union([l.buffer(3) for l in new])
            for l in [l for l in LN if l['k'] in('hedge','stonewall','fence','lowwall') and l['l'].intersects(o)]:
                v=l['l'].difference(o);v=[k for k in getattr(v,'geoms',[v]) if k.length>1.5]
                if v: l['l']=v[0];LN.extend({**l,'l':k} for k in v[1:])
                else: l['_x']=1
            for r in RD:
                if r.get('fw')==1:
                    r['fw']=2;br=[]
                    for i in HT_.query(r['l'],predicate='intersects'):
                        if hard[i][1]=='w':
                            for k in getattr(r['l'].intersection(hard[i][0]),'geoms',[r['l'].intersection(hard[i][0])]):
                                if k.length>.5: a_,b_=sorted((r['l'].project(Point(k.coords[0])),r['l'].project(Point(k.coords[-1]))));br.append(substring(r['l'],max(0,a_-1.5),min(r['l'].length,b_+1.5)));_nf['small bridges']+=1
                    r['br']=br
    LN[:]=[l for l in LN if not l.get('_x')];PT[:]=[p for p in PT if not(p[0] in('tree','oak','bush','pine','apple') and any(1 for i in _qt.query(Point(p[1],p[2]),predicate='dwithin',distance=2.4)))] if (_qt:=STRtree([r['l'] for r in RD if r.get('fw')])) else PT
    print('fieldways',dict(_nf),log[:60])
_fieldways()
def _turns():                                              # a track that ends in the fields ends in a small turning place where things stand, not in the hedge
    V=[r for r in RD if r['c']!='ghost'];T=STRtree([r['l'] for r in V]);FM=[a['g'] for a in AR if a['k']=='farm' or _iscrop(a['k'])];FT=STRtree(FM);bg=[b['g'] for b in BL];BT_=STRtree(bg);HR=[a['g'] for a in AR if a['k'] in('water','yard','court','gravelc','garden','plaza')];HT=STRtree(HR);R=_r3.Random(77);u=[];n=0
    KIT=(('hay','hay','cart'),('crate','crate','barrow'),('trough','hay','woodpost'),('barrel','crate','cart'),('logs','barrow','hay'),('sacks','crate','barrow'),('compost','barrow','woodpost'))
    for r in V:
        if r['c']!='track' or r['l'].length<30: continue
        for e in(0,-1):
            p=Point(r['l'].coords[e]);q=r['l'].interpolate(7 if e==0 else r['l'].length-7)
            if len(T.query(p,predicate='dwithin',distance=2.6))>1 or not len(FT.query(p,predicate='dwithin',distance=9)) or len(BT_.query(p,predicate='dwithin',distance=9)) or len(HT.query(p,predicate='dwithin',distance=6.5)): continue
            if any(v.distance(p)<20 for v in u): continue
            a=math.atan2(p.y-q.y,p.x-q.x);w=blob(p.x+1.5*math.cos(a),p.y+1.5*math.sin(a),6.4+R.uniform(-.6,1.2),5.2+R.uniform(-.4,1),R.randrange(9999),22,a,.09);u.append(w);ar('gravelc',w,a=0);k=KIT[R.randrange(len(KIT))]
            for i,s in enumerate((-1,1,1)[:2+R.randrange(2)]): b=a+s*(.75+.5*i*R.random());pt(k[i],p.x+1.5*math.cos(a)+4.7*math.cos(b),p.y+1.5*math.sin(a)+4.2*math.sin(b),b,.9)
            n+=1
    z=unary_union([v.buffer(1) for v in u])
    for a in AR:
        if _iscrop(a['k']) and a['g'].intersects(z):
            q=[v for v in poly(a['g'].difference(z)) if v.area>40]
            if q: a['g']=max(q,key=lambda v:v.area)
    for l in list(LN):
        if l['k'] in('hedge','stonewall','fence') and l['l'].intersects(z):
            v=l['l'].difference(z);v=[k for k in getattr(v,'geoms',[v]) if k.length>1.5]
            if v: l['l']=v[0];LN.extend({**l,'l':k} for k in v[1:])
            else: l['_x']=1
    LN[:]=[l for l in LN if not l.get('_x')];print('turning places',n)
_turns()
