# brooks, third part: no loops, no crawling along a road, mouths where they reach the sea; the brook of 长滩村 is whole again
import numpy as np,math
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union,substring
from shapely.strtree import STRtree
wa=[a for a in AR if a['k']=='water' and a.get('brook')];BL_=[l for l in LN if l['k']=='brook'];OLD=unary_union([a['g'] for a in wa])
def erase(z):
    n=0
    for a in wa:
        if a['g'].is_empty or not a['g'].intersects(z): continue
        a['g']=_keep(a['g'].difference(z));n+=1
    return n
def _keep(g): v=[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>2.5];return unary_union(v) if v else Polygon()
def smooth(P,n=3):
    for _ in range(n): P=[P[0]]+[q for a,b in zip(P,P[1:]) for q in((a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75))]+[P[-1]]
    return P
def width(p,t):
    n=LineString([(p.x-t[1]*8,p.y+t[0]*8),(p.x+t[1]*8,p.y-t[0]*8)]).intersection(OLD);g=[u for u in getattr(n,'geoms',[n]) if u.distance(p)<1];return g[0].length if g else None
def move(p0,p1,mid):                                            # the brook between p0 and p1 takes another course
    b=min(BL_,key=lambda l:l['l'].distance(Point(p0))+l['l'].distance(Point(p1)));l=b['l'];s0,s1=l.project(Point(p0)),l.project(Point(p1))
    if s0>s1: s0,s1=s1,s0;mid=mid[::-1]
    old=substring(l,s0,s1);a,z=substring(l,max(0,s0-9),s0),substring(l,s1,min(l.length,s1+9));P=smooth([a.coords[0][:2],a.coords[-1][:2]]+mid+[z.coords[0][:2],z.coords[-1][:2]])
    w=[]
    for s in(s0,s1): p,q=l.interpolate(s-1),l.interpolate(s+1);d=math.dist(p.coords[0],q.coords[0]) or 1;w.append(width(l.interpolate(s),((q.x-p.x)/d,(q.y-p.y)/d)) or b.get('w') or 2.5)
    new=LineString(P);N=max(8,int(new.length/2));rib=unary_union([LineString([new.interpolate(i/N,normalized=True),new.interpolate((i+1)/N,normalized=True)]).buffer((w[0]+(w[1]-w[0])*i/N)/2) for i in range(N)])
    erase(old.buffer(max(w)*.75+.8));t=min((x for x in wa if not x['g'].is_empty),key=lambda x:x['g'].distance(rib));t['g']=unary_union([t['g'],rib]).buffer(.05).buffer(-.05)
    b['l']=LineString(list(substring(l,0,max(0,s0-9)).coords)[:-1]+list(new.coords)+list(substring(l,min(l.length,s1+9),l.length).coords)[1:]);PT[:]=[p for p in PT if p[0] in('lamp','sign') or rib.distance(Point(p[1:3]))>1.3];print('brook moved',round(old.length),'->',round(new.length),'width',[round(v,1) for v in w]);return new,max(w)
def cross(new,w):
    for r in RD:
        if r.get('gone') or r['c'] in('ghost','steps') or not r['l'].intersects(new): continue
        l=LineString([c[:2] for c in r['l'].coords]);x=l.intersection(new);m=x if x.geom_type=='Point' else x.geoms[0] if hasattr(x,'geoms') else None
        if m is None or any(b.distance(m)<3 for b in r.get('br') or []): continue
        s=l.project(m);n0=len(r.get('br') or []);r['br']=list(r.get('br') or [])+[substring(l,max(0,s-w/2-2.6),min(l.length,s+w/2+2.6))];r['bt']=(list(r.get('bt') or [])+[0]*9)[:n0]+[{'path':1,'alley':9,'trail':2,'track':7}.get(r['c'],0)];print('  bridge',r['c'],r['n'],round(m.x),round(m.y))

def clean(z):                                                   # bridges that no longer have water under them
    for r in RD:
        if r.get('gone') or not r.get('br') or r['c']=='ghost' or not r['l'].intersects(z): continue
        k=[i for i,b in enumerate(r['br']) if not b.intersects(z) or b.length>70 or not b.centroid.within(z)]
        if len(k)<len(r['br']):
            n=len(r['br']);[r.__setitem__(q,[r[q][i] for i in k]) for q in('bt','bh','br') if r.get(q) and len(r[q])==n];print('  bridge off',r['c'],n-len(k))
def go(p0,p1,mid):
    b=min(BL_,key=lambda l:l['l'].distance(Point(p0))+l['l'].distance(Point(p1)))['l'];s=sorted((b.project(Point(p0)),b.project(Point(p1))));clean(substring(b,*s).buffer(16));n,w=move(p0,p1,mid);cross(n,w)
go((13832,2064),(13779,2045),[(13813,2071),(13796,2070),(13784,2059)])
go((3652,8122),(3672,8088.6),[(3646,8109),(3650,8098)])
go((6237,5203),(6270,5345),[(6243,5213),(6253,5220),(6265,5227),(6272,5243),(6271,5270),(6269,5295),(6268,5320)])
go((22035,6800),(21962,6884),[(22012,6815),(21992,6828),(21980,6841),(21980,6857),(21973,6871)])
go((6462,9547),(6392,9616),[(6453,9550),(6449,9561),(6440,9567),(6425,9570),(6413,9576),(6408,9588),(6403,9602)])
go((14921,10124),(14974,10069),[(14928,10109),(14940,10097),(14955,10087)])
go((2036,4357),(1913,4374),[(2015,4354),(1997,4355),(1985,4360),(1978,4367),(1971,4374),(1954,4378)])
# along 环林公路 the brook keeps to the uphill side
b=min((l for l in BL_),key=lambda l:l['l'].distance(Point(2253,2489)));r=min((r for r in RD if r.get('n')=='环林公路'),key=lambda r:r['l'].distance(Point(2160,2480)));R=LineString([c[:2] for c in r['l'].coords]);s0,s1=R.project(Point(2240,2497)),R.project(Point(2108,2460));d=1 if s1>s0 else -1;mid=[]
for s in np.arange(s0,s1,14*d):
    p,q=R.interpolate(s-1),R.interpolate(s+1);m=math.dist(p.coords[0],q.coords[0]);nx,ny=(q.y-p.y)/m,-(q.x-p.x)/m
    if ny>0: nx,ny=-nx,-ny
    c=R.interpolate(s);o=13+1.5*math.sin(s/19);mid.append((c.x+nx*o,c.y+ny*o))
go((2262,2489),(2091,2457),mid)
# 长滩村: the lower half of its brook
_lv=pickle.load(open('/tmp/bt/w51_live.pkl','rb'));l=min((l for l in _lv['lines'] if l['k']=='brook'),key=lambda l:l['l'].distance(Point(14308,10644))+l['l'].distance(Point(14185,10906)));LN.append({'k':'brook','l':LineString([c[:2] for c in l['l'].coords]),'w':3.})
a=next(a for a in _lv['areas'] if a['k']=='water' and a.get('m') and a['g'].distance(Point(14290,10800))<20 and a['g'].distance(Point(14200,10908))<8);AR.append({k:a[k] for k in('k','brook','g','m')});g=a['g'];n=len(PT);PT[:]=[p for p in PT if p[0] in('grate','lamp','xing') or not g.buffer(1.).contains(Point(p[1:3]))]
wa.append(AR[-1]);cross(LN[-1]['l'],3.);print('长滩村 brook back',round(g.area),n-len(PT),'fields under it',[(q['k'],round(q['g'].intersection(g).area)) for q in AR if q.get('fd') and q['g'].intersects(g)])
for q in AR:
    if q.get('fd') and q['g'].intersects(g): q['g']=q['g'].difference(g.buffer(1.5))
# a mouth for the brook at (5270,790)
_T=STRtree([z['g'] for z in wa if not z['g'].is_empty])
for px in((5269,791),):
    b=min(BL_,key=lambda l:l['l'].distance(Point(px)));l=b['l'];e,f=l.interpolate(l.length),l.interpolate(l.length-24);L2=substring(l,l.length-40,l.length);w=width(l.interpolate(l.length-30),(0,1)) or b['w'];w=min(w,2.9);t=min((x for x in wa if not x['g'].is_empty),key=lambda x:x['g'].distance(e));m=L2.buffer(w/2+.02,cap_style=2);t['g']=_keep(t['g'].difference(L2.buffer(w,cap_style=1)));t['g']=unary_union([t['g'],substring(l,l.length-46,l.length-39.8).buffer(w/2,cap_style=2)]);AR.append({'k':'water','brook':1,'g':m,'m':(f.x,f.y,e.x,e.y)});print('mouth at',px,'w',round(w,1))
# no shade where 枫林城's old track lay
for i in(10,11,12):
    r=W['rails'][i];v=[]
    for u in r.get('cu') or []:
        x=u.intersection(r['l'].buffer(.6));v+=[q for q in getattr(x,'geoms',[x]) if q.geom_type=='LineString' and q.length>4]
    r['cu']=v
for l in list(LN):
    if l['k'] in('tea','hedge','fence') and l['l'].length and any(l['l'].intersects(z['g']) for z in wa[-1:]): 
        x=l['l'].difference(wa[-1]['g'].buffer(.8));l['l']=max(getattr(x,'geoms',[x]),key=lambda q:q.length)

# the rill that met the old loop in the snow reaches the brook again; a bridge without water goes
_r=LineString([(13803,2088.6),(13799.5,2087),(13794,2079),(13789,2070),(13786,2062)]).buffer(.75);t=min((x for x in wa if not x['g'].is_empty),key=lambda x:x['g'].distance(Point(13786,2062)));t['g']=unary_union([t['g'],_r]).buffer(.15).buffer(-.15);print('rill joined',t['g'].geom_type)
r=next(r for r in RD if not r.get('gone') and r['c']=='trail' and any(b.distance(Point(6394,9585))<2 for b in r.get('br') or []));k=[i for i,b in enumerate(r['br']) if b.centroid.distance(Point(6394,9585))>4];n=len(r['br']);[r.__setitem__(q,[r[q][i] for i in k]) for q in('bt','bh','br') if r.get(q) and len(r[q])==n];print('stale bridge off',n-len(k))
