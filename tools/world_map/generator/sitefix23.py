# places found while looking at every open fault once more, and a few rules for the whole map. exec'd by run19.py after sitefix22.py
_n23=_c16.Counter()
_HARD=lambda P,R: unary_union([b['g'] for b in BL if b['g'].distance(P)<R]+[a['g'] for a in AR if a['k'] in('water','canalw') and a['g'].distance(P)<R])
def _link23(g,kind='path',w=2.6,far=70):
    """one short way from a yard to the nearest road, round the houses and dry-shod"""
    P=g.centroid;H=_HARD(P,far+40).buffer(1.2);best=None
    for r in sorted((r for r in RD if r['c'] in('street','lane','main','rural','hw','path','ped','track') and not r.get('tn') and r['l'].distance(g)<far),key=lambda r:r['l'].distance(g))[:5]:
        n=max(2,int(g.exterior.length/4))
        for i in range(n):
            e=g.exterior.interpolate(i/n,normalized=True);q=r['l'].interpolate(r['l'].project(e));l=LineString([(e.x,e.y),(q.x,q.y)])
            if l.length<2 or l.buffer(w/2).intersects(H) or l.crosses(g.buffer(-.5)): continue
            if best is None or l.length<best.length: best=l
    if best is None: return None
    d=best.length;e=g.representative_point();a=best.coords[0];u=((a[0]-e.x)*.12,(a[1]-e.y)*.12);rd(kind,LineString([(a[0]-u[0]*.6,a[1]-u[1]*.6),*best.coords]),None,w);nopt(best.buffer(w/2+.6),keep=('lamp',));_n23['yards given a way in']+=1;return best
@fix(674)
def _():                                                  # the hayfield closes over the line of the old track
    a=min((a for a in AR if a['k']=='hayfield'),key=lambda a:a['g'].distance(Point(12181,5741)));P=Point(12182,5741);z=P.buffer(60);w=unary_union([r['l'].buffer(r['w']/2+.8) for r in RD if r['l'].distance(P)<70])
    g=a['g'].union(a['g'].buffer(14,join_style=2).buffer(-14,join_style=2).intersection(z)).difference(w);a['g']=max(getattr(g,'geoms',[g]),key=lambda u:u.area) if g.geom_type!='Polygon' else g
    LN[:]=[l for l in LN if not(l['k']=='fence' and 120<l['l'].length<320 and l['l'].distance(P)<13 and l['l'].centroid.distance(P)<60)];_n23['old track in the hay gone']+=1
@fix(609)
def _():                                                  # a trail goes round the hanging roots of the ancient tree, not under them
    ST=[Point(q[0],q[1]).buffer(q[2]*1.25+4,quad_segs=10) for q in W['bt']['pill']];T=STRtree(ST)
    for r in RD:
        if r['c'] not in('path','trail','track') or r['l'].length<30: continue
        for i in T.query(r['l'],predicate='intersects'):
            C_=ST[int(i)];x=r['l'].intersection(C_.exterior);g=[u for u in getattr(x,'geoms',[x]) if u.geom_type=='Point']
            if len(g)<2: continue
            s=sorted(r['l'].project(u) for u in g);a,b=s[0],s[-1];A,B=r['l'].interpolate(a),r['l'].interpolate(b);e=C_.exterior;u,v=sorted((e.project(A),e.project(B)));w1=list(substring(e,u,v).coords);w2=list(substring(e,v,e.length).coords)+list(substring(e,0,u).coords)[1:];w=min((w1,w2),key=lambda c:LineString(c).length)
            if math.dist(w[0],(A.x,A.y))>math.dist(w[-1],(A.x,A.y)): w=w[::-1]
            r['l']=LineString(list(substring(r['l'],0,max(0,a-5)).coords)+w[1:-1]+list(substring(r['l'],min(b+5,r['l'].length),r['l'].length).coords));_n23['trails round the hanging roots']+=1
@fix(858)
def _():
    P=Point(11800,9913);AR[:]=[a for a in AR if not(a['k']=='mossbed' and a['g'].distance(P)<6 and a['g'].area<500)];PT[:]=[p for p in PT if not(p[0]=='fern' and math.dist(p[1:3],(P.x,P.y))<20)];_n23['moss without a pond gone']+=1
@fix(419)
def _():                                                  # two short ways that start from one gate and end on the same road: one is enough
    S=[r for r in RD if r['c']=='path' and 8<r['l'].length<60 and not r.get('br') and not r.get('tn')];gone=set();T=STRtree([r['l'] for r in RD]);k=0
    for i,a in enumerate(S):
        if id(a) in gone: continue
        for b in S[i+1:]:
            if id(b) in gone or a['l'].distance(b['l'])>1.5: continue
            for p,q in((a['l'].coords[0],a['l'].coords[-1]),(a['l'].coords[-1],a['l'].coords[0])):
                u=next(((x,y) for x,y in((b['l'].coords[0],b['l'].coords[-1]),(b['l'].coords[-1],b['l'].coords[0])) if math.dist(x[:2],p[:2])<1.6),None)
                if u is None or math.dist(u[1][:2],q[:2])>45: continue
                A,B=Point(q),Point(u[1]);m=[RD[int(j)] for j in T.query(A,predicate='dwithin',distance=9) if RD[int(j)] is not a and RD[int(j)] is not b and RD[int(j)]['c']!='path']
                if not any(r['l'].distance(A)<r['w']/2+3 and r['l'].distance(B)<r['w']/2+3 for r in m): continue
                x=max((a,b),key=lambda r:r['l'].length)
                if any(Point(e).distance(x['l'])<2 for r in RD if r is not a and r is not b and r['c'] in('path','ped') and r['l'].distance(x['l'])<2 for e in(r['l'].coords[0],r['l'].coords[-1])): continue
                gone.add(id(x));k+=1;break
            if id(a) in gone: break
    RD[:]=[r for r in RD if id(r) not in gone];_n23['second way to one gate gone']+=k
@fix(434)
def _():
    r=next(r for r in RD if r['c']=='track' and 28<r['l'].length<42 and r['l'].distance(Point(5583,8710))<9);a,b=sorted((r['l'].coords[0][:2],r['l'].coords[-1][:2]),key=lambda c:-c[1]);r['l']=LineString([a,((a[0]+b[0])/2+1.5,(a[1]+b[1])/2),b]);_n23['hook round the silo straight']+=1
@fix(344)
def _():                                                  # one yard for the sorting shed and its two stores, open to the road
    B=[b['g'] for b in BL if b['g'].distance(Point(6530,7312))<16];g=unary_union([box(6504,7297,6558,7330)]).difference(unary_union([r['l'].buffer(r['w']/2+1) for r in RD if r['l'].distance(Point(6530,7312))<60]));g=max(getattr(g,'geoms',[g]),key=lambda u:u.area).buffer(-2).buffer(2)
    nopt(g,keep=('lamp',));ar('yard',g);U=unary_union(B).buffer(1.6);n=0
    for i in range(60):
        q=Point(6508+random.Random(i).random()*46,7299+random.Random(i+70).random()*28)
        if n<9 and g.buffer(-1.5).contains(q) and not U.contains(q): pt(('crates','basket','crate')[n%3],q.x,q.y,i*.7);n+=1
    _link23(g,'track',3,30);_n23['yard of the sorting shed']+=1
@fix(486)
def _():
    for P in(Point(13903,10668),Point(20600,13488),Point(10700,6830)):
        k=[a for a in AR if a['k'] in('shingle','yard','asphalt','gravelc','sandlot','plaza','slab','quay','court','gravel','deck') and a['g'].distance(P)<8 and a['g'].area>180];print('  yard',[(a['k'],round(a['g'].area)) for a in k][:4])
        if k: l=_link23(max(k,key=lambda a:a['g'].area)['g'],'path',2.6,90);print('  way',l and round(l.length))
@fix(640)
def _():                                                  # the odd patch of grass is a sheepfold: fence, gate, sheep
    a=next(a for a in AR if a['k']=='pasture' and a['g'].distance(Point(6732,4862))<3);e=a['g'].exterior;d=e.project(Point(6726,4848));LN[:]=[l for l in LN if not(l['k']=='fence' and a['g'].exterior.buffer(2.5).covers(l['l']))];o=LineString(list(substring(e,min(d+3,e.length),e.length).coords)+list(substring(e,0,max(0,d-3)).coords)[1:]);LN.append(dict(k='fence',l=o))
    for i,(x,y) in enumerate(((6722,4856),(6728,4863),(6735,4860),(6741,4868),(6731,4870),(6746,4874),(6719,4864))):
        if a['g'].buffer(-1.5).contains(Point(x,y)): pt('sheep',x,y,i*1.1)
    pt('trough',6737,4854,.5);_n23['sheepfold']+=1
@fix(833)
def _():
    k=[r for r in RD if r['c']=='path' and r['l'].length<24 and r['l'].distance(Point(4386,9449))<4]
    for r in k: RD.remove(r);_n23['stub at the car park gone']+=1
@fix(1095)
def _():                                                  # walkers cut a corner: no trail turns on a point
    J=STRtree([Point(e[:2]) for r in RD for e in(r['l'].coords[0],r['l'].coords[-1])]);J2=[(id(r)) for r in RD for e in(0,1)];k=0
    for r in RD:
        if r['c'] not in('trail','path') or r['l'].length<60 or r.get('br') or r.get('tn'): continue
        c=[p[:2] for p in r['l'].coords];o=[c[0]];ch=False
        for i in range(1,len(c)-1):
            a,b,d=c[i-1],c[i],c[i+1];u,v=math.dist(a,b),math.dist(b,d)
            t=abs(math.remainder(math.atan2(d[1]-b[1],d[0]-b[0])-math.atan2(b[1]-a[1],b[0]-a[0]),math.tau)) if u>.1 and v>.1 else 0
            if t>.9 and u>5 and v>5 and not any(J2[int(j)]!=id(r) for j in J.query(Point(b),predicate='dwithin',distance=9)):
                s=min(9,u*.45,v*.45);p=(b[0]+(a[0]-b[0])*s/u,b[1]+(a[1]-b[1])*s/u);q=(b[0]+(d[0]-b[0])*s/v,b[1]+(d[1]-b[1])*s/v);o+=[((1-w)**2*p[0]+2*w*(1-w)*b[0]+w*w*q[0],(1-w)**2*p[1]+2*w*(1-w)*b[1]+w*w*q[1]) for w in(0,.25,.5,.75,1)];ch=True;k+=1
            else: o.append(b)
        if ch:
            l=LineString(o+[c[-1]])
            if not l.buffer(r['w']/2).difference(r['l'].buffer(r['w']/2)).intersects(_HARD(l.centroid,l.length)): r['l']=l
    _n23['corners of trails rounded']+=k
@fix(597)
def _():
    r=next(r for r in RD if r['c']=='trail' and r['l'].length>2500 and r['l'].distance(Point(5973,2115))<3);c=[p[:2] for p in r['l'].coords];i=min(range(len(c)),key=lambda i:math.dist(c[i],(5989,2055)));j=min(range(len(c)),key=lambda i:math.dist(c[i],(5999,2151)))
    a,b=min(i,j),max(i,j);m=[(5985,2075),(5979,2094),(5975,2109),(5978,2122),(5987,2134),(5995,2144)];m=m if i<j else m[::-1];r['l']=LineString(c[:a+1]+m+c[b:]);_n23['bulge of the trail straightened']+=1
@fix(274)
def _():
    M=unary_union([a['g'] for a in AR if a['k']=='mole']).buffer(-.8);n=len(PT);PT[:]=[p for p in PT if not(p[0] in('rock','rocks','stone') and M.contains(Point(p[1:3])))];_n23['stones off the piers']+=n-len(PT)
@fix(746)
def _(): BL[:]=[b for b in BL if not(b['k']=='ware' and b['g'].distance(Point(13431,7473))<2 and b['g'].area<130)];_n23['lone store by the bend gone']+=1
@fix(685)
def _():                                                  # the brook runs past the road in a bow, not in a point
    P=Point(25425,5940);l=min((l for l in LN if l['k'] in('canal','brook') and l['l'].length>120),key=lambda l:l['l'].distance(P));L=l['l'];m=L.project(P);best=max((abs(math.remainder(math.atan2(L.interpolate(t+9).y-L.interpolate(t).y,L.interpolate(t+9).x-L.interpolate(t).x)-math.atan2(L.interpolate(t).y-L.interpolate(t-9).y,L.interpolate(t).x-L.interpolate(t-9).x),math.tau)),t) for t in range(int(max(12,m-45)),int(min(L.length-12,m+45)),2));t=best[1]
    a,b,c=L.interpolate(max(0,t-26)),L.interpolate(t),L.interpolate(min(L.length,t+26));arc=[((1-w)**2*a.x+2*w*(1-w)*b.x+w*w*c.x,(1-w)**2*a.y+2*w*(1-w)*b.y+w*w*c.y) for w in [i/8 for i in range(9)]]
    l['l']=LineString(list(substring(L,0,max(.5,t-26)).coords)[:-1]+arc+list(substring(L,min(L.length-.5,t+26),L.length).coords)[1:]);_n23['point of the brook made a bow']+=1;print('  bow',l['k'],round(b.x),round(b.y),round(best[0],1))
@fix(634)
def _():                                                  # a lake this size has boats on it
    k=[]
    for q in json.load(open('/tmp/h/site/world.json'))['lakes']:
        x=y=0;c=[];q=q[0] if isinstance(q[0],list) else q
        for i in range(0,len(q),2): x+=q[i];y+=q[i+1];c.append((x/10,y/10))
        g=Polygon(c).buffer(0)
        if g.contains(Point(5600,5000)): k.append(g)
    L=max(k,key=lambda g:g.area) if k else None
    if L is None: print('  no lake');return
    print('  lake',L and round(L.area));R9=random.Random(634);n=0
    x0,y0,x1,y1=(L.bounds if L else (5150,4620,6050,5400))
    for i in range(200):
        x,y=R9.uniform(x0,x1),R9.uniform(y0,y1);q=Point(x,y)
        if n>=11 or (L is not None and not L.buffer(-28).contains(q)) or (L is None and q.distance(Point(5600,5000))>260) or any(math.dist(p[1:3],(x,y))<95 for p in PT if p[0] in('rowboat','sailer','punt','boat')): continue
        pt(('rowboat','sailer','punt','boat','sailer')[n%5],x,y,R9.uniform(0,6.28),1);n+=1
    _n23['boats on the lake']+=n
@fix(1003)
def _():                                                  # the ore line stops at the rim of the pit; it does not cross the steps
    Q=[a['g'] for a in AR if a['k']=='quarry' and a['g'].distance(Point(13880,5215))<150];U=max(Q,key=lambda g:g.area).buffer(-13) if Q else None;o=[]
    for l in LN:
        if U is not None and l['k']=='tram' and l['l'].intersects(U):
            for u in getattr(l['l'].difference(U),'geoms',[l['l'].difference(U)]):
                if u.length>18: o.append(dict(l,l=u))
            _n23['ore line stops at the rim']+=1
        else: o.append(l)
    LN[:]=o
@fix(1024)
def _():
    l=LineString([(21716,6731),(21719,6722),(21727,6713),(21735,6708)]);w=unary_union([a['g'] for a in AR if a['k']=='water' and a['g'].distance(l)<4])
    if l.distance(w)>0.5 if not w.is_empty else True: rd('path',l,None,2.4);nopt(l.buffer(2));g=blob(21738,6707,5,4,seed=1024).difference(w.buffer(1.5));ar('gravelc',g);nopt(g);pt('table',21738,6706,.4);pt('bench',21735,6710,1.2);pt('mapboard',21722,6724,.3);_n23['a seat by the river']+=1
@fix(1254)
def _():                                                  # the two village greens are not the same green twice
    k=[a for a in AR if a['g'].distance(Point(4222,11750))<70 and a['k'] in('green','lawn','turf','graze','grass_p','park','pasture','glade','meadow','longgrass') and 1200<a['g'].area<5200 and a['g'].geom_type=='Polygon'];print('  greens',[(a['k'],round(a['g'].area)) for a in k])
    if len(k)>1:
        a=min(k,key=lambda a:a['g'].centroid.y);g=shapely.affinity.scale(shapely.affinity.rotate(a['g'],14),.86,.74);a['g']=g.intersection(a['g'].buffer(6)).buffer(-3).buffer(3);c=g.centroid
        for i in range(5): pt(('round','swing','bench','slide','round')[i],c.x-7+i*4,c.y-6+(i*5)%11,i,.8)
        _n23['greens made different']+=1
@fix(51)
def _():
    b=next(b for b in BL if b.get('n')=='柴火场' or(b['k']=='barn' and b['g'].distance(Point(11580,3345))<3));a=min((a for a in AR if a['k']=='yard' and a['g'].distance(Point(11585,3365))<5),key=lambda a:a['g'].area);g=a['g'].union(b['g'].buffer(2.5,join_style=2)).buffer(3,join_style=2).buffer(-3,join_style=2);nopt(g.difference(a['g']),keep=('lamp','logs'));a['g']=g;_n23['shed inside its yard']+=1
@fix(394)
def _():                                                  # the station car park gets bays, a lane and a way in
    a=next(a for a in AR if a['k']=='grass_p' and a['g'].distance(Point(16950,7764))<2 and a['g'].area<1400);x0,y0,x1,y1=a['g'].bounds;cx=(x0+x1)/2;R=min((r for r in RD if r['c']=='rural' and r['l'].distance(a['g'])<30),key=lambda r:r['l'].distance(a['g']));q=R['l'].interpolate(R['l'].project(Point(x1+4,y0+17)))
    nopt(a['g'].buffer(1));ar('asphalt',box(cx-4,y0+2,cx+4,y1-2),pri=1.75);rd('lane',LineString([(cx,y0+17),(x1-2,y0+17),(q.x,q.y)]),None,4.6)
    for i in range(7):
        for sx,an in((9.6,4.712),(-9.6,1.571)):
            y=y0+4.6+i*4.3
            if sx>0 and abs(y-y0-17)<5: continue
            pt('bayg',cx+sx,y,an)
            if (i*3+(sx>0))%5<2: pt(('car_g','car_w','car2','car_v')[(i+(sx>0))%4],cx+sx,y,an+1.571)
    pt('tree' if False else 'round',x0+1.5,y0+2,0,.8);pt('round',x0+1.5,y1-2,0,.7);pt('psign',x1-1,y0+12,0);pt('bikerack',cx,y1-1.4,0);_n23['car park of the wind station']+=1
@fix(96)
def _():
    for y in(10462,10498,10532): rd('path',LineString([(24927,y),(24921.5,y)] if False else [(24928,y),(24934,y)]),None,3)
    # the wheel's square meets the pavement of the promenade along its whole side
    P=[a for a in AR if a['k']=='plaza' and a['g'].distance(Point(24950,10490))<1];s=min((r for r in RD if r['n']=='海滨步道'),key=lambda r:r['l'].distance(Point(24930,10490)));a=max(P,key=lambda a:a['g'].area);RD[:]=[r for r in RD if not(r['c']=='path' and r['l'].length<6.5 and r['l'].distance(Point(24931,r['l'].coords[0][1]))<1 and 10430<r['l'].coords[0][1]<10540)]
    g=a['g'].union(a['g'].buffer(9,join_style=2).intersection(s['l'].buffer(14,cap_style=2))).difference(s['l'].buffer(s['w']/2+2.2)).difference(unary_union([b['g'].buffer(.8) for b in BL if b['g'].distance(a['g'])<12 and not a['g'].contains(b['g'].centroid)]));a['g']=max(getattr(g,'geoms',[g]),key=lambda u:u.area).buffer(-1).buffer(1);_n23['the wheel stands on the promenade']+=1
@fix(174)
def _():
    r=next(r for r in RD if r['c']=='path' and 90<r['l'].length<130 and r['l'].distance(Point(24486,13267))<2 and r['l'].distance(Point(24442,13364))<3);r['l']=LineString([(24486,13267),(24484,13290),(24481.5,13310),(24480,13322)]);r['br']=[];nopt(Point(24480,13325).buffer(4));pt('ticketm',24478.5,13324,1.57);pt('bench',24482.5,13326,1.57);_n23['path through a station gone']+=1
@fix(155)
def _():                                                  # a path that stops just short of the hut or the pond it was made for goes on to it
    D=_c16.Counter((round(e[0]/3),round(e[1]/3)) for r in RD for e in(r['l'].coords[0],r['l'].coords[-1]));TR=STRtree([r['l'] for r in RD]);SB=[b['g'] for b in BL if b['g'].area<70];TB=STRtree(SB);k=0
    for r in RD:
        if r['c'] not in('trail','path') or r['l'].length<45 or r.get('tn'): continue
        for z in(0,-1):
            c=[p[:2] for p in r['l'].coords];e=Point(c[z])
            if len(TR.query(e,predicate='dwithin',distance=4))>1: continue
            i=[int(j) for j in TB.query(e,predicate='dwithin',distance=13)]
            if not i: continue
            b=min((SB[j] for j in i),key=lambda g:g.distance(e));d=b.distance(e)
            if d<2.4: continue
            q=nearest_points(b,e)[0];t=(d-.6)/d;n=(e.x+(q.x-e.x)*t,e.y+(q.y-e.y)*t);l=LineString([e,n])
            if _HARD(e,20).difference(b.buffer(.3)).intersects(l.buffer(1)) or any(r2['l'].distance(l)<2 for r2 in W['rails'] if r2['l'].distance(e)<20): continue
            r['l']=LineString([n]+c if z==0 else c+[n]);nopt(l.buffer(1.6),keep=('lamp','bench'));k+=1
    _n23['paths led on to the hut']+=k
@fix(151)
def _():
    P=Point(21030,13140);r=min((r for r in RD if r['c'] in('path','trail','lane') and r['l'].distance(P)<30),key=lambda r:min(P.distance(Point(r['l'].coords[0])),P.distance(Point(r['l'].coords[-1]))));e=min((r['l'].coords[0][:2],r['l'].coords[-1][:2]),key=lambda c:P.distance(Point(c)))
    w=min((a['g'] for a in AR if a['k'] in('water','pool') and a['g'].distance(P)<40),key=lambda g:g.distance(Point(e)));q=nearest_points(w,Point(e))[0];d=q.distance(Point(e))
    if 2<d<30: g=blob(e[0]+(q.x-e[0])*.6,e[1]+(q.y-e[1])*.6,5,4,seed=151).difference(w.buffer(.6));nopt(g);ar('gravelc',g);pt('bench',e[0]+(q.x-e[0])*.4,e[1]+(q.y-e[1])*.4+2.5,math.atan2(q.y-e[1],q.x-e[0])+1.57);pt('board',e[0]+2,e[1]-3,.2);_n23['seat by the pond']+=1
@fix(1154)
def _(): pt('bench',7951,16914,.4);pt('telescope',7957,16916,.9);pt('signpost',7950,16921,.2);_n23['look-out on the palm isle']+=1
@fix(748)
def _(): W['labels'].append({'t':'坎儿井','x':13716,'y':7395,'c':'part'});W['pois'].append(dict(i='well',n='坎儿井',x=13740,y=7491,d='一排竖井，下面是同一条地下水渠。水从山脚一路暗暗流到绿洲，走在上面能听见水声。',lv=2,set=1));_n23['the qanat has a name']+=1
@fix(531)
def _():                                                  # a brook that starts at the kerb is the mouth of the culvert under the road: it gets its stone mouth
    H=[r for r in RD if r['c'] in('rural','main','hw','street') and not r.get('tn')];T=STRtree([r['l'] for r in H]);k=0
    for l in LN:
        if l['k']!='brook': continue
        c=l['l'].coords;e=Point(c[0]);i=[int(j) for j in T.query(e,predicate='dwithin',distance=14)]
        i=[j for j in i if H[j]['l'].distance(e)<H[j]['w']/2+4]
        if not i or any(p[0]=='culvert' and math.dist(p[1:3],(e.x,e.y))<5 for p in PT): continue
        q=l['l'].interpolate(6);pt('culvert',e.x,e.y,math.atan2(q.y-e.y,q.x-e.x));k+=1
    _n23['mouths of culverts']+=k
@fix(162)
def _():                                                  # the warehouses of the harbour stand in paved yards with doors, bays and goods
    X=box(23560,12960,23900,13130);B=[b for b in BL if b['k'] in('ware','freight','barn','factory') and X.contains(b['g'].centroid) and b['g'].area>250];O=unary_union([b['g'].buffer(1.2) for b in BL if b['g'].distance(X)<30 and not any(b is u for u in B)]+[r['l'].buffer(r['w']/2+2.6) for r in RD if r['l'].distance(X)<20]+[a['g'].buffer(1) for a in AR if a['k'] in('water','canalw','court','garden','parking','plaza') and a['g'].distance(X)<20])
    g=unary_union([b['g'].buffer(8.5,join_style=2) for b in B]).buffer(5,join_style=2).buffer(-5,join_style=2).difference(O).buffer(-1.5,join_style=2).buffer(1.5,join_style=2);print('  warehouses',len(B));U=unary_union([b['g'] for b in B]).buffer(1.6) if B else None;R9=random.Random(162)
    for u in getattr(g,'geoms',[g]):
        if u.is_empty or u.area<200: continue
        nopt(u,keep=('lamp',));ar('yard',u);n=0
        for i in range(260):
            x0,y0,x1,y1=u.bounds;q=Point(R9.uniform(x0,x1),R9.uniform(y0,y1))
            if n<u.area/110 and u.buffer(-1.6).contains(q) and not U.contains(q): pt(('crates','barrel','palletrow','sacks','crate','lorry','forklift')[n%7],q.x,q.y,R9.choice((-.27,1.3)));n+=1
        _link23(u,'lane',4,18);_n23['yards of the warehouses']+=1
@fix(961)
def _():                                                  # palms stand on land
    if SEA is not None:                                       # the name is old: SEA holds the land
        S=SEA.buffer(1.5);shapely.prepare(S);n=len(PT);PT[:]=[p for p in PT if p[0] not in('palm','round','pine','jpine','sakura','redmaple','bush','birch','ginkgo') or S.contains(Point(p[1:3]))];_n23['trees out of the sea']+=n-len(PT)
@fix(658)
def _():                                                  # the lake walk keeps to its own path beside the road between its two halves
    R=min((r for r in RD if r['c']=='rural' and r['l'].length>1000),key=lambda r:r['l'].distance(Point(6262,5200)));S=[(r,e[:2]) for r in RD if r['n']=='镜湖步道' for e in(r['l'].coords[0],r['l'].coords[-1]) if R['l'].distance(Point(e[:2]))<8 and math.dist(e[:2],(6262,5200))<130]
    if len(S)!=2: print('  lake walk',len(S));return
    (ra,a),(rb,b)=sorted(S,key=lambda q:R['l'].project(Point(q[1])));u,v=R['l'].project(Point(a)),R['l'].project(Point(b));w=R['w']/2+5
    side=max((1,-1),key=lambda s9:sum(1 if any(s9*((R['l'].interpolate(t+1).x-R['l'].interpolate(t).x)*(q[1]-R['l'].interpolate(t).y)-(R['l'].interpolate(t+1).y-R['l'].interpolate(t).y)*(q[0]-R['l'].interpolate(t).x))>0 for q in[r['l'].interpolate(30 if e==r['l'].coords[0][:2] else r['l'].length-30).coords[0]]) else 0 for (r,e),t in zip(sorted(S,key=lambda q:R['l'].project(Point(q[1]))),(u,v))))
    c=[]
    for i in range(int((v-u)//12)+1):
        t=u+6+i*12
        if t>v-4: break
        p,q=R['l'].interpolate(t),R['l'].interpolate(t+1);nx,ny=-(q.y-p.y),q.x-p.x;c.append((p.x+nx*side*w,p.y+ny*side*w))
    l=LineString(c);x=l.buffer(1.8)
    if _HARD(l.centroid,120).intersects(x): print('  lake walk blocked');return
    for r,e in S:                                              # both halves let go of the road before they touch it
        L=r['l'];f=e==L.coords[0][:2];r['l']=substring(L,16,L.length) if f else substring(L,0,L.length-16)
        if e==a: a=r['l'].coords[0 if f else -1][:2]
        else: b=r['l'].coords[0 if f else -1][:2]
    rd('trail',LineString([a,*c[1:-1],b]),'镜湖步道',2.6);nopt(l.buffer(2.2));_n23['lake walk beside the road']+=1
@fix(889)
def _():                                                  # scraps of field without a crop
    T=STRtree([a['g'] for a in AR if a.get('fd')]);B=STRtree([b['g'] for b in BL]);n=len(AR);AR[:]=[a for a in AR if not(a['k']=='farm' and a['g'].area<900 and not len(T.query(a['g'],predicate='dwithin',distance=.8)) and not len(B.query(a['g'],predicate='dwithin',distance=6)))];_n23['scraps of empty field']+=n-len(AR)
@fix(797)
def _():
    P=Point(10312,8431);n=len(AR);AR[:]=[a for a in AR if not(a['k']=='water' and 200<a['g'].area<500 and a['g'].distance(P)<4)];nopt(P.buffer(20),keep=('lamp','round'));_n23['half pond under the motorway gone']+=n-len(AR)
@fix(853)
def _():                                                  # the tea closes over the three dry gullies
    P=Point(11380,9130);k=[a for a in AR if a['k']=='teab' and a['g'].distance(P)<45]
    if k:
        w=unary_union([a['g'].buffer(3) for a in AR if a['k']=='water' and a['g'].distance(P)<80]+[r['l'].buffer(r['w']/2+1) for r in RD if r['l'].distance(P)<80]);z=P.buffer(75);U=unary_union([a['g'] for a in k]);g=U.union(U.buffer(9).buffer(-9).intersection(z)).difference(w).buffer(0);b=max(k,key=lambda a:a['g'].area);AR[:]=[a for a in AR if a is b or not any(a is u for u in k)];b['g']=max(getattr(g,'geoms',[g]),key=lambda u:u.area);_n23['gullies in the tea closed']+=1
@fix(930)
def _():
    g=blob(26762,11120,6,4.4,seed=930);nopt(g.buffer(1));ar('water',g);[pt('reed',26762+6.4*math.cos(t),11120+4.8*math.sin(t),t,1) for t in(.3,1.5,2.2,4.1,5.2)];pt('rocks',26767,11116,.5,.7);_n23['spring of a brook']+=1
@fix(1301)
def _():                                                  # no way runs out into the middle of a sports ground; ways to the reed ponds arrive there
    G=[a['g'] for a in AR if a['k'] in('run','turf','sandcourt','ice') and a['g'].area>300];T=STRtree(G);bad=[];_c23=[]
    for r in RD:
        if r['c'] not in('path','trail') or r.get('br') or r['l'].length>90: continue
        k=[G[i] for i in T.query(r['l'],predicate='intersects')]
        if not k: continue
        u=unary_union(k).buffer(1.2);L=r['l'];a,b=u.contains(Point(L.coords[0][:2])),u.contains(Point(L.coords[-1][:2]))
        if a and b: bad.append(r)
        elif a or b:
            q=L.difference(u);q=max(getattr(q,'geoms',[q]),key=lambda z:z.length)
            if q.length<1.5: bad.append(r)
            else: r['l']=q
            _n23['ways kept off the sports ground']+=1;_c23.append([round(z) for z in(L.coords[0] if a else L.coords[-1])[:2]])
    for r in bad: RD.remove(r);_n23['ways kept off the sports ground']+=1
    print('  sports',_c23)
    P=[a['g'] for a in AR if a['k']=='leachpond2'];K=[a['g'] for a in AR if a['k']=='pkwalk'];KT=STRtree(K);ends=STRtree([r['l'] for r in RD])
    for r in list(RD):
        if r['c'] not in('path','trail') or r.get('br'): continue
        for e in(r['l'].coords[0][:2],r['l'].coords[-1][:2]):
            p=Point(e);g=min(P,key=lambda z:z.distance(p))
            if not 3<g.distance(p)<45 or len(ends.query(p,predicate='dwithin',distance=4))>1: continue
            k=[K[i] for i in KT.query(p,predicate='dwithin',distance=45) if K[i].distance(g)<3 and K[i].area>60]
            if not k: continue
            t=min(k,key=lambda z:z.distance(p))
            if t.distance(p)<2: continue
            q=nearest_points(t,p)[0];l=LineString([e,(q.x,q.y)]);w=unary_union([a['g'] for a in AR if a['k'] in('water','leachpond2') and a['g'].distance(p)<60])
            if l.buffer(1.4).intersects(w):
                c=unary_union([z.buffer(3.4) for z in getattr(w,'geoms',[w])]);c=min(getattr(c,'geoms',[c]),key=lambda z:z.distance(p));x=c.exterior;L=x.length;u,v=x.project(p),x.project(q);n=(v-u)%L;n=n if n<L/2 else n-L
                l=LineString([e]+[x.interpolate((u+n*i/12)%L).coords[0] for i in range(12) if not Point(x.interpolate((u+n*i/12)%L)).within(t)]+[(q.x,q.y)]);l=LineString([z for i,z in enumerate(l.coords) if i!=1]);print('  pond way round the water',[round(z) for z in e],round(l.length))
            rd('path',l,None,r['w']);nopt(l.buffer(1.8));_n23['ways led on to the reed pond']+=1
    e=[r for r in RD if r['c']=='path' and math.dist(r['l'].coords[0][:2],(24768,6890))<2]
    if e: rd('path',LineString([e[0]['l'].coords[0][:2],(24773,6888.6)]),None,2.4);_n23['two ends in the garden joined']+=1
@fix(1302)
def _():                                                  # a grass verge between every brook or canal and the crop beside it
    CR=('paddy','paddyw','paddyg','wheat','veg','terr1','terr2','terr3','bean','hayfield','flower','vine','herb','tea','teab','date1','date2','date3','swath')
    W=[l['l'].buffer(max(1.8,(l.get('w') or 0)/2)+2.3) for l in LN if l['k'] in('brook','canal')]+[a['g'].buffer(2.2) for a in AR if a['k']=='water' and a.get('brook')];T=STRtree(W);new=[]
    for a in list(AR):
        if a['k'] not in CR and not a['k'].startswith('fr_'): continue
        k=[W[i] for i in T.query(a['g'],predicate='intersects')]
        if not k: continue
        g=a['g'].difference(unary_union(k));g=g.buffer(-1.6).buffer(1.6)
        if a['g'].area-g.area<4: continue
        P=[q.simplify(.15) for q in getattr(g,'geoms',[g]) if q.area>70];_n23['fields kept off the brook']+=1
        if not P: AR.remove(a);continue
        P.sort(key=lambda q:-q.area);a['g']=P[0];new+=[dict(a,g=q) for q in P[1:]]
    AR.extend(new)
print('sitefix23 finished',{k.replace('river','stream'):v for k,v in _n23.items()},flush=True)
