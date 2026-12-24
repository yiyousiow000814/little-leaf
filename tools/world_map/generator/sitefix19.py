# ways that stop in the grass, paths with a hard corner, washing beside the rails, odd leftovers. exec'd in joints.py after sitefix18.py
_n19=_c16.Counter();_e19=[];from shapely.ops import nearest_points as nearest_points19
_HARD19=('court','court_d','plaza','yard','parking','walk','pkwalk','gravelc','gravel','schoolyard','platform','deck','asphalt','slab','sandlot','snowlot','pier','quay','sandp','pkisle','run','terrace','tilep','gravelp','stonec','dock','boardwalk','apron','campsite','knoll','clearing','plank')
@fix(1106)
def _(): LN[:]=[l for l in LN if not(l['k']=='wall' and l['l'].distance(Point(10300,11420))<6)]
@fix(1250)
def _():
    z=[Point(14474,7978),Point(14658,8333)];LN[:]=[l for l in LN if not(l['k']=='mudwall' and any(l['l'].distance(q)<30 for q in z))];AR[:]=[a for a in AR if not(a['k'] in('datefield','dategrove','palmfield','farm','fallow') and any(a['g'].distance(q)<8 for q in z) and a['g'].area<4000)]
@fix(1257)
def _():
    g=unary_union([r['l'].buffer(6) for r in W['rails']]);from shapely import prepared;q=prepared.prep(g);k=len(PT);PT[:]=[p for p in PT if not(p[0] in('linen','cloth_w','cloth','laundry') and q.contains(Point(p[1],p[2])))];_n19['washing beside the rails']+=k-len(PT)
@fix(1084)
def _():
    for r in [r for r in RD if r['c'] in('path','trail') and r['l'].distance(Point(11880,10050))<14 and r['l'].length<60]: RD.remove(r);_n19['little path at the port gate']+=1
@fix(1095)
def _():                                                  # a footpath bends, it has no corners in open country
    J=_c16.Counter((round(c[0]),round(c[1])) for r in RD for c in r['l'].coords)
    for r in RD:
        if r['c'] not in('trail','track') or r.get('br') or len(r['l'].coords)>60 and 0: continue
        c=list(r['l'].coords);o=[c[0]];ch=0
        for i in range(1,len(c)-1):
            a,b,d=c[i-1],c[i],c[i+1];u,v=math.dist(a,b),math.dist(b,d)
            if u<.5 or v<.5: o.append(b);continue
            t=abs((math.atan2(d[1]-b[1],d[0]-b[0])-math.atan2(b[1]-a[1],b[0]-a[0])+math.pi)%(2*math.pi)-math.pi);m=min(14,u*.45,v*.45)
            if t<.6 or m<3 or J[(round(b[0]),round(b[1]))]>1: o.append(b);continue
            p=(b[0]+(a[0]-b[0])/u*m,b[1]+(a[1]-b[1])/u*m);q=(b[0]+(d[0]-b[0])/v*m,b[1]+(d[1]-b[1])/v*m)
            o+=[((1-s)**2*p[0]+2*s*(1-s)*b[0]+s*s*q[0],(1-s)**2*p[1]+2*s*(1-s)*b[1]+s*s*q[1]) for s in(0,.2,.4,.6,.8,1)];ch+=1
        if ch: r['l']=LineString(o+[c[-1]]);_n19['corners of paths rounded']+=ch
@fix(1107)
def _():                                                  # a path leads somewhere: on to the beach or the next way, else to a place to sit with a board
    from wl import LAND as _L19
    ln=_L19 if hasattr(_L19,'area') else unary_union([g if hasattr(g,'area') else Polygon(g) for g in _L19]);co=[g.exterior for g in getattr(ln,'geoms',[ln])];CT=STRtree(co)
    hard=[a['g'] for a in AR if a['k'] in _HARD19];HT=STRtree(hard);block=[a['g'] for a in AR if a['k'] in('farm','water','canalw','moat','brine0','vine','herb','orchard','paddy','fallow','teab')];XT=STRtree(block);BT=STRtree([b['g'] for b in BL]);RT=STRtree([r['l'] for r in W['rails']])
    PX=STRtree([Point(p[1],p[2]) for p in PT]);QT=STRtree([Point(q['x'],q['y']) for q in W['pois']]);T=STRtree([r['l'] for r in RD]);n0=len(RD);k=0
    for i,r in enumerate(RD[:n0]):
        if r['c'] not in('trail','path') or r.get('us') or r['l'].length<25: continue
        for e in(0,-1):
            p=Point(r['l'].coords[e])
            if any(int(j)!=i for j in T.query(p,predicate='dwithin',distance=5)) or len(BT.query(p,predicate='dwithin',distance=10)) or len(HT.query(p,predicate='dwithin',distance=4)) or len(QT.query(p,predicate='dwithin',distance=30)): continue
            if any(PT[int(j)][0] in('bench','board','mapboard','signpost','table','picnic','tent','deckchair','hammock','fire') for j in PX.query(p,predicate='dwithin',distance=9)): continue
            if any(l_['k'] in('rope','lift') and l_['l'].distance(p)<15 for l_ in LN): continue
            if any(p.distance(Point(q))<45 for q in((25826,10379),(11354,9484),(9172,4437),(11130,10115))): continue
            c=[]
            j=CT.query_nearest(p)
            for j in j[:1]:
                z=nearest_points19(co[int(j)],p)[0];d=z.distance(p)
                if 6<d<75: c.append((d,((z.x*(d-3)+p.x*3)/d,(z.y*(d-3)+p.y*3)/d),'to the beach'))
            for j in T.query(p,predicate='dwithin',distance=60):
                q=RD[int(j)]
                if int(j)==i or q.get('us') or q.get('br') or q['c'] in('mw','ramp','exp','motorway'): continue
                z=q['l'].interpolate(q['l'].project(p));c.append((z.distance(p)+8,(z.x,z.y),'to the next way'))
            for d,z,w in sorted(c):
                l=LineString([(p.x,p.y),z])
                if len(BT.query(l,predicate='dwithin',distance=2)) or len(XT.query(l,predicate='intersects')) or len(RT.query(l,predicate='dwithin',distance=3)): continue
                a,b=(r['l'].coords[e],z);m=((a[0]+b[0])/2+(b[1]-a[1])*.08,(a[1]+b[1])/2-(b[0]-a[0])*.08);RD.append(dict(r,l=LineString([a,m,b]),br=[],tn=[]));_n19['paths led on '+w]+=1;break
            else:
                o=r['l'].coords[1 if e==0 else -2];t=math.atan2(p.y-o[1],p.x-o[0]);x,y=p.x+math.cos(t)*2.5,p.y+math.sin(t)*2.5
                if len(XT.query(Point(x,y),predicate='dwithin',distance=5)): _n19['end in a field, left']+=1;continue
                nr_=[PT[int(j)] for j in PX.query(p,predicate='dwithin',distance=9) if PT[int(j)][0] not in('grate','hedge','lamp')];ob=any(q_[0].startswith(('big','old','stump','spring','rocks','stele','menhir','boulder')) for q_ in nr_);ar('gravelc',blob(x,y,4.6 if not ob else 3.4,3.8 if not ob else 2.8,seed=k,rot=t));s=1 if k%2 else -1;pt('bench',x+math.cos(t)*2.6,y+math.sin(t)*2.6,t+math.pi/2);pt('mapboard' if k%3==0 else 'board' if k%3==1 else 'signpost',x-math.sin(t)*2.6*s,y+math.cos(t)*2.6*s,t);pt('stone' if k%2 else 'flowerbed',x+math.sin(t)*2.8*s,y-math.cos(t)*2.8*s,t,.8);k+=1;_n19['seat at the end of a path']+=1;_e19.append((round(x),round(y)))
@fix(1102)
def _():                                                  # the hut of the cleaning reeds is reached by a path
    b=min(BL,key=lambda b:b['g'].distance(Point(10735,11112)));c=b['g'].centroid;r=min((r for r in RD if r['c'] in('hw','street','lane','main','rural','path','trail') and not r.get('br')),key=lambda r:r['l'].distance(c));z=r['l'].interpolate(r['l'].project(c));print('  hut',b['k'],round(b['g'].distance(Point(10735,11112))),r['c'],round(z.distance(c)))
    if 12<z.distance(c)<500: walk17((c.x+4,c.y),(z.x,z.y),w=2.4,seed=5)
@fix(1137)
def _():                                                  # where a cable comes out of the sea stands the hut it goes into
    BT=STRtree([b['g'] for b in BL])
    for l in [l for l in LN if l['k']=='seacable']:
        q=list(l['l'].coords)
        for e,o in((0,1),(-1,-2)):
            p=Point(q[e]);t=math.atan2(q[e][1]-q[o][1],q[e][0]-q[o][0])
            if len(BT.query(p,predicate='dwithin',distance=22)) or any(p.distance(Point(h[1:]))<60 for h in _e19 if h[0]=='hut'): continue
            x,y=p.x+math.cos(t)*5,p.y+math.sin(t)*5;g=Point(x,y).buffer(9)
            if any(r['l'].distance(Point(x,y))<r['w']/2+7 for r in RD) or any(a['k'] in('water','canalw') and a['g'].intersects(g) for a in AR): _n19['no room for a landing hut']+=1;continue
            c,s=math.cos(t),math.sin(t);ar('slab',Polygon([(x+u*6.5*c-v*5*s,y+u*6.5*s+v*5*c) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]));nopt(g,keep=());bl(x+c,y+s,6,4.4,t,'gable','#8a5a4a','shed',use='海缆登陆小屋');pt('board',x-4.6*c+3.4*s,y-4.6*s-3.4*c,t);_n19['cable landing huts']+=1;_e19.append(('hut',round(x),round(y)))
print('sitefix19 done',dict(_n19),_e19[:40])
