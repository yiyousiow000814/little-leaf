import math,collections,shapely,numpy as np
from shapely.geometry import *;from shapely.ops import unary_union,substring,nearest_points
from shapely import STRtree
exec(open('/tmp/h/sitefix.py').read().split('# ------------------------------------------------ 小叶镇')[0],globals())      # the small helpers: ar, pt, blob
# footpaths as people walk them: never through a house, never round and round a yard, a gate where they cross a railway, something to see where they end. exec'd in joints.py after square.py, before surf.py
from skimage.graph import MCP_Geometric as _MCP
from PIL import Image as _Im2, ImageDraw as _Id2
_pt=collections.Counter();_SW=('path','alley','trail','ped');_NH=('arcade','canopy','footbridge','gate','bridge','pylon')
def _tidypaths():
    H=[b['g'] for b in BL if b['k'] not in _NH];T=STRtree(H);W2=[a['g'] for a in AR if a['k']=='water' and a['g'].area>40];WT2=STRtree(W2);LL=[l['l'] for l in LN if l['k'] in('hedge','fence','lowwall','stonewall','whitewall','wall2','mudwall','adobewall')];LT=STRtree(LL);RLS=[r['l'] for r in W['rails']];RT2=STRtree(RLS)
    for r in RD:                                           # 1. through a house: round its corner instead
        if r['c'] not in _SW or r['l'].length<3 or r.get('tn'): continue
        for _ in range(3):
            l=r['l'];hit=[H[i] for i in T.query(l,predicate='intersects') if H[i].buffer(-.25).intersection(l).length>.5]
            if not hit: break
            h=hit[0];a,b=Point(l.coords[0]),Point(l.coords[-1]);z=h.buffer(.05)
            if z.contains(a) or z.contains(b):
                d=[u for u in getattr(l.difference(z),'geoms',[l.difference(z)]) if u.length>1.2]
                if not d: break
                r['l']=max(d,key=lambda u:u.length);_pt['ends at the door']+=1;continue
            g=h.convex_hull.buffer(r['w']/2+.7,join_style=2);x=l.intersection(g.exterior);P=sorted((l.project(q) for q in getattr(x,'geoms',[x]) if q.geom_type=='Point'))
            if len(P)<2: break
            s0,s1=P[0],P[-1];e=g.exterior;u,v=e.project(l.interpolate(s0)),e.project(l.interpolate(s1));A=substring(e,min(u,v),max(u,v));B=LineString(list(substring(e,max(u,v),e.length).coords)+list(substring(e,0,min(u,v)).coords)[1:]) if max(u,v)<e.length-.01 or min(u,v)>.01 else A
            c=min((A,B),key=lambda q:q.length+60*sum(k.intersection(q).length for k in(H[i] for i in T.query(q,predicate='intersects')) if k is not h)).coords;c=list(c)
            if Point(c[0]).distance(l.interpolate(s0))>Point(c[-1]).distance(l.interpolate(s0)): c=c[::-1]
            r['l']=LineString(list(substring(l,0,s0).coords)[:-1]+c+list(substring(l,s1,l.length).coords)[1:]) if s0>0 and s1<l.length else r['l'];_pt['round the house']+=1
    for r in RD:                                           # 2. wriggling round a yard: the short way
        l=r['l']
        if r['c'] not in('path','alley') or r.get('n') or r.get('tn') or not 14<l.length<190: continue
        a,b=l.coords[0],l.coords[-1];d=math.dist(a,b)
        if d<5 or l.length<1.55*d+5: continue
        x0,y0,x1,y1=l.buffer(14).bounds;S=.7;w,h=int((x1-x0)/S)+1,int((y1-y0)/S)+1;im=_Im2.new('F',(w,h),1.);q=_Id2.Draw(im);tr=lambda c:[((p[0]-x0)/S,(p[1]-y0)/S) for p in c];bx=box(x0,y0,x1,y1)
        for i in LT.query(bx,predicate='intersects'):
            for u in getattr(LL[i],'geoms',[LL[i]]): q.line(tr(u.coords),fill=12.,width=2)
        for i in WT2.query(bx,predicate='intersects'):
            for u in poly(W2[i].buffer(1)): q.polygon(tr(u.exterior.coords),fill=-1.)
        for i in T.query(bx,predicate='intersects'):
            for u in poly(H[i].buffer(r['w']/2+.45)): q.polygon(tr(u.exterior.coords),fill=-1.)
        for i in RT2.query(bx,predicate='intersects'): q.line(tr(RLS[i].coords),fill=-1.,width=9)
        C=np.asarray(im).copy();ij=lambda p:(min(h-1,max(0,int((p[1]-y0)/S))),min(w-1,max(0,int((p[0]-x0)/S))))
        for p in(a,b): i,j=ij(p);k=C[max(0,i-4):i+5,max(0,j-4):j+5];k[k<0]=3.
        try: m=_MCP(C);D,_t=m.find_costs([ij(a)],[ij(b)]);t=m.traceback(ij(b))
        except Exception: continue
        n=LineString([a]+[(x0+(j+.5)*S,y0+(i+.5)*S) for i,j in t][1:-1]+[b]).simplify(1.1)
        if n.length<.74*l.length:
            c=list(n.coords)
            for _ in range(2): c=[c[0]]+[z for p,o in zip(c,c[1:]) for z in((p[0]*.8+o[0]*.2,p[1]*.8+o[1]*.2),(p[0]*.2+o[0]*.8,p[1]*.2+o[1]*.8))]+[c[-1]]
            n=LineString(c);oth=[o for o in RD if o is not r and o['c'] in('path','alley','ped') and any(Point(o['l'].coords[e]).distance(l)<2.5 for e in(0,-1)) and not any(Point(o['l'].coords[e]).distance(Point(p))<2.5 for e in(0,-1) for p in(a,b))]
            r['l']=n;r['br']=[];_pt['shorter way']+=1
            for o in oth:                                   # paths that met the old line are led on to the new one
                e=min((0,-1),key=lambda e:Point(o['l'].coords[e]).distance(l));z=n.interpolate(n.project(Point(o['l'].coords[e]))).coords[0];c=list(o['l'].coords);o['l']=LineString([z]+c) if e==0 else LineString(c+[z])
    def go(p,q,w,pad=16,S=.7):                             # the shortest way on foot or by cart between two points, clear of houses and water
        x0,y0,x1,y1=LineString([p,q]).buffer(pad).bounds;nx,ny=int((x1-x0)/S)+1,int((y1-y0)/S)+1;im=_Im2.new('F',(nx,ny),1.);d=_Id2.Draw(im);tr=lambda c:[((a[0]-x0)/S,(a[1]-y0)/S) for a in c];bx=box(x0,y0,x1,y1)
        for i in LT.query(bx,predicate='intersects'):
            for u in getattr(LL[i],'geoms',[LL[i]]): d.line(tr(u.coords),fill=9.,width=2)
        for i in WT2.query(bx,predicate='intersects'):
            for u in poly(W2[i].buffer(1)): d.polygon(tr(u.exterior.coords),fill=-1.)
        for i in T.query(bx,predicate='intersects'):
            for u in poly(H[i].buffer(w/2+.6)): d.polygon(tr(u.exterior.coords),fill=-1.)
        for i in RT2.query(bx,predicate='intersects'): d.line(tr(RLS[i].coords),fill=-1.,width=9)
        C=np.asarray(im).copy();ij=lambda a:(min(ny-1,max(0,int((a[1]-y0)/S))),min(nx-1,max(0,int((a[0]-x0)/S))))
        for a in(p,q): i,j=ij(a);k=C[max(0,i-3):i+4,max(0,j-3):j+4];k[k<0]=4.
        try: m=_MCP(C);m.find_costs([ij(p)],[ij(q)]);t=m.traceback(ij(q))
        except Exception: return None
        n=LineString([p]+[(x0+(j+.5)*S,y0+(i+.5)*S) for i,j in t][1:-1]+[q]).simplify(1.6);c=list(n.coords)
        for _ in range(3): c=[c[0]]+[z for a,o in zip(c,c[1:]) for z in((a[0]*.75+o[0]*.25,a[1]*.75+o[1]*.25),(a[0]*.25+o[0]*.75,a[1]*.25+o[1]*.75))]+[c[-1]]
        return LineString(c)
    WA=[r for r in RD if r['c'] in('lane','street','rural','track','path') and not r.get('tn') and not r.get('hwy')]
    for r in WA:                                           # the farm lane goes through the yard and on as the field track, without circles round the barn
        if r['c'] not in('track','trail'): continue
        for e in(0,-1):
            l=r['l'];p=Point(l.coords[e])
            if l.length<30 or not len(T.query(p,predicate='dwithin',distance=16)): continue
            back=min(48,l.length*.7);s=back if e==0 else l.length-back;b=l.interpolate(s);end=substring(l,0,s) if e==0 else substring(l,s,l.length);tq=[(o['l'].distance(p),o) for o in WA if o is not r and o['c']!='path' and o['l'].distance(p)<62];on=[o for d,o in tq if d<2.6]
            wr=end.length>1.17*math.dist(end.coords[0],end.coords[-1])
            if on and not wr: continue
            if r['c']=='trail' and not(on and wr): continue
            if on: q=(p.x,p.y)
            elif tq: o=min(tq,key=lambda t:t[0]-(8 if t[1]['c']!='track' else 0))[1];z=min((Point(o['l'].coords[0]),Point(o['l'].coords[-1])),key=lambda z:z.distance(p));z=z if z.distance(p)<62 else o['l'].interpolate(o['l'].project(p));q=(z.x,z.y)
            elif wr: q=(p.x,p.y)
            else: continue
            n=go((b.x,b.y),q,r['w'])
            if n is None or n.length>105: _pt['yard way not found']+=1;continue
            k=substring(l,s,l.length) if e==0 else substring(l,0,s);r['l']=LineString(list(n.coords)[::-1]+list(k.coords)[1:]) if e==0 else LineString(list(k.coords)+list(n.coords)[1:]);r['br']=[x for x in r.get('br') or [] if x.distance(r['l'])<1];_pt['farm lane led on to the field track']+=1
    G=[Point(p[1],p[2]) for p in PT if p[0] in('xing','barrier','gates')];GT=STRtree(G) if G else None;new=[]
    for r in RD:                                           # 3. over a railway on the level: planks between the rails and small gates
        if r['c'] not in _SW+('track',) or r.get('tn'): continue
        for i in RT2.query(r['l'],predicate='crosses'):
            k=W['rails'][i];x=r['l'].intersection(k['l'])
            for p in getattr(x,'geoms',[x]):
                if p.geom_type!='Point' or any(b.distance(p)<4 for q in(k,r) for f in('br','tn','un') for b in(q.get(f) or [])) or any(b['g'].distance(p)<5 for b in BL if b['k']=='footbridge') or len(GT.query(p,predicate='dwithin',distance=9)) or any(p.distance(z)<9 for z in new): continue
                L=k['l'];s=L.project(p);u,v=L.interpolate(max(0,s-1)),L.interpolate(min(L.length,s+1));ra=math.atan2(v.y-u.y,v.x-u.x);PT.append(('xing',p.x,p.y,ra,max(.5,r['w']/6)));PT.append(('barrier',p.x,p.y,ra,max(.6,r['w']/6.4)));new.append(p);_pt['gates for walkers']+=1
    Y=[a['g'].buffer(-1.6) for a in AR if a['k'] in('yard','court','court_d') and a['g'].area>120]+[g.buffer(-.2) for g in H];YT=STRtree(Y)
    for l in list(LN):                                     # 4. a hedge does not run over a yard or through a house, a wall not across a street
        if l['k'] not in('hedge','whitewall','lowwall'): continue
        c=[Y[i] for i in YT.query(l['l'],predicate='intersects') if l['l'].intersection(Y[i]).length>2.5] if l['k']=='hedge' else []
        if not c: continue
        v=l['l'].difference(unary_union(c).buffer(1.2));v=[u for u in getattr(v,'geoms',[v]) if u.length>2];_pt['hedges cut at yards']+=1
        if v: l['l']=v[0];LN.extend({**l,'l':u} for u in v[1:])
        else: l['_x']=1
    CRS=[r['l'].buffer(r['w']/2+.3) for r in RD if r['c'] in('main','street','rural','lane') and not r.get('tn')];CT2=STRtree(CRS)
    for l in list(LN):
        if l['k'] not in('whitewall','lowwall','stonewall','fence') or l.get('_x'): continue
        q=[CRS[i] for i in CT2.query(l['l'],predicate='intersects') if CRS[i].buffer(-1.2).intersection(l['l']).length>1.2]
        if q:
            v=l['l'].difference(unary_union(q).buffer(.5));v=[u for u in getattr(v,'geoms',[v]) if u.length>1];_pt['walls open at the street']+=1
            if v: l['l']=v[0];LN.extend({**l,'l':u} for u in v[1:])
            else: l['_x']=1
    LN[:]=[l for l in LN if not l.get('_x')]
    A=[r for r in RD if r['c']!='ghost'];AT=STRtree([r['l'] for r in A]);PO=STRtree([Point(p['x'],p['y']) for p in W['pois']]);R=_r3.Random(5)
    for r in A:                                            # 5. a trail that ends in the open has a place at its end; two ways a few metres apart meet
        for e in(0,-1):
            if r['l'].length<20: continue
            p=Point(r['l'].coords[e]);nb=[i for i in AT.query(p,predicate='dwithin',distance=6.5) if A[i] is not r]
            if r['c'] in('alley','trail','path') and nb and all(A[i]['l'].distance(p)>1.2 for i in nb):
                i=min(nb,key=lambda i:A[i]['l'].distance(p));z=shapely.shortest_line(p,A[i]['l'])
                if not len(T.query(z,predicate='intersects')) and not len(LT.query(z,predicate='intersects')): c=list(r['l'].coords);r['l']=LineString([z.coords[-1]]+c) if e==0 else LineString(c+[z.coords[-1]]);_pt['last metres closed']+=1
                continue
            if r['c']=='trail' and not nb and not len(PO.query(p,predicate='dwithin',distance=45)) and not len(T.query(p,predicate='dwithin',distance=14)) and not len(WT2.query(p,predicate='dwithin',distance=4)):
                q=r['l'].interpolate(6 if e==0 else r['l'].length-6);a=math.atan2(p.y-q.y,p.x-q.x);ar('gravelc',blob(p.x+2.4*math.cos(a),p.y+2.4*math.sin(a),4.6,3.8,R.randrange(999),20,a,.12),a=0);k=R.choice((('bench','mapboard','rocks'),('tableset','stone','board'),('bench','telescope','stone'),('menhir','bench','flowerbed')))
                for i,s in enumerate((-.9,.9,0)): pt(k[i],p.x+2.4*math.cos(a)+3.3*math.cos(a+s),p.y+2.4*math.sin(a)+3.*math.sin(a+s),a+s+1.57,.9)
                _pt['places at the end of a trail']+=1
_tidypaths()
_at=STRtree([r['l'] for r in RD]);_rm=[r for r in RD if r['c'] in('track','path') and r['l'].length<16 and not r.get('br') and len(_at.query(r['l'],predicate='dwithin',distance=2.6))<2 and not any(a['g'].distance(r['l'])<1.5 for a in AR if a['k'] in('yard','court','plaza','parking','platform','pkwalk'))]
for r in _rm: RD.remove(r);_pt['bits of a path that touch nothing']+=1
print('pathtidy',dict(_pt))
