# where a motorway ramp meets an old road: the asphalt of the ramp opens like a fan up to the edge of the road, its kerbs follow the corners, and the road itself keeps one ground all the way through.
# Works on world.pkl after ringpave.py; each ramp gets r['f'] (the fan), r['fk'] (its kerb lines), r['fs'] (the give-way line). Drawn by site/highway.js.
import pickle,math,collections
from shapely.geometry import Point,Polygon,LineString
from shapely.ops import unary_union,linemerge,substring
from shapely.strtree import STRtree
P_='/tmp/h/world.pkl';W=pickle.load(open(P_,'rb'));S=W['surf']['m'];RP=W['hwy']['ramps'];NT=collections.Counter()
poly=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and not u.is_empty];line=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='LineString' and u.length>.05]
RD=[r for r in W['roads'] if r['c'] in('hw','main','street','rural','lane') and not r.get('hwy')];RT=STRtree([r['l'] for r in RD])
al=[(k,g) for k,v in S.items() for g in v];AT=STRtree([g for _,g in al]);move=[]
for r in RP:
    for f in('f','fk','fs','cut'): r.pop(f,None)
    if r.get('jn')==1:                                    # merges: the ramp is drawn up to the edge of the old road, the lane beside it is already part of the road
        r['cut']=r['cutm'];NT['merging']+=1;z=r['mg'].buffer(1.2);MK=W['surf']['mk'];o=[]
        for ty,l in MK:
            if ty!='e' or not l.intersects(z): o.append((ty,l));continue
            o+=[(ty,u) for u in line(l.difference(z)) if u.length>2]
        MK[:]=o;continue
    if r.get('jn')==2: NT['runs into the new road']+=1;continue
    if r.get('n2') or r.get('over'): continue
    c=list(r['l'].coords);E=Point(c[-1]);H=r['h'][-1] if 'h' in r else 3.
    rs=[RD[i] for i in RT.query(E,predicate='dwithin',distance=26)];
    if not rs: NT['no road at the end']+=1;print('no road',r['n'],[round(v) for v in c[-1][:2]]);continue
    near=min(rs,key=lambda q:q['l'].distance(E)-q['w']/2);D=E.buffer(30)
    U=unary_union([al[i][1] for i in AT.query(D,predicate='intersects')]).buffer(.05).intersection(D)
    band=unary_union([q['l'].buffer(q['w']/2+.05,cap_style=2) for q in rs if q['l'].distance(E)<q['w']/2+16]).buffer(2).buffer(-2)
    t=math.atan2(c[-1][1]-c[-4][1],c[-1][0]-c[-4][0]);body=[]
    for i in range(max(0,len(c)-14),len(c)): body.append(c[i][:2])
    bl=LineString(body+[(c[-1][0]+math.cos(t)*14,c[-1][1]+math.sin(t)*14)]);strip=bl.buffer(H,cap_style=2)
    fan=unary_union([U.difference(band),strip.difference(band)]).buffer(.04).intersection(bl.buffer(17,cap_style=2))
    # only the part that hangs on the ramp and lies on its side of the road
    side=[u for u in poly(fan) if u.intersects(LineString(body[-6:]))]
    if not side: NT['no fan']+=1;print('no fan',r['n'],[round(v) for v in c[-1][:2]],round(near['l'].distance(E),1),near['w']);continue
    F=max(side,key=lambda u:u.area);back=LineString(body).length;far=Point(body[0]).buffer(max(0,back-20)) if back>20 else Polygon();F=F.difference(far);F=max(poly(F.buffer(-.3).buffer(.3)) or [F],key=lambda u:u.area)
    edge=F.exterior;give=edge.intersection(band.buffer(.45));g=linemerge(give) if hasattr(give,'geoms') else give;g=max(line(g),key=lambda l:l.length,default=None)
    if g is None: NT['no edge']+=1;print('no edge',r['n'],[round(v) for v in c[-1][:2]]);continue
    kb=edge.difference(band.buffer(.45)).difference(LineString(body).buffer(H-.2,cap_style=2));kb=line(linemerge(kb) if hasattr(kb,'geoms') else kb)
    r['f']=F;r['fk']=[l for l in kb if l.length>.6];r['fs']=g;NT['fans']+=1;_l=r['l'];_q=[_l.project(Point(z)) for x in line(_l.intersection(band)) for z in x.coords];r['cut']=max(4,(min(_q) if _q else _l.length)-7)
    m=near and next((al[i][0] for i in sorted(AT.query(near['l'].interpolate(near['l'].project(E)).buffer(40),predicate='intersects'),key=lambda i:al[i][1].distance(E)) if al[i][0]!=5 and al[i][1].intersection(band).area>8),None)
    for i in AT.query(D,predicate='intersects'):
        k,q=al[i]
        if m is None or k==m or q.area>1150 or q.intersection(band).area<.5 or q.centroid.distance(E)>24: continue
        if near['c']=='hw' : continue
        move.append((k,m,q))
for k,m,q in move:
    L=S[k]
    for i,u in enumerate(L):
        if u is q: L.pop(i);S[m].append(q);NT['patches with the ground of the road']+=1;break
pickle.dump(W,open(P_,'wb'));print('ramp joins',dict(NT))
