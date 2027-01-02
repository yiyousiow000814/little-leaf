# small mends on a finished world.pkl; running it twice changes nothing
import pickle,math,numpy as np
from shapely.geometry import LineString,Point
from shapely.ops import unary_union,substring
W=pickle.load(open('/tmp/h/world.pkl','rb'));A=W['areas']
Y=[a['g'] for a in A if a['k'] in('asphalt','yard','quay') and a['g'].area>20000];U=unary_union(Y).buffer(1);n=[0]*3
for a in A:                                      # a brook goes into a pipe at the edge of a paved port
    if a['k']=='water' and a.get('brook') and a['g'].intersects(U.buffer(-3)):
        d=a['g'].difference(U);d=max(getattr(d,'geoms',[d]),key=lambda g:g.area)
        c=a['g'].intersection(U.buffer(3)).difference(U)
        for g in getattr(c,'geoms',[c]):
            if g.area>4 and g.distance(d)<1: W['pts'].append(['drain',g.centroid.x,g.centroid.y,0.,1.])
        a['g']=d;n[0]+=1
for r in W['roads']:                             # the port road stops at the gate, the paving takes over
    l=r['l']
    if r['c'] in('hw','main') or l.length<40: continue
    for e in(0,-1):
        if any(y.buffer(-4).contains(Point(l.coords[e])) for y in Y) and not any(y.buffer(-4).contains(Point(l.coords[-1-e if e else -1])) for y in Y):
            x=l.intersection(l.difference(U).buffer(.01));x=max(getattr(x,'geoms',[x]),key=lambda u:u.length)
            if 20<x.length<l.length-6: r['l']=l=x;n[1]+=1
def soft(c,w):
    l=LineString(c);m=max(8,int(l.length/2));p=np.array([l.interpolate(i/m,normalized=True).coords[0] for i in range(m+1)]);q=p.copy()
    for i in range(1,m): h=min(w,i,m-i);q[i]=p[i-h:i+h+1].mean(0)
    return q
for r in W['rails']:                             # tracks bend, they do not break
    c=np.array(r['l'].coords)
    if r.get('_soft') or len(c)<5 or not any(r['l'].intersects(y) for y in Y) : continue
    r['l']=LineString(soft(c,9));r['_soft']=1;n[2]+=1
import json,os                                   # houses that would need a wall higher than 5 m are taken off that spot (nobody lives there, no name)
if os.path.exists('/tmp/h/toohigh.json'):
    H=json.load(open('/tmp/h/toohigh.json'));k0=len(W['blds'])
    def bad(b): return not b.get('n') and not b.get('who') and any(abs(b['parts'][0][0]-x)<1.5 and abs(b['parts'][0][1]-y)<1.5 for x,y in H)
    gone=[b for b in W['blds'] if bad(b)];W['blds']=[b for b in W['blds'] if not bad(b)]
    print('houses taken off steep spots',k0-len(W['blds']),'kept because named or lived in',len(H)-(k0-len(W['blds'])))
pickle.dump(W,open('/tmp/h/world.pkl','wb'));print('mended brooks, roads, tracks',n)
