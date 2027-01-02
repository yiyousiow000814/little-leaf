# where the surface of one street changes in the open a band of setts lies across it. exec'd at the end of mend16.py (needs W RD C)
def _matlines():
    import numpy as np,shapely
    S=W['surf'];G=[];M=[]
    for m,v in S['m'].items(): G+=v;M+=[m]*len(v)
    T=STRtree(G);M=np.array(M);BT=STRtree(S['bo'] or [Point(-9e4,0)]);CR=[r for r in RD if r['c'] in('hw','main','street','rural','lane') and r['l'].length>14 and not r.get('tn')];CT=STRtree([r['l'] for r in CR]);add=[]
    RG=STRtree([Point(q['x'],q['y']).buffer(q['半径']+9) for q in _js.load(open('/tmp/h/roundabouts.json'))])
    for r in CR:
        c_=[tuple(q[:2]) for q in r['l'].coords]
        for e in(0,-1):                                  # the street goes on as another one: look eight metres further
            p,q=c_[e],c_[1 if e==0 else -2];h=math.dist(p,q) or 1;nb=[int(j) for j in CT.query(Point(p),predicate='dwithin',distance=.6) if CR[int(j)] is not r]
            if len(nb)==1 and min(math.dist(p,CR[nb[0]]['l'].coords[k][:2]) for k in(0,-1))<.8: x=(p[0]+(p[0]-q[0])/h*8,p[1]+(p[1]-q[1])/h*8);c_=[x]+c_ if e==0 else c_+[x]
        L=LineString(c_);n=int(L.length//1.5);P=shapely.line_interpolate_point(L,np.arange(n+1)*1.5);m=np.zeros(n+1,int);a,b=T.query(P,predicate='within');m[a]=M[b]
        for i in range(3,n-2):
            if m[i]!=m[i+1] and m[i]>0 and m[i+1]>0 and (m[i-3:i+1]==m[i]).all() and (m[i+1:i+4]==m[i+1]).all():
                p=P[i];q=P[i+1];t=math.atan2(q.y-p.y,q.x-p.x);c=Point((p.x+q.x)/2,(p.y+q.y)/2)
                for s in range(8):                       # the very place
                    z=L.interpolate((i+(s+.5)/8)*1.5)
                    if not any(M[int(j)]==m[i] for j in T.query(z,predicate='within')): c=L.interpolate((i+s/8)*1.5);break
                if len(BT.query(c,predicate='dwithin',distance=6)) or len(RG.query(c,predicate='within')): continue
                def turn(o):
                    s=o.project(c);u,v=o.interpolate(max(0,s-3)),o.interpolate(min(o.length,s+3));w=abs(math.sin(math.atan2(v.y-u.y,v.x-u.x)-t));return w>.35
                if any(CR[int(j)] is not r and turn(CR[int(j)]['l']) for j in CT.query(c,predicate='dwithin',distance=r['w']/2+5)): continue
                w=r['w']/2+2.5;l=LineString([(c.x-math.sin(t)*w,c.y+math.cos(t)*w),(c.x+math.sin(t)*w,c.y-math.cos(t)*w)]);R=unary_union([G[int(j)] for j in T.query(l.buffer(2),predicate='intersects')]).buffer(.05).buffer(-.17);l=l.intersection(R)
                l=max((u for u in getattr(l,'geoms',[l]) if u.geom_type=='LineString'),key=lambda u:-u.distance(c)+u.length/100,default=None)
                if l is not None and 2.5<l.length<r['w']+6 and all(l.distance(o)>8 for o in add): add.append(l);C['band of setts where the surface changes']+=1
    S['bo']=S['bo']+add;return add
_ml=_matlines()
