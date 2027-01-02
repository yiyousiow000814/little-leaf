# 人行道的平段和斜段在这些 s 上转折：三角形也在这里切开，盲道、路缘才贴得住。KN={1:[...],-1:[...]}
_tris0=tris
def tris(g,step):
  if g.is_empty or g.intersects(box(0,-7.85,1300,7.85)):return _tris0(g,step)
  o=[];a,_,b,_=g.bounds
  for sg in(1,-1):
    h=g.intersection(box(-50,7,1300,90) if sg>0 else box(-50,-90,1300,-7));n=[a-1]+[k for k in KN[sg] if a+.02<k<b-.02]+[b+1]
    if h.is_empty:continue
    for p,q in zip(n[:-1],n[1:]):
      c=h.intersection(box(p,-90,q,90))
      if not c.is_empty:
        c=unary_union([x for x in getattr(c,'geoms',[c]) if x.geom_type=='Polygon' and x.area>1e-5])
        if not c.is_empty:o+=list(_tris0(c,step))
  return o
def addk(l):
  c=list(l.coords);o=[c[0]]
  for p,q in zip(c[:-1],c[1:]):
    if min(abs(p[1]),abs(q[1]))>7.5 and abs(q[0]-p[0])>1e-6:
      o+=[(k,p[1]+(q[1]-p[1])*(k-p[0])/(q[0]-p[0])) for k in sorted((k for k in KN[1 if p[1]>0 else -1] if min(p[0],q[0])+.01<k<max(p[0],q[0])-.01),reverse=q[0]<p[0])]
    o.append(q)
  return LineString(o)
