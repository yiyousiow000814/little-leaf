# two waters that touch become one: where a channel ends with its round head against a larger water, or stops a metre or two short of it, the corners are filled, so that the banks swing out on both sides of the mouth.
import pickle,math,collections,json,shapely
from shapely.geometry import Point,Polygon,box
from shapely.ops import unary_union
from shapely.strtree import STRtree
W=pickle.load(open('/tmp/h/world.pkl','rb'));C=pickle.load(open('/tmp/h/coast9.pkl','rb'));AR=W['areas'];NT=collections.Counter();LAND=C['LAND'];shapely.prepare(LAND)
poly=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and not u.is_empty]
KW=('water','canalw','moat','pond','lake');V=[(u,'a') for a in AR if a['k'] in KW and not a.get('pool') for u in poly(a['g']) if u.area>6]+[(u,'r') for g in C['RIVS'] for u in poly(g)];G=[u for u,_ in V];T=STRtree(G)
wid=lambda g:min(14,max(1.6,2*g.area/g.length)) if g.area<9000 or g.length**2/g.area>90 else 99
RT=STRtree([r['l'] for r in W['roads'] if r['c']!='ghost' and not r.get('tn')]);RW=[r for r in W['roads'] if r['c']!='ghost' and not r.get('tn')];BD=STRtree([b['g'] for b in W['blds']]);spots=[];new=[]
DR=[a['g'] for a in AR if a['k'] in('dam','damgrass','quay','weir','jdeck','site','plaza','court','walk')];DT=STRtree(DR)
DL=[l['l'] for l in W['lines'] if l['k'] in('damcrest','weir','stonewall','lock')];DLT=STRtree(DL) if DL else None
def ok(u):
    if any(RW[i]['l'].distance(u)<RW[i]['w']/2 and not any(b.distance(u)<1 for b in RW[i].get('br') or []) for i in RT.query(u,predicate='dwithin',distance=9)): return False
    return not len(BD.query(u.buffer(.6),predicate='intersects')) and not any(DR[i].intersection(u).area>.3 for i in DT.query(u,predicate='intersects')) and not(DLT and len(DLT.query(u,predicate='dwithin',distance=2)))
def fill(A,B,c,w,name):
    r=max(1.6,min(6.5,w*.62));D=c.buffer(3*r+w);U=unary_union([A.intersection(D),B.intersection(D)]);F=U.buffer(r,quad_segs=10).buffer(-r,quad_segs=10).difference(U).intersection(c.buffer(2.2*r+w*.6));n=0
    for u in poly(F):
        if u.area<.35 or u.area>9*r*r or not ok(u): continue
        if u.distance(A)>.1 or u.distance(B)>.1: continue
        new.append(u.buffer(.35,join_style=2) if u.area>2 else u.buffer(.25));n+=1
    if n: NT[name]+=1;spots.append((round(c.x),round(c.y),name,round(w,1)))
done=set()
for i,A in enumerate(G):
    wa=wid(A)
    if wa>=99: continue
    for j in T.query(A,predicate='dwithin',distance=4.5):
        if j==i or (min(i,j),max(i,j)) in done: continue
        done.add((min(i,j),max(i,j)));B=G[j];w=min(wa,wid(B));X=A.buffer(2.3).intersection(B.buffer(2.3))
        if A.contains(B) or B.contains(A): continue
        for x in poly(X):
            if x.length>14*w+40: continue                  # two that run side by side
            n=A.intersection(B).intersection(x.buffer(1));c=(n if not n.is_empty else x).representative_point();fill(A,B,c,w,'joined' if n.is_empty else 'mouth rounded')
    # the sea
    if A.area>12 and V[i][1]!='r' and not LAND.contains(A.buffer(4.5)):   # the big rivers fade into the sea by themselves
        S=A.buffer(4.5).difference(LAND)
        for x in poly(S):
            if x.area<1 or x.length>14*wa+60: continue
            c=x.representative_point();sea=c.buffer(6*wa+30).difference(LAND)
            if sea.area<200: continue
            fill(A,sea,c,wa,'to the sea')
for g in new: AR.append(dict(k='water',brook=1,g=g,join=1))
_bu=unary_union([a['g'].buffer(.3) for a in AR if a['k'].startswith('brine')])
for a in AR:
    if a['k']=='water' and a['g'].area<900 and a['g'].intersects(_bu):
        q=poly(a['g'].difference(_bu))
        if q: a['g']=max(q,key=lambda u:u.area);NT['water cut at a salt pond']+=1
# a channel between the sea and a salt pond ends at both edges, not inside the other water
from shapely.ops import substring
_br=[a['g'] for a in AR if a['k'].startswith('brine')];_bt=STRtree(_br)
for l in W['lines']:
    if l['k'] not in('canal','ditch','drain','brook'): continue
    z=[_br[i] for i in _bt.query(l['l'],predicate='intersects')]
    if not z: continue
    d=l['l'].intersection(LAND).difference(unary_union(z));d=max(getattr(d,'geoms',[d]),key=lambda u:u.length)
    if d.geom_type=='LineString' and 8<d.length<l['l'].length-1:
        print('channel ends at the edges',[round(v) for v in d.coords[0]],round(l['l'].length),round(d.length));l['l']=d;NT['ends at the edge']+=1
json.dump(spots,open('/tmp/h/waterjoin.json','w'));pickle.dump(W,open('/tmp/h/world.pkl','wb'));print('waterjoin',dict(NT),'pieces',len(new),round(sum(g.area for g in new)))

exec(open('/tmp/h/mend13.py').read())
exec(open('/tmp/h/waterclean.py').read())
exec(open('/tmp/h/mend14.py').read())
