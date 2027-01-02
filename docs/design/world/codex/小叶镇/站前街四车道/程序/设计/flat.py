# 人行道：门口 2 米平，车道口最多斜 2%，两家中间才斜。sg=+1 北，-1 南。sig(s,sg)：这一点的高度取离东头几米处的高度
_dr=[]
for f in load('房子'):
  d=f['properties'].get('door')
  if d and A.distance(Point(d))<17:
    s,v=sv(d)
    if 14<s<1070 and P0.distance(Point(s,v))<1.3:_dr.append((float(s),1 if v>0 else -1,'门'))
for i,k,s,v,an in OBJ:
  if k in('dropk','gdoor','cbay') and 14<s<1070 and 9<abs(v)<17 and P0.distance(Point(s,v))<1.6:_dr.append((float(s),1 if v>0 else -1,'车'))
_gr=lambda s:abs(hr(s+4)-hr(s-4))/8*100
def _prof(sg):
  pin=[(13,14.5),(1069.,1085)]
  for m in LN6:
    if m['sg']==sg:
      b=m['g'].intersection(box(0,min(sg*8,sg*16),1200,max(sg*8,sg*16))).bounds
      if b:pin.append((b[0]-1.4,b[2]+1.4))
  pin+=[(z-2.7,z+2.7) for z in ZEB]+([(171,263)] if sg<0 else [(171,217)])
  free=lambda a,b:all(b<=p or a>=q for p,q in pin)
  F=[]
  for s,g,t in sorted(x for x in _dr if x[1]==sg):
    if t=='车':
      if free(s-1.7,s+1.7) and all(abs(s-c)>1.7+h for c,h,_ in F):F.append((s,1.7,min(1.,2/max(_gr(s),.01))))
  D=[s for s,g,t in sorted(_dr) if g==sg and t=='门' and free(s-.7,s+.7)]
  G=[]
  for s in D:
    if G and s-G[-1][-1]<1.6:G[-1].append(s)          # 两扇门紧挨着：一起平
    else:G.append([s])
  C=[((g[0]+g[-1])/2,(g[-1]-g[0])/2) for g in G if g[-1]-g[0]<3];C=[(c,w) for c,w in C if all(abs(c-x)>h+.7+w for x,h,_ in F)]
  X=[(c,w) for c,w in C]
  for i,(c,w) in enumerate(X):
    gaps=[abs(c-x) for x,_ in X if x!=c];g=min(gaps) if gaps else 99;sl=_gr(c);h=1.
    while h>.6 and sl*g/max(.1,g-2*(h+w))>8.3:h-=.05
    h+=w
    while h>w+.3 and not(free(c-h-.5,c+h+.5) and all(abs(c-x)>=h+q+.5 for x,q,_ in F if x!=c)):h-=.1
    F.append((c,h,0.))
  for _ in range(40):          # 太陡的那一小段：把旁边的平段收短一点
    F.sort();K=[(-10.,-10.)]
    for p,q in sorted(pin):K+=[(p,p),(q,q)]
    for c,h,k in F:K+=[(c-h,c-h*k),(c+h,c+h*k)]
    K.sort();K=np.array(K);bad=[i for i in range(len(K)-1) if K[i+1,0]-K[i,0]>1e-6 and abs(hr(K[i+1,1])-hr(K[i,1]))/(K[i+1,0]-K[i,0])>.083];ch=0
    for i in bad:
      for j,(c,h,k) in enumerate(F):
        if k==0 and h>.45 and (abs(c+h-K[i,0])<1e-6 or abs(c-h-K[i+1,0])<1e-6):F[j]=(c,h-.05,k);ch=1
    if not ch:break
  F.sort();K=[(-10.,-10.)]
  for p,q in sorted(pin):K+=[(p,p),(q,q)]
  for c,h,k in F:K+=[(c-h,c-h*k),(c+h,c+h*k)]
  K+=[(1100.,1100.)];K.sort();return np.array(K),F
_PF={g:_prof(g) for g in(1,-1)}
def sig(s,sg):K=_PF[sg][0];return float(np.interp(s,K[:,0],K[:,1]))
if __name__=='__main__' and os.environ.get('FLATSHOW'):
  json.dump([[round(c,2),g,round(h,2),k] for g in(1,-1) for c,h,k in _PF[g][1]]+[[251.5,-1,1.,0],[257.,-1,1.,0]],open('/tmp/x/v6/flats.json','w'))
  for g in(1,-1):
    K,F=_PF[g];x=np.arange(15,1069,.25);y=np.array([hr(sig(a,g)) for a in x]);sl=abs(np.diff(y)/.25*100)
    print('北' if g>0 else '南','平的门口',sum(k==0 for *_,k in F),'车道口',sum(k>0 for *_,k in F),'半宽最小',round(min(h for _,h,k in F if k==0),2),'最陡',sl.max().round(1),'超过8.3的米数',(sl>8.3).sum()*.25,'最大抬高低 cm',round(max(abs(y-np.array([hr(a) for a in x])))*100,1),'倒退',(np.diff(K[:,1])<-1e-6).sum())
  print('没平到的门',[(round(s,1),g,round(_gr(s),1)) for s,g,t in _dr if t=='门' and not any(abs(s-c)<h for c,h,k in _PF[g][1])])
