import scipy.ndimage as ndi_
from shapely.ops import unary_union as _uu_
# where the tracks end and where they part: no line runs on past its last station, every end has a buffer stop, sidings lie at the height of the line they leave,
# and a siding never meets its line inside a hill. exec'd in joints.py after depotroad.py; also rewrites the rail part of levels.json
from shapely.ops import substring as _rs
from scipy.optimize import linprog as _lp
_RL=W['rails'];_HR=np.load('/tmp/h/land.npz')['H'];_hr=lambda x,y:float(ndi_.map_coordinates(_HR,[[y/6-.5],[x/6-.5]],order=1,mode='nearest')[0]);_rn=lambda n:next(r for r in _RL if r.get('n')==n)
def _runs(k):
    o=[];i=0
    while i<len(k):
        j=i
        while j<len(k) and k[j]==k[i]: j+=1
        o.append((i,j,int(k[i])));i=j
    return o
def _kinds(r,water=None):
    """0 ground 1 bank 2 cutting 3 viaduct 4 river bridge 5 sea bridge 6 tunnel"""
    d=r['vz']-r['vg'];w=water if water is not None else np.zeros(len(d),int);k=np.where(w==1,4,np.where(w==2,5,np.where(d>5,3,np.where(d>1.2,1,np.where(d<-11,6,np.where(d<-1.2,2,0))))))
    for a,b,v in _runs(k.copy()):
        if v<=3 and b-a<3 and a>0: k[a:b]=k[a-1] if k[a-1]!=6 else 2
        if v==6 and b-a<5: k[a:b]=2
    return k
def _dress(r):
    s=r['vs'];cut=lambda a,b:_rs(r['l'],max(0,s[a]),s[min(b,len(s)-1)])
    for f,ks in(('br',(3,4,5)),('tn',(6,7)),('bk',(1,)),('cu',(2,))):
        o=[]
        for a,b,v in _runs(r['vk']):
            if v not in ks: continue
            if o and o[-1][1]==a: o[-1][1]=b
            else: o.append([a,b])
        r[f]=[u for u in(cut(a,b) for a,b in o) if u.length>2]
_ch=set()
def _trim(n,d,end=-1):                                   # take d metres off the far end
    r=_rn(n);L=r['l'].length;k=r['vs']<=L-d-6;r['l']=_rs(r['l'],0,L-d)
    e=float(np.interp(L-d,r['vs'],r['vz'])),float(np.interp(L-d,r['vs'],r['vg']));kk=int(r['vk'][k][-1]);r['vz'],r['vg'],r['vk']=[np.append(np.asarray(r[f])[k],v) for f,v in(('vz',e[0]),('vg',e[1]),('vk',kk))];r['vs']=np.append(r['vs'][k],L-d);_dress(r);_ch.add(n)
for r in _RL:
    if 'vz' in r:
        for f in('vs','vz','vg','vk'): r[f]=np.asarray(r[f]).copy()
_trim('半岛线',196);_trim('北岸线',46)
r=_rn('雪山线');r['vk'][-1]=r['vk'][-2];_dress(r);_ch.add('雪山线')
# the freight branch comes down to the quay: a steep mile, under the hill, level with the road and the yard at the end
r=_rn('旧城货港支线');s=r['vs'];z=np.where(s<905,r['vz'][0]-(r['vz'][0]-14.5)*s/905,14.5);_pd=np.r_[z[0]-(z[1]-z[0])*np.arange(8,0,-1),z,np.full(8,z[-1])];z=ndi_.gaussian_filter1d(_pd,2,mode='nearest')[8:-8];z[0]=r['vz'][0];r['vz']=z;r['vk']=_kinds(r);_dress(r);_ch.add(r['n']);_br=r
print('freight branch steepest',round(float(np.abs(np.diff(r['vz'])/np.diff(s)).max()*100),1),[(round(float(s[a])),v) for a,b,v in _runs(r['vk'])])
_LJ=json.load(open('/tmp/h/levels0.json'));_xk=[t for t in _LJ['铁路和道路交叉'] if t['铁路']!=_br['n'] and not(t['铁路']=='半岛线' and _rn('半岛线')['l'].distance(Point(t['x'],t['y']))>6)]
for q in RD:
    if q['c']=='ghost' or not q['l'].intersects(_br['l']): continue
    for p in getattr(q['l'].intersection(_br['l']),'geoms',[q['l'].intersection(_br['l'])]):
        p=p.centroid;t=_br['l'].project(p);z=float(np.interp(t,_br['vs'],_br['vz']));g=float(np.interp(t,_br['vs'],_br['vg']));kd=int(_br['vk'][int(np.argmin(abs(_br['vs']-t)))]);it=dict(x=round(p.x,1),y=round(p.y,1),铁路=_br['n'],公路=q.get('n') or '小路',轨面高=round(z,1),地面高=round(g,1));print('branch meets',q['c'],q.get('n'),[round(p.x),round(p.y)],'rail over ground',round(z-g,1),kd)
        for f in('ov','oa'): q[f]=[b for b in(q.get(f) or []) if b.distance(p)>30]
        if kd==6: it.update(方式='铁路隧道在下',净空=round(g-z-6.5,1),路面高=round(g,1))
        elif z-g>=5: it.update(方式='铁轨在上，路从下面过',净空=round(z-g-.9,1),路面高=round(g,1))
        else:
            it.update(方式='平交道，有栏杆',净空=None,路面高=round(z,1));u,v=_br['l'].interpolate(t-4),_br['l'].interpolate(t+4);ra=math.atan2(v.y-u.y,v.x-u.x);sn=max(.34,abs(math.sin(ra-dirat(q['l'],q['l'].project(p)))));PT+=[('xing',p.x,p.y,ra,max(.5,q['w']/6/sn)),('barrier',p.x,p.y,ra,max(.9,q['w']/6.4))]
        _xk.append(it)
_main=[r for r in _RL if 'vz' in r and not r.get('sd')]
_MT=STRtree([r['l'] for r in _main])
# where a siding would leave its line inside a hill the hill is opened: a deep cutting instead of a tunnel
for r in _RL:
    if not r.get('sd'): continue
    for e in(0,-1):
        p=Point(r['l'].coords[e])
        for i in _MT.query(p,predicate='dwithin',distance=2.5):
            m=_main[i];t=m['l'].project(p);j=int(np.argmin(abs(m['vs']-t)))
            if m['vk'][j]!=6 or not r.get('dep'): continue
            for a,b,v in _runs(m['vk']):
                if a<=j<b and v==6:
                    d0,d1=j-a,b-j
                    if d1<=d0: m['vk'][max(a,j-3):b]=2
                    else: m['vk'][a:j+4]=2
                    _dress(m);_ch.add(m['n']);print('hill opened',m['n'],r['dep'],round(float(m['vs'][max(a,j-3)])),round(float(m['vs'][min(b,len(m["vs"])-1)])),'deepest',round(float((m['vz']-m['vg'])[max(a,j-3):b].min()),1) if d1<=d0 else '')
# every siding: its own heights, starting at the height of the line, never steeper than 2.8 in 100
_yd=[a['g'] for a in AR if a['k'] in('yard','court','asphalt','quay')];_ydt=STRtree(_yd);_sdz={};_nbs=0
_sd=sorted([r for r in _RL if r.get('sd')],key=lambda r:0 if any(_main[i]['l'].distance(Point(r['l'].coords[e]))<2.5 for e in(0,-1) for i in _MT.query(Point(r['l'].coords[e]).buffer(3))) else 1);_done=[]
import shapely as _sh
_sb_=SEA.boundary;_sh.prepare(_sb_)
def _tiles(g,o):
    a,b,c,d=g.bounds
    if g.geom_type=='Polygon' and (len(g.exterior.coords)<150 and not g.interiors or max(c-a,d-b)<60): o.append(g);return
    if g.geom_type!='Polygon': [_tiles(u,o) for u in getattr(g,'geoms',[]) if u.geom_type=='Polygon'];return
    for q in((box(a,b,(a+c)/2,d),box((a+c)/2,b,c,d)) if c-a>d-b else (box(a,b,c,(b+d)/2),box(a,(b+d)/2,c,d))): _tiles(g.intersection(q),o)
_lt=[];_tiles(SEA,_lt);_lt=STRtree(_lt)
for r in _sd:
    l=r['l'];n=max(3,int(l.length/8)+1);s=np.linspace(0,l.length,n);P=[l.interpolate(t) for t in s];g=np.array([_hr(p.x,p.y) for p in P]);g=ndi_.gaussian_filter1d(g,1.2);mz=np.full(n,np.nan)
    for i,p in enumerate(P):
        c=[(_main[q]['l'].distance(p),q) for q in _MT.query(p.buffer(40)) if _main[q]['l'].distance(p)<40]
        if c: m=_main[min(c)[1]];mz[i]=np.interp(m['l'].project(p),m['vs'],m['vz'])
    fix={}
    for i in(0,n-1):
        c=[(_main[q]['l'].distance(P[i]),q) for q in _MT.query(P[i].buffer(3))]
        if c and min(c)[0]<2.5: fix[i]=mz[i]
        else:
            c=[(t['l'].distance(P[i]),k) for k,t in enumerate(_done) if t['l'].distance(P[i])<2.5]
            if c: t=_done[min(c)[1]];fix[i]=float(np.interp(t['l'].project(P[i]),t['vs'],t['vz']))
    if len(fix)==2 or not np.isfinite(mz).any(): z=np.where(np.isfinite(mz),mz,g)
    else:
        # variables z, |z-ground|, |z-line|
        near=np.array([1. if np.isfinite(a) else 0. for a in mz]);w2=near*1.6;w1=1-near*.55;c=np.r_[np.zeros(n),w1,w2];A=[];B=[];ds=s[1]
        for i in range(n):
            for sg in(1,-1):
                q=np.zeros(3*n);q[i]=sg;q[n+i]=-1;A.append(q);B.append(sg*g[i])
                if near[i]: q=np.zeros(3*n);q[i]=sg;q[2*n+i]=-1;A.append(q);B.append(sg*mz[i])
                if i+1<n: q=np.zeros(3*n);q[i+1]=sg;q[i]=-sg;A.append(q);B.append(.028*ds)
        o=_lp(c,A_ub=np.array(A),b_ub=B,bounds=[(fix[i],fix[i]) if i in fix else (None,None) for i in range(n)]+[(0,None)]*(2*n),method='highs');z=o.x[:n] if o.status==0 else np.where(np.isfinite(mz),mz,g)
        if o.status: print('siding heights not solved',r.get('dep'))
    wt=None
    if len(WT.query(l,predicate='intersects')) or l.distance(_sb_)<60:
        wt=np.array([1 if len(WT.query(p,predicate='intersects')) else 0 if len(_lt.query(p,predicate='intersects')) else 2 for p in P])
    r['vs'],r['vz'],r['vg']=s,z,g;r['vk']=_kinds(r,wt)
    for i,p in enumerate(P):                             # beside its line it is what the line is
        c=[(_main[q]['l'].distance(p),q) for q in _MT.query(p.buffer(13)) if _main[q]['l'].distance(p)<13]
        if c:
            m=_main[min(c)[1]];k=int(m['vk'][int(np.argmin(abs(m['vs']-m['l'].project(p))))])
            if k in(6,7) or r['vk'][i]==6: r['vk'][i]=k if k in(2,6,7) else 2
    if len(fix)<2: r['vk'][r['vk']==6]=2
    on=_uu_([_yd[i] for i in _ydt.query(l,predicate='intersects')]) if len(_ydt.query(l,predicate='intersects')) else None;_dress(r)
    if on is not None:
        for f in('bk','cu'): r[f]=[u for v in r[f] for u in getattr(v.difference(on),'geoms',[v.difference(on)]) if u.geom_type=='LineString' and u.length>3]
    _done.append(r);_sdz.setdefault(r.get('dep') or '待避线',[]).append((round(float((z-g).min()),1),round(float((z-g).max()),1),''.join(map(str,r['vk']))))
for k,v in _sdz.items(): print('siding',k,v)
# buffer stops
_al=STRtree([r['l'] for r in _RL]);_bs=[]
for k,r in enumerate(_RL):
    for e in(0,-1):
        p=Point(r['l'].coords[e])
        if any(i!=k and _RL[i]['l'].distance(p)<2.5 for i in _al.query(p.buffer(3))): continue
        t=dirat(r['l'],0 if e==0 else r['l'].length)+(math.pi if e==0 else 0);_bs.append((p.x,p.y,t))
PT[:]=[p for p in PT if not(p[0]=='bollard' and any(abs(p[1]-b[0])<4 and abs(p[2]-b[1])<4 for b in _bs))]+[('bufstop',x-1.2*math.cos(t),y-1.2*math.sin(t),t,1) for x,y,t in _bs];NT['buffer stops']=len(_bs)
# the table for the game
_VK=('地面','路堤','路堑','高架','跨河桥','跨海桥','隧道','水下隧道');_sg=[t for t in _LJ['铁路分段'] if t['线'] not in _ch]
for r in _RL:
    if 'vz' not in r or not(r.get('n') in _ch or r.get('sd')): continue
    s,z=r['vs'],r['vz'];one=r.get('sd') or r['n'] not in('横贯线','眠风环线','南环线','雪山线','小叶线')
    for a,b,v in _runs(r['vk']):
        b=min(b,len(s)-1)
        if b<=a: continue
        l=_rs(r['l'],s[a],s[b]).simplify(.4);_sg.append(dict(线=r.get('n') or (r.get('dep') or '待避线'),类型=_VK[v],起=round(float(s[a])),止=round(float(s[b])),起点高=round(float(z[a]),1),终点高=round(float(z[b]),1),坡度=round(float(np.abs(np.diff(z[a:b+1])/np.diff(s[a:b+1])).max()*100),1),股道='单线' if one else '双线',图层={0:0,1:0,2:0,3:1,4:1,5:1,6:-1,7:-1}[v],线形=[[round(x,1),round(y,1),round(float(np.interp(r['l'].project(Point(x,y)),s,z)),1)] for x,y in l.coords]))
_LJ['铁路分段']=_sg;_LJ['铁路和道路交叉']=_xk;json.dump(_LJ,open('/tmp/h/levels.json','w'),ensure_ascii=False)
