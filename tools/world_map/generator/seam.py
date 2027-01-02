# finds every place where two things meet and says which are not joined well (exec'd at the end of joints.py) -> seams.json
_B=[];_N=collections.Counter();_bad=lambda k,p,w='':_B.append((k,round(p.x,1),round(p.y,1),w));S_=SEAM_;FT=STRtree(S_['FP']) if S_['FP'] else None;_yall=[u for a in AR if a['k'] in('plaza','parking','sandp','asphalt','court','yard','quay','plaza_d','court_d','gravelc','snowlot','schoolyard','sandlot','site','platform','grass_p','deck','pier','slab') for u in poly(a['g'])];_yq=STRtree(_yall)
near=lambda T,L,p,d:any(L[i].distance(p)<d for i in T.query(p.buffer(d)))
for p,ks in S_['nodes'].values():
    ks=[k for k in ks if S_['SL'][k].distance(p)<2.9];c=[k for k in ks if k in S_['MT']]
    if len(c)>1:
        _N['road to road']+=1;m=min(S_['RN'][k]['w'] for k in c);d=p.buffer(m/2-.5);u=_uu([UP[i] for i in UT.query(d,predicate='intersects')])
        if d.difference(u).area>.4 and not any(b.distance(p)<6 for k in c for b in(S_['RN'][k].get('tn') or [])): _bad('road to road',p,round(d.difference(u).area,1))
        b=u.intersection(p.buffer(m/2+7))
    if len(ks)>len(c) and c:
        _N['path to road']+=1
        for k in ks:
            if k in c: continue
            l=S_['SL'][k];s=l.project(p);far=[l.interpolate(min(l.length,s+t)) for t in(S_['RN'][c[0]]['w']/2+4,)] if s<l.length/2 else [l.interpolate(max(0,s-S_['RN'][c[0]]['w']/2-4))]
            if l.length<9: continue
            z=LineString([p,far[0]]);cov=_uu([UP[i] for i in UT.query(z,predicate='intersects')]+[WP[i] for i in WPT.query(z,predicate='intersects')]+[S_['FP'][i] for i in FT.query(z,predicate='intersects')]+[_yall[i] for i in _yq.query(z,predicate='intersects')]).buffer(.15);x=l.intersection(z.buffer(1)).difference(cov)
            if x.length>.9: _bad('path to road',p,round(x.length,1))
for k,e,p in S_['open']:
    r=S_['RN'][k]
    if near(_yq,_yall,p,2.6): 
        if k in S_['MT']:
            _N['road to yard']+=1;m=[l for l in MO if l.distance(S_['SL'][k])<1.5]
            cw_=sum(UP[i].intersection(_yall[y].exterior.buffer(.4)).intersection(p.buffer(r['w']*1.6)).area for y in _yq.query(p.buffer(2.6),predicate='intersects') for i in UT.query(p.buffer(r['w']*1.6),predicate='intersects'))/.6
            if (not m or max(l.length for l in m)<r['w']*.6) and cw_<r['w']*.6: _bad('road to yard',p,round(max([l.length for l in m] or [0]),1))
        else:
            _N['path to yard']+=1
            if not near(FT,S_['FP'],p,3) and not near(UT,UP,p,3) and not near(_yq,_yall,p,.3): _bad('path to yard',p)
    elif k in S_['MT']:
        _N['road that ends']+=1;q=p.buffer(r['w']/2+.45)
        if not near(UT,UP,p,.1): _bad('road that ends',p)
    else: _N['path that ends']+=1
for k,b in S_['BRL']:
    if k in S_['MT']:
        _N['road on a bridge']+=1;x=b.difference(_uu([UP[i] for i in UT.query(b,predicate='intersects')]).buffer(.05)).length
        if x>.5: _bad('road on a bridge',b.interpolate(.5,normalized=True),round(x,1))
_sw=[l for l in LN if l['k']=='swale'];_no=UP+WP+_yall;_nt=STRtree(_no)
for l in _sw:
    _N['ditch']+=1
    if any(_no[i].distance(l['l'])<.12 for i in _nt.query(l['l'].buffer(.2),predicate='intersects')): _bad('ditch',l['l'].interpolate(.5,normalized=True))
for u in WK:
    _N['pavement']+=1
    if u.area<6: _bad('pavement crumb',u.centroid,round(u.area,1))
_wq=STRtree(WK)
for i,u in enumerate(WK):                                # two pieces that nearly meet, with nothing between them
    for j in _wq.query(u.buffer(3)):
        if j<=i: continue
        d=u.distance(WK[j])
        if .05<d<3:
            s=shapely.shortest_line(u,WK[j]);h=s.buffer(.3)
            if not len(UT.query(h,predicate='intersects')) and not len(_ht.query(h,predicate='intersects')) and not len(WT.query(h,predicate='intersects')) and not len(_yq.query(h,predicate='intersects')) and not len(_rt.query(s.buffer(3),predicate='intersects')): _bad('gap in the pavement',s.centroid,round(d,1))
_rq=STRtree(UP);_wq2=STRtree(WP)
for b in BL:
    if b['k'] in('arcade','canopy','footbridge'): continue
    _N['house beside the road']+=1;a_=sum(UP[i].intersection(b['g']).area for i in _rq.query(b['g'],predicate='intersects'))+sum(WP[i].intersection(b['g']).area for i in _wq2.query(b['g'],predicate='intersects'))
    if a_>1.2: _bad('house in the road',b['g'].centroid,round(a_,1))
_pvr=UP+WP;_pvq=STRtree(_pvr)
for a in AR:                                             # gardens, yards and fields end at the kerb
    if not ypriv(a['k']): continue
    q=_pvq.query(a['g'],predicate='dwithin',distance=3)
    if not len(q): continue
    _N['plot beside the road']+=1;x_=_uu([_pvr[i] for i in q]).intersection(a['g']).area
    if x_>1.2: _bad('plot under the road',a['g'].centroid,a['k']+' %.1f'%x_)
for l in LN:
    if l['k'] not in YF: continue
    q=_pvq.query(l['l'],predicate='dwithin',distance=3)
    if not len(q): continue
    _N['fence beside the road']+=1;x_=_uu([_pvr[i] for i in q]).intersection(l['l']).length
    if x_>.5: _bad('fence on the road',l['l'].interpolate(.5,normalized=True),l['k']+' %.1f'%x_)
_refs=[(p[1],p[2]) for p in PT if p[0]=='refuge']
_std=[p for p in PT if p[0] in('bench','lamp','bin','vending','planter','bs_pole','board','signpost','flowerbed','round','sakura','ginkgo','redmaple','letterbox') ]
for p in _std:
    q=Point(p[1],p[2]);_N['thing beside the road']+=1
    if any(ED[i].distance(q)<99 for i in []) : pass
    if len(UT.query(q,predicate='intersects')) and all(ED[i].distance(q)>.3 for i in _ue.query(q.buffer(.3))): _bad('thing in the road',q,p[0])
for p in PT:
    q=Point(p[1],p[2])
    if p[0]=='grate':
        _N['grate']+=1
        if not any(ED[i].distance(q)<.45 for i in _ue.query(q.buffer(.5))) or not len(UT.query(q,predicate='intersects')): _bad('grate off the kerb',q)
    elif p[0].startswith('zeb') and p[0]!='zebra':       # both ends of the stripes at the kerb, over their whole length
        m=int(p[0][3:])*p[4]/2;c_,s_=math.cos(p[3]),math.sin(p[3]);_N['end of a zebra']+=2
        for d in(-1,1):
            if any(abs(z[0]-p[1])<11 and abs(z[1]-p[2])<11 for z in _refs) : continue
            for o in(-1.4,0,1.4):
                z=Point(p[1]+c_*d*m-s_*o,p[2]+s_*d*m+c_*o);h=min((ED[i].distance(z) for i in _ue.query(z.buffer(1.5))),default=9)
                if h>.75: _bad('zebra not at the kerb',z,round(h,1));break
_bz=W['surf']['bo']
for l in _bz:
    _N['two materials']+=1
    if l.length<2.2: _bad('crumb between two materials',l.interpolate(.5,normalized=True),round(l.length,1))
_all_=UP+WP;_aq=STRtree(_all_);_ob2=_hb+_yall+S_['FP']+WG+S_['MOUTH'];_oq=STRtree(_ob2)
for u in WK:                                             # no grass between the pavement and its road
    for h in shard(u.buffer(1.6).difference(u),200,2):
        z=_uu([_all_[i] for i in _aq.query(h.buffer(3),predicate='intersects')]);g=z.buffer(1.1,join_style=2).buffer(-1.1,join_style=2).difference(z).intersection(h);q=[_ob2[i] for i in _oq.query(g,predicate='intersects')] if not g.is_empty else []
        if q: g=g.difference(_uu(q).buffer(.15))
        for v in poly(g.buffer(-.12)):
            if v.area>.25 and len(UT.query(v,predicate='dwithin',distance=.4)): _bad('grass between pavement and road',v.centroid,round(v.area,1))
print('SEAMS checked',dict(_N));print('SEAMS bad',dict(collections.Counter(b[0] for b in _B)));json.dump(dict(查过=dict(_N),没过=_B),open('/tmp/h/seams.json','w'),ensure_ascii=False)

# twenty four spots of every kind, by chance, to be looked at
import random as _rs
_q=_rs.Random(2027);_sp={}
_nd_=[(p,[k for k in ks if S_['SL'][k].distance(p)<2.9]) for p,ks in S_['nodes'].values()]
_K={'马路接马路':[p for p,ks in _nd_ if len([k for k in ks if k in S_['MT']])>1],'步道接马路':[p for p,ks in _nd_ if any(k in S_['MT'] for k in ks) and any(k not in S_['MT'] for k in ks)],
 '路接铺面':[p for k,e,p in S_['open'] if k in S_['MT'] and near(_yq,_yall,p,2.6)],'路的尽头':[p for k,e,p in S_['open'] if k in S_['MT'] and not near(_yq,_yall,p,2.6)],'步道接铺面':[p for k,e,p in S_['open'] if k not in S_['MT'] and near(_yq,_yall,p,2.6)],
 '路上桥':[b.interpolate(0) for k,b in S_['BRL'] if k in S_['MT']],'草沟收尾':[Point(l['l'].coords[0]) for l in _sw],'人行道转角':[p for p,ks in _nd_ if sum(k in S_['MT'] and bool(S_['RN'][k].get('sw')) for k in ks)>1],'斑马线':[Point(z['x'],z['y']) for z in XREC],'院子靠路':[shapely.shortest_line(a['g'],_pvr[int(_pvq.query_nearest(a['g'])[0])]).interpolate(0) for a in AR if a['k'] in('garden','jgarden','court','yard','snowlot','sandlot','court_d') and len(_pvq.query(a['g'],predicate='dwithin',distance=.6))]}
json.dump({k:[[round(p.x,1),round(p.y,1)] for p in _q.sample(v,min(24,len(v)))] for k,v in _K.items()},open('/tmp/h/spots.json','w'),ensure_ascii=False);print('spots',{k:len(v) for k,v in _K.items()})
