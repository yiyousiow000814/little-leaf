# 差几毫米到三厘米没碰到的零件，整组移过去贴住。先跑 boatgap.py（结果在 /tmp/gap），再：python3 放稳.py 船夹 存到的夹子 [名字…]
import sys
A=sys.argv[1:];sys.argv=['x',A[0],A[1]]
exec(open('fixboats.py').read().split("if _n0=='__main__':")[0])
SKIP={'共用_驳船','千层湾_稻船','共用_救援船','极光湾_冰海渔船'}   # 圆木堆本来就有缝；后三条 Duet 在做
SK={'渡口村_竹排':('木板条',),'共用_渡轮':('布和垫子','漆件'),'共用_小渡轮':('布和垫子','漆件'),'星川_水上巴士':('漆件',)}   # 窗帘、滑门、甲板板缝
names=A[2:] or [os.path.basename(f)[:-4] for f in sorted(glob.glob(A[0]+'/模型/*.glb'))]
for n in names:
  if n in SKIP or n.endswith('_里面') or not os.path.exists(f'/tmp/gap/{n}.pkl'):continue
  b=B(n);k=0;left=[]
  for h in b.h:
    nm=b.nm(h)[0];nd=b.ps[h['j']].node;d=h['d'];ids=b.mem(h)
    if nd=='里面_简' or nd.startswith('门_') or any(nm.endswith(x) for x in SK.get(n,())):continue
    if n=='共用_货轮' and nm=='漆件' and abs(b.ps[h['j']].c[0]-36.99)<.02:b.S([h],(0,-1,0),far=1.,more=.01);k+=1;continue   # 两个缆桩浮在甲板上面 42 厘米，放下来
    if isinstance(d,str) or d>33 or len(ids)>60 or h['v'] is None:left.append(f"{nm} {d}毫米 {np.round(b.ps[h['j']].c,2).tolist()} {len(ids)}件 往下到{b.gap(ids,np.array([0,-1.,0]),1.5)*1000:.0f}");continue
    L=np.linalg.norm(h['v']);b.mv(ids,h['v']*(1+.0015/max(L,1e-6)));k+=1
  if k:save(f'{A[1]}/{n}.glb',b.g,b.order)
  print(n,'移',k,'留下',left,flush=True)
