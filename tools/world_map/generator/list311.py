# lanes keep their own paving right up to the edge of the bigger road; a row of flat stones runs along that edge
import math,json,sys,pickle
from collections import Counter
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union,linemerge
from shapely.strtree import STRtree
sys.path.insert(0,'/tmp/h')
import surfenc as _se
_S=W['surf'];_pl=lambda g:[u for u in (g.geoms if hasattr(g,'geoms') else [g]) if u.geom_type=='Polygon' and u.area>.05]
def _ls(g):
    if g.is_empty: return []
    g=[u for u in (g.geoms if hasattr(g,'geoms') else [g]) if u.geom_type=='LineString']
    if len(g)>1: g=linemerge(g);g=list(g.geoms) if hasattr(g,'geoms') else [g]
    return g
_t=open('/tmp/h/site/pavedata.js').read();_PV,_=json.JSONDecoder().raw_decode(_t[_t.index('{'):]);_PV=_PV['r']
_Z=_se.zones(RD,_S.get('jz',()));_ZT=STRtree([g for _,g in _Z])
_ml=[[int(k),g] for k,v in _S['m'].items() for g in v];_mt=STRtree([g for _,g in _ml])
def _look(c,x,y):
    if c==5: return 'c5'
    z=next((_Z[int(i)][0] for i in _ZT.query(Point(x,y),predicate='within')),len(_PV)-1);r=_PV[z]['s'];return r[2 if c==1 else 1 if c==2 else 1 if c==3 and r[1][0]=='柏油' else 0]
def _same(a,b):
    A='柏油' if a=='c5' else a[0];B='柏油' if b=='c5' else b[0]
    if A=='柏油' and B=='柏油': return True
    if a=='c5' or b=='c5' or A!=B: return False
    h=lambda v:[int(v[i:i+2],16) for i in(1,3,5)];return math.dist(h(a[3][0]),h(b[3][0]))<26
_RK={'hw':6,'ramp':6,'main':5,'rural':4,'street':3,'lane':2,'alley':1}
_rd=[r for r in RD if r['c'] in _RK and not r.get('gone') and not r.get('tn') and r['l'].length>2];_rt=STRtree([r['l'] for r in _rd])
_jobs=[];_n=Counter()
_SHELL=box(5480,15720,6170,16300)                                   # waits for the road changes that come from the 3D side
for _i,l in enumerate(_S['bo']):
    if not globals().get('SHELL_TOO') and l.intersects(_SHELL): _n['贝壳岛 waits']+=1;continue
    a,b=l.coords[0],l.coords[-1];h=math.dist(a[:2],b[:2]) or 1;d=(-(b[1]-a[1])/h,(b[0]-a[0])/h);o=l.interpolate(.5,normalized=True);v=[]
    for s in(1,-1): v.append(next(((int(i),(o.x+d[0]*s*f,o.y+d[1]*s*f)) for f in(1,2.5,4) for i in _mt.query(Point(o.x+d[0]*s*f,o.y+d[1]*s*f),predicate='within')),None))
    if None in v or _ml[v[0][0]][0]==_ml[v[1][0]][0]: _n['one side only or same level']+=1;continue
    s=1
    if _ml[v[0][0]][0]>_ml[v[1][0]][0]: v=v[::-1];s=-1
    (m,pm),(j,pj)=v
    if _same(_look(_ml[m][0],*pm),_look(_ml[j][0],*pj)): _n['looks the same']+=1;continue
    _jobs.append((_i,l,o,m,j,(-d[0]*s,-d[1]*s)))                      # last: towards the bigger road
_RB=[(q[0],q[1],q[2]) for q in W['mini']]+[(q['x'],q['y'],q['半径']) for q in W['rbt']]
_jl=[q[1] for q in _jobs];_jt=STRtree(_jl);_stay=[];_drop=set();_FL=_S.setdefault('fl',[]);_moved=[]
def _cross(r,o,R=30):
    return any(r['l'].crosses(_jl[int(k)]) or r['l'].distance(_jl[int(k)])<.05 for k in _jt.query(o.buffer(R),predicate='intersects'))
for _i,l,o,m,j,d in _jobs:
    near=[_rd[int(k)] for k in _rt.query(o.buffer(26),predicate='intersects')]
    mi=[r for r in near if r['l'].distance(l)<.4]
    if not mi: _n['no road over the band']+=1;continue
    lo=min(mi,key=lambda r:r['l'].distance(o));J=_ml[j][1]
    if J is None: continue
    bg=[]
    for r in near:
        if any(r is q for q in mi) or _RK[r['c']]<_RK[lo['c']]: continue
        if _RK[r['c']]==_RK[lo['c']] and _cross(r,o): continue
        u=r['l'].intersection(o.buffer(26))
        if u.length>6 and u.intersection(J).length>.6*u.length: bg.append(r)
    if not bg: _n['no bigger road there']+=1;continue
    bands=[]
    for r in bg:                                                       # the true half width, measured away from the junction
        L=r['l'];h0=r['w']/2;c0=L.project(o);q=[]
        for e in range(12,40,2):
            for sg in(1,-1):
                t=c0+sg*e
                if not 1<t<L.length-1: continue
                A,B=L.interpolate(t-.5),L.interpolate(t+.5);n=(-(B.y-A.y),B.x-A.x);p=L.interpolate(t)
                if (o.x-p.x)*n[0]+(o.y-p.y)*n[1]<0: n=(-n[0],-n[1])
                x=[u for u in _ls(LineString([(p.x,p.y),(p.x+n[0]*(h0+6),p.y+n[1]*(h0+6))]).intersection(J)) if u.distance(p)<.1]
                if x and h0-.6<x[0].length<h0+1.6: q.append(x[0].length)
        q.sort();h=q[len(q)//2] if q else h0
        g_=L.buffer(h,cap_style=2)
        for z,z2 in((L.coords[0],L.interpolate(min(6,L.length))),(L.coords[-1],L.interpolate(max(0,L.length-6)))):   # round only where the road goes on
            for r2 in bg:
                if r2 is r: continue
                M2=r2['l'];t2=M2.project(Point(z))
                if M2.distance(Point(z))<.6 and (t2<.6 or t2>M2.length-.6):
                    q2=M2.interpolate(min(6,M2.length)) if t2<.6 else M2.interpolate(max(0,M2.length-6));u1=(z[0]-z2.x,z[1]-z2.y);u2=(q2.x-z[0],q2.y-z[1]);c2=(u1[0]*u2[0]+u1[1]*u2[1])/((math.hypot(*u1)*math.hypot(*u2)) or 1)
                    if c2>.6: g_=g_.union(Point(z).buffer(min(h,r2['w']/2)))
        bands.append(g_)
    if any(math.dist((o.x,o.y),(x,y))<r+20 for x,y,r in _RB): _n['ring, stays']+=1;continue
    J0=J;al_=list(range(len(bg)));cs=[al_]+([[k for k in al_ if k!=z] for z in al_] if len(al_)>1 else [])+([[z] for z in al_] if len(al_)>2 else []);ok=None;why=''
    for cand in cs:                                                    # a stub that ends here must not make a tooth in the edge: the straightest edge wins
        bset=[bands[k] for k in cand];rset=[bg[k] for k in cand]
        B=unary_union(bset)
        # the bigger road has to go on to both sides; where it ends in the junction the whole junction keeps one paving
        ctr=min((r['l'].interpolate(r['l'].project(o)) for r in bg),key=lambda p:p.distance(o));ray=LO_=LineString([(o.x,o.y),(o.x+d[0]*24,o.y+d[1]*24)]);th=[ray.intersection(r['l']) for r in rset];th=[t.centroid for t in th if not t.is_empty]
        if th: ctr=min(th,key=lambda p:p.distance(o))
        ring=ctr.buffer(11).exterior;arms=[u for u in _ls(ring.intersection(B)) if u.length>2]
        ang=[math.atan2(u.centroid.y-ctr.y,u.centroid.x-ctr.x) for u in arms]
        if len(arms)<2 or max(abs((p_-q_+math.pi)%(2*math.pi)-math.pi) for p_ in ang for q_ in ang)<1.9: why='bigger road ends there, stays';continue
        LO=unary_union([q['l'] for q in mi]).intersection(o.buffer(36))
        X=J.intersection(o.buffer(36)).difference(B).intersection(LO.buffer(lo['w']/2+20,cap_style=2))
        hp=Polygon([(o.x+d[0]*a+d[1]*b,o.y+d[1]*a-d[0]*b) for a,b in((-.3,-25),(-.3,25),(34,25),(34,-25))]);X=X.intersection(hp)
        X=X.buffer(-.25).buffer(.25,join_style=2).intersection(X);X=[u for u in _pl(X) if u.distance(l)<.4 and u.boundary.intersection(l.buffer(.4)).length>l.length*.4]
        if not X: why='already at the edge';continue
        X=unary_union(X)
        for g in _pl(J.intersection(o.buffer(45)).difference(B.buffer(.12)).difference(X.buffer(.01))):          # what is left beside the mouth belongs to it as well
            if 1<g.area<160 and g.distance(X)<.1 and g.boundary.intersection(X.buffer(.1)).length>1.2 and not any(_rd[int(k)]['l'].intersection(g).length>4 for k in _rt.query(g,predicate='intersects') if not any(_rd[int(k)] is q for q in mi)): X=unary_union([X,g.buffer(.02)])
        X=unary_union([X,J.intersection(X.buffer(.16)).difference(B)]);E=[u for u in _ls(X.boundary.intersection(B.boundary.buffer(.03)).simplify(.02)) if u.length>1.5]
        if not E: why='mouth does not reach the big road';print('   no reach',round(o.x),round(o.y),lo['c'],[r['c'] for r in rset]);continue
        dep=max(0,max(o.distance(u) for u in E))
        if min(o.distance(u) for u in E)>26: why='too long a mouth';continue
        st=min(math.dist(u.coords[0],u.coords[-1])/u.length for u in E)
        J1=J.difference(X.buffer(.01));op=X.boundary.intersection(J1.buffer(.06)).difference(unary_union(E).buffer(.35))
        if op.length>1.6: why='paving would meet without a row of stones';continue
        if ok is None or st>ok[0]+.01: ok=(st,X,E)
        if st>.97: break
    if ok is None or ok[0]<.93: _n['stays: '+(why or 'edge would not be straight')]+=1;_stay.append((round(o.x),round(o.y)));continue
    st,X,E=ok
    _ml[j][1]=[*_pl(J.difference(X.buffer(.01)))]
    big=max(_ml[j][1],key=lambda g:g.area)
    for g in _ml[j][1]:
        if g is not big:
            if g.area<12: X=unary_union([X,g.buffer(.02)])
            else: _ml.append([_ml[j][0],g])
    _ml[j][1]=big;_ml[m][1]=unary_union([_ml[m][1],X.buffer(.02),l.buffer(.05)]).buffer(.02).buffer(-.02)
    _FL+=[LineString([(c[0],c[1]) for c in u.coords]) for u in E];_drop.add(_i);_moved.append((X,E,lo,o,d));_n['done']+=1
_AL=STRtree(_FL);print('meets without a band',[(round(x),round(y),round(L,1)) for x,y,L in []]);print('paving of lanes up to the big road',dict(_n))
_new={}
for k,g in _ml: _new.setdefault(k,[]).extend(_pl(g))
for k in list(_S['m']): _S['m'][k][:]=_new.get(int(k),[])
_S['bo'][:]=[l for i,l in enumerate(_S['bo']) if i not in _drop]
# no painted lines on the lane's own stones
_X=unary_union([q[0].buffer(-.15) for q in _moved]);_XT=STRtree(_pl(_X));_XP=_pl(_X);_mk=[];_c=0
for q in _S['mk']:
    h=[_XP[int(k)] for k in _XT.query(q[1],predicate='intersects')]
    if not h: _mk.append(q);continue
    g=q[1].difference(unary_union(h));_c+=q[1].length-g.length;_mk+=[(q[0],u,*q[2:]) for u in _ls(g) if u.length>1]
_S['mk'][:]=_mk;print('painted lines taken off the stones',round(_c),'m')
# give-way marks stand at the new edge
_y=_fl=_lf=0;_zb=[Point(p[1],p[2]) for p in PT if str(p[0]).startswith('zeb')];_zt=STRtree(_zb);_mx=STRtree([q[0] for q in _moved])
for i,p in enumerate(PT):
    if p[0]!='yield': continue
    P=Point(p[1],p[2]);f=(math.sin(p[3]),-math.cos(p[3]))                # the broken line is on this side
    own=min((_rd[int(k)] for k in _rt.query(P.buffer(4),predicate='intersects')),key=lambda r:r['l'].distance(P),default=None)
    if own is None: continue
    q=[]
    for s in(1,-1):
        y=LineString([(P.x+f[0]*s*.2,P.y+f[1]*s*.2),(P.x+f[0]*s*18,P.y+f[1]*s*18)])
        q.append(min((P.distance(y.intersection(_rd[int(k)]['l'])) for k in _rt.query(y,predicate='intersects') if _rd[int(k)] is not own and _RK[_rd[int(k)]['c']]>=_RK[own['c']]),default=99))
    rot=p[3];s=1
    rg=[(x,y) for x,y,r_ in _RB if math.dist((P.x,P.y),(x,y))<r_+16]
    if rg: q=[1,0] if (rg[0][0]-P.x)*f[0]+(rg[0][1]-P.y)*f[1]<0 else [0,1]
    if q[1]<q[0]-1: rot=p[3]+math.pi;s=-1;_fl+=1                        # line at the bigger road, teeth towards the one who waits
    f=(f[0]*s,f[1]*s);t=0
    c=[int(k) for k in _mx.query(P,'dwithin',distance=16)]
    if c:
        E=_moved[min(c,key=lambda k:_moved[k][0].distance(P))][1];ray=LineString([(P.x-f[0]*3,P.y-f[1]*3),(P.x+f[0]*16,P.y+f[1]*16)])
        d=[ray.project(ray.intersection(u).centroid)-3 for u in E if not ray.intersection(u).is_empty]
        if d:
            t=min(d)-1.5
            if t>2 and any(_zb[int(k)].distance(LineString([(P.x,P.y),(P.x+f[0]*t,P.y+f[1]*t)]))<4 for k in _zt.query(ray.buffer(5))): t=0
            if abs(t)>.3: _y+=1
    nx,ny=P.x+f[0]*t,P.y+f[1]*t;w=own['w'];sc=max(.5,min(1.,(w/2-.35)/3.4)) if not own.get('oneway') and not own.get('ow') else p[4]
    if w>=4 and not own.get('oneway') and not own.get('ow'):           # one keeps left: the marks lie on the left half of the one who waits
        c_=own['l'].project(Point(nx,ny));A,B_=own['l'].interpolate(max(0,c_-1)),own['l'].interpolate(min(own['l'].length,c_+1));u=(B_.x-A.x,B_.y-A.y);h=math.hypot(*u) or 1;u=(u[0]/h,u[1]/h)
        if u[0]*f[0]+u[1]*f[1]<0: u=(-u[0],-u[1])
        if u[0]*f[0]+u[1]*f[1]>.7:
            m_=own['l'].interpolate(c_);k_=(nx-m_.x)*u[0]+(ny-m_.y)*u[1];nx,ny=m_.x+u[0]*k_+u[1]*w/4,m_.y+u[1]*k_-u[0]*w/4;rot=math.atan2(u[0],-u[1]);_lf+=1
    PT[i]=(p[0],nx,ny,rot,sc,*p[5:])
for i,p in enumerate(PT):
    if p[0]=='yield' and math.dist(p[1:3],(24351,13443))<5 and -math.cos(p[3])>0: PT[i]=(p[0],p[1],p[2],p[3]+math.pi,*p[4:]);print('one turned by hand')   # one curve of the same road, no other road to go by
print('turned round',_fl,'on the left half',_lf);print('give-way marks moved',_y,'flat stones',len(_FL),round(sum(u.length for u in _FL)))
pickle.dump([(o.x,o.y,lo['c'],X.area,[e.length for e in E]) for X,E,lo,o,d in _moved],open('/tmp/bt/mouths.pkl','wb'));pickle.dump(_stay,open('/tmp/bt/stay.pkl','wb'))

# ---- back yards: fences leave the small paths open, gates open onto something, nothing stands on a path
_FT=_S['f'];_ft=STRtree(_FT);_cn=Counter();_add=[];_gt=[Point(p[1],p[2]) for p in PT if p[0]=='bgate']
_YB=unary_union([g.buffer(60) for g in _gt]) if 0 else None;_gT=STRtree(_gt)
_rp=[r['l'] for r in RD if r['c'] in('path','alley','trail') and not r.get('gone')];_rT=STRtree(_rp);_FENCE={'fence','hedge','lowwall','whitewall','mudwall','moorl','rope','wall','wall2','stonewall','adobewall'}
def _swap(i,parts):
    k=LN[i];parts=[u for u in parts if u.length>.35]
    if parts: LN[i]={**k,'l':parts[0]};_add.extend({**k,'l':u} for u in parts[1:])
    else: LN[i]={**k,'l':LineString([(0,0),(0,.01)])}
for i,k in enumerate(LN):
    if k['k']!='fence' or len(k)>2 or k['l'].length>60: continue
    l=k['l']
    if not len(_gT.query(l,'dwithin',distance=45)): continue
    cut=[]
    for q in _ft.query(l,predicate='intersects'):
        g=_FT[int(q)];x=l.intersection(g)
        if x.length<.5: continue
        for u in _ls(x):                                               # through the path, not along its edge
            m=u.interpolate(.5,normalized=True);a,b=u.coords[0],u.coords[-1];h=math.dist(a[:2],b[:2]) or 1;n=(-(b[1]-a[1])/h,(b[0]-a[0])/h)
            z=[g.buffer(.05).intersection(LineString([(m.x,m.y),(m.x+n[0]*s*1.2,m.y+n[1]*s*1.2)])).length for s in(1,-1)]
            if min(z)>.45 or len(_rT.query(u.buffer(.05),predicate='intersects')): cut.append(u.buffer(.2,cap_style=3))
    for q in _rT.query(l,predicate='intersects'):
        for pt in getattr(_rp[int(q)].intersection(l),'geoms',[_rp[int(q)].intersection(l)]):
            if pt.geom_type=='Point': cut.append(pt.buffer(1.25))
    if cut: _swap(i,_ls(l.difference(unary_union(cut))));_cn['fence opened for a path']+=1
LN.extend(_add);_add=[]
_PK=[a['g'] for a in AR if a['k']=='pkwalk' and len(_gT.query(a['g'],'dwithin',distance=30))];_pt=STRtree(_PK);_pw=_S['w'];_wT=STRtree(_pw);_ext=[]
for i,k in enumerate(LN):
    if k['k']!='fence' or len(k)>2: continue
    l=k['l'];cut=[]
    for q in _pt.query(l,'dwithin',distance=.4):
        g=_PK[int(q)];B=g.buffer(.4,join_style=2)
        for u in _ls(l.intersection(B)):
            if not 1<u.length<5.6: continue
            m=u.interpolate(.5,normalized=True);a,b=u.coords[0],u.coords[-1];h=math.dist(a[:2],b[:2]) or 1
            if h<1: continue
            n=(-(b[1]-a[1])/h,(b[0]-a[0])/h);rim=[g.intersection(LineString([(m.x,m.y),(m.x+n[0]*s*5,m.y+n[1]*s*5)])).length for s in(1,-1)]
            if max(rim)<2.2: continue                                    # beside the path, not across it
            cut.append(u.buffer(.12,cap_style=3));_cn['fence opened for a path']+=1
            if min(rim)>1.5: continue
            sg=1 if rim[0]<rim[1] else -1;ray=LineString([(m.x,m.y),(m.x+n[0]*sg*5,m.y+n[1]*sg*5)])
            H=[g2 for T2,L2 in((_wT,_pw),(_ft,_FT)) for g2 in (L2[int(z)] for z in T2.query(ray,predicate='intersects'))]
            if H:
                d=min(ray.intersection(g2).distance(m) for g2 in H)
                if d>.25: _ext.append(Polygon([(a[0]-n[0]*sg*.5,a[1]-n[1]*sg*.5),(b[0]-n[0]*sg*.5,b[1]-n[1]*sg*.5),(b[0]+n[0]*sg*(d+.15),b[1]+n[1]*sg*(d+.15)),(a[0]+n[0]*sg*(d+.15),a[1]+n[1]*sg*(d+.15))]))
    for q in _pt.query(l,'dwithin',distance=.4):                      # where a yard path and a lane run together no fence stands between them
        for z in _ft.query(l,'dwithin',distance=.4):
            x=l.intersection(_PK[int(q)].buffer(.45)).intersection(_FT[int(z)].buffer(.45))
            for u in _ls(x):
                if u.length>1: cut.append(u.buffer(.12,cap_style=3));_cn['fence between two paths opened']+=1
    if cut: _swap(i,_ls(l.difference(unary_union(cut))))
LN.extend(_add);_add=[]
_solid=STRtree([b['g'] for b in BL]);_ext=[g for g in _ext if g.is_valid and not len(_solid.query(g,predicate='intersects'))]
_pi=next(a for a in AR if a['k']=='pkwalk');AR.extend({**_pi,'g':g} for g in _ext);_cn['paths led on to the pavement']=len(_ext)
_fi=[i for i,k in enumerate(LN) if k['k'] in _FENCE];_fT=STRtree([LN[i]['l'] for i in _fi]);_bT=STRtree([b['g'] for b in BL]);_open={};_out=set();_shut=[]
for i,p in enumerate(PT):
    if p[0]!='bgate': continue
    o=p[3]+math.pi/2;c,s=math.cos(o),math.sin(o);G=Point(p[1],p[2]);bad=0
    for sg in(1,-1):
        ray=LineString([(p[1]+c*sg*.45,p[2]+s*sg*.45),(p[1]+c*sg*1.6,p[2]+s*sg*1.6)])
        if len(_bT.query(ray,predicate='intersects')): bad=1;break
        for q in _fT.query(ray,predicate='intersects'): _open.setdefault(_fi[int(q)],[]).append(ray.interpolate(ray.project(LN[_fi[int(q)]]['l'].intersection(ray).centroid)).buffer(.95))
    if bad: _out.add(i);_shut.append(dict(k='fence',l=LineString([(p[1]-s*.85,p[2]+c*.85),(p[1]+s*.85,p[2]-c*.85)])));_cn['gate against a house taken out']+=1
for i,v in _open.items(): _swap(i,_ls(LN[i]['l'].difference(unary_union(v))));_cn['fence opposite a gate opened']+=1
LN.extend(_add);LN.extend(_shut)
_NK={'gasb','cartons','chairs2','seat_b','seat_c','seat_d','hosec','mops','crst','bik2','bik3','lean','washtub','herbs','acfl','boxes','dolly','bins2','stump3','potrow','birdt','sacks','pottedtree','greens','flpot','crate'}
for i,p in enumerate(PT):
    if p[0] in _NK and len(_gT.query(Point(p[1],p[2]),'dwithin',distance=45)):
        if any(_FT[int(q)].buffer(-.2).contains(Point(p[1],p[2])) for q in _ft.query(Point(p[1],p[2]),predicate='within')) or any(_PK[int(q)].buffer(-.15).distance(Point(p[1],p[2]))<.35 for q in _pt.query(Point(p[1],p[2]),'dwithin',distance=.3)): _out.add(i);_cn['off the path']+=1
PT[:]=[p for i,p in enumerate(PT) if i not in _out];_fT=STRtree([k['l'] for k in LN if k['k'] in _FENCE]);n0=len(PT);PT[:]=[p for p in PT if not(p[0]=='bgate' and not len(_fT.query(Point(p[1],p[2]),'dwithin',distance=1.4))) and not('barrel' in str(p[0]) and min(math.dist(p[1:3],c) for c in((9037,7355),(27007,9344)))<2.5)];_cn['lone gates and two barrels away']=n0-len(PT);print('yards',dict(_cn))
# ---- designed shops whose stalls left no room to walk: the house stands back, the ground in front becomes pavement
from shapely.affinity import translate as _tr
_SB=[(4544,2.),(11062,2.5)]
for i,B in _SB:
    b=BL[i];o=b['g'];a=b['dr'][0];f=(math.cos(a),math.sin(a));dx,dy=-f[0]*B,-f[1]*B;n=_tr(o,dx,dy)
    near=[round(q['g'].distance(n),2) for q in BL if q is not b and q['g'].distance(n)<4]
    w=max(math.dist(o.exterior.coords[0],o.exterior.coords[1]) if abs((o.exterior.coords[1][0]-o.exterior.coords[0][0])*f[0]+(o.exterior.coords[1][1]-o.exterior.coords[0][1])*f[1])<1 else math.dist(o.exterior.coords[1],o.exterior.coords[2]),4)
    b['g']=n;b['parts']=[(p[0]+dx,p[1]+dy,*p[2:]) for p in b['parts']];d0=b['door'];b['door']=(d0[0]+dx,d0[1]+dy)
    fore=_tr(o,0,0).difference(n).union(LineString([(d0[0]-f[1]*(w/2-.05),d0[1]+f[0]*(w/2-.05)),(d0[0]+f[1]*(w/2-.05),d0[1]-f[0]*(w/2-.05))]).buffer(.6,cap_style=2))
    fore=fore.buffer(.02).difference(unary_union([q['g'] for q in BL if q['g'].distance(o)<4]+[g for v in _S['m'].values() for g in v if g.distance(o)<4]+[g for g in _S['w'] if g.distance(o)<4]))
    fore=[u for u in _pl(fore) if u.area>.3];hit=[g for g in _S['w'] if any(u.distance(g)<.1 for u in fore)]
    _S['w'][:]=[g for g in _S['w'] if not any(g is h for h in hit)];_S['w'].extend(_pl(unary_union([*hit,*[u.buffer(.03,join_style=2) for u in fore]]).buffer(.01).buffer(-.01).difference(n)))
    for a_ in AR:
        if a_['k'] in('garden','court','court_d','lawn') and a_['g'].intersects(n.union(unary_union(fore))): a_['g']=max(_pl(a_['g'].difference(n.union(unary_union(fore)).buffer(.02))),key=lambda g:g.area)
    for k,p in enumerate(PT):
        P=Point(p[1],p[2])
        if str(p[0]).startswith('sr_') and P.distance(Point(d0))<.6 or (o.contains(P) and p[0]!='tactile'): PT[k]=(p[0],p[1]+dx,p[2]+dy,*p[3:])
    for q in W['pois']:
        if o.contains(Point(q['x'],q['y'])): q['x']+=dx;q['y']+=dy
    F=[l for l in LN if l['l'].distance(n)<.02 and l['l'].length>.1]
    for l in F: u=_ls(l['l'].difference(n.buffer(.1)));l['l']=max(u,key=lambda q:q.length) if u else LineString([(0,0),(0,.01)])
    print('shop back',i,b.get('n'),B,'neighbours',near,'things under it',[p[0] for p in PT if n.buffer(-.1).contains(Point(p[1],p[2])) and not str(p[0]).startswith('sr_')],'lines',len(F),'on lane',round(n.intersection(unary_union([g for g in _S['f'] if g.distance(n)<1] or [Point(0,0)])).area,1))
# three give-way marks by hand: at the mouth of 北坡路, on the left half at (24351,13443), and the one on 贝壳岛 as it was
_H=json.load(open('/tmp/h/yield311.json'));_h=0
for i,p in enumerate(PT):
    if p[0]=='yield':
        for o_,n_ in _H:
            if math.dist(p[1:3],o_)<.12: PT[i]=(*n_,*p[5:]);_h+=1
print('marks by hand',_h)
