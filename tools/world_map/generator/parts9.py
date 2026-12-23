# names on orchards and gardens, shown once the plants can be told apart; the last kinds of the fruit sections (exec'd at the end of final.py)
_n9=0;_pl9=[]
for a in areas:
    if a['k']=='orch':
        f=a.get('fr') or {'苹果':'apple','樱桃':'cherry'}.get(a.get('t'),'apple');a['k']='fr_'+f;a.setdefault('t',FRUIT[f][0]);a.setdefault('d',FRUIT[f][1])
    elif a['k']=='palmgrove': a['k']='fr_'+(a.get('fr') or 'coco');a['t'],a['d']=FRUIT['coco'] if a['k']=='fr_coco' else ('椰子苗','从落地的椰子里长出来，一年后移到大园子里。')
    elif a['k'] in('vine',): a.setdefault('t','葡萄');a.setdefault('d','旧城的酒都是用这一坡葡萄酿的。')
    elif a['k'].startswith('date'): a.setdefault('t','椰枣')
    else: continue
    q=a['g'].representative_point();c=a['g'].centroid;c=c if a['g'].buffer(-3).contains(c) else q;s=a['g'].area
    if s<700 or any(t==a['t'] and math.dist((c.x,c.y),z)<(74 if a['k'][:2]=='fr' else 130) for t,z in _pl9): continue
    _pl9.append((a['t'],(c.x,c.y)));labels.append(dict(c='part',t=a['t'],x=c.x,y=c.y,z=1.5 if a['k'][:2]=='fr' else 2.2));_n9+=1
print('fruit names',_n9)
# ---- every ferry line ends at the head of a quay, with a small ferry lying there
_pr=[a for a in areas if a['k']=='pier'];_done=[]
def _head(p):
    c=[];_dm=min((a['g'].distance(p) for a in _pr),default=999)
    for a in _pr:
        if _dm<270 and a['g'].distance(p)<_dm+45:
            for q in a['g'].exterior.coords: c.append((LAND.distance(Point(q))-.6*p.distance(Point(q)),q))
    return max(c)[1] if c and max(c)[0]>-150 else None
for l in lines:
    if l['k']!='ferry': continue
    cs=list(l['l'].coords)
    for e in(0,-1):
        p=Point(cs[e])
        if p.distance(Point(PL['欧洲旧城区'].ferry))<60 or p.distance(Point(PL['欧洲旧城区'].lead[0]))<60: continue
        if any(p.distance(Point(d))<60 for d,_ in _done): h=next(h for d,h in _done if p.distance(Point(d))<60)
        else:
            h=_head(p)
            if h is None:
                bd=min(getattr(LAND.boundary,'geoms',[LAND.boundary]),key=lambda g:g.distance(p));s=bd.interpolate(bd.project(p));d=s.distance(p);u=((p.x-s.x)/d,(p.y-s.y)/d);h=(s.x+u[0]*46,s.y+u[1]*46)
                area('pier',LineString([(s.x-u[0]*9,s.y-u[1]*9),h]).buffer(2.2,cap_style=2));area('pier',Point(h).buffer(6,cap_style=3))
                rr=[r for r in roads if r['c'] not in('ghost',) and r['l'].distance(s)<500]
                if rr:
                    r=min(rr,key=lambda r:r['l'].distance(s));z=r['l'].interpolate(r['l'].project(s));m=((s.x+z.x)/2+(z.y-s.y)*.13,(s.y+z.y)/2-(z.x-s.x)*.13)
                    roads.append(dict(c='path',n='码头小径',l=LineString(smooth([(s.x-u[0]*8,s.y-u[1]*8),m,(z.x,z.y)],8)),w=2.6,isl=r.get('isl',1),br=[],tn=[]))
                poi('ferry','渡轮小码头',h[0],h[1],'渡轮靠岸的地方，每班船都会等一等跑过来的人。',2);print('new quay',[round(v) for v in h],round(d))
            _done.append((tuple(p.coords[0]),h))
        n=[c for c in cs if math.dist(c,h)>70];q=n[0] if e==0 else n[-1];t=(q[0]-h[0],q[1]-h[1]);k=math.hypot(*t);t=(t[0]/k,t[1]/k)
        b=(h[0]+t[0]*9,h[1]+t[1]*9);cs=[b]+n if e==0 else n+[b]
        print('ferry end',l.get('n'),[round(v) for v in h])
    l['l']=LineString(cs)
for _,h in _done:
    if any(p[0][:5]=='ferry' and math.dist(p[1:3],h)<45 for p in pts): continue
    #                    # a boat alongside
    w=min((a for a in _pr+[a for a in areas if a['k']=='pier'][-2:]),key=lambda a:a['g'].distance(Point(h)))
    for g in range(0,360,20):
        a_=math.radians(g);c=(h[0]+math.cos(a_)*13,h[1]+math.sin(a_)*13);bx=affinity.rotate(affinity.translate(box(-10,-3.6,10,3.6),*c),math.degrees(a_)+90)
        if not bx.intersects(LAND) and not any(bx.intersects(a['g']) for a in areas if a['k'] in('pier','quay','raft') and a['g'].distance(Point(h))<60) and not any(math.dist(p[1:3],c)<9 for p in pts): 
            pt('ferryboat_s',c[0],c[1],a_+math.pi/2,1);break
# ---- the last sharp corner between two highways becomes one bend; the dam road loses its kinks; ferries leave the laver nets a channel; hedges stop at walls and water
_hh=[r for r in roads if r['c']=='hw']
for i_,r in enumerate(_hh):
    for q in _hh[i_+1:]:
        for a_ in(0,-1):
            for b_ in(0,-1):
                P0=r['l'].coords[a_]
                if math.dist(P0,q['l'].coords[b_])>1 or r['l'].length<300 or q['l'].length<300: continue
                D_=95;p1=r['l'].interpolate(D_ if a_==0 else r['l'].length-D_);p2=q['l'].interpolate(D_ if b_==0 else q['l'].length-D_)
                v1=(p1.x-P0[0],p1.y-P0[1]);v2=(p2.x-P0[0],p2.y-P0[1]);co=(v1[0]*v2[0]+v1[1]*v2[1])/math.hypot(*v1)/math.hypot(*v2)
                if co<-.8 or any(z is not r and z is not q and z['c']=='hw' and z['l'].distance(Point(P0))<3 for z in roads): continue
                cv=lambda t:((1-t)**2*p1.x+2*t*(1-t)*P0[0]+t*t*p2.x,(1-t)**2*p1.y+2*t*(1-t)*P0[1]+t*t*p2.y);c1=[cv(t) for t in np.linspace(0,.5,8)];c2=[cv(t) for t in np.linspace(1,.5,8)]
                for z,e,c in((r,a_,c1),(q,b_,c2)):
                    b=substring(z['l'],D_,z['l'].length) if e==0 else substring(z['l'],0,z['l'].length-D_);z['l']=LineString(c[::-1]+list(b.coords)[1:]) if e==0 else LineString(list(b.coords)[:-1]+c)
                for z in roads:
                    if z['c'] in('trail','path','rural','track') and Point(z['l'].coords[0]).distance(Point(P0))<4: z['l']=LineString([cv(.5)]+list(z['l'].coords)[1:])
                print('hw bend',r['n'],q['n'],[round(v) for v in P0])
for r in roads:
    if r['n']=='水坝路':
        a=np.array([r['l'].interpolate(d).coords[0] for d in np.linspace(0,r['l'].length,int(r['l'].length/6))]);g_=ndi.gaussian_filter1d(a,5,axis=0,mode='nearest');g_[0],g_[-1]=a[0],a[-1];k=np.minimum(1,np.minimum(np.arange(len(a)),np.arange(len(a))[::-1])/7)[:,None];r['l']=LineString(a*(1-k)+g_*k)
_fl=unary_union([l['l'].buffer(17) for l in lines if l['k']=='ferry']);_n=len(pts);pts[:]=[p for p in pts if not(p[0] in('kelp','raft_w') and _fl.intersects(Point(p[1],p[2])))];print('nets off the ferry way',_n-len(pts))
_bg9=STRtree([b['g'].buffer(1.2) for b in blds]);_wg9=STRtree([a['g'].buffer(.6) for a in areas if a['k'] in('water','canal')]);_n=len(pts)
_bf9=STRtree([l['l'].buffer(2.2) for l in lines if l['k'] in('canal','brook','stream')])
pts[:]=[p for p in pts if not(p[0] in('hedgeb','bush','shrub','hedge','round') and any(len(t.query(Point(p[1],p[2]),predicate='intersects')) for t in(_bg9,_wg9,_bf9)))];print('bushes off walls',_n-len(pts))
