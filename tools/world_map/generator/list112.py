# railways, second part: bridges, tunnels, heights follow the new lines; yards, sheds, trains, buffers and signs stand by the new tracks
import sys;sys.path.insert(0,'/tmp/h')
import numpy as np,math,random
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union as _u
from shapely.strtree import STRtree as _T
from railgeo import *
RL=W['rails'];TU=W['turnouts'];_G=np.load('/tmp/h/hf.npy');_hz=lambda x,y:float(_G[int(y//6),int(x//6)]);_wp=pickle.load(open('/tmp/bt/w110.pkl','rb'))['rails'];nr=0
for i,r in enumerate(RL):
    o=LineString([c[:2] for c in _wp[i]['l'].coords]);l=r['l']
    if r.get('gone'): r.update(br=[],tn=[],bk=[],cu=[]);[r.pop(k,None) for k in('vs','vz','vg','vk','ti','tk')];continue
    if o.equals_exact(l,.01): continue
    nr+=1
    # which main line does this one lie on, place by place: bridges and tunnels are taken from there, otherwise from the old line
    def pieces(key):
        P=[]
        src=[(o,_wp[i].get(key) or [])]+[(LineString([c[:2] for c in _wp[j]['l'].coords]),_wp[j].get(key) or []) for j in range(len(RL)) if j!=i and _wp[j].get(key) and RL[j]['l'].distance(l)<4 and not RL[j].get('gone')]
        s=np.arange(0,l.length+1,2.);on=np.zeros(len(s),bool);U=_u([u for _,z in src for u in z]) if any(z for _,z in src) else None
        if U is None: return []
        # a track next to a bridge or over a tunnel of its neighbour: same ground, same answer
        Q=[l.interpolate(v) for v in s];w=7. if key=='br' else 3.2;on=np.array([U.distance(q)<w for q in Q])
        if key=='tn' and r.get('sd') and not (_wp[i].get(key)): return []
        a=None
        for k,v in enumerate(list(on)+[False]):
            if v and a is None: a=k
            if not v and a is not None:
                if s[k-1]-s[a]>5: P.append(sub(l,float(s[a]),float(min(l.length,s[k-1]))))
                a=None
        return P
    n={k:pieces(k) for k in('br','tn')};r['br']=n['br'];r['tn']=n['tn'];r['bk']=[v for v in(sub(l,l.project(Point(u.coords[0])),l.project(Point(u.coords[-1]))) for u in r.get('bk') or [] if l.distance(u.interpolate(.5,normalized=True))<4) if v.length>4];r['cu']=[v for v in(sub(l,l.project(Point(u.coords[0])),l.project(Point(u.coords[-1]))) for u in r.get('cu') or [] if l.distance(u.interpolate(.5,normalized=True))<4) if v.length>4]
    if 'vz' in _wp[i] or r.get('dep'):
        L=[(LineString([c[:2] for c in _wp[j]['l'].coords]),_wp[j]) for j in range(len(RL)) if 'vz' in _wp[j] and _wp[j]['l'].distance(l)<30]
        if not L: continue
        s=np.linspace(0,l.length,max(2,int(l.length/8)));Z=[];K=[]
        for v in s:
            p=l.interpolate(v);q=min(L,key=lambda q:q[0].distance(p)+(0 if q[1] is _wp[i] else 1));a=q[0].project(p);Z.append(float(np.interp(a,q[1]['vs'],q[1]['vz'])));k=int(np.argmin(abs(np.asarray(q[1]['vs'])-a)));K.append(int(q[1]['vk'][k]))
        Z=np.array(Z);w=np.ones(5)/5;Z=np.convolve(np.pad(Z,2,mode='edge'),w,'valid') if len(Z)>5 else Z
        inb=lambda p,key:any(u.distance(p)<1 for u in r[key]);K=[(k if (k in(0,1,2))!=(inb(l.interpolate(v),'br') or inb(l.interpolate(v),'tn')) else (4 if inb(l.interpolate(v),'br') else 6 if inb(l.interpolate(v),'tn') else 0)) for k,v in zip(K,s)]
        r['vs']=s;r['vz']=Z;r['vg']=np.array([_hz(*l.interpolate(v).coords[0]) for v in s]);r['vk']=np.array(K)
print('tracks changed',nr)
for t in TU: t['on']=''.join(k for k,key in(('B','br'),('T','tn')) if any(u.distance(Point(t['p']))<4 for u in RL[t['m']].get(key) or []))
print('points',len(TU),'on a bridge or in a tunnel',[(t['on'],round(t['p'][0]),round(t['p'][1])) for t in TU if t['on']])
# ---- yards
_blt=_T([b['g'] for b in BL]);_rd=_u([r['l'].buffer(r['w']/2+.5) for r in RD if r['c'] not in('ghost',)]) ;R9=random.Random(911)
VEH={'railcar':19.7};isv=lambda k:k=='railcar' or k.startswith('fw_')
def flatpart(i,nm):                                            # where a train may stand: straight, clear of the points
    l=RL[i]['l'];e=[t for t in TU if t['b']==i and nm];a,b=0,l.length;free=[]
    for k,s in((0,0.),(-1,l.length)):
        p=Point(l.coords[k])
        if any(Point(t['p']).distance(p)<1.5 for t in TU if t['b']==i): free.append(False)
        else: free.append(True)
    oth=[RL[t['m']]['l'] for t in TU if t['b']==i]+[RL[t['b']]['l'] for t in TU if t['m']==i];U=_u([q for q in oth])
    s=np.arange(0,l.length,1.);ok=np.array([U.distance(l.interpolate(v))>4.3 for v in s]);best=(0,0);a=None
    for k,v in enumerate(list(ok)+[False]):
        if v and a is None: a=k
        if not v and a is not None:
            if k-a>best[1]-best[0]: best=(a,k)
            a=None
    return float(best[0]),float(min(l.length,best[1])),free
for nm,y in W['yards'].items():
    ids=y.get('ids') or [i for i in y['all'] if not RL[i].get('gone')];old=_u([_wp[i]['l'] for i in y['all']]);new=_u([RL[i]['l'] for i in ids])
    ve=[(k,p) for k,p in enumerate(PT) if isv(p[0]) and old.distance(Point(p[1],p[2]))<2.2];kinds=[p[0] for _,p in ve];kill={k for k,_ in ve}
    kill|={k for k,p in enumerate(PT) if p[0]=='bufstop' and old.distance(Point(p[1],p[2]))<4};z=new.buffer(3.4)
    kill|={k for k,p in enumerate(PT) if k not in kill and p[0] not in('gantry','xing','barrier') and abs(p[1]-new.centroid.x)<400 and abs(p[2]-new.centroid.y)<400 and z.contains(Point(p[1],p[2]))}
    PT[:]=[p for k,p in enumerate(PT) if k not in kill]
    port_=nm in('旧城货港','灯河货港');sh=next((b for b in BL if (b.get('n') or '')==nm+'检修库'),None);inside=set();msh=None
    F={i:flatpart(i,nm) for i in ids}
    if sh is not None:                                          # the shed stands over the outermost track, and over the next one where two fit under its roof
        far=max(ids,key=lambda i:RL[y['main']]['l'].distance(RL[i]['l'].interpolate(F[i][1]-5)));p0=sh['parts'][0];Ls,Ws=max(p0[2],p0[3]),min(p0[2],p0[3]);l=RL[far]['l'];a,b,fr=F[far]
        nb=min((i for i in ids if i!=far),key=lambda i:RL[i]['l'].distance(l.interpolate((a+b)/2)));two=nm!='绿洲停车场';Ws=min(Ws,13.4) if two else 9.6;Ls=min(Ls,b-a-6,86);e=b+2.5 if fr[1] else a-2.5;m_=l.interpolate(b+2-Ls/2 if fr[1] else a-2+Ls/2);t=tang(l,l.project(m_));c=np.array((m_.x,m_.y))
        if two: q=RL[nb]['l'].interpolate(RL[nb]['l'].project(m_));c=(c+np.array((q.x,q.y)))/2
        an=math.atan2(t[1],t[0]);h=[(c[0]+math.cos(an)*u_-math.sin(an)*v_,c[1]+math.sin(an)*u_+math.cos(an)*v_) for u_,v_ in((-Ls/2,-Ws/2),(Ls/2,-Ws/2),(Ls/2,Ws/2),(-Ls/2,Ws/2))]
        sh['parts']=[(c[0],c[1],Ls,Ws,an)+tuple(p0[5:])];sh['g']=Polygon(h);msh=sh['g'];inside={far}|({nb} if two else set())
        for q in W['pois']:
            if q['n']==sh['n']: q['x'],q['y']=float(c[0]),float(c[1])
    # trains again, whole ones, clear of buffers and points
    pool=kinds[:];R9.shuffle(pool);nv=0;order=[i for i in ids if i not in inside];R9.shuffle(order)
    car=any(k=='railcar' for k in kinds) or not kinds
    for q_,i in enumerate(order):
        a,b,fr=F[i];l=RL[i]['l'];s1=b-(4.5 if fr[1] else 6);s0=a+6;st=19.7 if car else 15.2;n=int((s1-s0)//st);n=min(n,4 if car else 7)
        if n<2 or q_>=max(1,round(len(order)*.7)): continue
        if not car and R9.random()<.4: n=max(2,n-2)
        s1-=st/2-.2 if car else st/2
        for k in range(n):
            s=s1-k*st
            if s-st/2<s0-1: break
            p=l.interpolate(s);t=tang(l,s);PT.append((('railcar' if car else R9.choice(pool)),round(p.x,2),round(p.y,2),round(math.atan2(t[1],t[0]),4),1));nv+=1
    for i in ids:
        l=RL[i]['l']
        for k,s in((0,.8),(1,l.length-.8)):
            if F[i][2][k] and (msh is None or not msh.buffer(1).contains(l.interpolate(s))): p=l.interpolate(s);t=tang(l,s);PT.append(('bufstop',round(p.x,2),round(p.y,2),round(math.atan2(t[1],t[0])+(math.pi if k==0 else 0),4),1))
    if not port_:
        ap=max((a for a in AR if a['k']=='yard' and a.get('g') is not None and a['g'].distance(old)<8),key=lambda a:a['g'].area,default=None)
        if ap is not None:
            fl=_u([sub(RL[i]['l'],max(0,F[i][0]-22),F[i][1]).buffer(6.5) for i in ids]);w=fl.buffer(9).buffer(-9)
            keep=ap['g'].difference(old.buffer(9).difference(fl.buffer(16)));g=_u([w,keep.buffer(.1)]+([msh.buffer(3)] if msh is not None else [])).buffer(4).buffer(-4)
            oth=[b['g'].buffer(.8) for b in BL if b is not sh and b['g'].distance(w)<30 and not ap['g'].contains(b['g'].centroid)]+[a['g'] for a in AR if a is not ap and a.get('g') is not None and a['k'] in('garden','parking','walk','water','court','court_d','park','plot') and a['g'].distance(w)<40]
            g=g.difference(_rd.intersection(box(*g.bounds)).difference(ap['g'])).difference(_u(oth)) if oth else g.difference(_rd.intersection(box(*g.bounds)).difference(ap['g']))
            ml=RL[y['main']]['l'].buffer(4.6);g=g.difference(ml).buffer(-1.2).buffer(1.2);g=max(getattr(g,'geoms',[g]),key=lambda q:q.area);ap['g']=Polygon(g.exterior,[h for h in g.interiors if Polygon(h).area>60])
            z=ap['g'].buffer(1);n0=len(PT);PT[:]=[p for p in PT if not(p[0] in('scrub','cactus','oak','birch','pine','tree','bush','shrub','rock','flowers','tuft','fir','maple','jpine') and abs(p[1]-z.centroid.x)<400 and abs(p[2]-z.centroid.y)<400 and z.contains(Point(p[1],p[2])))]
    hit=[(b['k'],b.get('n'),round(b['g'].centroid.x),round(b['g'].centroid.y)) for b in BL if b is not sh and b['g'].distance(new)<2.6]
    if sh is not None: hit+=[('shed!',b['k'],b.get('n')) for b in BL if b is not sh and b['g'].distance(msh)<1]+([('shed on road',)] if msh.intersects(_rd) else [])
    print(nm,'vehicles',len(kinds),'->',nv,'shed',None if msh is None else round(max(sh['parts'][0][2:4])),'hits',hit[:5])
for q in W['pois']:
    y=W['yards'].get(q['n'])
    if y: ids=[i for i in (y.get('ids') or y['all']) if not RL[i].get('gone')];c=_u([RL[i]['l'] for i in ids]).centroid;i=min(ids,key=lambda i:RL[i]['l'].distance(c));p=RL[i]['l'].interpolate(RL[i]['l'].project(c));q['x'],q['y']=p.x,p.y
