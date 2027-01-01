
fl=lambda x,z:(UPY+float(sq(x)) if z>20.7 else 0.)+0.
B=comps(['things','wood','plants'],floor=fl)
P=dict(origin=[14228,85.95,8192],说明='车站自己的坐标：原点就是模型的原点，+X 东，+Z 南，米')
P['盒子_东西']=boxes(B)
P['栏杆']=[dict(线=[_rot(p) for p in q],高=h) for q,h in RLOG]
R=[]
for (zc,w) in SZ:
    for a,b in(([FOOT,0,zc],[FOOT+4.8,BY/2,zc]),([FOOT+6.2,BY/2,zc],[BX0,BY,zc])):R.append(dict(低=[round(v,3) for v in(a[0],a[1],-a[2])],高=[round(v,3) for v in(b[0],b[1],-b[2])],宽=w))          # 桥那一组已经翻过东西
R.append(dict(低=_rot([0,0,SZ0+ru*nS-ru*nS-ru]),高=_rot([0,UPY,SZ0+ru*(nS-1)]),宽=2*SW));P['斜面']=R
P['盲道']=boxes(comps(['dots'],-.1,.1,.09,maxa=900.)) if 0 else None
from scipy import ndimage as nd
v=M['dots'].arrays()[0][::3][:,[0,2]];o=np.floor(v/.10).astype(int);mn=o.min(0);gg=np.zeros(o.max(0)-mn+1,bool);gg[tuple((o-mn).T)]=True;L_,n_=nd.label(gg,np.ones((3,3)));l_=L_[tuple((o-mn).T)];P['盲道']=[]
for i_ in range(1,n_+1):
    q=v[l_==i_];a,b=q.min(0),q.max(0);P['盲道'].append([_rot([a[0],0,a[1]]),_rot([b[0],0,b[1]])])
def blobs(k,flip):
    v=M[k].arrays()[0].reshape(-1,3);o=np.floor(v/.25).astype(int);mn=o.min(0);g_=np.zeros(o.max(0)-mn+1,bool);g_[tuple((o-mn).T)]=True;L_,n_=nd.label(g_,np.ones((3,3,3)));l_=L_[tuple((o-mn).T)];r=[]
    for i_ in range(1,n_+1):
        q=v[l_==i_];a,b=q.min(0),q.max(0);c=(a+b)/2
        if (b-a).max()<1.2:r.append([round(float(c[0]*(1 if flip else -1)),3),round(float(c[1]),3),round(float(-c[2]),3),round(float((b-a).max()),2)])
    return r
P['灯罩']=blobs('glow',0);P['桥的灯罩']=blobs('bglow',0);print('灯罩',P['灯罩'],P['桥的灯罩'])
json.dump(P,open(OUTD+'/../pack.json','w'),ensure_ascii=False);print('盒子',len(B),'栏杆',len(RLOG),'盲道',P['盲道'][:12],P['盒子_东西'][:4])
