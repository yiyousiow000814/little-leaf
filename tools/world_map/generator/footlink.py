# pavements that do not stop: from every station, school, bus stop, clinic and sight a pavement on one side leads to the pavement of the next houses, and short gaps are closed. exec'd in surf.py once PB is laid
import heapq as _hq9
_fk=[k for k in MT if RN[k]['c'] not in('ramp',) and not RN[k].get('hwy') and not RN[k].get('tn') and SL[k].length>4];_fs=[];_fi={};_fa=collections.defaultdict(list);_pv9=STRtree(PB)
for k in _fk:
    l=SL[k];n=max(1,int(l.length/9));p=None
    for i in range(n+1):
        s=l.length*i/n;q=l.interpolate(s);j=len(_fs);_fs.append((k,s,q.x,q.y));_fi[(k,i)]=j
        if p is not None: _fa[p].append((j,l.length/n));_fa[j].append((p,l.length/n))
        p=j
_fp=shapely.points([(a[2],a[3]) for a in _fs]);_ft9=STRtree(_fp)
for k in _fk:                                            # where roads meet one can walk on
    for e in(0,-1):
        p=Point(SL[k].coords[e]);i=_fi[(k,0)] if e==0 else _fi[(k,max(1,int(SL[k].length/9)))]
        for j in _ft9.query(p,predicate='dwithin',distance=7):
            if _fs[j][0]!=k: d=p.distance(_fp[j]);_fa[i].append((int(j),d+3));_fa[int(j)].append((i,d+3))
_side9=np.zeros((len(_fs),2),bool)
for sd in(0,1):
    q=[]
    for k,s,x,y in _fs: t=dirat(SL[k],s);o=(RN[k]['w']/2+1.3)*(1 if sd else -1);q.append((x-math.sin(t)*o,y+math.cos(t)*o))
    q=shapely.points(q);_side9[np.unique(_pv9.query(q,predicate='intersects')[0]),sd]=True
_have=_side9.any(1);D9=np.full(len(_fs),1e9);F9=np.full(len(_fs),-1);hq=[]
for i in np.nonzero(_have)[0]: D9[i]=0;hq.append((0.,int(i)))
_hq9.heapify(hq)
while hq:
    d,i=_hq9.heappop(hq)
    if d>D9[i] or d>1300: continue
    for j,c in _fa[i]:
        if d+c<D9[j]: D9[j]=d+c;F9[j]=i;_hq9.heappush(hq,(d+c,j))
_mk={};_gl=[]
_far={'eye':650,'leaf':650,'train':1300,'cable':1300,'ferry':1300,'school':1300,'bus':1300,'cross':1300,'hospital':1300,'market':1300,'temple':700,'star':600,'palm':600,'steam':700,'bed':700,'bowl':500,'cup':500,'basket':700,'book':700,'home':600}
for p in W['pois']:
    if p['i'] in _far: _gl.append((p['x'],p['y'],_far[p['i']],p['n']))
for p in PT:
    if p[0].startswith('bs_'): _gl.append((p[1],p[2],700,'巴士站'))
_done9=0;_long=0
for x,y,m,n in _gl:
    q=_ft9.query(Point(x,y),predicate='dwithin',distance=75)
    if not len(q): continue
    i=int(min(q,key=lambda j:_fp[j].distance(Point(x,y))+D9[j]*.02));k=_fs[i][0];t=dirat(SL[k],_fs[i][1]);sd=int(-math.sin(t)*(x-_fs[i][2])+math.cos(t)*(y-_fs[i][3])>0)
    if D9[i]>m: _long+=D9[i]<1e8;continue
    _done9+=1;pt=(x,y)
    while i>=0 and not _have[i]:
        k=_fs[i][0];_mk.setdefault(i,sd);j=int(F9[i])
        if j<0: break
        if _fs[j][0]!=k:                                 # stay on the same side round the corner
            t1=dirat(SL[k],_fs[i][1]);o=(1 if _mk[i] else -1)*(RN[k]['w']/2+1);P9=(_fs[i][2]-math.sin(t1)*o,_fs[i][3]+math.cos(t1)*o);t2=dirat(SL[_fs[j][0]],_fs[j][1]);sd=int(-math.sin(t2)*(P9[0]-_fs[j][2])+math.cos(t2)*(P9[1]-_fs[j][3])>0)
        i=j
# short gaps between two stretches of one road
for k in _fk:
    n=max(1,int(SL[k].length/9));h=[_have[_fi[(k,i)]] or _fi[(k,i)] in _mk for i in range(n+1)];i=0
    while i<=n:
        if h[i]: i+=1;continue
        j=i
        while j+1<=n and not h[j+1]: j+=1
        if i>0 and j<n and (j-i+1)*SL[k].length/n<260:
            a=_fi[(k,i-1)];b=_fi[(k,j+1)];sd=int(_side9[a,1]) if _side9[a].any() else _mk.get(a,1)
            for z in range(i,j+1): _mk.setdefault(_fi[(k,z)],sd)
        i=j+1
# one side per stretch, then the strips themselves
_by=collections.defaultdict(dict)
for i,sd in _mk.items(): _by[_fs[i][0]][round(_fs[i][1]/max(.01,SL[_fs[i][0]].length/max(1,int(SL[_fs[i][0]].length/9))))]=sd
FLK=[]
for k,v in _by.items():
    n=max(1,int(SL[k].length/9));st=SL[k].length/n;ix=sorted(v);runs=[]
    for i in ix:
        if runs and i-runs[-1][-1]==1: runs[-1].append(i)
        else: runs.append([i])
    for r_ in runs:
        sd=int(sum(v[i] for i in r_)*2>=len(r_));a=max(0,(r_[0]-1.25)*st);b=min(SL[k].length,(r_[-1]+1.25)*st)
        if b-a<3: continue
        l=substring(SL[k],a,b);w=RN[k]['w']/2+2.4;g=l.buffer(w*(1 if sd else -1),single_sided=True,join_style=1)
        PB.append(g);FLK.append((k,a,b,sd));RN[k].setdefault('fl',[]).append((round(a,1),round(b,1),sd))
NT['pavement carried on, metres']=round(sum(b-a for _,a,b,_ in FLK));NT['goals with a pavement']=_done9;NT['goals too far for a pavement']=_long;print('footlink',len(FLK),'stretches',NT['pavement carried on, metres'],'m, goals',_done9,'too far',_long,flush=True)
