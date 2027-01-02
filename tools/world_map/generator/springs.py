# what a stream looks like where it begins, by the ground it begins on; what lies at joints, mouths and steep steps (exec'd at the end of brooks.py)
_sr=rng_(616);_ax0=np.array(_AX[0].coords);SPR={}
_g9=lambda x,y,cx,cy,rx,ry:math.exp(-(((x-cx)/rx)**2+((y-cy)/ry)**2))
def _cold(x,y): h=hz(x,y);s=_g9(x,y,11450,3045,560,720)+_g9(x,y,10800,2358,900,500)*.8+_g9(x,y,14235,3105,900,700)*.55+_g9(x,y,10170,972,700,500)*.5+_g9(x,y,8100,1458,600,500)*.6+_g9(x,y,12510,2358,900,600)*.7;return (h>510 or s>.52) and slp(x,y)<.8
def _cold0(x,y): h=hz(x,y);return h>330 or math.hypot((x-11450)/640,(y-3045)/760)<1 or math.hypot((x-10800)/900,(y-2358)/520)<1 or math.hypot((x-14235)/900,(y-3105)/700)<1 or math.hypot((x-10170)/700,(y-972)/500)<.9 or (math.hypot((x-8100)/650,(y-1458)/520)<1)
def _rel(p,a): return lambda u,v:off(p[0],p[1],a,u,v)
def _thread(q0,q1,w0,w1,bend):         # one of the little threads that gather into a brook
    m=((q0[0]+q1[0])/2-(q1[1]-q0[1])*bend,(q0[1]+q1[1])/2+(q1[0]-q0[0])*bend);T=np.linspace(0,1,14);P=[((1-t)**2*q0[0]+2*t*(1-t)*m[0]+t*t*q1[0],(1-t)**2*q0[1]+2*t*(1-t)*m[1]+t*t*q1[1]) for t in T]
    g=_band(P,w0+(w1-w0)*T)
    if LAND.contains(g) and not any(b['g'].intersects(g) for b in blds): area('water',g,brook=1)
_sT=STRtree([r['l'] for r in roads if r['c']!='ghost']+[r['l'] for r in rails])
for k_,(p,a,w,l) in enumerate(SRC9):
    x,y=p;F=_rel(p,a);s=slp(x,y);h=hz(x,y);des_=Z['des'][int(y/6),int(x/6)];big=k_<len(HEADS);z=1.5 if big else 1;marsh=False
    if _cold(x,y): t=('glacier' if big and h>200 else 'melt','rocksnow','threads_snow')[k_%3 if not big else (0,2,1)[k_%3]]
    elif des_>.3: t='seep'
    elif s>.42: t='cleft'
    elif s>.2: t=('cleft','threads','moss')[k_%3]
    else: t=('moss','threads','pool')[k_%3]
    SPR[t]=SPR.get(t,0)+1
    if _sT.query_nearest(Point(p),return_distance=True)[1][0]<20: continue      # a road or railway runs right past: the water simply comes out of its bank
    if t=='glacier':
        L=70*z;area('glacier',blob([F(u*z,v*z) for u,v in((3,-9),(-9,-21),(-34,-27),(-60,-17),(-72,4),(-58,22),(-30,27),(-8,18),(2,8),(-3,0))]));[pt('stone',*F(_sr.uniform(-4,12)*z,_sr.choice((-1,1))*_sr.uniform(5,20)*z),_sr.uniform(0,6),_sr.uniform(.4,1)) for _ in range(9)];area('water',affinity.rotate(ell(*F(4,0),9*z,5*z,16,0,.2,k_),math.degrees(a),origin=F(4,0)),brook=1)
    elif t=='melt':
        area('water',affinity.rotate(ell(*F(-6,0),10*z,7*z,18,0,.22,k_),math.degrees(a),origin=F(-6,0)),brook=1);area('floe',affinity.rotate(ell(*F(-8,-2),6*z,3.6*z,12,.4,.25,k_+3),math.degrees(a),origin=F(-8,-2)));[pt('stone',*F(-6+13*z*math.cos(q),9*z*math.sin(q)),q,_sr.uniform(.4,.8)) for q in(.9,2.2,3.0,4.1,5.2)]
    elif t in('rocksnow','cleft','seep'):
        [pt('stone',*F(-2-3.2*z*math.cos(q),5*z*math.sin(q)),q*1.7,(.6+.5*math.cos(q))*z) for q in(-1.2,-.6,0,.55,1.1)];area('water',affinity.rotate(ell(*F(0,0),3.4*z,2.3*z,12,0,.2,k_),math.degrees(a),origin=F(0,0)),brook=1)
        if t=='seep': [pt('reeds',*F(4+3*i,(-1)**i*3.4),0,1) for i in range(5)]
        elif t=='cleft': [pt('fern',*F(6+5*i,(-1)**i*3.6),i,1) for i in range(3)]
    elif t.startswith('threads'):
        for v,b,L in sorted(((s_*_sr.uniform(.25,1.25),-s_*_sr.uniform(.08,.34),_sr.uniform(12,52)) for s_ in _sr.choice(((-1,1),(-1,1,1),(1,-1,-1),(1,),(-1,1,-1,1)))),key=lambda t:abs(t[0])):
            q=F(-L*z*.8,v*L*.55*z);e=l.interpolate(6+_sr.uniform(2,22)*abs(v));_thread(q,(e.x,e.y),.5,1.2*z,b)
            if t=='threads': pt('reeds' if s<.2 else 'fern',*q,0,.9)
            else: pt('stone',q[0],q[1],b*9,.5)
    else:
        r=(7 if t=='pool' else 4.6)*z*_sr.uniform(.6,1.35);sq=_sr.uniform(.45,.95);area('mossbed',affinity.rotate(ell(*F(-_sr.uniform(-3,6),_sr.uniform(-4,4)),r*_sr.uniform(1.3,2.4),r*_sr.uniform(1,2),11,0,.42,k_),math.degrees(a),origin=F(-2,0)));area('water',affinity.rotate(ell(*F(-2,0),r,r*sq,13,0,.32,k_+1),math.degrees(a),origin=F(-2,0)),brook=1)
        [pt('fern' if t=='moss' else 'reeds',*F(-2+r*1.35*math.cos(q),r*1.1*math.sin(q)),q,1) for q in [_sr.uniform(.7,5.6) for _ in range(_sr.randint(1,7))]];[pt('stone',*F(-r*_sr.uniform(.9,1.6),r*_sr.uniform(-1,1)),_sr.uniform(0,3),_sr.uniform(.3,.9)) for _ in range(_sr.randint(0,3))]
    if _cold(x,y):                      # snow bridges: the water goes under and comes out again
        d=16.
        while d<min(150*z,l.length-10):
            q=l.interpolate(d);b=l.interpolate(d+2);an=math.atan2(b.y-q.y,b.x-q.x);r=_sr.uniform(2.2,4.2)*z;area('snowbridge',affinity.translate(ell(0,0,r*1.25,r*.8,14,an+.5,.22,int(d)+k_),q.x,q.y));d+=_sr.uniform(17,42)*z
for x,y,a,sg,wh,w,i,j in CONF:          # gravel dropped where two currents meet, on the downstream corner
    if i<0 and _sr.random()<.35: continue
    r=min(9,2.2+w*.5);q=off(x,y,a,r*1.6,0);g=affinity.translate(ell(0,0,r*2,r*.75,14,a,.2,int(x)%97),*q)
    if not _cold(x,y): area('gravel',g)
    [pt('stone',*off(q[0],q[1],a,_sr.uniform(-r*1.6,r*1.8),_sr.uniform(-r*.5,r*.5)),_sr.uniform(0,6),_sr.uniform(.22,.45)) for _ in range(4)]
nf9=0
for l in [l['l'] for l in lines if l['k']=='brook']+[_AX[i] for i in(1,2,3,4,6)]:   # steep steps become waterfalls that can be recognised as such
    s=30;last=-999
    while s<l.length-40:
        q,b,c=l.interpolate(s),l.interpolate(s-7),l.interpolate(s+7);d=(hz(b.x,b.y)-hz(c.x,c.y))/14
        if d>.62 and s-last>230:
            i9=next((i for i in(1,2,3,4,6) if l is _AX[i]),None);wd=_RW[i9] if i9 is not None else 3.4;an=math.atan2(c.y-b.y,c.x-b.x);pt('fall',q.x,q.y,an,wd/4);last=s;nf9+=1
            if i9 is None: e=l.interpolate(s+8);area('water',affinity.translate(ell(0,0,6,4.4,14,an,.15,int(s)),e.x,e.y),brook=1)
            [pt('stone',*off(q.x,q.y,an,_sr.uniform(-3,8),v*(wd*.6+1.5+_sr.random()*2)),_sr.uniform(0,6),_sr.uniform(.5,.95)) for v in(-1,1,-1,1)]
        s+=9
print('springs',SPR,'joints',len(CONF),'mouths',len(MOUTH2),'waterfalls',nf9)
SHO9=[]
for x,y,a,w in MOUTH2:                  # small mouths: a bar thrown up on one side, reeds behind it
    q=off(x,y,a,13+w*2,_sr.choice((-1,1))*(9+w*2));g=affinity.translate(ell(0,0,7+w*1.3,2.6+w*.35,16,a+1.35,.2,int(x)%83),*off(q[0],q[1],a,9,0));area('sandbar',g) if g.distance(LAND)>3 else 0;g=affinity.translate(ell(0,0,24+w*3,17+w*2,20,a,.16,int(y)%83),*off(x,y,a,20,0)).difference(LAND.buffer(1.5));g=max(getattr(g,'geoms',[g]),key=lambda u:u.area);area('shoal',g) if g.area>60 else 0
    [pt('egret' if i<1 else 'reeds',*off(x,y,a,-_sr.uniform(6,20),_sr.choice((-1,1))*(w*2.2+_sr.uniform(4,9))),_sr.uniform(0,6),1) for i in range(5)]
