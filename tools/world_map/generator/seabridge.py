# cameras, call boxes and ways down on the sea bridges, and who gets there how fast (exec'd in build2.py after levels.py)
from skimage.graph import MCP_Geometric as _MCP
_BR=[];_n17=0
for r in _main14:
    for a,b,v in _run14(list(r['vk'])):
        if v==5:
            s0,s1=float(r['vs'][a]),float(r['vs'][min(b,len(r['vs'])-1)])
            if s1-s0>120: _BR.append((r,s0,s1))
_C17=24.;_ny,_nx=int(17604/_C17)+1,int(28008/_C17)+1
from PIL import Image as _I17,ImageDraw as _D17
_im=_I17.new('L',(_nx,_ny),0);_dr=_D17.Draw(_im)
for g in LAND.geoms:
    _dr.polygon([(x/_C17,y/_C17) for x,y in g.exterior.coords],fill=1)
    for h in g.interiors: _dr.polygon([(x/_C17,y/_C17) for x,y in h.coords],fill=0)
_cost=np.where(np.asarray(_im)>0,-1.,1.);_BOAT={}
for p in SEAP:
    if not p['boats'] or not p.get('dock'): continue
    c=_cost.copy();j,i=int(p['dock'][1]/_C17),int(p['dock'][0]/_C17);c[max(0,j-1):j+2,max(0,i-1):i+2]=1.;m=_MCP(c,fully_connected=True);_BOAT[p['n']]=m.find_costs([(j,i)])[0]*_C17
def _boat(p):
    j,i=int(p[1]/_C17),int(p[0]/_C17);o=[(float(np.min(d[max(0,j-2):j+3,max(0,i-2):i+3])),n) for n,d in _BOAT.items()];return min(o)
_lo=[dict(n=p['n'],l=p['loco'][0],s=p['loco'][1]) for p in SEAP if p['loco']]
for n,x,y in(('眠风车辆段',26100,11300),):
    r=next(r for r in _main14 if r['n']=='眠风环线');_lo.append(dict(n=n,l='眠风环线',s=r['l'].project(Point(DEPOT[n][:2] if n in DEPOT else (x,y)))))
def _loco(r,s):
    o=[]
    for q in _lo:
        if q['l']!=r['n']: continue
        d=abs(q['s']-s);d=min(d,r['l'].length-d) if r['n']=='眠风环线' else d;o.append((d,q['n']))
    return min(o)
_ref=[]                                                  # refuge platforms along each line
for a in areas:
    if a['k']=='platform' and a.get('pri')==3.2:
        for r in _main14:
            if r['l'].distance(a['g'])<4: _ref.append((r['n'],r['l'].project(a['g'].centroid)))
for n,v in NODE.items():                                 # a station platform serves as well
    if 'rail' in v['m']:
        for r in _main14:
            if r['l'].distance(Point(v['x'],v['y']))<40: _ref.append((r['n'],r['l'].project(Point(v['x'],v['y']))))
_T17=[];_num='一二三四五六七八九十'
for i,(r,s0,s1) in enumerate(_BR):
    L=s1-s0;l=r['l'];w=r['w'];fr=lambda s:(l.interpolate(s),(lambda a,b:math.atan2(b.y-a.y,b.x-a.x))(l.interpolate(max(0,s-3)),l.interpolate(min(l.length,s+3))))
    ship=[l.project(Point(t['x'],t['y'])) for t in _XS if t['桥']==r['n']+'铁路桥' and s0-5<l.project(Point(t['x'],t['y']))<s1+5 and l.distance(Point(t['x'],t['y']))<5]
    n=max(1,round(L/190));st=[]
    for k in range(n):                                   # a stair down a pier to a floating stage, never in the ships' way
        s=s0+(k+.5)*L/n
        for u in sorted(range(-90,91,6),key=abs):
            if all(abs(s+u-q)>42 for q in ship) and s0+20<s+u<s1-20: s+=u;break
        else: print('no room for a stage',i,k);continue
        p,t=fr(s);sd=1 if k%2 else -1;q=(p.x-math.sin(t)*sd*(w/2+2.6),p.y+math.cos(t)*sd*(w/2+2.6))
        if LAND.contains(Point(q)): continue
        pts.append(('landstage',*q,t+(0 if sd>0 else math.pi),1));st.append(s)
    nc=max(2,round(L/95));cams=0
    for k in range(nc):
        s=s0+(k+.5)*L/nc;p,t=fr(s);sd=-1 if k%2 else 1;pts.append(('cctv',p.x-math.sin(t)*sd*(w/2+1.5),p.y+math.cos(t)*sd*(w/2+1.5),t+(0 if k%2 else math.pi),.8));cams+=1
        if k%2==0: pts.append(('sospole',p.x+math.sin(t)*sd*(w/2+1.3),p.y-math.cos(t)*sd*(w/2+1.3),t,.8))
    S=np.linspace(s0,s1,13);B=[_boat(l.interpolate(s).coords[0]) for s in S];d,who=max(B);bm=[3+q[0]/580 for q in B];O=[_loco(r,s) for s in S];od,ow=max(O);om=8+od/670
    rf=max(min([min(abs(s-q),(l.length-abs(s-q)) if r['n']=='眠风环线' else 1e9) for n_,q in _ref if n_==r['n']] or [9e9]) for s in S)
    gap=max(np.diff([s0]+sorted(st)+[s1])) if st else L;nm=f'跨海{_num[i]}号桥';p,t=fr((s0+s1)/2);near=_boat(p.coords[0])[1]
    _T17.append({'桥':nm,'线':r['n'],'起':round(s0),'止':round(s1),'长':round(L),'x':round(p.x,1),'y':round(p.y,1),'镜头':cams,'求救电话':(nc+1)//2,'下水梯':[{'x':round(l.interpolate(s).x,1),'y':round(l.interpolate(s).y,1)} for s in st],'离下水梯最远':round(float(max(st[0]-s0,s1-st[-1],*(np.diff(st)/2 if len(st)>1 else [0])))) if st else None,'救援艇':near,'救援艇最慢几分钟':round(max(bm)),'救援机车':ow,'机车最慢几分钟':round(om),'到避险站台或车站最远':round(rf) if rf<1e8 else None})
    pois.append(dict(i='train',n=nm,x=p.x,y=p.y,d=f"{r['n']}，长 {round(L)} 米。{cams} 个镜头看着，有 {(nc+1)//2} 部求救电话和 {len(st)} 座下水梯。火车停在桥上，{near}的救援艇最多 {round(max(bm))} 分钟到，{ow}的救援机车最多 {round(om)} 分钟到。",lv=0,set=1))
    print(_T17[-1])
json.dump({'说明':'火车在海上停住以后怎么救。长度单位是米。救援艇按每小时 35 公里、出动 3 分钟算；救援机车按每小时 40 公里、出动 8 分钟算，都是设定。',
 '步骤':['镜头、车轮检查门和桥上的感应器都接到桥救屿的监控中心。火车在桥上停超过一分钟就亮红灯，前后的火车立刻停下。','还能滑行或还有电的车，开到最近的避险站台，大家下车进避险屋。','动不了的车，由救援机车拖到最近的避险站台。','拖不动，就让旁边那条轨道的空车开过来接人。','只有着火或桥坏了才走下水梯，由救援艇接走。','桥工屿的抢修班最后上桥修车修轨。'],
 '据点':[{'名字':p['n'],'x':round(p['at'][0],1),'y':round(p['at'][1],1),'值班':p['manned'],'救援艇':p['boats'],'救援机车':bool(p['loco'])} for p in SEAP],'跨海桥':_T17},open('/tmp/h/searescue.json','w'),ensure_ascii=False,indent=0)
