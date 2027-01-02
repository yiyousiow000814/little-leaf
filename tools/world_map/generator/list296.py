# things of the yards that the new houses touch: racks, beds and ponds step aside, kerbs left in a house go
import shapely,math
from shapely.geometry import Point
from collections import Counter
_o={b['g'].wkb for b in __import__('pickle').load(open('/tmp/bt/w280.pkl','rb'))['blds']}
_N=[b['g'] for b in BL if b['g'].wkb not in _o and b['k'] not in('arcade','canopy','footbridge')];_T=shapely.STRtree(_N);_AH=[b['g'] for b in BL];_AT=shapely.STRtree(_AH);tc=Counter()
_NEED={'cloth':1.75,'greens':1.5,'sandpit':1.6,'flowerbed':1.2,'toro':.6,'tableset':1.1,'table':.9,'bikerack':1.,'swing':1.8,'rug':1.2,'rug_b':1.2,'rug_g':1.2,'blooms':.7}
_ob=S['w']+S['f']+[m for v in S['m'].values() for m in v];_oT=shapely.STRtree(_ob);out=[]
for p in PT:
    if p[0]=='dropk':
        if any(_N[int(j)].buffer(-.25).contains(Point(p[1],p[2])) for j in _T.query(Point(p[1],p[2]),'intersects')): tc['kerb gone']+=1;continue
    elif p[0] in _NEED:
        need=_NEED[p[0]];q=Point(p[1],p[2]);js=_T.query(q,'dwithin',distance=need)
        if len(js):
            x,y=p[1],p[2]
            for _ in range(3):
                h=min((_AH[int(j)] for j in _AT.query(Point(x,y),'dwithin',distance=need)),key=lambda g:g.distance(Point(x,y)),default=None)
                if h is None: break
                n=h.exterior.interpolate(h.exterior.project(Point(x,y)));ins=h.contains(Point(x,y));d=math.hypot(x-n.x,y-n.y) or .01;s=-1 if ins else 1;ux,uy=s*(x-n.x)/d,s*(y-n.y)/d;x,y=n.x+ux*(need+.02),n.y+uy*(need+.02)
            q=Point(x,y)
            if len(_AT.query(q,'dwithin',distance=need-.05)) or len(_oT.query(q,'dwithin',distance=.5)) or math.hypot(x-p[1],y-p[2])>3.2: tc['taken away']+=1;continue
            p=(p[0],x,y)+tuple(p[3:]);tc['moved']+=1
    out.append(p)
PT[:]=out;_d=[]
for i,a in enumerate(AR):
    if a['k'] not in('water','pond','pool') or a['g'].area>120: continue
    h=[_N[int(j)] for j in _T.query(a['g'],'intersects') if _N[int(j)].intersection(a['g']).area>.05]
    if not h: continue
    g=a['g'].difference(shapely.union_all(h).buffer(.7)).buffer(-.5).buffer(.5);g=max(getattr(g,'geoms',[g]),key=lambda z:z.area)
    if g.area<2.5: _d.append(i);tc['pond gone']+=1
    else: a['g']=g;tc['pond aside']+=1
for i in reversed(_d): del AR[i]
print('yard things',dict(tc))
