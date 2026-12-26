# where a rill joins a brook it leans into the stream: no square hook at the mouth
import math,pickle
import numpy as np
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union,substring
from shapely.strtree import STRtree
BK=pickle.load(open('/tmp/w/brooks.pkl','rb'));BB=[l for l in LN if l['k']=='brook'];wa=[a for a in AR if a['k']=='water' and a.get('brook')];WT=STRtree([a['g'] for a in wa]);BT3=STRtree([l['l'] for l in BB])
rr=[r for r in RD if not r.get('gone') and r['c']!='ghost' and r['l'].length>1];RT=STRtree([r['l'].buffer(r['w']/2+1) for r in rr]+[r['l'].buffer(3) for r in W['rails'] if not r.get('gone')]+[b['g'].buffer(1.5) for b in BL]+[a['g'] for a in AR if a['k'] in('field','paddy','yard','court','plaza')])
an=lambda p,q:math.atan2(q.y-p.y,q.x-p.x);df=lambda a,b:abs((a-b+math.pi)%(2*math.pi)-math.pi)
def half(l,s,cap,g):                                            # half width of the water at a place on its line, measured across
    p=l.interpolate(s);a=an(l.interpolate(max(0,s-1.5)),l.interpolate(min(l.length,s+1.5)))+math.pi/2;c=LineString([(p.x-math.cos(a)*cap,p.y-math.sin(a)*cap),(p.x+math.cos(a)*cap,p.y+math.sin(a)*cap)]).intersection(g)
    c=[v for v in getattr(c,'geoms',[c]) if v.geom_type=='LineString'];c=min(c,key=lambda v:v.distance(p),default=None);return c.length/2 if c is not None and c.distance(p)<.8 else None
done=[];skip={};MOVED=[]
for i,(k,r) in enumerate(BK['RILL']):
    n=r.length;Q=lambda s:r.interpolate(n-s)
    if n<24: continue
    e=Q(0);loc=unary_union([wa[int(j)]['g'] for j in WT.query(e.buffer(60))]).intersection(e.buffer(60)) if len(WT.query(e.buffer(60))) else Polygon()
    if loc.is_empty or sum(loc.distance(Q(s))<.35 for s in(8,12,16,20))<3: skip['dry']=skip.get('dry',0)+1;continue
    c=[int(j) for j in BT3.query(e,predicate='dwithin',distance=8)]
    if not c: skip['no brook']=skip.get('no brook',0)+1;continue
    m=min((BB[j]['l'] for j in c),key=lambda l:l.distance(e));q=m.project(e)
    if q>m.length-22 or q<14: skip['end']=skip.get('end',0)+1;continue
    t=an(m.interpolate(q-5),m.interpolate(q+5));back=min(26,n*.6);b=an(Q(back+8 if back+8<n else n),Q(back-4))
    turn=max(df(an(Q(j+4),Q(j)),b) for j in(0,2,4,7,10));
    if turn<math.radians(32) and df(b,t)<math.radians(78): continue
    p=Q(back);hw=[half(r,n-s,6,loc) for s in(back,back+3,back-3)];hw=[h for h in hw if h and h<2.2];hw=min(hw) if hw else .8
    tw=[half(m,s,14,loc) for s in(q-9,q+9,q+16,q-14)];tw=sorted(h for h in tw if h)[:3];tw=max(tw) if tw else 2.
    if m.distance(p)<tw+hw+.6: skip['beside']=skip.get('beside',0)+1;continue
    best=None
    for d in(12,18,8,24,4,0):
        s=q+d
        if s>m.length-4: continue
        g=m.interpolate(s);tt=an(m.interpolate(s-3),m.interpolate(s+3));sd=math.copysign(1,math.cos(tt)*(p.y-g.y)-math.sin(tt)*(p.x-g.x));u=tt-sd*math.radians(24);D=p.distance(g);h=np.linspace(0,1,16)[:,None];v0=np.array((math.cos(b),math.sin(b)));v1=np.array((math.cos(u),math.sin(u)));P=np.array((p.x,p.y));G=np.array((g.x,g.y))
        cv=LineString((2*h**3-3*h**2+1)*P+(h**3-2*h**2+h)*v0*D*.9+(-2*h**3+3*h**2)*G+(h**3-h**2)*v1*D*.9)
        if cv.length>D*1.45+4 or not cv.is_simple: continue
        x=cv.intersection(m.buffer(tw));out=cv.difference(m.buffer(tw))
        if len(getattr(out,'geoms',[out]))>1: continue
        if len(RT.query(cv.buffer(hw+.5),predicate='intersects')): continue
        cc=list(cv.coords);kink=max(df(math.atan2(cc[j+1][1]-cc[j][1],cc[j+1][0]-cc[j][0]),math.atan2(cc[j][1]-cc[j-1][1],cc[j][0]-cc[j-1][0])) for j in range(1,len(cc)-1))
        if best is None or kink<best[0]-.05: best=(kink,cv)
    if best is None: skip['no way']=skip.get('no way',0)+1;continue
    cv=best[1];old=substring(r,max(0,n-back),n);old=LineString(list(old.coords)+[m.interpolate(q).coords[0]]) if m.distance(e)>.3 else old;far=[a for a in(back+2,back+5,back+8,back+11,back+14,back+17,back+20) if a<n-1];cut=bool(far) and sum(loc.distance(Q(a))<.05 for a in far)<len(far)-1
    z=old.buffer(hw+.7,cap_style=2).difference(m.buffer(tw+.02));new=cv.buffer(hw*1.05,cap_style=2).union(p.buffer(hw)) if not cut else m.interpolate(q).buffer(.3);skip['broken']=skip.get('broken',0)+int(cut)
    done.append((i,round(math.degrees(turn)),round(best[0],2),round(e.x),round(e.y),round(hw,2),round(tw,2)))
    js=[int(j) for j in WT.query(e.buffer(30)) if wa[int(j)]['g'].intersects(z.union(new))]
    host=min(js,key=lambda j:wa[j]['g'].distance(cv.interpolate(cv.length))) if js else None
    if host is None: continue
    for j in js:
        g=wa[j]['g'].difference(z)
        if j==host:
            g=g.union(new).buffer(.02);w=e.buffer(34);l=g.intersection(w);zo=z.buffer(.9);tr=l.buffer(-.55).buffer(.56);l=l.difference(zo).union(tr.intersection(zo)).union(new).buffer(.02).buffer(-.02);f=l.buffer(.9).buffer(-.9).buffer(-.08).buffer(.08);keep_=cv.buffer(5).union(old.buffer(4));g=g.difference(keep_).union(f.intersection(keep_)).buffer(.03).buffer(-.03)
        wa[j]['g']=unary_union([v for v in getattr(g,'geoms',[g]) if v.geom_type=='Polygon' and v.area>(9 if v.distance(e)<14 else 1.)])
    MOVED.append((z.buffer(2),new))
allw=[(j,v) for j,a in enumerate(wa) for v in getattr(a['g'],'geoms',[a['g']]) if v.geom_type=='Polygon'];VT=STRtree([v for _,v in allw]);orph=[i for i,(j,v) in enumerate(allw) if v.area<60 and len(VT.query(v,predicate='dwithin',distance=.6))<2 and not len(BT3.query(v,predicate='dwithin',distance=.3)) and any(r.distance(v)<.6 for _,r in BK['RILL'])]
for i in orph: j,v=allw[i];wa[j]['g']=wa[j]['g'].difference(v.buffer(.05))
hole=0
for a in wa:
    g=[];
    for v in getattr(a['g'],'geoms',[a['g']]):
        if v.geom_type!='Polygon' or v.area<.5: continue
        h=[u for u in v.interiors if Polygon(u).area>4];hole+=len(v.interiors)-len(h);g.append(Polygon(v.exterior,h))
    a['g']=unary_union(g) if g else Polygon()
print('loose pieces off',[(round(allw[i][1].area),round(allw[i][1].centroid.x),round(allw[i][1].centroid.y)) for i in orph],'specks in the water',hole)
print('mouths',len(done),skip);json_=__import__('json');json_.dump([[d[3],d[4],6] for d in done],open('/tmp/x/mdone.json','w'))
N=STRtree([v for _,v in MOVED]);Z=STRtree([v for v,_ in MOVED]);o=[];c=0
for x in PT:
    p=Point(x[1:3])
    if len(N.query(p.buffer(1),predicate='intersects')) and x[0] not in('lamp','post'): c+=1;continue
    if ('stone' in x[0] or 'rock' in x[0] or 'reed' in x[0]) and len(Z.query(p,predicate='intersects')) and not any(MOVED[int(q)][1].distance(p)<2 for q in Z.query(p,predicate='intersects')): c+=1;continue
    o.append(x)
PT[:]=o;print('things off',c)
