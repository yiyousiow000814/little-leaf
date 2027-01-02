# three336.py : shared tools for the plans of 海边小镇, 热带岛屿 and 红岩村 (list336 to list338)
import math,json
from collections import Counter
from shapely.geometry import Point,Polygon,LineString,box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely import affinity
IDS=json.load(open('/tmp/h/places336.json'))
LOOSE={'grate','greens','blooms','flowerbed','tuft','stone','pebbles','shrub','flowers','fern','reed','bush'}
r2=lambda P:[[round(float(a),2),round(float(b),2)] for a,b in P]
def ring(E): return r2(E[:-1] if list(E[0])==list(E[-1]) else E)
class Near:
    """everything a new tree or rack must keep clear of, inside one box"""
    def __init__(s,W,B):
        S=W['surf'];hit=lambda g:g.intersects(B)
        s.rg=[g for v in S['m'].values() for g in v if hit(g)];s.rd=STRtree(s.rg);s.bl=STRtree([b['g'] for b in W['blds']]);s.dv=STRtree([a['g'] for a in W['areas'] if (a['k'][:2]=='dv' or a['k'] in('parking','bay','water','brook','tact','pool','lbay','kbay')) and hit(a['g'])] or [Point(0,0)])
        s.dr=STRtree([Point(b['door'][:2]) for b in W['blds'] if b.get('door')]);s.rl=[r for r in W['roads'] if not r.get('gone') and r['c'] in('hw','main','street','lane','alley','rural','ramp') and hit(r['l'])];s.rt=STRtree([r['l'] for r in s.rl])
        s.ps=[p for p in W['pts'] if p[0] not in LOOSE and B.contains(Point(p[1],p[2]))];s.pt=STRtree([Point(p[1],p[2]) for p in s.ps]);s.ln=STRtree([l['l'] for l in W['lines'] if l['k'] not in('upipe','ug','hv','power','ferry') and hit(l['l'])]);s.new=[]
    def bad(s,g,r=0,door=1.7,house=2.0,line=.35,mine=2.2,pts=1.0):
        d=lambda t,m:len(t.query(g,'dwithin',distance=m))>0
        if d(s.rd,max(.3,r)) or d(s.bl,house) or d(s.dv,.3) or d(s.dr,door) or d(s.pt,r+pts) or d(s.ln,line+r): return True
        if any(s.rl[i]['l'].distance(g)<s.rl[i]['w']/2+.3 for i in s.rt.query(g,'dwithin',distance=8)): return True
        return any(q.distance(g)<mine for q in s.new)
    def place(s,g,far=3,step=.25,**k):
        for d in range(0,int(far/step)+1):
            for e in range(16 if d else 1):
                q=(math.cos(e*.3927)*d*step,math.sin(e*.3927)*d*step);z=affinity.translate(g,*q)
                if not s.bad(z,**k): s.new.append(z);return q
def mixc(c,v,w): h=lambda c:[int(c[i:i+2],16) for i in(1,3,5)];return '#%02x%02x%02x'%tuple(round(a*(1-w)+b*w) for a,b in zip(h(c),h(v)))
def tone(i,L):                                        # nearly alike, now and then a little darker or paler
    s=(i*7919)%101;c=L[s%len(L)];return mixc(c,'#5a4a3e',.16) if s<6 else mixc(c,'#f3ead8',.22) if s>96 else mixc(c,'#fff6e4' if s%2 else '#6a5444',.05)
def own(W,name,L,rule,cut=None):
    """one paving over the carriageway of the roads in L, under the paving of nobody else"""
    S=W['surf'];S.setdefault('own',[]);dn=unary_union([g.buffer(.01) for _,_,v in S['own'] for g in v] or [Polygon()]);z=unary_union([q['l'].buffer(q['w']/2+5,cap_style=2) for q in L]);core=unary_union([q['l'].buffer(q['w']/2+.35) for q in L])
    oth=unary_union([q['l'].buffer(q['w']/2+.3) for q in W['roads'] if not q.get('gone') and not any(q is x for x in L) and q['c'] in('lane','alley','street','main','rural','hw','ramp') and q['l'].distance(z)<1] or [Polygon()])
    ks=[k for k in S['m'] if sum(g.intersection(core).area for g in S['m'][k] if g.intersects(core))>.12*core.area];g=unary_union([h.buffer(.02) for k in ks for h in S['m'][k] if h.intersects(z)]).intersection(z.difference(oth).union(core)).difference(dn)
    if cut is not None: g=g.intersection(cut)
    P=[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>1.5];S['own'].append((name,rule,P));return round(sum(u.area for u in P)),unary_union(P)
