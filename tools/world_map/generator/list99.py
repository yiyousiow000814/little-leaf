# lookouts and decks: the path ends at the edge of the boards; bare lookouts get a rail, seats, a telescope, lamps
_D99=[a for a in AR if a['k']=='deck' and a['g'].area>60];_dt=_T48([a['g'] for a in _D99]);_c99=__import__('collections').Counter()
def _cut99(l):
    z=[_D99[int(i)]['g'] for i in _dt.query(l,predicate='intersects')]
    z=[d for d in z if d.buffer(-.4).contains(Point(l.coords[0]))!=d.buffer(-.4).contains(Point(l.coords[-1]))]
    if not z: return None
    u=l.difference(unary_union([d.buffer(-.15) for d in z]));u=max(getattr(u,'geoms',[u]),key=lambda q:q.length);return u if u.length>1 else None
_cz=[]
for r in RD:
    if r['c'] in('path','steps','step','trail') or r['w']<=3.2:
        u=_cut99(r['l'])
        if u is not None and u.length<r['l'].length-.3 and r['l'].length-u.length<16:
            _cz.append((r['l'].difference(u.buffer(.01)),r['w']));r['l']=u;_c99['path cut']+=1
_zz=[l.buffer(w/2+1) for l,w in _cz];_zt=_T48(_zz)
F=S['f']
for i,g in enumerate(F):
    if not hasattr(g,'area') or g.geom_type not in('Polygon','MultiPolygon'): continue
    for j in _zt.query(g,predicate='intersects'):
        d=[_D99[int(k)]['g'] for k in _dt.query(_zz[int(j)],predicate='intersects')]
        if d:
            n=g.difference(unary_union(d).intersection(_zz[int(j)]).buffer(-.05));n=max(getattr(n,'geoms',[n]),key=lambda q:q.area)
            if n.area<g.area-.2: F[i]=g=n;_c99['surface cut']+=1
_P99=_T48([Point(p[1:3]) for p in PT])
def _look99(X,Y,scope=True,rail=True):
    a=min(_D99,key=lambda a:a['g'].distance(Point(X,Y)));D=a['g'];R=D.minimum_rotated_rectangle;c=list(R.exterior.coords);e=max(((c[i],c[i+1]) for i in range(2)),key=lambda t:math.dist(*t));A=math.atan2(e[1][1]-e[0][1],e[1][0]-e[0][0]);L=math.dist(*e)/2;H=min(math.dist(c[0],c[1]),math.dist(c[1],c[2]))/2;m=R.centroid
    W_=[r for r in RD if r['l'].distance(D)<1.6];q=min((Point(p) for r in W_ for p in(r['l'].coords[0],r['l'].coords[-1])),key=lambda p:p.distance(D),default=Point(m.x-9,m.y))
    f=lambda u,v:(m.x+u*math.cos(A)-v*math.sin(A),m.y+u*math.sin(A)+v*math.cos(A))
    s=1 if math.dist(f(0,H),(q.x,q.y))<math.dist(f(0,-H),(q.x,q.y)) else -1                              # s: the side of the path
    if rail:
        d=LineString(D.buffer(-.3,join_style=2).exterior.coords).difference(unary_union([r['l'].buffer(r['w']/2+.9) for r in W_]+[z['g'].buffer(.1) for z in AR if z['g'].area<4000 and z is not a and z['k'] not in('shoal','deck') and z['g'].intersects(D)]+[Point(0,0).buffer(.1)]+[b['g'].buffer(.6) for b in BL if b['g'].distance(D)<3]))
        LN.extend(dict(k='fence',l=u) for u in getattr(d,'geoms',[d]) if u.length>1)
    n=[]
    for u in((-.5,0,.5) if L>8 else (-.35,.35)): n.append(('bench',*f(u*L,-s*H*.3),A,1))
    if scope: n+=[('telescope',*f(-.25*L,-s*(H-1)),A-1.57*s,1.2),('telescope',*f(.25*L,-s*(H-1)),A-1.57*s,1.2)]
    n+=[('lantern',*f(-L*.8,-s*H*.72),0,1),('lantern',*f(L*.8,-s*H*.72),0,1),('board',*f(L*.62,s*H*.55),A,1)]
    had=[PT[int(i)][0] for i in _P99.query(D,predicate='contains')];k=0
    for p in n:
        if p[0]=='bench' and 'bench' in had: continue
        if D.buffer(-.4).contains(Point(p[1:3])) and all(r['l'].distance(Point(p[1:3]))>r['w']/2+.6 for r in W_): PT.append((p[0],round(p[1],2),round(p[2],2),round(p[3],3),p[4]));k+=1
    print('lookout',X,Y,round(D.area),k)
for q in((11278,3031),(23166,5770),(13142,5961)): _look99(*q)
_look99(25678,6465,False,False)
# the landing stage of the oasis is joined to the lake road
_o9=min(_D99,key=lambda a:a['g'].distance(Point(14116,7525)))['g'];_w9=min((g for g in S['w']),key=lambda g:g.distance(_o9));_y=_o9.bounds[3];_p=Point((_o9.bounds[0]+_o9.bounds[2])/2,_y-.4)
from shapely.ops import nearest_points as _np9
_q=_np9(_w9,_p)[0];_l=LineString([(_p.x,_y-.1),(_q.x,_q.y)]);print('oasis path',round(_l.length,1))
if _l.length<30:
    RD.append(dict(c='path',w=2.2,l=_l,n=None,br=[],tn=[],ov=[],oa=[],un=[]));S['f'].append(LineString([(_p.x,_y-.05),(_q.x+(_q.x-_p.x)*.02,_q.y+.3)]).buffer(1.1,cap_style=2));PT[:]=[p for p in PT if not(p[0].startswith(('palm','bush','tuft','grass','round','date')) and _l.distance(Point(p[1:3]))<1.6)]
print(dict(_c99))
# a channel ends in the middle of the water it runs into; its round end must not push out the bank on the far side
_cw={'canal':1.6,'ditch':.62,'drain':.85,'rill':.85,'stream':1.5};_wl=[l for l in LN if l['k'] in _cw or l['k']=='brook'];_wt9=_T48([l['l'] for l in _wl]);_nc=0
for l in _wl:
    if l['k']=='brook': continue
    for e in(0,-1):
        p=Point(l['l'].coords[e]);h=0
        for i in _wt9.query(p,predicate='dwithin',distance=2.2):
            o=_wl[int(i)]
            if o is l: continue
            s=o['l'].project(p)
            if 2<s<o['l'].length-2: h=max(h,_cw.get(o['k'],1.5));d=o['l'].distance(p)
        if not h or l['l'].length<12: continue
        w=_cw[l['k']];back=w-h+.75
        if back>.1:
            L=l['l'].length;from_=(back,L) if e==0 else (0,L-back)
            from shapely.ops import substring as _ss9
            l['l']=_ss9(l['l'],*from_);_nc+=1
print('channel ends pulled back',_nc)
for l in LN:
    c=list(l['l'].coords)
    if l['k']=='drain' and math.dist(c[-1],(22565.0,14602.9))<1.6: l['l']=LineString(c[:-3]+[(22564.1,14597),(22565.0,14602.9)]);print('drain joined')
    if l['k']=='canal' and math.dist(c[-1],(25475.4,5626.6))<1.6: l['l']=LineString([p for p in c if p[1]>5655]+[(25476.6,5650),(25475.3,5640),(25473,5631),(25472.4,5628.2)]);print('canal joined')
_n=len(PT);_ff=_T48([g for g in S['f'] if hasattr(g,'area')]);PT[:]=[p for p in PT if not(p[0]=='sluice' and len(_ff.query(Point(p[1:3]),predicate='intersects')))];print('sluices off the path',_n-len(PT))
# benches at the ends of park paths: not in the water, not beside a railway, not in the way into the star tower
import json as _js9
def _dec9(f):
    x=y=0;o=[]
    for i in range(0,len(f)-1,2): x+=f[i];y+=f[i+1];o.append((x/10,y/10))
    return o
def _pol9(p):
    r=[_dec9(q) for q in p if len(q)>5];return Polygon(r[0],r[1:]).buffer(0) if r and len(r[0])>2 else Polygon()
from shapely.geometry import box as _box9
from shapely.ops import unary_union as _uu9
_jw=_js9.load(open('/tmp/x/cand11/world.json'));_wg=[g for k in('rivers','lakes') for p in _jw[k] for g in [_pol9(p)] if not g.is_empty]+[a['g'] for a in AR if a['k'] in('water','moat','canalw') and a.get('g') is not None and not a['g'].is_empty]
_wt=_T48(_wg);_rl=[r['l'] for r in W['rails']];_rt=_T48(_rl);_pw9=[a for a in AR if a['k']=='pkwalk'];_pt9=_T48([a['g'] for a in _pw9]);_b9=collections.Counter() if 'collections' in globals() else __import__('collections').Counter()
_wet9=lambda x,y:len(_wt.query(Point(x,y),predicate='dwithin',distance=1.1))>0
def _rd9(x,y):
    p=Point(x,y);return min((_rl[int(i)].distance(p) for i in _rt.query(p,predicate='dwithin',distance=11)),default=99)
_old9={(round(p[1],1),round(p[2],1)) for p in __import__('pickle').load(open('/tmp/bt/w51_live.pkl','rb'))['pts'] if p[0]=='bench'};_tow=[(25264,10059),(25264,10091),(25248,10075),(25280,10075)];_out=[];_mv9=[]
for p in PT:
    if p[0]!='bench': _out.append(p);continue
    x,y,r=p[1:4];ux,uy=math.cos(r-math.pi/2),math.sin(r-math.pi/2);kx,ky=x-ux*1.6,y-uy*1.6
    I=[int(i) for i in _pt9.query(Point(kx,ky),predicate='intersects')];tw=any(math.dist((x,y),t)<2.5 for t in _tow)
    if tw and I:
        a=_pw9[I[0]];n=(-uy,ux);q=Point(kx-ux*4.5,ky-uy*4.5);X=LineString([(q.x+n[0]*8,q.y+n[1]*8),(q.x-n[0]*8,q.y-n[1]*8)]).intersection(a['g']).length;w=X if X>1.6 else 2.4
        a['g']=_uu9([a['g'].difference(Point(kx,ky).buffer(2.62)),LineString([(kx-ux*3.2,ky-uy*3.2),(x+ux*1.2,y+uy*1.2)]).buffer(w/2,cap_style=2)]).buffer(.02);_b9['tower']+=1;continue
    if I and (round(x,1),round(y,1)) not in _old9 and len(_pt9.query(Point(x+ux*2.6,y+uy*2.6),predicate='intersects')) and len(_pt9.query(Point(x+ux*4.5,y+uy*4.5),predicate='intersects')):   # the path goes on behind the bench: it is no end
        _b9['in the middle of a path']+=1;continue
    wet=_wet9(x,y);rr=_rd9(x,y)
    if not wet and rr>7.5: _out.append(p);continue
    if not I:
        if wet and not any(a['g'].distance(Point(x,y))<.5 for a in AR if a['k'] in('boardwalk','deck','quay','pier','jetty')): _b9['loose bench in water']+=1;print('  loose',x,y)
        _out.append(p);continue
    a=_pw9[I[0]];ok=None
    for d in [v*.5 for v in range(1,40)]:
        X,Y=x-ux*d,y-uy*d
        if not len(_wt.query(Point(X,Y),predicate='dwithin',distance=3.2)) and _rd9(X,Y)>=8.5 and a['g'].contains(Point(kx-ux*d,ky-uy*d)): ok=d;break
    if not ok and _mv9 and min(math.dist((x,y),m[:2]) for m in _mv9)<3:          # two paths meet at this seat: one round place is enough
        m=min(_mv9,key=lambda m:math.dist((x,y),m[:2]));g=_uu9([a['g'].difference(Point(kx,ky).buffer(2.62)),LineString([(kx-ux*3.4,ky-uy*3.4),m[2:]]).buffer(.95)]);a['g']=max(getattr(g,'geoms',[g]),key=lambda q:q.area);_b9['two in one']+=1;continue
    if not ok: print('  no place back',x,y,wet,round(rr,1),round(a['g'].area));_out.append(p);continue
    d=ok;n=(-uy,ux);kx-=ux*d;ky-=uy*d;_mv9.append((x,y,kx,ky));far=Polygon([(kx+n[0]*3.2+ux*0,ky+n[1]*3.2),(kx-n[0]*3.2,ky-n[1]*3.2),(kx-n[0]*3.2+ux*(d+4.5),ky-n[1]*3.2+uy*(d+4.5)),(kx+n[0]*3.2+ux*(d+4.5),ky+n[1]*3.2+uy*(d+4.5))])
    g=a['g'].difference(far);dk=Point(kx,ky).buffer(2.5);g=_uu9([g,dk]);g=g.difference(_uu9([_wg[int(i)] for i in _wt.query(dk,predicate='intersects')]).buffer(.4)) if len(_wt.query(dk,predicate='intersects')) else g
    a['g']=max(getattr(g,'geoms',[g]),key=lambda q:q.area).buffer(-.45).buffer(.45).buffer(.6).buffer(-.6);_out.append(('bench',round(x-ux*d,2),round(y-uy*d,2),r)+tuple(p[4:]));_b9['wet' if wet else 'rail']+=1;print('  back',round(x),round(y),d,'wet' if wet else round(rr,1))
PT[:]=_out
_bb=[i for i,p in enumerate(PT) if p[0]=='bench'];_bt=_T48([Point(PT[i][1:3]) for i in _bb]);_dr=set()
for a_,i in enumerate(_bb):
    for j in _bt.query(Point(PT[i][1:3]),predicate='dwithin',distance=1.25):
        if int(j)>a_ and i not in _dr and abs(math.sin(PT[i][3]-PT[_bb[int(j)]][3]))>.35: _dr.add(_bb[int(j)])
PT[:]=[p for i,p in enumerate(PT) if i not in _dr];print('benches',[(round(PT[0][1]) if 0 else 0)][:0],dict(_b9),'crossing each other',len(_dr))
# a small drain that comes out on a beach opens into the sea (mouthfix.py): it gets a narrow mouth with a middle line of its own
from shapely.ops import substring as _ss9
_B9=__import__('pickle').load(open('/tmp/h/coastN.pkl','rb')).boundary;__import__('shapely').prepare(_B9);_m9=0
for l in LN:
    if l['k'] not in('canal','drain','ditch','rill'): continue
    for e in(0,-1):
        p=Point(l['l'].coords[e][:2])
        if l['l'].length<60 or not _B9.dwithin(p,1.5): continue
        A=[a for a in AR if a['k']=='water' and a.get('g') is not None and a.get('brook') and not a.get('m') and a['g'].area<140 and a['g'].distance(p)<2]
        if not A or any(a['k']=='water' and a.get('m') and a.get('g') is not None and a['g'].distance(p)<14 for a in AR): continue
        L=l['l'] if e==-1 else LineString(list(l['l'].coords)[::-1]);h=_cw[l['k']]+.05;T=_ss9(L,L.length-48,L.length);q=L.interpolate(L.length-5);z=L.interpolate(L.length);dd=q.distance(z);X=LineString(list(T.coords)+[(z.x+(z.x-q.x)/dd*8,z.y+(z.y-q.y)/dd*8)])
        g=_ss9(X,16,X.length).buffer(h,cap_style=2);AR[:]=[a for a in AR if not any(a is b for b in A)];AR.append(dict(k='water',brook=1,g=g,m=(q.x,q.y,z.x,z.y),cl=X,hw=h));K=_ss9(L,0,L.length-20);l['l']=K if e==-1 else LineString(list(K.coords)[::-1]);_m9+=1;break
for a in [a for a in AR if a['k']=='water' and a.get('g') is not None and a.get('brook') and not a.get('m') and a['g'].area<140 and _B9.dwithin(a['g'],.5)]:
    if any(b['k']=='water' and b.get('m') and b.get('g') is not None and b['g'].distance(a['g'])<14 for b in AR): AR[:]=[b for b in AR if b is not a] if any(b is not a and b['k']=='water' and b.get('m') and b['g'].contains(a['g'].centroid) for b in AR) else AR;continue
    Q=[(a['g'].distance(Point(l['l'].coords[e][:2])),i,e) for i,l in enumerate(LN) if l['k'] in _cw for e in(0,-1) if a['g'].dwithin(Point(l['l'].coords[e][:2]),6)]
    if not Q: continue
    _,i,e=min(Q);l=LN[i];L=l['l'] if e==-1 else LineString(list(l['l'].coords)[::-1])
    if L.length<44: continue
    p=Point(L.coords[-1]);v=max(a['g'].exterior.coords,key=lambda c:-Point(c[:2]).distance(a['g'].centroid)*0+math.dist(c[:2],p.coords[0]));z=_np9(_B9,a['g'].centroid)[0]
    d=math.dist(z.coords[0],p.coords[0]) or 1;h=_cw[l['k']]+.05;T=_ss9(L,max(0,L.length-40),L.length);X=LineString(list(T.coords)+[(z.x+(z.x-p.x)/d*8,z.y+(z.y-p.y)/d*8)]);g=_ss9(X,10,X.length).buffer(h,cap_style=2)
    AR[:]=[b for b in AR if not(b['k']=='water' and b.get('g') is not None and b['g'].area<140 and b['g'].distance(a['g'])<1 and b.get('brook'))];AR.append(dict(k='water',brook=1,g=g,m=(p.x,p.y,z.x,z.y),cl=X,hw=h));K=_ss9(L,0,max(6,L.length+d-20));l['l']=K if e==-1 else LineString(list(K.coords)[::-1]);_m9+=1;print('  mouth too',round(z.x),round(z.y),round(d,1))
print('beach mouths',_m9)
# canals that go under a car park get a stone head; a canal ends at the edge of the salt basin; the spring keeps off the motorway
for l in LN:
    if l['k']!='canal': continue
    for e in(0,-1):
        c=l['l'].coords[e][:2]
        if min(math.dist(c,(26874.3,9335.2)),math.dist(c,(26856.8,9364.4)),math.dist(c,(10240.3,11384.9)))<1.5:
            b=1.9 if c[0]<20000 else 3.1;L=l['l'];l['l']=_ss9(L,b,L.length) if e==0 else _ss9(L,0,L.length-b);q=l['l'].coords[e];r=l['l'].coords[1 if e==0 else -2];n=math.dist(q,r)
            if c[0]>20000: t=math.atan2(r[1]-q[1],r[0]-q[0]);PT.append(('culvert',round(q[0]-math.cos(t)*1.0,2),round(q[1]-math.sin(t)*1.0,2),round(t,3),1.1));print('  canal head',q)
from shapely.affinity import translate as _tr9
for a in AR:
    if a['k']=='water' and a.get('small') and a.get('g') is not None and a['g'].distance(Point(10306.3,8438.3))<1 and a['g'].area<200:
        mw=_uu9([q for v in S['m'].values() for q in v if q.distance(Point(10312,8437))<4]);g=a['g']
        for t in range(12):
            if g.distance(mw)>2.6: break
            g=_tr9(g,-.62,1.0*.78)
        a['g']=g;print('  spring moved',t)
        dx,dy=-.62*t,.78*t;c=g.centroid
        PT[:]=[(p[0],round(p[1]+dx,2),round(p[2]+dy,2))+tuple(p[3:]) if math.dist(p[1:3],(10306.3,8437))<8 else p for p in PT]
        for l in LN:
            if l['k']=='canal' and math.dist(l['l'].coords[-1][:2],(10306.3,8438.3))<1.5: l['l']=_ss9(l['l'],0,l['l'].project(c));print('  spring canal',round(l['l'].coords[-1][1]))

# no ornamental pond on a path
_pt9=_T48([a['g'] for a in _pw9]);_dp=[a for a in AR if a['k']=='water' and a.get('g') is not None and a['g'].area<160 and not a.get('brook') and any(_pw9[int(i)]['g'].intersection(a['g']).area>1 for i in _pt9.query(a['g'],predicate='intersects'))]
print('ponds on a path',[(round(a['g'].centroid.x),round(a['g'].centroid.y),round(a['g'].area)) for a in _dp])

# no park path through a private yard: the yard ends before the path, with a whole fence of its own
import re as _re9,collections
from shapely.ops import linemerge as _lm9
_pp9=[a['g'] for a in _pw9]+[g for g in S['f'] if hasattr(g,'area')];_pt9=_T48(_pp9);_bg9=[b['g'] for b in BL];_bt9=_T48(_bg9);_lt9=_T48([l['l'] for l in LN]);_del=set();_nw=[];_ptt=_T48([Point(p[1:3]) for p in PT]);_dpt=set();_y9=collections.Counter();_dar=set()
_plants={'tree','round','palm','sakura','redmaple','pine','ginkgo','cloudtree','birch','jpine','maple','orange_t','olive'}
for a in AR:
    g=a.get('g')
    if g is None or not _re9.search('号的(后院|院子)',a.get('t') or '') or g.area>3000: continue
    I=[_pp9[int(i)] for i in _pt9.query(g,predicate='intersects')]
    if sum(z.intersection(g).area for z in I)<1.5: continue
    P_=_uu9(I).buffer(.9);R=g.difference(P_).buffer(-.7,join_style=2).buffer(.7,join_style=2);C=[c for c in getattr(R,'geoms',[R]) if c.geom_type=='Polygon' and c.area>16]
    J=[_bg9[int(i)] for i in _bt9.query(g.buffer(1.5),predicate='intersects') if _bg9[int(i)].area>30]
    C=[c for c in C if any(c.distance(b)<1.5 for b in J)];new=max(C,key=lambda c:c.area) if C else None
    kd=None
    for i in _lt9.query(g.buffer(.75),predicate='intersects'):
        l=LN[int(i)]
        if l['k'] in('fence','whitewall','hedge','wall','bamboofence','stonewall','lowwall') and l['l'].intersection(g.buffer(.75)).length>.7*l['l'].length: _del.add(int(i));kd=kd or (l['k'] if l['k']!='hedge' else None)
    lost=g if new is None else g.difference(new)
    for i in _ptt.query(lost.buffer(.2),predicate='intersects'):
        if PT[int(i)][0] not in _plants: _dpt.add(int(i))
    for b in AR:
        if b['k']=='water' and b.get('small') and b.get('g') is not None and b['g'].intersects(g) and (new is None or not new.buffer(-.5).contains(b['g'])): _dar.add(id(b))
    pk=[b for b in AR if b['k']=='park' and b.get('g') is not None and b['g'].intersects(P_)]
    if pk: b=min(pk,key=lambda b:b['g'].area);b['g']=_uu9([b['g'],lost.buffer(.15)])
    if new is None: _dar.add(id(a));_y9['given up']+=1;print('  yard gone',a['t'],round(g.area));continue
    a['g']=new;_y9['made smaller']+=1;print('  yard',a['t'],round(g.area),round(new.area))
    e=LineString(new.exterior.simplify(.2).coords).buffer(0) if False else new.buffer(-.3,join_style=2).exterior
    e=e.difference(_uu9([b.buffer(.75) for b in J])) if J else e;e=_lm9(e) if e.geom_type=='MultiLineString' else e
    for u in getattr(e,'geoms',[e]):
        c=list(u.coords)
        for q0,q1 in zip(c,c[1:]):
            if math.dist(q0,q1)>.8: _nw.append(dict(k=kd or 'fence',l=LineString([q0,q1])))
LN[:]=[l for i,l in enumerate(LN) if i not in _del]+_nw;PT[:]=[p for i,p in enumerate(PT) if i not in _dpt];AR[:]=[a for a in AR if id(a) not in _dar]
print('yards',dict(_y9),'fences',len(_del),len(_nw),'things',len(_dpt))

_c9=Point(24672.6,6136.3)
for a in _pw9:
    if a['g'].intersects(_c9): g=_uu9([a['g'].difference(_c9.buffer(2.75)),LineString([(24667.6,6134.7),(24669.2,6136),(24670.2,6139)]).buffer(.95)] if a['g'].distance(Point(24667.6,6134.7))<.5 else [a['g'].difference(_c9.buffer(2.75))]);a['g']=max(getattr(g,'geoms',[g]),key=lambda q:q.area).buffer(-.5).buffer(.5).buffer(.8).buffer(-.8)
