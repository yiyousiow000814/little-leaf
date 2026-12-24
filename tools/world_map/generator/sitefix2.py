# second round of single places from the checking list. exec'd in the names of sitefix.py, at its end
R2=_r3.Random(2024)
def near(x,y,k=None): return min((b for b in BL if k is None or b['k']==k),key=lambda b:b['g'].distance(Point(x,y)))
def area(k,x,y): return min((a for a in AR if a['k']==k and a['g'].geom_type=='Polygon'),key=lambda a:a['g'].distance(Point(x,y)))
def ln(k,p,**q): LN.append(dict(k=k,l=p if hasattr(p,'coords') else LineString(p),**q))
_wt2=STRtree(WG);_rl2=STRtree([q['l'] for q in W['rails']])
def freeway(l,w=2.,own=()): return not any(b['g'].intersects(l.buffer(w)) for b in BL if b not in own and b['g'].distance(l)<w+1)
def walk(g,pts,w=1.3,pri=3.2): return ar('pkwalk',LineString(pts).buffer(w,cap_style=2,join_style=1).intersection(g.buffer(.6)),pri=pri)
# ------------------------------------------------ 白鹤城: three temples, three characters
@fix(117)
def _():
    # 鹤寿寺, the big one: wall, gate, bell tower, a row of lanterns, a hall behind
    a=area('gravelc',26228,11800);g=a['g'];x0,y0,x1,y1=g.bounds;nopt(g.buffer(2));b=near(26232,11796);wall=g.exterior;street=min((r for r in RD if r['c']=='street'),key=lambda r:r['l'].distance(g));q=g.exterior.interpolate(g.exterior.project(street['l'].interpolate(street['l'].project(g.centroid))))
    ln('whitewall',wall.difference(q.buffer(3)) if wall.difference(q.buffer(3)).geom_type=='LineString' else LineString(list(wall.coords)[:-1]));pt('gate_b',q.x,q.y,1.57)
    c=b['g'].centroid;walk(g,[(q.x,q.y),(c.x,c.y)],2.2);[pt('lantern',q.x+(c.x-q.x)*t,q.y+(c.y-q.y)*t+s*4) for t in(.25,.5) for s in(-1,1)]
    bl(x0+9,y0+8,7,7,0,'hip','#5a4a3c','temple',None,'钟亭：每天傍晚敲一下，城里的鹤听见才回巢');[pt('jpine',x1-4,y,0,1.05) for y in np.linspace(y0+6,y1-6,3)]
    # 猫石寺: moss and stones, no wall, a hedge; the hall is small
    a=area('gravelc',26230,11850);a['k']='mossbed';g=a['g']=blob(26230,11850,20,19,8,amp=.1);nopt(g.buffer(4));b=near(26234,11846);b['parts']=[(26236,11846,11,9,.2,'hip','#6b5a4a')];s_=Polygon([(26236+u*5.5,11846+v*4.5) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]);b['g']=shapely.affinity.rotate(s_,.2,use_radians=True)
    ar('gravelc',blob(26223,11856,7,5,3,amp=.12),pri=3.1);[pt('rock',26223+u,11856+v,0,s) for u,v,s in((-3,1,.7),(0,-1,.9),(3,1.5,.6))];z=street['l'].interpolate(street['l'].project(Point(26230,11842)));rd('path',[(z.x,z.y),(26222,11843),(26230,11845)],None,2.4);[pt('jpine' if i%2 else 'redmaple',26230+18*math.cos(t),11850+17*math.sin(t),0,.8+.1*(i%3)) for i,t in enumerate(np.linspace(-1.2,2.2,6))]
    # 雨音寺: a pond under the eaves
    p=next(p for p in W['pois'] if p['n']=='雨音寺');h=near(p['x'],p['y'],'temple');g=min((a for a in AR if a['k']=='gravelc'),key=lambda a:a['g'].distance(Point(p['x'],p['y'])))['g'];nopt(g);c=h['g'].centroid;ar('water',blob(c.x-13 if c.x-13>g.bounds[0]+7 else c.x+13,g.bounds[3]-10,8,5.5,4),pri=3.3)
    ln('hedge',list(g.buffer(-.6).exterior.coords)[1:]) if g.exterior.is_simple else 0;[pt('bamboo',g.bounds[2]-3-(i%2)*2.4,g.bounds[1]+5+i*4,0,.9) for i in range(8)]
# ------------------------------------------------ 小叶镇: the hospital has a front door, an ambulance door, places to park
@fix(4)
def _():
    g=area('yard',9131,6732)['g'];u=near(9121,6722,'hospital')['g'];w_=near(9147,6746,'hospital')['g'];nopt(g.buffer(1),('lamp',))
    e1=Point(9094,6706);ar('asphalt',LineString([(9094,6706),(9104,6699),(9126,6695),(9150,6706)]).buffer(3.4,cap_style=2).intersection(g),pri=3.2) if 0 else None
    H9=Point(9135,6773);S9=[r for r in RD if r['c'] in CAR and r['l'].distance(g)<3];print('  hospital streets',[(round(q[0]),round(q[1])) for r in S9 for q in(r['l'].coords[0],r['l'].coords[-1]) if Point(q).distance(g)<4])
    free=g.buffer(-3).difference(unary_union([u,w_]).buffer(3.5));P=max(poly(free.buffer(-4).buffer(4)),key=lambda t:t.area);R_=u.minimum_rotated_rectangle;C=list(R_.exterior.coords);a=max((math.dist(C[i],C[i+1]),math.atan2(C[i+1][1]-C[i][1],C[i+1][0]-C[i][0])) for i in range(4))[1]
    n=0;c0=u.centroid
    for off in(-22,22,-34,34):
        for s in np.arange(-34,40,4.6):
            x=c0.x+math.cos(a)*s-math.sin(a)*off;y=c0.y+math.sin(a)*s+math.cos(a)*off;B=shapely.affinity.rotate(box(x-2.2,y-3.15,x+2.2,y+3.15),a,origin=(x,y),use_radians=True)
            if P.contains(B) and n<14 and not any(Point(q).distance(B)<7 for r in S9 for q in(r['l'].coords[0],r['l'].coords[-1])): ar('stall_g',B,pri=3.3);n+=1;n%3==1 and pt('car',x,y,a+1.57)
        if n>=6: break
    print('  hospital bays',n)
    for h,name in((u,'门诊大门的雨棚'),(w_,'救护车停这里，顶棚一直亮着灯')):
        q=h.exterior.interpolate(h.exterior.project(Point(min((q for r in S9 for q in(r['l'].coords[0],r['l'].coords[-1])),key=lambda q:h.distance(Point(q))))));m=h.centroid;d=q.distance(m) or 1;x,y=q.x+(q.x-m.x)/d*3,q.y+(q.y-m.y)/d*3;bl(x,y,7,5,a,'flat','#c9d6da','canopy',None,name)
# ------------------------------------------------ 红岩村: three potteries, three ways to fire
@fix(326)
def _():
    g=area('court_d',15250,6915)['g'];BL[:]=[b for b in BL if not(b['k']=='kiln' and b['g'].intersects(g))];nopt(g)
    c=g.centroid;[bl(c.x-22+i*9,c.y+6-i*2.4,8.6,6.2,-.26,'gable','#a4532f' if i%2 else '#94492a','kiln',None,'顺坡而上的龙窑，一节比一节热') for i in range(5)];bl(c.x-26,c.y-10,9,7,-.1,'flat','#d9b58a','shed',None,'柴棚')
    [pt('woodpile',c.x-16+i*4,c.y-10,0) for i in range(4)]
    g=area('court_d',15124,6830)['g'];K=[b for b in BL if b['k']=='kiln' and b['g'].intersects(g)][1:];BL[:]=[b for b in BL if b not in K];nopt(g);c=g.centroid
    for i in range(3): bl(c.x-14,c.y-10+i*8,17,3.4,.05,'gable','#cfa876','shed',None,'晒坯的长棚');[pt('pot',c.x-21+j*3,c.y-6+i*8,0,.8) for j in range(6)]
# ------------------------------------------------ 西湾村: the lane goes behind the slipways
@fix(465)
def _():
    S=[a['g'] for a in AR if a['k']=='deck' and a['g'].distance(Point(3470,10320))<45 and 500<a['g'].area<1200];r=min((r for r in RD if r['c']=='alley'),key=lambda r:r['l'].distance(Point(3480,10300)));U=unary_union(S).convex_hull.buffer(5);l=r['l'];x=l.intersection(U)
    a=l.project(Point(l.intersection(U.exterior).geoms[0]));k=sorted(l.project(p) for p in l.intersection(U.exterior).geoms);a,b=k[0],k[-1];A,B=l.interpolate(a),l.interpolate(b);e=U.exterior;s,t=sorted((e.project(A),e.project(B)));w1=substring(e,s,t);w2=LineString(list(substring(e,t,e.length).coords)+list(substring(e,0,s).coords)[1:])
    land=lambda w:w.intersection(SEA).length/w.length if hasattr(SEA,'area') else 1
    w=max((w1,w2),key=lambda w:(land(w)>.99,-w.length));w=w if Point(w.coords[0]).distance(A)<Point(w.coords[-1]).distance(A) else LineString(list(w.coords)[::-1]);r['l']=LineString(list(substring(l,0,a).coords)[:-1]+list(w.simplify(1.5).coords)+list(substring(l,b,l.length).coords)[1:])
    print('  slip lane',round(l.length),'->',round(r['l'].length))
# ------------------------------------------------ 南角, 染井村: one big drying ground is enough
@fix(498)
def _():
    S=sorted((a for a in AR if a['k']=='shingle' and a['g'].distance(Point(4200,11570))<420 and a['g'].area>800),key=lambda a:a['g'].centroid.y);print('  fish yards',[(round(a['g'].centroid.x),round(a['g'].centroid.y),round(a['g'].area)) for a in S])
    for i,a in enumerate(S[1:]):
        g=a['g'];P=[p for p in PT if g.contains(Point(p[1],p[2]))]
        if i==0:
            n=blob(g.centroid.x,g.centroid.y,19,12,31,amp=.2).intersection(g);keep=[p for p in P if n.buffer(-1.5).contains(Point(p[1],p[2]))];a['g']=n
        else: keep=[];a['k']='meadow';c=g.centroid;[pt('netdry' if 0 else 'fishbox',c.x+R2.uniform(-9,9),c.y+R2.uniform(-9,9),R2.uniform(0,3)) for _ in range(3)]
        ids={id(p) for p in P}-{id(p) for p in keep};PT[:]=[p for p in PT if id(p) not in ids]
# ------------------------------------------------ 温泉谷: a bath house one can reach
@fix(648)
def _():
    r=min((r for r in RD if r['c']=='rural'),key=lambda r:r['l'].distance(Point(11565,4140)));P=[(11531,4071),(11541,4094),(11549,4108)];r['l']=LineString([r['l'].coords[0]]+P[1:]) if math.dist(r['l'].coords[0],P[0])<3 else r['l']
    ar('asphalt',box(11541,4098,11569,4117).buffer(2),pri=1.6);[ar('stall_g',box(11545+i*4.6,4099,11549.4+i*4.6,4105.3),pri=1.8) for i in range(5)];pt('car',11551.8,4102,1.57);pt('car',11561,4102,1.57)
    bl(11528,4135,17,8,1.35,'gable','#8a6a4a','house','更衣和洗身的屋子','先洗干净再下池子。竹篮放衣服，木牌挂手腕。')
    for p in([(11549,4117),(11541,4122),(11535,4130)],[(11534,4142),(11541,4149),(11549,4151),(11556,4150)],[(11562,4149),(11570,4146),(11577,4147)],[(11566,4147),(11564,4154)],[(11571,4145),(11574,4137),(11577,4130)],[(11549,4151),(11547,4162),(11549,4174)],[(11546,4155),(11540,4158)]): rd('path',p,None,2.2)
    ln('hedge',[(11517,4148),(11516,4170),(11534,4176)]);ln('hedge',[(11592,4112),(11613,4132),(11615,4160),(11604,4174)]);[pt('rock',x,y,0,s) for x,y,s in((11586,4133,1),(11552,4147,.8),(11569,4163,.9),(11608,4150,1.1))]
# ------------------------------------------------ 圆角稳稳汽车厂: lanes in the works yard
@fix(700)
def _():
    g=area('yard',11857,6363)['g'];B=unary_union([b['g'].buffer(5) for b in BL if b['g'].intersects(g)]);E=g.buffer(-7);L=E.exterior.buffer(3.6).union(LineString([(11690,6345),(11890,6545)]).buffer(0));C=unary_union([b['g'] for b in BL if b['g'].intersects(g)]).buffer(9).buffer(-1).exterior if 0 else None
    x=E.exterior.buffer(3.6).difference(B)
    for u in poly(x):
        if u.area>120: ar('asphalt',u,pri=3.1)
    for i,q in enumerate(np.arange(0,g.exterior.length,17)):
        p=g.buffer(4).exterior.interpolate(q*1.01);not any(b['g'].distance(p)<4 for b in BL) and not any(r['l'].distance(p)<7 for r in RD if r['l'].distance(p)<8) and pt('round' if i%3 else 'poplar' if 0 else 'round',p.x,p.y,0,.8+.1*(i%3))
# ------------------------------------------------ 风车坡: a service way from mill to mill
@fix(742)
def _():
    M=[(p[1],p[2]) for p in PT if p[0].startswith(('windmill','mill','turbine')) and math.dist(p[1:3],(12860,7480))<260] or [(b['g'].centroid.x,b['g'].centroid.y) for b in BL if b['k'] in('windmill','mill') and b['g'].distance(Point(12860,7480))<260];print('  mills',len(M),collections.Counter(p[0] for p in PT if math.dist(p[1:3],(12860,7480))<200).most_common(8))
    if not M: raise ValueError('no mills found')
    M.sort();mid=[(sum(q[0] for q in M[i:i+3])/len(M[i:i+3]),sum(q[1] for q in M[i:i+3])/len(M[i:i+3])) for i in range(0,len(M),3)];h=min((r for r in RD if r['c'] in('hw','rural','main') and not r.get('tn')),key=lambda r:min(r['l'].distance(Point(m)) for m in(mid[0],mid[-1])));mid=mid if h['l'].distance(Point(mid[0]))<h['l'].distance(Point(mid[-1])) else mid[::-1];q=h['l'].interpolate(h['l'].project(Point(mid[0])));l=LineString([(q.x,q.y)]+mid)
    for _ in range(2): c=list(l.coords);l=LineString([c[0]]+[p for a,b in zip(c,c[1:]) for p in((a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75))]+[c[-1]])
    rd('track',l,'风车坡小路',3.2)
    for m in M+[(12888,7588)]:
        s=l.interpolate(l.project(Point(m)));d=s.distance(Point(m))
        if d>9: rd('track',[(s.x,s.y),(m[0]+(s.x-m[0])*5/d,m[1]+(s.y-m[1])*5/d)],None,2.6)
# ------------------------------------------------ 云端城市: a way to the foot of every bridge tower
@fix(195)
def _():
    n=0;T=[b for b in BL if b['k']=='tower' and '城墙塔楼' in (b.get('n'),b.get('use')) and b['g'].distance(Point(14300,3100))<900]
    for i,b in enumerate(T):
        c=b['g'].centroid;q=[]
        for r in RD:
            if r['c'] in('street','lane','main','ped') and 8<r['l'].distance(c)<95:
                for s in np.arange(0,r['l'].length,4):
                    z=r['l'].interpolate(s);d=z.distance(c)
                    if d<95 and freeway(LineString([z,c]),1.8,(b,)): q.append((d,z.x,z.y))
        b['n']=['看云塔','借风塔','等雨塔','收星塔','歇翅塔','回声塔','晾云塔','问路塔'][i%8];b['use']='绕着里面的木梯上去，从塔顶走吊桥到对面。风大的日子要扶着绳子。'
        if q: d,x,y=min(q);rd('path',[(x,y),(c.x,c.y)],None,2.6);n+=1
    print('  bridge towers',len(T),'with a way',n)
# ------------------------------------------------ 旧城: 城墙根, the lane along the inside of the wall
@fix(32)
def _():
    n=t=0;c=Point(10400,10300);WL=[l['l'] for l in LN if l['k']=='wall' and l['l'].distance(c)<700 and l['l'].length>150];hub=unary_union([b['g'] for b in BL if b['g'].distance(c)<650]).centroid;bt=STRtree([b['g'] for b in BL]);rt=STRtree([r['l'] for r in RD])
    for l in WL:
        for off in(5.2,6.2,7.4):
            cand=[]
            for sd in('left','right'):
                o=l.parallel_offset(off,sd,join_style=1);o=max(getattr(o,'geoms',[o]),key=lambda u:u.length);cand.append(o)
            o=min(cand,key=lambda u:sum(u.interpolate(f,normalized=True).distance(hub) for f in(.2,.5,.8)));X=o.buffer(12);bad=[bt.geometries[i].buffer(2.1) for i in bt.query(X,predicate='intersects')]+[RD[i]['l'].buffer(RD[i]['w']/2+.5) for i in rt.query(o,predicate='intersects') if RD[i]['c'] in CAR and not RD[i].get('tn')]+[g.buffer(1) for g in WG if g.intersects(X)]
            P=[u for u in getattr(o.difference(unary_union(bad)),'geoms',[o.difference(unary_union(bad))]) if u.length>28];L=sum(u.length for u in P)
            if off==5.2 or L>best[0]: best=(L,P)
        for u in best[1]:
            q=list(u.simplify(.3).coords)
            for e in(0,-1):                                   # join the ends to the street or lane beside them
                p=Point(q[e]);z=[(RD[i]['l'].distance(p),i) for i in rt.query(p.buffer(26),predicate='intersects') if RD[i]['c'] in CAR+('ped','path','alley')]
                for d,i in sorted(z):
                    y=RD[i]['l'].interpolate(RD[i]['l'].project(p));s=LineString([p,y])
                    if d<.3: break
                    if freeway(s,1.4): q=[(y.x,y.y)]+q if e==0 else q+[(y.x,y.y)];break
            rd('alley',q,'城墙根',3.2);n+=1;t+=LineString(q).length
    print('  wall lane pieces',n,'metres',round(t))
print('sitefix2',len(_fx),flush=True)
exec(open('/tmp/h/sitefix3.py').read(),dict(globals()))
