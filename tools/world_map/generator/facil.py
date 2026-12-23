# everyday life: schools, clinics, grocers, kitchens, workshops, parks. Large plots before the houses are placed (exec'd in build2.py after mills.py)
_fr=rng_(2024)
for n_,p_ in PL.items(): VL.setdefault(n_,dict(loc=(lambda p_:lambda u,v:(p_.x+u,p_.y+v))(p_),th=0,flip=1,x=p_.x,y=p_.y,place=1))
VL['小叶镇']=dict(loc=lambda u,v:(u,v),th=0,flip=1,x=8955,y=7080,place=1)
_who=set()
for a_ in json.load(open('/tmp/h/addr.json')): _who.add(tuple(a_.split('|')))
def _stp(n,st,f):                            # a point along a named street
    L=VL[n];rs=[r for r in roads if r['n']==st and r['l'].distance(Point(L['x'],L['y']))<1800]
    if not rs: print('NO STREET',n,st);return L['x'],L['y']
    r=max(rs,key=lambda r:r['l'].length);q=r['l'].interpolate(f,normalized=True);return q.x,q.y
class F(Y):
    """a plot that lies along a street; b<0 is the street side. at=(u,v) in place metres or (street, fraction)"""
    def __init__(s,n,at,w,d,kind=None,R=230,sm=.24,cls=('street','main','lane','rural'),evict=0,gap=1.2,gate=0):
        V=VL[n];X,Y_=_stp(n,*at) if isinstance(at[0],str) else (at if n=='小叶镇' else V['loc'](at[0],V['flip']*at[1]));s.ok=False;road_index();C=[]
        for r in roads:
            if r['c'] not in cls or r['l'].distance(Point(X,Y_))>R: continue
            for t in np.arange(w/2*.6,max(w/2*.6+1,r['l'].length-w*.3),7):
                p=r['l'].interpolate(t);dd=math.dist((p.x,p.y),(X,Y_))
                if dd>R: continue
                u,v=r['l'].interpolate(max(0,t-w*.4)),r['l'].interpolate(min(r['l'].length,t+w*.4));a=math.atan2(v.y-u.y,v.x-u.x)
                for e in(0,math.pi): C.append((dd,r,p,a+e))
        C.sort(key=lambda c:c[0]);T=STRtree([b['g'] for b in blds]) if evict else None
        for dd,r,p,a in C:
            for g_ in(gap,gap+3,gap+7):
                q=off(p.x,p.y,a,0,r['w']/2+g_+d/2);g=rect(*q,w,d,a)
                if max(slp(*off(*q,a,i,j)) for i in(-w/2,0,w/2) for j in(-d/2,0,d/2))>sm or blocked(g.buffer(1),sm): continue
                if evict:
                    h=[blds[i] for i in T.query(g.buffer(1.5)) if blds[i]['g'].buffer(1.2).intersects(g)]
                    if len(h)>evict or any(b['n'] or b['k'] not in('house','shed','stone') or (b['a'] and (str(b['a'][0]),str(b['a'][1])) in _who) or b.get('who') for b in h): continue
                    k_={id(b) for b in h};blds[:]=[b for b in blds if id(b) not in k_]
                elif OCC.hit(g): continue
                s.ok=True;break
            if s.ok: break
        if not s.ok: print('NO PLOT',n,at,w,d);s.x=s.y=-9e3;s.a=0;s.w,s.d=w,d;s.g=None;return
        s.x,s.y=q;s.a=a;s.w,s.d=w,d;s.g=g;RES.append(g);OCC.add(g)
        if kind: area(kind,g,a=a)
        e=s(gate,-d/2+1);z=r['l'].interpolate(r['l'].project(Point(e)));roads.append(dict(c='path',n=None,l=LineString([(z.x,z.y),e]),w=2.6,isl=2,fp=1,br=[],tn=[],**({'town':1} if n=='小叶镇' else {})));road_index()
    def hedge(s,m=-1,gate=0,step=2.9):
        w,d=s.w/2+m,s.d/2+m
        for a,b in [(x,-d) for x in np.arange(-w,w+.1,step) if abs(x-gate)>3.4]+[(x,d) for x in np.arange(-w,w+.1,step)]+[(x,y) for x in(-w,w) for y in np.arange(-d+step,d-1,step)]: s.pt('hedge',a,b,0,_fr.uniform(.6,.8))
    def tr(s,k,*ps,z=1.): [s.pt(k,a,b,0,z*_fr.uniform(.8,1.15)) for a,b in ps]
def yardof(n,at,name,ic,d,w,dp,kind,bl,ps,lv=1,**k):   # one-off plots: bl = buildings, ps = things
    s=F(n,at,w,dp,kind,**k)
    if s.ok:
        for i,b in enumerate(bl): s.b(*b[:4],*b[4:6],b[6],b[7],name if i==0 else None,h=b[8] if len(b)>8 else 1)
        for p in ps: s.pt(*p)
        s.poi(ic,name,d,*bl[0][:2],lv) if ic else None
    return s
exec(open('/tmp/h/schools.py').read())
# ---------------------------------------------------------------- 小叶镇: a town of about four thousand
yardof('小叶镇',(9250,6660),'消防站','fire','红色的大门总是开着。',38,28,'asphalt',[(0,8,30,10,'gable','#b0453a','ware','消防站',2),(-14,8,7,7,'hip','#a9553f','tower','晒水带的塔',4)],[('firetruck',-8,-6,1.57),('firetruck',0,-6,1.57),('barrel',14,-8),('hoop',13,-2)],evict=4,R=330)
# ---------------------------------------------------------------- the nine places
yardof('云端城市',('北风阶',.7),'集雨塔','drop','云端没有河，喝的水都是从云里收下来的。',26,22,'terrace',[(0,3,12,12,'cone','#6d7fb8','tower','收集雨水的塔',5),(-9,6,5,5,'round','#9cc4d4','silo','水箱',2),(9,6,5,5,'round','#9cc4d4','silo','水箱',2)],[('barrel',-8,-6),('barrel',-6,-7),('bench',5,-7)],sm=.6)
yardof('樱花小镇',('河畔小路',.22),'花汤','steam','镇上的公共澡堂，水是从山上接下来的。',34,28,'jgarden',[(0,6,24,12,'hip','#6f5a62','house','公共澡堂',2),(-12,9,6,6,'hip','#7b6a6e','shed','锅炉房')],[('chimney',-13,10,0,.7),('lantern',-5,-9),('lantern',5,-9),('bench',9,-6),('bike',12,-10,1.57),('bike',13.4,-10,1.57)])
yardof('沙漠绿洲',('香料大街',.72),'公共浴室','steam','水省着用，用过的水再流去浇椰枣树。',30,26,'court_d',[(0,4,20,14,'flat','#dcc093','adobe','公共浴室'),(-4,4,7,7,'dome','#3f8a92','adobe','热水室',2),(5,4,6,6,'dome','#6aa99b','adobe','热水室',2)],[('palm',-12,-8),('bench',4,-8),('barrel',11,-7)])
# ---------------------------------------------------------------- the villages: only what each of them can keep going
exec(open('/tmp/h/services.py').read())
exec(open('/tmp/h/markets.py').read())
exec(open('/tmp/h/salt.py').read())
exec(open('/tmp/h/port.py').read())
exec(open('/tmp/h/bay.py').read())
exec(open('/tmp/h/nihon2.py').read())
exec(open('/tmp/h/newserv.py').read())
exec(open('/tmp/h/waste.py').read())
exec(open('/tmp/h/safety.py').read())
exec(open('/tmp/h/works.py').read())
print('facility plots done',round(time.time()-t0))
