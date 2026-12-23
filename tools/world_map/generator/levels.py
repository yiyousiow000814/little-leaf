# who is above and who is below: every place where tracks, roads, rivers and shipping lanes meet, solved with real heights (exec'd in build2.py after net.py)
from shapely.ops import substring as _sub14
_XT=[];_XN=dict(road_over='公路桥在上，铁轨在下',rail_over='铁轨在上，路从下面过',level='平交道，有栏杆',level_s='平交道，只有铃和告示牌')
_main14=[r for r in rails if 'vz' in r];_run14=lambda k:[(a,b,k[a]) for a,b in (lambda e:list(zip(e[:-1],e[1:])))([0]+[i for i in range(1,len(k)) if k[i]!=k[i-1]]+[len(k)])]
_VC=('地面','路堤','路堑','高架','跨河桥','跨海桥','隧道','水下隧道')
def _z14(r,p): return float(np.interp(r['l'].project(Point(p)),r['vs'],r['vz']))
for r in _main14:                                  # a gap of a few metres between two tunnels is one tunnel
    s=np.asarray(r['vs']);k=np.asarray(r['vk']).copy()
    for a,b,v in _run14(list(k)):
        if v not in(6,7) and a>0 and b<len(k) and k[a-1] in(6,7) and k[b] in(6,7) and s[b]-s[a]<95 and v not in(3,4,5): k[a:b]=6
    r['vk']=k
    cut=lambda a,b:_sub14(r['l'],s[max(0,a)],s[min(len(s)-1,b)])
    for f,ks in(('br',(3,4,5)),('tn',(6,7)),('bk',(1,)),('cu',(2,))): r[f]=[cut(a,b) for a,b,v in _merge(_run14(list(k)),ks)]
_rt=STRtree([q['l'] for q in roads]);_bt=STRtree([b['g'] for b in blds]);_bar=[];_no=0
for q in roads: q['ov']=[];q['oa']=[];q['un']=[]
for r in _main14:
    for i in _rt.query(r['l'],predicate='intersects'):
        q=roads[i]
        if q['c']=='ghost': continue
        X=r['l'].intersection(q['l'])
        for p in getattr(X,'geoms',[X]):
            p=p.centroid if p.geom_type!='Point' else p;s=q['l'].project(p);L=q['l'].length;z=_z14(r,(p.x,p.y));g=hz(p.x,p.y);d=z-g;kd=int(r['vk'][int(np.argmin(abs(np.asarray(r['vs'])-r['l'].project(p))))]);w=q['w'];big=q['c'] in('hw','main')
            if any(math.dist((p.x,p.y),(t['x'],t['y']))<9 and t['路'] is q for t in _XT): continue
            t=r['l'].project(p);u,v=r['l'].interpolate(max(0,t-4)),r['l'].interpolate(min(r['l'].length,t+4));ra=math.atan2(v.y-u.y,v.x-u.x);u,v=q['l'].interpolate(max(0,s-4)),q['l'].interpolate(min(L,s+4));qa=math.atan2(v.y-u.y,v.x-u.x);sn=max(.34,abs(math.sin(ra-qa)))
            it=dict(x=round(p.x,1),y=round(p.y,1),路=q,轨=r,铁路=r['n'],公路=q.get('n') or {'hw':'公路','main':'大街','street':'街','rural':'乡道','lane':'小路','trail':'步道','path':'小径','track':'田埂路'}.get(q['c'],'小路'),轨面高=round(z,1),地面高=round(g,1))
            seen=kd in(6,7)
            if seen: it.update(方式='铁路隧道在下',净空=round(-d-6.5,1),路面高=round(g,1));_XT.append(it);continue
            free=not len(_bt.query(_sub14(q['l'],max(0,s-95),min(L,s+95)).buffer(w/2+9),predicate='intersects')) and s>70 and L-s>70
            if d>=3.2:                              # the line passes over: the road dips a little where it must
                need=5.2 if big else 4.2 if q['c'] in('rural','street','lane') else 2.6;dip=max(0,need-d);it.update(方式=_XN['rail_over'],净空=round(max(d,need)-.9,1),路面高=round(g-dip,1))
                if kd in(0,1,2):
                    h=(w/2+3.5)/sn;b=_sub14(r['l'],max(0,t-h),min(r['l'].length,t+h));r['br'].append(b)
                    r['bk']=[u for a_ in r['bk'] for u in(lambda z_:[v_ for v_ in getattr(z_,'geoms',[z_]) if v_.geom_type=='LineString' and v_.length>3])(a_.difference(b.buffer(.5)))]
            elif d<=-4.6 or(big and q['c']=='hw' and free):
                up=max(0,6.6+d);h=(5.2+w*.25)/sn+(3 if up>1 else 1);q['ov'].append(_sub14(q['l'],max(0,s-h),min(L,s+h)));it.update(方式=_XN['road_over'],净空=round(max(-d,6.6)-.9,1),路面高=round(g+up,1))
                if up>.8:
                    e=min(up/.055,s-4,L-s-4);[q['oa'].append(l) for l in(_sub14(q['l'],max(0,s-h-e),s-h+1),_sub14(q['l'],s+h-1,min(L,s+h+e))) if l.length>4]
            else:
                small=q['c'] in('trail','path','track');it.update(方式=_XN['level_s' if small else 'level'],净空=None,路面高=round(z,1));pts.append(('xing',p.x,p.y,ra,max(.5,w/6/sn)))
                if not small: pts.append(('barrier',p.x,p.y,ra,max(.9,w/6.4)))
                else: a=qa;pts.append(('board',p.x+math.cos(a)*5/sn-math.sin(a)*1.8,p.y+math.sin(a)*5/sn+math.cos(a)*1.8,ra,.7))
                if abs(d)>1.2:
                    e=min(abs(d)/.06,s-3,L-s-3)
                    if d>0 and e>6: q['oa'].extend([_sub14(q['l'],max(0,s-e),max(.5,s-3)),_sub14(q['l'],s+3,min(L,s+e))])
            _XT.append(it)
exec(open('/tmp/h/siding.py').read())
# water: rivers under the line, sea lanes under the bridges
_XW=[];_deck=lambda r,p:_z14(r,p)-1.4
for r in _main14:
    for a,b,v in _run14(list(r['vk'])):
        if v in(4,5): s=np.asarray(r['vs']);m=float((s[a]+s[min(b,len(s)-1)])/2);p=r['l'].interpolate(m);_XW.append(dict(x=round(p.x,1),y=round(p.y,1),铁路=r['n'],种类=_VC[v],长=round(float(s[min(b,len(s)-1)]-s[a])),桥底离水面=round(float(min(np.asarray(r['vz'])[a:b])-(0 if v==5 else min(np.asarray(r['vg'])[a:b])))-1.4,1)))
_XS=[]
for l in lines:
    if l['k'] not in('ferry','cargo'): continue
    need=24. if l['k']=='cargo' else 5.5
    for r in _main14:
        if not l['l'].intersects(r['l']): continue
        X=l['l'].intersection(r['l'])
        for p in getattr(X,'geoms',[X]): p=p.centroid;c=_deck(r,(p.x,p.y));_XS.append(dict(x=round(p.x,1),y=round(p.y,1),航线=l.get('n'),桥=r['n']+'铁路桥',净空=round(c,1),船高=need,够=bool(c>=need)))
    for q in roads:
        if q['c'] not in('hw','main','rural') or not l['l'].intersects(q['l']): continue
        X=l['l'].intersection(q['l'])
        for p in getattr(X,'geoms',[X]):
            p=p.centroid
            if LAND.contains(p): continue
            c=max(12.,28. if l['k']=='cargo' or any(math.dist((p.x,p.y),s_[:2])<700 for s_ in SHIPWAY) else 12.)-1.6;_XS.append(dict(x=round(p.x,1),y=round(p.y,1),航线=l.get('n'),桥=(q.get('n') or '公路')+'公路桥',净空=round(c,1),船高=need,够=bool(c>=need)))
import collections as _co14
print('crossings',len(_XT),dict(_co14.Counter(t['方式'] for t in _XT)),'over water',len(_XW),'ships',len(_XS),'too low',[t for t in _XS if not t['够']])
_bad=[(t['铁路'],t['公路'],t['x'],t['y'],t['净空']) for t in _XT if t['净空'] is not None and t['净空']<1.6]+[(w_['铁路'],w_['x'],w_['y'],w_['桥底离水面']) for w_ in _XW if w_['桥底离水面']<2.5]
print('levels wrong',_bad)
# each stretch of line, and each station, in one table for the game
_SEG=[]
for r in _main14:
    s=np.asarray(r['vs']);z=np.asarray(r['vz']);tr=2 if r['n'] in('横贯线','眠风环线','南环线','雪山线','小叶线') else 1
    for a,b,v in _run14(list(r['vk'])):
        b=min(b,len(s)-1);l=_sub14(r['l'],s[a],s[b]) if b>a else None
        if l is None or l.length<1: continue
        _SEG.append(dict(线=r['n'],类型=_VC[v],起=round(float(s[a])),止=round(float(s[b])),起点高=round(float(z[a]),1),终点高=round(float(z[b]),1),坡度=round(float(np.abs(np.gradient(z[a:b+1],s[a:b+1])).max()*100),1) if b-a>0 else 0,股道='单线' if tr==1 else '双线',图层={0:0,1:0,2:0,3:1,4:1,5:1,6:-1,7:-1}[int(v)],线形=[[round(x,1),round(y,1),round(float(np.interp(r['l'].project(Point(x,y)),s,z)),1)] for x,y in l.simplify(1).coords]))
_STL=[]
for n,v in NODE.items():
    if 'rail' in v['m']:
        r=min(_main14,key=lambda r:r['l'].distance(Point(v['x'],v['y'])));i=int(np.argmin(abs(np.asarray(r['vs'])-r['l'].project(Point(v['x'],v['y'])))));k=int(r['vk'][i]);_STL.append(dict(站=n,月台高=round(float(r['vz'][i])+1,1),地面高=round(float(r['vg'][i]),1),形式='高架站' if k in(3,4,5) else '地下站' if k in(6,7) else '路堤站' if k==1 else '路堑站' if k==2 else '地面站',线路=[l['no'] for l in LINES if n in l['s']]))
_cl=lambda t:{k:v for k,v in t.items() if k not in('路','轨')}
json.dump({'说明':'高度单位是米，海面是 0。图层 -1 在地下，0 在地面，1 在桥上。线形的每个点是 x、y、轨面高度，相邻两段的高度一定接得上。','铁路分段':_SEG,'车站':_STL,'铁路和道路交叉':[_cl(t) for t in _XT],'铁路过水':_XW,'船从桥下过':_XS},open('/tmp/h/levels.json','w'),ensure_ascii=False)
_j=0
for r in _main14: d_=np.abs(np.diff(r['vz'])/np.diff(r['vs']));_j=max(_j,float(d_.max()))
print('segments',len(_SEG),'stations',_co14.Counter(t['形式'] for t in _STL),'steepest',round(_j*100,1))
