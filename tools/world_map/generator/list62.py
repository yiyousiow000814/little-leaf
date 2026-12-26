# streets with bays at the kerb: the centre line moves over so that both lanes keep their width; one way streets lose it and get arrows and signs; loading bays
from shapely.ops import substring
_R62=[r for r in RD if r['c'] in('main','street','lane') and not r.get('tn') and r['l'].length>24 and r['w']>=5.9];_L62=[LineString([z[:2] for z in r['l'].coords]) for r in _R62];_T62=_T48(_L62);_B62=collections.defaultdict(list);_Q62=collections.Counter()
for p in PT:
    if p[0] in('kbay','lbay'):
        i=int(_T62.nearest(Point(p[1:3])));l=_L62[i];s=l.project(Point(p[1:3]));a,b=l.interpolate(max(0,s-1)),l.interpolate(min(l.length,s+1));_B62[i].append((s,1 if (b.x-a.x)*(p[2]-a.y)-(b.y-a.y)*(p[1]-a.x)>0 else -1))
OW62=[]
for i,v in _B62.items():
    r=_R62[i];l=_L62[i];pl=_plan61(l);r['kb']=1
    if pl['m']!='one': continue
    v.sort();run=[]
    for s,sd in v:
        if run and run[-1][2]==sd and s-run[-1][1]<36: run[-1][1]=s
        else: run.append([s,s,sd])
    G=[(a-3.6,b+3.6,sd) for a,b,sd in run]
    def off(s):
        o=0
        for a,b,sd in G:
            u=min(1,max(0,(s-a+11)/11),max(0,1)) if s<a else 1 if s<=b else max(0,1-(s-b)/11)
            o+=-sd*1.3*u*u*(3-2*u)
        return o
    Z=unary_union([substring(l,max(0,a-11),min(l.length,b+11)).buffer(1.1,cap_style=2) for a,b,_ in G]);n=0
    for k,(kd,g) in enumerate(S['mk']):
        if kd not in('m','r','h') or not g.intersects(Z): continue
        q=[]
        for c,e in zip(g.coords,g.coords[1:]):
            m=max(1,int(math.dist(c[:2],e[:2])/1.2));q+=[(c[0]+(e[0]-c[0])*u/m,c[1]+(e[1]-c[1])*u/m) for u in range(m)]
        q.append(g.coords[-1][:2]);w=[]
        for c in q:
            P=Point(c);s=l.project(P);f=off(s) if l.distance(P)<1.1 else 0
            if f: a,b=l.interpolate(max(0,s-1)),l.interpolate(min(l.length,s+1));h=math.dist((a.x,a.y),(b.x,b.y));u=abs(f)/1.3;z=l.interpolate(s);c=(c[0]*(1-u)+z.x*u-(b.y-a.y)/h*f,c[1]*(1-u)+z.y*u+(b.x-a.x)/h*f)
            w.append((round(c[0],2),round(c[1],2)))
        S['mk'][k]=(kd,LineString(w));n+=1
    r['ks']=[[round(a,1),round(b,1),sd] for a,b,sd in G];_Q62['streets with the line moved']+=n>0;_Q62['lines moved']+=n
    if not n: print('no centre line found',r.get('n'),r['w'],[round(x) for x in l.interpolate(.5,normalized=True).coords[0]])
for i,l in enumerate(_L62):                   # one way
    r=_R62[i];pl=_plan61(l)
    if not pl or not pl['d']: continue
    if i not in _B62: print('one way without bays',r.get('n'));continue
    d=pl['d'];g=l if d>0 else LineString(l.coords[::-1]);A=g.buffer(1.2,cap_style=2);r['ow']=d
    S['mk'][:]=[(k,q) for k,u in S['mk'] for q in(_ls48(u.difference(A)) if k in('m','r','h') and u.intersects(A) else [u]) if q.length>.8]
    E=Point(g.coords[0]);w=r['w'];off_=1.3 if pl['m']=='ow1' else 0      # the lane lies right of the bays, which are on the left
    PT[:]=[p for p in PT if not(p[0] in('yield','giveway','stopline') and math.dist(p[1:3],(E.x,E.y))<16 and g.distance(Point(p[1:3]))<w/2 and abs(math.cos(p[3]+math.pi/2)*(g.interpolate(6).x-E.x)+math.sin(p[3]+math.pi/2)*(g.interpolate(6).y-E.y))>3)]
    J=sorted({0.,g.length}|{round(g.project(Point(q.coords[k])),1) for q in [_L62[int(j)] for j in _T62.query(g,predicate='dwithin',distance=2) if int(j)!=i] for k in(0,-1) if g.distance(Point(q.coords[k]))<2.5});J=[s for k,s in enumerate(J) if not k or s-J[k-1]>20]
    zb=_T48([Point(p[1:3]) for p in PT if p[0][:3]=='zeb' and p[0][3:].isdigit()])
    def at(s,v): 
        a,b=g.interpolate(max(0,s-1)),g.interpolate(min(g.length,s+1));h=math.dist((a.x,a.y),(b.x,b.y)) or 1;t=((b.x-a.x)/h,(b.y-a.y)/h);c=g.interpolate(s);return c.x-t[1]*v,c.y+t[0]*v,math.atan2(t[1],t[0])
    for a,b in zip(J,J[1:]):                  # an arrow after every junction and each 70 m
        s=a+w/2+13
        while s<b-12:
            for s_ in(s,s+7,s-5):
                x,y,t=at(s_,off_)
                if not len(zb.query(Point(x,y),predicate='dwithin',distance=6)): PT.append(('arrow',round(x,2),round(y,2),round(t,3),1));_Q62['arrows']+=1;break
            s+=70
    ring=math.dist(g.coords[0],g.coords[-1])<12;rj=[z for z in J[1:-1]]
    for s,kd,sg in ([(z+w/2+9.5,'oneway',1) for z in (rj if ring else J[:-1]) if z+w/2+9.5<g.length-4]+([] if ring else [(g.length-9.5,'noentry',-1)])):      # a ring has no end: a sign after every junction
        for v in((-1,1) if kd=='noentry' else (-1,)):
            x,y,t=at(s,v*(w/2+.55));PT.append((kd,round(x,2),round(y,2),round(t+(0 if sg>0 else math.pi),3),1));_Q62[kd]+=1
    c=l.interpolate(.5,normalized=True);OW62.append(dict(街名=r.get('n') or '',中点=[round(c.x),round(c.y)],宽=w,长=round(l.length),起点=[round(z) for z in g.coords[0][:2]],终点=[round(z) for z in g.coords[-1][:2]]))
json.dump(OW62,open(__import__('os').environ.get('OUT51','/tmp/h/')+'oneway.json','w'),ensure_ascii=False,indent=1);print('kerb',dict(_Q62),len(OW62),'one way')
