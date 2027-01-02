# lane ends and footpath edges by hand after the comparison with the live map
import json,math,shapely
import numpy as np
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union,substring
def _pp(g,a=0): return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>a]
def _cutl(C,ks=('ed',)):
    for k in ks:
        z=[]
        for g in S[k]:
            if g.intersects(C): x=g.difference(C);z+=[v for v in getattr(x,'geoms',[x]) if v.geom_type=='LineString' and v.length>.3]
            else: z.append(g)
        S[k][:]=z
def _setw(C,n,off):
    # inside C the pavement becomes n, minus off
    k=[i for i,g in enumerate(S['w']) if g.intersects(C)];o=unary_union([S['w'][i] for i in k]);q=unary_union([o.difference(C).buffer(.01),n.difference(off).buffer(.01)]).buffer(-.01).difference(off);S['w'][:]=[g for i,g in enumerate(S['w']) if i not in set(k)]+_pp(q,.2)
def _m(p): return next((k,i) for k,v in S['m'].items() for i,g in enumerate(v) if g.contains(Point(p)))
# 四条一巷: ends straight before the footpath, the two gardens beyond get their corners back
C=box(24176,6584.6,24192,6598);k,i=_m((24183,6593));g=S['m'][k][i]
r=next(r for r in RD if r.get('n')=='四条一巷' and not r.get('gone'));l=r['l'];e=Point(24183.35,6593.5);s=l.project(e) if l.project(e)>l.length/2 or True else 0
c=list(l.coords);l=l if Point(c[0]).distance(e)>Point(c[-1]).distance(e) else LineString(c[::-1]);s=l.project(e);h=r['w']/2
st=LineString([(24182.7,6582),(24183.08,6585.5),(24183.5,6593.1)]);nm=st.buffer(h,cap_style=2,join_style=2);b=st.interpolate(st.length-1);e=st.interpolate(st.length);d=(e.x-b.x,e.y-b.y);K=box(24176,6585.5,24192,6598)
m2=unary_union([g.difference(K).buffer(.01),nm.intersection(K).buffer(.01)]);S['m'][k][i]=m2=max(_pp(m2),key=lambda q:q.area)
_al=min((q for q in RD if not q.get('gone') and q['c']=='alley'),key=lambda q:q['l'].distance(Point(24150,6597.2)));_b=_al['l'].intersection(box(24174,6585,24194,6605)).buffer(_al['w']/2,cap_style=2);_i=max((i for i,g in enumerate(S['f']) if g.intersects(_b)),key=lambda i:S['f'][i].intersection(_b).area);S['f'][_i]=max(_pp(unary_union([S['f'][_i].buffer(.02),_b.buffer(.02)]).buffer(-.02)),key=lambda q:q.area)
F=unary_union([g for g in S['f'] if g.intersects(C)]);B=unary_union([b['g'] for b in BL if b['g'].intersects(C)])
wd=st.buffer(h+1.5,cap_style=2,join_style=2).union(LineString([e,(e.x+d[0]*3,e.y+d[1]*3)]).buffer(h+1.5,cap_style=2)).intersection(K)
_setw(K,wd.intersection(box(24176,6585,24192,6595.6)),unary_union([m2,F,B]))
_cutl(K,('ed','mo','bo','pa'))
for sg in(1,-1):
    o=st.offset_curve(sg*h).intersection(K)
    if o.geom_type=='LineString': S['ed'].append(o)
S['bo'].append(LineString([(e.x-d[1]*h,e.y+d[0]*h),(e.x+d[1]*h,e.y-d[0]*h)]))
al=min((q for q in RD if not q.get('gone') and q['c']=='alley'),key=lambda q:q['l'].distance(Point(24150,6597.2)))
r['l']=LineString(list(substring(l,0,l.project(Point(24181.2,6574))).coords)+list(st.coords)+[al['l'].interpolate(al['l'].project(e)).coords[0]])
S['w'][:]=[g for g in S['w'] if not (g.area<12 and g.distance(Point(24185.5,6601.6))<.5)]
for a in list(AR):
    if a['k']=='walk' and a['g'].area<100 and a['g'].distance(Point(24185,6596))<9: AR.remove(a);print('walk gone',round(a['g'].area))
    elif a['k']=='jgarden' and a['g'].contains(Point(24180,6602)): a['g']=unary_union([a['g'],box(24178.4,6597.8,24185.75,6603.5)]).buffer(.05).buffer(-.05)
    elif a['k']=='court' and a['g'].contains(Point(24190,6602)): a['g']=unary_union([a['g'],box(24185.8,6597.95,24190,6603.5)]).buffer(.05).buffer(-.05)
P0=Point(24185.7,6600)
LN[:]=[q for q in LN if not(q['k']=='fence' and q['l'].distance(P0)<4.5 and q['l'].length<8 and not (abs(q['l'].coords[0][0]-q['l'].coords[-1][0])<.4 or abs(q['l'].coords[0][1]-q['l'].coords[-1][1])<.5))]
for c_ in([(24181.8,6597.75),(24185.7,6597.7),(24185.7,6602.7)],[(24185.7,6597.85),(24189.4,6597.9)]): LN.append({'k':'fence','l':LineString(c_)})
PT[:]=[p for p in PT if not((p[0]=='woodpost' and 24180.8<p[1]<24183.6 and 6597.5<p[2]<6600))]
# 海滨大道二巷: pavement fills everything between the house, the yards and the lane
Q=box(25046,10051.1,25053.8,10061.6);k,i=_m((25049.8,10057));g=S['m'][k][i]
for a in list(AR):
    if a['k']=='walk' and a['g'].area<60 and a['g'].contains(Point(25047.9,10051.2)): AR.remove(a)
for a in AR:
    if a['k']=='court' and a['g'].distance(Point(25045,10049))<.1: a['g']=unary_union([a['g'],box(25047,10050,25049,10051.7)])
CT=unary_union([a['g'] for a in AR if a['k'] in('court','dvc') and a['g'].intersects(Q)]);B=unary_union([b['g'] for b in BL if b['g'].intersects(Q)])
_setw(Q,Q.intersection(LineString([(25049.9,10051),(25048.6,10062)]).buffer(4.2)),unary_union([g,CT,B]))
# 贝壳岛: the lane narrows evenly to its end
K=box(5950,15837.3,5964,15843.18);k,i=_m((5957,15841));g=S['m'][k][i];x=g.intersection(LineString([(5950,15837.3),(5964,15837.3)])).bounds;y=g.intersection(LineString([(5950,15842.9),(5964,15842.9)])).bounds
n=Polygon([(x[0],15837.3),(x[2],15837.3),(y[2],15843.14),(y[0],15843.16)]);S['m'][k][i]=m2=max(_pp(unary_union([g.difference(K).buffer(.01),n.buffer(.01)])),key=lambda q:q.area)
o=unary_union([v for v in S['w'] if v.intersects(K)]+[g]).intersection(K);_setw(K,o,m2);_cutl(K);S['ed']+=[LineString([(x[0],15837.3),(y[0],15843.1)]),LineString([(x[2],15837.3),(y[2],15843.05)])]
# footpath edges where a stub was taken away: the edge runs on as before and after
_RP=[r for r in RD if not r.get('gone') and r['l'].length>2];_T=shapely.STRtree([r['l'] for r in _RP]);nb=0
_z=json.load(open('/tmp/bt/z254.json'));_z=[]
for X,Y,R in((21466.5,13151.5,3),(21476,13146,5.5),(21474.5,13149.8,2.5),(8691.5,8007.2,4),(8686,8004,3),(25402.6,11811.5,5.5)):
    P=Point(X,Y);r=_RP[_T.nearest(P)];l=r['l'];s=l.project(P);lo,hi=max(0,s-R),min(l.length,s+R);side=[[],[]];fi=min((i for i,g in enumerate(S['f']) if g.distance(l.interpolate(s))<.1),key=lambda i:0);g=S['f'][fi]
    def off(t):
        a,b,c=l.interpolate(max(0,t-.4)),l.interpolate(t),l.interpolate(min(l.length,t+.4));q=math.dist(a.coords[0],c.coords[0]);n=(-(c.y-a.y)/q,(c.x-a.x)/q);o=[]
        for sg in(1,-1):
            x=LineString([b,(b.x+n[0]*sg*4,b.y+n[1]*sg*4)]).intersection(g);v=[u.length for u in getattr(x,'geoms',[x]) if u.distance(b)<.05];o.append(v[0] if v else r['w']/2)
        return b,n,o
    A,Z=off(lo),off(hi);lf=[];rt=[]
    for f in np.linspace(0,1,15):
        b,n,_=off(lo+(hi-lo)*f);w0=A[2][0]*(1-f)+Z[2][0]*f;w1=A[2][1]*(1-f)+Z[2][1]*f;lf.append((b.x+n[0]*w0,b.y+n[1]*w0));rt.append((b.x-n[0]*w1,b.y-n[1]*w1))
    n=Polygon(lf+rt[::-1]).buffer(0);C=substring(l,lo,hi).buffer(r['w']/2+1.6,cap_style=2);S['f'][fi]=max(_pp(unary_union([g.difference(C).buffer(.015),n.buffer(.015)]).buffer(-.015)),key=lambda q:q.area);nb+=1
print('edges',nb)
