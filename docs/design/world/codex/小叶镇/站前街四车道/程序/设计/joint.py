# 人行道后边和旧小路相接：地面压到旧铺面下面，接缝铺 1.3 米的小斜面。由 move6 最后调用
_D=json.load(open('/tmp/g/v/side2.json'));_T=np.concatenate([np.array(o['v']).reshape(-1,3,3) for o in _D['m']])
_nn=np.cross(_T[:,1]-_T[:,0],_T[:,2]-_T[:,0]);_ll=np.linalg.norm(_nn,axis=1);_T=_T[(_ll>.06)&(abs(_nn[:,1])>.9*_ll)];_c=svA(_T.mean(1)[:,[0,2]]);_k=(_c[:,0]>S0_-3)&(_c[:,0]<S1_+3);_T=_T[_k];_c=_c[_k]
_er=[(Polygon(e['p']).buffer(0),e['y0'],e['y1']) for e in erase];_et=shapely.STRtree([e[0] for e in _er]);_cm=_T.mean(1);_al=np.ones(len(_T),bool)
for a_,b_ in _et.query(shapely.points(_cm[:,[0,2]]),predicate='within').T:
  if _er[b_][1]<_cm[a_,1]-gh(*map(float,_c[a_]))<_er[b_][2]:_al[a_]=False
for i in range(len(_T)):
  if abs(_cm[i,1]-gh(*map(float,_c[i])))>.35:_al[i]=False
_T=_T[_al];_SV=svA(_T[:,:,[0,2]].reshape(-1,2)).reshape(-1,3,2);_P=shapely.polygons(_SV);_trJ=shapely.STRtree(_P)
def otop(s,v):
  b=None
  for k in _trJ.query(Point(s,v),predicate='dwithin',distance=.02):
    (a0,a1),(b0,b1),(c0,c1)=_SV[k];d=(b0-a0)*(c1-a1)-(c0-a0)*(b1-a1)
    if abs(d)<1e-4:continue
    p=((s-a0)*(c1-a1)-(c0-a0)*(v-a1))/d;q=((b0-a0)*(v-a1)-(s-a0)*(b1-a1))/d;y=_T[k][0,1]+p*(_T[k][1,1]-_T[k][0,1])+q*(_T[k][2,1]-_T[k][0,1])
    if b is None or y>b:b=y
  return b
_near=_trJ.query(SO,predicate='dwithin',distance=3.3);_OP=unary_union([_P[i].buffer(.01) for i in _near if _P[i].area>1e-3]).difference(SO.buffer(.01)).difference(HU).intersection(SO.buffer(3.2)).intersection(unary_union([box(0,10.3,1200,17.5),box(0,-17.5,1200,-10.3)]))
if WN=='b':_OP=_OP.difference(unary_union([box(172,-80,262,-8.05),box(172,8.05,216,40)]))      # 第五版那一块另有人算
_OP=unary_union([q for q in Cc(_OP.buffer(-.1).buffer(.1)) if q.geom_type=='Polygon' and q.area>.3]) if not _OP.is_empty else _OP
_smp=[];shapely.prepare(_OP)
if not _OP.is_empty:
  for q in Cc(_OP):
    x0,y0,x1,y1=q.bounds
    for s in np.arange(x0+.1,x1,.35):
      for v in np.arange(y0+.1,y1,.35):
        if q.contains(Point(s,v)):
          o=otop(s,v)
          if o is not None:_smp.append((s,v,o))
_smp=np.array(_smp).reshape(-1,3);_n=0;_mx=0
_ks=[]      # 差 45 厘米以上的（旧巷尾的土坡）照原来，用土坡接
for q in Cc(_OP):
  if q.geom_type!='Polygon':continue
  e=[pave_h(round(s,2),round(v,2))-o for s,v,o in _smp if pave.distance(Point(s,v))<.45 and q.contains(Point(s,v))]
  if e and max(e)>.45:print('照原来',[round(x,1) for x in q.bounds],round(max(e),2));continue
  _ks.append(q)
_OP=unary_union(_ks) if _ks else Polygon();shapely.prepare(_OP);_smp=np.array([t for t in _smp if _OP.contains(Point(t[0],t[1]))]).reshape(-1,3)
for r in gr:
  s,v=map(float,svA([[r[0],r[1]]])[0]);d=np.hypot(_smp[:,0]-s,_smp[:,1]-v);m=d<1.15
  if not m.any():continue
  lim=float(_smp[m,2].min())-.035;lim=max(lim,gh(s,v)-(.3 if d.min()<.45 or SO.distance(Point(s,v))<.02 else .06))
  if r[2]>lim:_mx=max(_mx,r[2]-lim);r[2]=round(lim,3);_n+=1;del r[3:]
_rp=[];_st=[]
for q in Cc(_OP.intersection(pave.buffer(2.6)).intersection(box(S0_,-40,S1_,40))):
  if q.geom_type!='Polygon' or q.area<.25 or q.distance(pave)>.05:continue
  e=[a for a in(pave_h(round(s,2),round(v,2))-o for s,v,o in _smp if q.distance(Point(s,v))<.01 and pave.distance(Point(s,v))<.45)]
  if not e:continue
  if max(e)<.45 and min(e)>-.12:_w=1.3 if max(e)<.11 else 2.6;q=max(Cc(q.intersection(pave.buffer(_w))),key=lambda g:g.area);_rp.append((q.simplify(.03),_w));_st.append((round(q.centroid.x,1),round(q.centroid.y,1),round(max(e),2)))
  else:print('不做斜面',[round(x,1) for x in q.bounds],round(min(e),2),round(max(e),2))
def _rh_(s,v,w):
  p=Point(s,v);t=min(1,pave.distance(p)/w);c=shapely.ops.nearest_points(pave,p)[0];o=otop(s,v)
  if o is None:
    d=np.hypot(_smp[:,0]-s,_smp[:,1]-v);o=float(_smp[d.argmin(),2])
  d=np.hypot(_smp[:,0]-s,_smp[:,1]-v);_m=d<.6;o2=float(_smp[_m,2].max()) if _m.any() else o      # 附近最高的旧面，免得尖角露出来
  return max(pave_h(round(c.x,2),round(c.y,2))*(1-t)+t*o,max(o,o2-.03)+.006*(t<.97)+.004)-.002*(1-t)+.004
for q,_w in _rp:
  _rh=functools.lru_cache(None)(lambda s,v,_w=_w:_rh_(s,v,_w))
  q2=unary_union([q,unary_union([q,pave]).buffer(.3,join_style=2).buffer(-.3,join_style=2).intersection(q.buffer(.5)).difference(unary_union([pave.buffer(-.03),road,Jn]))]).difference(HU).buffer(-.01).buffer(.01);emit('edge',tris(q2,.5),'#b9ad99',_rh,0)
  for z in Cc(q2):
    if z.geom_type=='Polygon':wall('edge',list(shapely.segmentize(z.exterior,.5).coords),'#b9ad99',lambda s,v:_rh(s,v)-.3,lambda s,v:_rh(s,v)-.001)
print('小路接缝',len(_rp),_st,'压低地面',_n,round(_mx,2))
