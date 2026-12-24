# coast lines that run dead straight for a long way or turn in a sharp wedge get a natural shape; built shores stay as they are. coast9_b5.pkl -> coast9.pkl
import pickle,math,random,os,shutil,shapely,shapely.affinity,sys
from shapely.geometry import *
from shapely.ops import unary_union
from shapely.strtree import STRtree
if not os.path.exists('/tmp/h/coast9_b5.pkl'): shutil.copy('/tmp/h/coast9.pkl','/tmp/h/coast9_b5.pkl')
C=pickle.load(open('/tmp/h/coast9_b5.pkl','rb'));W=pickle.load(open('/tmp/h/world_pre.pkl','rb'))
G=[a['g'] for a in W['areas'] if a['k'] not in('shoal','reef','sandbar','seagrass','longgrass','green','swath','urban')]+[b['g'] for b in W['blds']]+[r['l'].buffer(r['w']/2+3) for r in W['roads'] if r['c']!='ghost']+[r['l'].buffer(5) for r in W['rails']]+[g for g in C['RIVS']]+[(x['g'] if isinstance(x,dict) else x) for x in C['SEAM']];T=STRtree(G);R=random.Random(99);n=0;where=[]
def frac(a,b,amp):
    p=[a,b]
    while max(math.dist(u,v) for u,v in zip(p,p[1:]))>9:
        o=[p[0]]
        for u,v in zip(p,p[1:]):
            d=math.dist(u,v);k=R.gauss(0,amp*min(1,d/90)*.55);k=max(-d*.16,min(d*.16,k));o+=[((u[0]+v[0])/2-(v[1]-u[1])/d*k,(u[1]+v[1])/2+(v[0]-u[0])/d*k),v]
        p=o
    return p
def ring(c):
    global n
    c=list(c)[:-1];m=len(c);o=[]
    for i in range(m):
        a,b=c[i],c[(i+1)%m];d=math.dist(a,b);o.append(a)
        if d<38 or len(T.query(LineString([a,b]),predicate='dwithin',distance=13)): continue
        o+=frac(a,b,min(9,d*.08))[1:-1];n+=1;where.append((round((a[0]+b[0])/2),round((a[1]+b[1])/2),round(d)))
    # sharp wedges are worn round by the sea
    for _ in range(3):
        q=[];m=len(o)
        for i in range(m):
            a,b,d=o[i-1],o[i],o[(i+1)%m];t=abs(math.remainder(math.atan2(d[1]-b[1],d[0]-b[0])-math.atan2(b[1]-a[1],b[0]-a[0]),2*math.pi))
            if t>.95 and not len(T.query(Point(b),predicate='dwithin',distance=16)):
                f=lambda u:(b[0]+(u[0]-b[0])*min(.45,9/max(.1,math.dist(u,b))),b[1]+(u[1]-b[1])*min(.45,9/max(.1,math.dist(u,b))));q+=[f(a),f(d)]
            else: q.append(b)
        o=q
    return o
def worn(p):                                             # no needle of land and no crack of water that the sea would not have worn away
    near=lambda g:len(T.query(g,predicate='dwithin',distance=14));q=p
    op=p.buffer(-12).buffer(12);cut=[u for u in getattr(p.difference(op),'geoms',[p.difference(op)]) if u.geom_type=='Polygon' and u.area>25 and not near(u)]
    cl=p.buffer(12).buffer(-12);add=[u for u in getattr(cl.difference(p),'geoms',[cl.difference(p)]) if u.geom_type=='Polygon' and u.area>25 and not near(u)]
    if cut: q=q.difference(unary_union(cut).buffer(.05))
    if add: q=q.union(unary_union(add).buffer(.05))
    q=max(getattr(q,'geoms',[q]),key=lambda u:u.area);global nw;nw+=len(cut)+len(add);return Polygon(q.exterior,[h for h in q.interiors if Polygon(h).area>400])
nw=0
P=[]
for p in C['LAND'].geoms:
    e=Polygon(ring(p.exterior.coords),[h.coords for h in p.interiors])
    if not e.is_valid: e=e.buffer(0);e=max(getattr(e,'geoms',[e]),key=lambda u:u.area)
    e=e if e.area>.9*p.area else p;v=worn(e) if e.area>9000 else e;P.append(v if v.area>.9*p.area else e)
L=unary_union(P);C['LAND']=L if L.geom_type=='MultiPolygon' else MultiPolygon([L]);print('needles and cracks',nw);print('straight shores made natural',n,'islands',len(P),len(C['LAND'].geoms),round(sum(p.area for p in P)/1e6,2),'km2',sorted(where,key=lambda t:-t[2])[:12])
exec(open('/tmp/h/headland.py').read());L,_hl=headland(C['LAND'],W,C['RIVS']);C['LAND']=L if L.geom_type=='MultiPolygon' else MultiPolygon([L]);print('headlands under streets, houses and gardens',len(_hl),_hl)
exec(open('/tmp/h/riverbank.py').read())
if GROW: _dl=GROW[0];GROW[0]=riverbank(GROW[0],C['RIVS'],W)
C['LAND']=MultiPolygon([Polygon(p.exterior,[h for h in p.interiors if Polygon(h).area>1500]) for p in C['LAND'].geoms])        # no scrap of sea in the middle of the land
def _headl():                                             # 鹤影园 stands on a rounded headland, not on a square block set into the sea
    L=C['LAND'];cx,cy=25194,11648;R9=random.Random(106);f=[(R9.uniform(-.05,.05),R9.uniform(0,6.28)) for _ in range(5)];o=[]
    for i in range(90): t=i*2*math.pi/90;k=1+sum(q*math.sin((j+2)*t+p)/(1+j*.35) for j,(q,p) in enumerate(f));o.append((cx+70*k*math.cos(t),cy+57*k*math.sin(t)))
    b=Polygon(o);hb=box(25090,11540,cx,11745);foot=Polygon([(cx-1,11699),(25216,11704),(25236,11712),(25252,11706),(25252,11680),(cx-1,11680)])
    L=L.difference(hb).union(b).union(foot).buffer(6).buffer(-12).buffer(6).union(L.difference(box(25060,11520,25280,11760)));return L if L.geom_type=='MultiPolygon' else MultiPolygon([L])
_z0=C['LAND'].intersection(box(25060,11520,25280,11760));_n9=_headl().intersection(box(25060,11520,25280,11760));C['LAND']=unary_union([C['LAND'].difference(box(25060,11520,25280,11760)),_n9.buffer(.02)]);C['LAND']=C['LAND'] if C['LAND'].geom_type=='MultiPolygon' else MultiPolygon([C['LAND']]);print('headland of 鹤影园',round(_z0.area),round(_n9.area))
# the oyster lagoon of 东望港 breathes with the tide through a short winding inlet
_in=LineString([(16366,5566),(16378,5576),(16385,5589),(16397,5597),(16408,5614)]).buffer(1).buffer(4.2);C['LAND']=C['LAND'].difference(_in);C['LAND']=C['LAND'] if C['LAND'].geom_type=='MultiPolygon' else MultiPolygon([C['LAND']]);print('tidal inlet, holes left',sum(len(g.interiors) for g in C['LAND'].geoms))
def _smooth9(L):                                          # small spikes and cracks close to houses and roads, where the coarse pass keeps away: 5 m rule instead of 12
    q=[];n=[0,0];ob=[];wt=unary_union([g.buffer(16) for g in C['RIVS']]+[l['l'].buffer(14) for l in W['lines'] if l['k'] in('brook','drain','canal','ditch')]+[r['l'].buffer(r['w']/2+2) for r in W['roads']]+[b['g'].buffer(2) for b in W['blds']]+[a['g'].buffer(2) for a in W['areas'] if a['k'] in('pier','quay','mole','bund','deck')]);import shapely as _s;_s.prepare(wt)
    for p in L.geoms:
        if p.area<2500: q.append(p);continue
        A=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon']
        cut=[u for u in A(p.difference(p.buffer(-5).buffer(5.05))) if u.area>14 and not wt.intersects(u)];add=[u for u in A(p.buffer(5).buffer(-5.05).difference(p)) if u.area>14 and not wt.intersects(u)];o=p
        if cut: o=o.difference(unary_union(cut).buffer(.06))
        if add: o=o.union(unary_union(add).buffer(.06))
        o=o.buffer(0);o=max(getattr(o,'geoms',[o]),key=lambda u:u.area);n[0]+=len(cut);n[1]+=len(add);q.append(Polygon(o.exterior,[h for h in o.interiors if Polygon(h).area>1500]))
    print('small spikes and cracks of the shore',n);return MultiPolygon(q)
C['LAND']=_smooth9(C['LAND']);_g=[g for g in C['LAND'].geoms if g.distance(Point(16460,5720))<30 and g.area<6000]
for g in _g:                                              # the shoal of 东望港 is no heart: a low bank drawn out by the current
    c=g.centroid;R9=random.Random(278);o=[]
    for i in range(40): t=i*math.pi/20;o.append((c.x+math.cos(t)*36*(1+.08*math.sin(2*t+1)+.05*math.sin(3*t)),c.y+math.sin(t)*17*(1+.1*math.sin(2*t+.4)+.06*math.cos(3*t))))
    C['LAND']=MultiPolygon([u for u in C['LAND'].geoms if u is not g]+[shapely.affinity.rotate(Polygon(o),-24,origin=(c.x,c.y))])
_u=unary_union([g.buffer(0) for g in C['LAND'].geoms]);C['LAND']=_u if _u.geom_type=='MultiPolygon' else MultiPolygon([_u]);print('heart bank',len(_g),C['LAND'].is_valid)
_ec9=unary_union([g.exterior for g in C['LAND'].geoms]);_nb9=0;import shapely as _s9;_s9.prepare(_ec9)
def _bank9(g):                                            # no notch and no step in the bank of a big river: hard corners are drawn out into bends
    global _nb9;q=[]
    def rg(c):
        global _nb9;o=list(LineString(c).simplify(.35).coords)[:-1]
        for _ in range(4):
            n=[];m=len(o)
            for i in range(m):
                a,b,d=o[i-1],o[i],o[(i+1)%m];u,v=math.dist(a,b),math.dist(b,d);t=abs(math.remainder(math.atan2(d[1]-b[1],d[0]-b[0])-math.atan2(b[1]-a[1],b[0]-a[0]),2*math.pi)) if u>.01 and v>.01 else 0
                if t<.5 or _ec9.distance(Point(b))<12: n.append(b);continue
                if u<3.5 and v<3.5 and t>.6: _nb9+=1;continue      # the tip of a small step goes altogether
                k=lambda w,l:(b[0]+(w[0]-b[0])*min(.42,8/l),b[1]+(w[1]-b[1])*min(.42,8/l));n+=[k(a,u),k(d,v)];_nb9+=1
            o=n
            i=0                                          # a sideways step between two stretches that run the same way: the bank passes over it
            while i<len(o) and len(o)>8:
                m=len(o);a,b,d,e=o[i-1],o[i],o[(i+1)%m],o[(i+2)%m]
                if .3<math.dist(b,d)<4.5 and math.dist(a,b)>5 and math.dist(d,e)>5 and _ec9.distance(Point(b))>=2:
                    w1,w2,w3=(math.atan2(q[1]-p[1],q[0]-p[0]) for p,q in((a,b),(b,d),(d,e)))
                    if abs(math.remainder(w1-w3,2*math.pi))<.3 and abs(math.remainder(w2-w1,2*math.pi))>.6:
                        z=(i+1)%m;o[i]=((b[0]+d[0])/2,(b[1]+d[1])/2);o.pop(z);_nb9+=1;continue
                i+=1
        return o
    for u in getattr(g,'geoms',[g]):
        if u.geom_type!='Polygon': continue
        p=Polygon(rg(u.exterior.coords),[rg(h.coords) for h in u.interiors if Polygon(h).area>30]).buffer(0);q.append(p if p.area>.97*u.area else u)
    return unary_union(q)
C['RIVS']=[_bank9(g) for g in C['RIVS']];print('corners of river banks drawn out',_nb9)
C['RIVS']=[g.difference(GROW[0]) if GROW and g.intersects(GROW[0]) else g for g in C['RIVS']];pickle.dump(GROW[0] if GROW else None,open('/tmp/h/grown.pkl','wb'));pickle.dump(ROOM,open('/tmp/h/room.pkl','wb'));pickle.dump(C,open('/tmp/h/coast9.pkl','wb'));pickle.dump(C['LAND'],open('/tmp/h/coastN.pkl','wb'))
