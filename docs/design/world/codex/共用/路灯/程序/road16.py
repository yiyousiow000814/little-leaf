from solve import *
import glob
ly=collections.defaultdict(list)
for g in glob.glob(R+'*/地图/*.geojson'):
    n=g.split('/')[-1][:-8]
    if n in('小物件','房子','道路'):continue
    for f in json.load(open(g))['features']:
        try:s=shape(f['geometry'])
        except Exception:continue
        if s.geom_type in('Polygon','MultiPolygon'):(n=='地块' or n=='水面' or n=='路面') and ly[n].append((s.buffer(0),f['properties'].get('material') or f['properties'].get('kind') or ''))
TR_={n:STRtree([a for a,_ in v]) for n,v in ly.items()}
def under(P):return [(n,ly[n][i][1]) for n in ly for i in TR_[n].query(P,predicate='intersects')]
zb_=lambda Q,g:False
res=pickle.load(open('res.pkl','rb'));out={}
for p,m in sorted(res.items()):
    if m['kind']!='不在人行道' or not LM[p]['style'] or m['off']>=.25:continue
    P=Point(p);j=m['road'];l=RD[j]['l'];h=RD[j]['w']/2;v0=l.project(P);b=None
    for dv in sorted([k*.5 for k in range(-16,17)],key=abs):
        v=v0+dv
        if b or not .3<=v<=l.length-.3:continue
        cc=l.interpolate(v);a=l.interpolate(max(0,v-.5));e=l.interpolate(min(l.length,v+.5));t=math.atan2(e.y-a.y,e.x-a.x);nn=(-math.sin(t),math.cos(t))
        if (P.x-cc.x)*nn[0]+(P.y-cc.y)*nn[1]<0:nn=(-nn[0],-nn[1])
        for s in(1,-1):
            for o in(.35,.45,.3,.28,.6):
                Q=Point(cc.x+s*nn[0]*(h+o),cc.y+s*nn[1]*(h+o));w=bad(Q,P,j,Q.distance(P));u=under(Q)
                if w or any('水' in x[0]+x[1] or '河' in x[1] for x in u):continue
                if not {x for x in under(P) if x[0]=='地块'}<=set(u):continue
                if any(RD[i]['l'].distance(Q)<RD[i]['w']/2+.27 for i in RT.query(Q,predicate='dwithin',distance=12) if RD[i]['c']!='ghost'):continue
                if len(ST.query(Q,predicate='dwithin',distance=.35)) or len(TT.query(Q,predicate='dwithin',distance=.55)):continue
                b=(round(Q.x,2),round(Q.y,2),abs(dv),o,'路边外面');break
            if b:break
    print(p,LM[p]['towns'],RD[j]['c'],m['off'],'->',b,b and round(math.dist(p,b[:2]),2),under(P),b and under(Point(b[:2])))
    if b:out[p]=b
Z_=pickle.load(open('sol2.pkl','rb'));mv0=Z_[4]
for p in sorted(res):
    v=LM[p]
    if not v['style'] or p in mv0 or p in out or p in Z_[6] or surf(Point(p))>=.15:continue
    P=Point(p);b=None
    for r in(.3,.5,.7,.9,1.2,1.6,2,2.5,3):
        for k in range(24):
            Q=Point(p[0]+r*math.cos(k*math.pi/12),p[1]+r*math.sin(k*math.pi/12))
            if surf(Q)<.3 or any(w for w in under(Q) if w[0]=='水面') or len(BT.query(Q,predicate='dwithin',distance=.35)) or len(ST.query(Q,predicate='dwithin',distance=.35)) or len(LNT.query(Q,predicate='dwithin',distance=.3)) or len(TT.query(Q,predicate='dwithin',distance=.56)):continue
            g=measure(Q,p)
            if g and g.get('kind')=='人行道' and (g['free']<g['need'] or zb_(Q,g)):continue
            b=(round(Q.x,2),round(Q.y,2),0,r,'路面外面')
            if g and g.get('kind')=='人行道':break
        if b:break
    print('extra',p,v['towns'],res[p]['kind'],round(surf(P),2),'->',b,b and measure(Point(b[:2]),p).get('kind') if b and measure(Point(b[:2]),p) else None)
    if b:out[p]=b
pickle.dump(out,open('r16.pkl','wb'));print(len(out))
