# the three misty places go; one stretch of the map stays empty behind a snow storm that never ends. exec'd first in joints.py
_old=[a for a in AR if a['k']=='mist'];_mz=unary_union([a['g'].buffer(75) for a in _old]) if _old else Point(0,0).buffer(.1)
AR[:]=[a for a in AR if a['k']!='mist'];_n=len(RD);RD[:]=[r for r in RD if not(r.get('isl')==2 and r['c']=='trail' and any(a['g'].buffer(66).intersects(Point(r['l'].coords[-1])) for a in _old))]
PT[:]=[p for p in PT if not(p[0] in('stele','glowlamp','archway','greattree','well','lantern','bs_snow','snowheap') and _mz.contains(Point(p[1],p[2])) and any(math.dist((p[1],p[2]),(a['g'].centroid.x,a['g'].centroid.y))<260 for a in _old))]
W['pois'][:]=[p for p in W['pois'] if p['n'] not in('旧光谷','听雪坳','回头坡')];print('old misty places gone',len(_old),'trails',_n-len(RD))
_c=(12050,1850);AR.append(dict(k='mist',g=Polygon([(_c[0]+640*(1+.13*math.sin(3*t+1)+.08*math.sin(5*t+2))*math.cos(t),_c[1]+520*(1+.12*math.sin(2*t+.5)+.09*math.sin(4*t))*math.sin(t)) for t in np.arange(0,6.28,.1)]),a=0,pri=30))
W['pois'].append(dict(i='mist',n='忘归谷',x=_c[0],y=_c[1],d='地图上只有这一块是空着的。风雪从来没有停过。画地图的人去过三次，每次都从同一个地方走出来，口袋里多了一颗糖。',lv=1,set=1))
_zz=AR[-1]['g'].buffer(-60);_nb=len(BL);BL[:]=[b for b in BL if not _zz.contains(b['g'].centroid)];RD[:]=[r for r in RD if not(r['c'] in('trail','path') and _zz.contains(r['l'].interpolate(.5,normalized=True)) and not r.get('n'))];print('taken out of the storm: houses',_nb-len(BL),'pts',sum(_zz.contains(Point(p[1],p[2])) for p in PT if p[0] not in('pine','round')))

# the stream of the southern slope starts at a warm spring under the outer wall, not in the middle of the storm; no water of the valley leaves it
_wv=affinity.scale(Point(12050,1850).buffer(1,64),430,372).union(box(11500,1400,12600,2296));_wq=0
for a in list(AR):
    if a['k'] in('water','mossbed','snowbridge') and a['g'].intersects(_wv) and a['g'].centroid.distance(Point(12050,1850))<1300 and a['g'].bounds[0]>11800:
        d=a['g'].difference(_wv);_wq+=1
        d=max([u for u in getattr(d,'geoms',[d]) if u.geom_type=='Polygon'],key=lambda u:u.area,default=None)
        if d is None or d.area<8: AR.remove(a)
        else: a['g']=d
for l in list(LN):
    if l['k']=='brook' and l['l'].intersects(_wv) and l['l'].bounds[0]>11800:
        d=l['l'].difference(_wv);d=max([u for u in getattr(d,'geoms',[d]) if u.geom_type=='LineString'],key=lambda u:u.length,default=None)
        if d is None or d.length<8: LN.remove(l)
        else: l['l']=d;print('warm spring at',[round(v) for v in d.coords[0]],[round(v) for v in d.coords[-1]])
PT[:]=[p for p in PT if not(p[0] in('stone','fern','fall','stele') and _wv.contains(Point(p[1:3])) and abs(p[1]-12050)<430)]
