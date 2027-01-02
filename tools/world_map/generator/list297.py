# walls of the yards beside changed houses drawn anew along the yard's own edge: one wall, none in the water, none loose
import shapely,math,json,pickle
from shapely.geometry import Point,Polygon,LineString,shape,box
from shapely.ops import unary_union,linemerge,nearest_points
from collections import Counter
WK_={'hedge','fence','lowwall','wall','stonewall','bamboo','picket','whitewall','adobewall','mudwall','wall2'};wc=Counter()
_pp=lambda g,a=0:[q for q in getattr(g,"geoms",[g]) if q.geom_type=="Polygon" and q.area>a]
def _cb(g,q,d):
    b=box(*q.buffer(d).bounds)
    try: return g.intersection(b).buffer(0)
    except Exception: return shapely.make_valid(g).buffer(0).intersection(b)
_lc=lambda T,L,q,d,b=0:[_cb(L[int(j)],q,d+2).buffer(b,join_style=2) for j in T.query(q,'dwithin',distance=d)]
_SV={'court_d','sandlot','snowlot','yard','asphalt','plaza','parking'};_YO=('park','quay','pkwalk','walk','parking','asphalt','field','pen','pond','water','pool')
_isy=lambda a:(a['k'] in('garden','court','jgarden','lawn') or a.get('yd')) and a['k'] not in _YO and a['k'] not in _SV and a['k'][:2]!='dv' and a['g'].geom_type=='Polygon'
_live=pickle.load(open('/tmp/bt/w262.pkl','rb'));_ow={l['l'].wkb for l in _live['lines'] if l['k'] in WK_};_ob=[b['g'] for b in _live['blds']];_nk={b['g'].wkb for b in BL}
_ch=[g for g in _ob if g.wkb not in _nk and g.area>30];_cT=shapely.STRtree(_ch);_oa={a['g'].wkb for a in _live['areas']}
_wat=[shape(f['geometry']).buffer(0) for f in json.load(open('/tmp/h/gamedata/水面.geojson'))['features'] if 'Polygon' in f['geometry']['type']]+[a['g'] for a in AR if a['k'] in('water','pond') and a['g'].area<200 and a['g'].area>.5];_wat=[shapely.make_valid(g) for g in _wat];_wT=shapely.STRtree(_wat)
_bg=[b['g'] for b in BL];_bT=shapely.STRtree(_bg);_sf=[u for v in S['m'].values() for u in v]+S['w']+S['f'];_sT=shapely.STRtree(_sf)
_dv=[a['g'] for a in AR if a['k'].startswith('dv') or a['k'] in('pkwalk','walk','parking','asphalt','cway') and a['g'].area>1];_dT=shapely.STRtree(_dv)
YK=[n for n,a in enumerate(AR) if _isy(a) and 12<a['g'].area<1500 and (a['g'].wkb not in _oa or len(_cT.query(a['g'],'dwithin',distance=.8)))]
def _open(u,r): 
    p=_pp(shapely.intersection(u.buffer(-r,join_style=2).buffer(r,join_style=2).buffer(0),shapely.make_valid(u),grid_size=.01),.5);return max(p,key=lambda t:t.area) if p else None
_yg=[];_ho={}
for n in YK:   # the yard: dry, without narrow arms, without tiny steps
    g=AR[n]['g'].buffer(0)
    if g.geom_type=='Polygon' and g.interiors:      # the hole under a pond is no edge of the yard: closed here, cut again at the end
        _ho[n]=[Polygon(q) for q in g.interiors if Polygon(q).area<140 and len(_wT.query(Polygon(q),'intersects'))];g=g if not _ho[n] else unary_union([g]+[q.buffer(.02) for q in _ho[n]]).buffer(0)
    w=[_wat[int(j)] for j in _wT.query(g,'dwithin',distance=.8) if _wat[int(j)].area>=200]
    if w: g=g.difference(unary_union([_cb(z,g,5).buffer(.8) for z in w]));wc['yard out of the water']+=1
    if g.geom_type!='Polygon': g=max(_pp(g) or [Polygon()],key=lambda t:t.area)
    o=_open(g,1.15) if g.area>3 else None
    if o is None or o.area<8: AR[n]['g']=Polygon([(0,0),(.01,0),(0,.01)]);wc['yard gone']+=1;_yg.append(None);continue
    if o.area<g.area-.6: wc['arm off']+=1
    w2=_open(o,2.1)      # a small box on a thin neck goes, a slit closes
    if w2 is not None and 0<o.area-w2.area<45 and w2.area>.6*o.area:
        for q in _pp(o.difference(w2.buffer(.05)),9):
            if q.buffer(-1.6).area>1: o=_open(o.difference(q.buffer(.3,join_style=2)),1.15) or o;wc['box off']+=1
    q=o.buffer(1.1,join_style=2).buffer(-1.1,join_style=2).difference(o)
    if q.area>.8:
        q=q.difference(unary_union(_lc(_bT,_bg,o,2,.02)+_lc(_sT,_sf,o,2,.05)+_lc(_dT,_dv,o,2,.05)));u=_pp(unary_union([o,q.buffer(.03)]).buffer(.14,join_style=2).buffer(-.14,join_style=2).difference(unary_union(_lc(_bT,_bg,o,2,0))),5);u=max(u,key=lambda t:t.area) if u else o
        if u.area>o.area+.5: o=Polygon(u.exterior) if u.interiors and Polygon(u.exterior).area<u.area+4 else u;wc['slit closed']+=1
    if o.area<60 and not len(_bT.query(o,'dwithin',distance=1.2)): AR[n]['g']=Polygon([(0,0),(.01,0),(0,.01)]);wc['yard of no house gone']+=1;_yg.append(None);continue
    s=o.simplify(.25);AR[n]['g']=s if s.is_valid and s.geom_type=='Polygon' else o;_yg.append(AR[n]['g'])
# a yard reaches its house: the gap left by the smaller house belongs to it
_alk=[n for n,a in enumerate(AR) if a['k'] not in('meadow','grass','forest','wood','urban','suburb') and a['g'].area<20000 and a['g'].area>.5];_alT=shapely.STRtree([AR[n]['g'] for n in _alk])
_kw=[l['l'] for l in LN if l['k'] in WK_ and l['l'].wkb in _ow];_kT=shapely.STRtree(_kw)
for i,(n,g) in enumerate(zip(YK,_yg)):
    if g is None: continue
    hs=[int(j) for j in _bT.query(g,'dwithin',distance=9) if _bg[int(j)].area>30]
    if not hs: continue
    hs.sort(key=lambda j:_bg[j].distance(g));h=_bg[hs[0]]
    c=unary_union([g,h]).buffer(4.6,join_style=2,mitre_limit=2).buffer(-4.6,join_style=2,mitre_limit=2);add=c.difference(unary_union([g,h]).buffer(.01))
    if add.area<2: continue
    ob=_lc(_bT,_bg,add,.5,.02)+_lc(_sT,_sf,add,.5,.05)+[_cb(AR[_alk[int(j)]]['g'],add,2).buffer(.05,join_style=2) for j in _alT.query(add,'dwithin',distance=.2) if _alk[int(j)]!=n]+[z.buffer(.3,cap_style=2) for z in (_kw[int(j)] for j in _kT.query(add,'intersects'))]+[_cb(_wat[int(j)],add,2).buffer(.8) for j in _wT.query(add,'dwithin',distance=.8)]
    add=add.difference(unary_union(ob));u=_open(unary_union([g,add.buffer(.06,join_style=2)]).difference(unary_union(_lc(_bT,_bg,g,9,0))),1.15)
    if u is None or u.geom_type!='Polygon' or u.area<g.area+1.5 or u.intersection(g).area<g.area*.93: continue
    s_=u.simplify(.12);u=s_ if s_.is_valid and s_.geom_type=='Polygon' else u;u=Polygon(u.exterior)if u.interiors and Polygon(u.exterior).area<u.area+1 else u
    AR[n]['g']=_yg[i]=u;wc['reaches its house']+=1
    _alT=_alT
Y=[(n,g) for n,g in zip(YK,_yg) if g is not None];YT=shapely.STRtree([g for _,g in Y])
ally=[a['g'] for a in AR if (_isy(a) or a['k'] in('field','pen')) and a['g'].area>8];aT=shapely.STRtree(ally)
# old walls away: the new ones round these yards, and older ones left in the middle of a yard
out=[];had={}
for l in LN:
    if l['k'] not in WK_: out.append(l);continue
    z=l['l'];js=[int(j) for j in YT.query(z,'dwithin',distance=1.4)];new=z.wkb not in _ow
    if new:
        for j in js:
            L=z.intersection(Y[j][1].buffer(1.4)).length
            if L>.3: had.setdefault(j,Counter())[l['k']]+=L
        near=len(_cT.query(z,'dwithin',distance=1.5))>0
        rest=z
        if js: rest=rest.difference(unary_union([Y[j][1].buffer(1.5,join_style=2) for j in js]))
        if near or js:   # what is left must stand at the edge of some other yard
            k=[ally[int(j)].exterior for j in aT.query(rest,'dwithin',distance=1.) if ally[int(j)].geom_type=='Polygon'] if rest.length else []
            rest=rest.intersection(unary_union([q.intersection(rest.buffer(4)).buffer(1.) for q in k])) if k else LineString()
        for q in getattr(rest,'geoms',[rest]):
            if q.geom_type=='LineString' and q.length>(2.2 if q.length<z.length-.2 else .2): out.append(dict(l,l=q))
        if rest.length<z.length-.2: wc['old wall cut']+=1
    else:
        inn=unary_union([Y[j][1].buffer(-1.3) for j in js]) if js else None
        if inn is not None and z.intersection(inn).length>1:
            for j in js: had.setdefault(j,Counter())[l['k']]+=z.intersection(Y[j][1]).length
            for q in getattr(z.difference(inn.buffer(1.)),'geoms',[z.difference(inn.buffer(1.))]):
                if q.geom_type=='LineString' and q.length>2.2: out.append(dict(l,l=q))
            wc['wall in the middle of a yard gone']+=1
        else:
            for j in js: had.setdefault(j,Counter())[l['k']]+=.01
            out.append(l)
K=[l['l'] for l in out if l['k'] in WK_];KT=shapely.STRtree(K);done={};nw=[]
def _cell(g):
    x0,y0,x1,y1=g.buffer(2).bounds;return [(x,y) for x in range(int(x0//15),int(x1//15)+1) for y in range(int(y0//15),int(y1//15)+1)]
for j,(n,g) in sorted(enumerate(Y),key=lambda q:-q[1][1].area):
    if sum(had.get(j,Counter()).values())<3: continue
    k=had[j].most_common(1)[0][0];I=g.buffer(-.3,join_style=2)
    if I.is_empty: continue
    if I.geom_type!='Polygon': I=max(_pp(I),key=lambda t:t.area)
    R=I.exterior;ob=_lc(_bT,_bg,g,1.4,.75)+_lc(_sT,_sf,g,.6,.25)+_lc(_dT,_dv,g,.6,.3)+_lc(_wT,_wat,g,.6,.6)
    nb=[K[int(i)] for i in KT.query(g,'dwithin',distance=1.4)]+list({id(z):z for c in _cell(g) for z in done.get(c,[]) if z.distance(g)<1.6}.values())
    M=R.difference(unary_union(ob+[z.buffer(1.5,cap_style=2) for z in nb]))
    M=linemerge(M) if M.geom_type=='MultiLineString' else M
    for z in getattr(M,'geoms',[M]):
        if z.geom_type!='LineString' or z.length<1.1: continue
        c=[p[:2] for p in z.coords];fr=0
        if not z.is_ring:
            for e in(0,-1):   # each end goes on to the house or the wall beside it
                q=Point(c[e]);m=c[1 if e==0 else -2];d=math.dist(c[e],m) or 1;u=((c[e][0]-m[0])/d,(c[e][1]-m[1])/d);ray=LineString([c[e],(c[e][0]+u[0]*2.2,c[e][1]+u[1]*2.2)]);t=None
                hit=[x for x in [_bg[int(i)].exterior.intersection(ray) for i in _bT.query(ray,'intersects')]+[w.intersection(ray) for w in nb if w.intersects(ray)] if not x.is_empty]
                if hit: t=min((nearest_points(x,q)[0] for x in hit),key=lambda p:p.distance(q))
                else:
                    o=[nearest_points(x,q)[0] for x in [_bg[int(i)].exterior for i in _bT.query(q,'dwithin',distance=1.3)]+[w for w in nb if w.distance(q)<1.75]]
                    if o: t=min(o,key=lambda p:p.distance(q))
                if t is None: fr+=1
                elif t.distance(q)>.02: c=[(t.x,t.y)]+c if e==0 else c+[(t.x,t.y)]
        z=LineString(c)
        if z.length<(2.4 if fr else 1.2): continue
        nw.append({'k':k,'l':z});wc['drawn']+=1
        for q in _cell(z): done.setdefault(q,[]).append(z)
LN[:]=out+nw
# ponds stay inside one yard
_wl=[l['l'] for l in LN if l['k'] in WK_];_WL=shapely.STRtree(_wl)
for a in AR:
    if a['k'] in('pond','water') and .5<a['g'].area<200:
        js=[_wl[int(j)] for j in _WL.query(a['g'],'dwithin',distance=.35)]
        if not js: continue
        p=_pp(shapely.make_valid(a['g']).difference(unary_union(js).buffer(.9)),.2);p=max(p,key=lambda q:q.area).buffer(-.5).buffer(.5) if p else None
        if p is not None and p.geom_type=='Polygon' and p.area>4: a['g']=p.simplify(.05);wc['pond inside']+=1
        else: a['g']=Polygon([(0,0),(.01,0),(0,.01)]);wc['pond gone']+=1
for n,hs_ in _ho.items():
    if hs_:
        u=AR[n]['g'].difference(unary_union(hs_))
        if u.geom_type=='Polygon' and u.area>8: AR[n]['g']=u;wc['pond hole kept']+=1
# the path of the leaning pillar reaches the steps
_e=LineString([(8231.6,6601.4),(8232.4,6604.6)]).buffer(1.15,cap_style=2);_j=min(range(len(S['f'])),key=lambda j:S['f'][j].distance(Point(8232.2,6599.8)));S['f'][_j]=unary_union([S['f'][_j],_e,Point(8231.6,6601.4).buffer(1.15)]).buffer(.4).buffer(-.8).buffer(.4)
for r in RD:
    if r['c']=='path' and r['l'].distance(Point(8231.6,6601.4))<.1: r['l']=LineString(list(r['l'].coords)+[(8232.4,6604.6)])
print('walls',dict(wc),len(YK))
