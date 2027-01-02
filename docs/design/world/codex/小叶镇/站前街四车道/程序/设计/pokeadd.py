# 把 poke2 找到的旧铺面写进各段的「拿掉」
_s=open('/tmp/x/v6/poke2.py').read().split("if __name__")[0];exec(_s)
R=run('abcdefghijkz');G=DEAD;ar=np.zeros(len(D['m']));de=ar.copy();m=FL&(abs(C[:,1]-HC)<.45);np.add.at(ar,I[m],A[m]/2);np.add.at(de,I[m&G],A[m&G]/2);pv=(ar>90)&(de>.5*ar)
L=dict(a=(14,102.4),b=(102.4,262),c=(262,372),d=(372,490),e=(490,600),f=(600,700),g=(700,780),h=(780,850),i=(850,925),j=(925,1000),k=(1000,1200),z=(-99,14));out={k:[] for k in L};skip=[]
for r in R:
  i=r[0]
  if not(pv[I[i]] and FL[i] and r[4]<.35):continue
  if not np.isfinite(HC[i]):continue
  if r[5]<5:skip.append(r[1:]);continue
  t=T[i][:,[0,2]];c=t.mean(0);w=next(k for k,(a,b) in L.items() if a<=r[1]<b);y=float(C[i,1]-HC[i])
  out[w].append(dict(p=[[round(float(q),3) for q in c+(p-c)*.5] for p in t],y0=round(y-.03,3),y1=round(y+.03,3),poke=1))
for w,l in out.items():
  f=f'/tmp/g/v/geo_{w}.json';g=json.load(open(f));g['things']['er']=[e for e in g['things']['er'] if not e.get('poke')]+l;json.dump(g,open(f,'w'))
print('冒尖的旧铺面',{k:len(v) for k,v in out.items()},'边上的没动',len(skip),[s[:5] for s in skip if s[3]>.02][:12])
