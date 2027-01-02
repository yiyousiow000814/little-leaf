# 茶亭：一间一间画平面和四面墙。REGN=T8A python3 sheets9.py
import os
os.environ.update(GAME='1',OPEN='0');R9=os.environ['REGN'];os.environ['ROOM']=R9[:2]
s=open('sheets2.py').read()
def S(a,b,n=1):
    global s
    assert a in s,a;s=s.replace(a,b) if n==0 else s.replace(a,b,n)
S("build();bpy.context.view_layer.update()","""build();bpy.context.view_layer.update()
exec(open('cut9.py').read())
import shell as SHM
_L=REG[RID][R9[2]];F9=RID;RID=R9;RN=NM[R9];HID=2012;X0,Y0,X1,Y1=min(a[0] for a in _L),min(a[1] for a in _L),max(a[2] for a in _L),max(a[3] for a in _L)
SHM.ROOMS[RID]=(X0,Y0,X1,Y1)
for k_,(d_,f0,f1,c_,w_) in DR.items():SHM.DOOR[k_]=(d_,f0,f1,c_,w_,DHT)
for _,o in PL:o.hide_render=RG[o.name]!=R9[2]
PL[:]=[(k,o) for k,o in PL if RG[o.name]==R9[2]];LAMPS=[]
WN={f'墙_{i}':{('y',1):'前',('y',-1):'后',('x',1):'左',('x',-1):'右'}[(w[0],w[4])] for i,w in enumerate(WALLS)}""")
S("for r in RW:r['o'].hide_render=bool(hide(r))","for r in RW:r['o'].hide_render=bool(hide(r))")
S("'11084':dict(","'2012':{},'11084':dict(")
S("r['no'][3:]","r['no'][4:]",0);S("q[2]['no'][3:]","q[2]['no'][4:]",0)
S("r['key'].startswith('墙_') and not r['key'].endswith(n)","r['key'].startswith('墙_') and WN['_'.join(r['key'].split('_')[:2])]!=n")
S("startswith(('顶_','梁_'","startswith(('顶','梁_'",0);S("r['key'].startswith('顶_') or","r['key'].startswith('顶') or",0);S("startswith(('顶_','梁')","startswith(('顶','梁')",0)
S("SH=('门套',","SH=('动_门槛','楼梯','栏杆','顶','店窗','滑轨','动_滑门','动_室内门','门套',")
S("ppm,sct=sc(max(BX,0))","ppm,sct=sc(max(BX,0)) if BY<7 else (100,'比例 1:79')");S("ppm,sct=sc(BX);lo_z","ppm,sct=sc(BX) if BY<7 else (100,'比例 1:79');lo_z")
S("fs=int(fs*min(1,k*1.05))","fs=max(9,int(fs*min(1,k*1.05)))")
# 东西多的房间：编号往上下伸开，不叠在一起
S("st=min(74,(im.size[1]+60)/n)","st=min(74,max((im.size[1]+60)/n,min(54,1800/n)));mg=max(0,(st*n-im.size[1]-60)/2);mu=min(mg,oy-230);mg=2*mg-mu")
S("ys[0]=max(ys[0],oy-20);ys[-1]=min(ys[-1],oy+im.size[1]+20)","ys[0]=max(ys[0],oy-20-mu);ys[-1]=min(ys[-1],oy+im.size[1]+20+mg)")
# 1500 圆只找自己这间里面
S("best=(0,0,0)","best=(0,0,0);OU=np.array([(a,b) for a in np.arange(X0-.1,X1+.15,.05) for b in np.arange(Y0-.1,Y1+.15,.05) if not any(c[0]<=a<=c[2] and c[1]<=b<=c[3] for c in ([(0,0,0,0)] if R9=='T8S' else _L[:3] if R9=='T9L' else _L))])")
S("q=min([u-X0,X1-u,v-Y0,Y1-v]","q=min([float(np.hypot(OU[:,0]-u,OU[:,1]-v).min())]")
if os.environ.get('LIST'):       # 只重写逐件清单，不画图
    S("bpy.ops.render.render(write_still=True);im=Image.open('/室内/out/_o_'+RID+'.png').convert('RGBA')","im=Image.new('RGBA',(W,Hh))",0);S("pg.save(f'{OUT}/{fn}.png')","pass",0)
if os.environ.get('ONLY'):S("im,pj=shot('p'","im,pj=shot('p'");s=s[:s.index('\n',s.index("page(T1+'平面图'"))]
exec(compile(s,'sheets9','exec'))
