# 碰撞、盲道、碎石、牌子的位置
xs=lambda a,b,n:np.linspace(a,b,n+1);ze0=lambda x,z:0.
for a,b,z0,z1 in((PX0,PX1,1.9,WB),(PX0,PX1,IE,IW)):
    strip(xs(a,b,20),z0,z1,ze0)
    for z in(z0,z1):
        if z!=WB:wall((a,z),(b,z),-1.6,0.)
    for x in(a,b):wall((x,z0),(x,z1),-2.3,0.)
wall((PX0,WB),(STX0,WB),FG-.3,0.);wall((STX1,WB),(PX1,WB),FG-.3,0.)
strip([STX0-.3,STX1+.3],WB-.02,9.,ze0);strip([-33.5,-31.3],8.3,8.56,ze0)
for (a,p),(b,q) in zip(prof[1:],prof[2:]):
    slope((STC,p,a),(STC,q,b),STX1-STX0)
    for x in(STX0,STX1):cq((x,FG-1,a),(x,FG-1,b),(x,q,b),(x,p,a))
fy=FG+.02
for a,b,z0 in ZS:cq((a,fy,z0),(b,fy,z0),(b,fy,DZ),(a,fy,DZ))
cq((DX1,fy,18.66),(34.2,fy,16.6),(34.2,fy,GZ1),(DX1,fy,GZ1));cq((34.2,fy,16.6),(GX1,fy,16.6),(GX1,fy,GZ1),(34.2,fy,GZ1))          # 小圆厅门口的平台
BL=[('hall',hc,HZ1,12.,10.,1.2),('tea',9.1,22.2,7.2,13.2,.9),('lug',25.15,18.5,8.25,9.,1.1)]
for t,c,zf,w,d,h in BL:
    cq((c-w,YF,zf-d),(c+w,YF,zf-d),(c+w,YF,zf+.1),(c-w,YF,zf+.1))
    for a,b in(((c-w,zf),(c-h,zf)),((c+h,zf),(c+w,zf)),((c-w,zf-d),(c+w,zf-d)),((c-w,zf-d),(c-w,zf)),((c+w,zf-d),(c+w,zf))):wall(a,b,FG-1.5,FG+3.2)
    for s_ in(-1,1):wall((c+s_*h,zf-.05),(c+s_*(h+.02),zf-.05-h*.98),FG,FG+2.4)          # 开着的门扇
    wall((c-h,zf+.1),(c+h,zf+.1),FG-1.5,fy)
pw_=lambda c,zf,u0,v0,u1,v1:wall((c+u0,zf-v0),(c+u1,zf-v1),FG,FG+2.98)
pw_(hc,HZ1,-12,4.79,-7.07,4.79);pw_(hc,HZ1,-12,4.93,-7.2,4.93)
for q in((-7.07,0,-7.07,4.92),(-7.07,6.08,-7.07,6.5),(-7.07,7.5,-7.07,10),(-7.21,6.08,-7.21,6.5),(-12,6.2,-7.1,6.2),(8.97,4.43,8.97,10),(8.97,4.43,12,4.43)):pw_(hc,HZ1,*q)
pw_(hc,HZ1,-7.07,6.5,-7.95,6.5)          # 洗手间开着的门
for q in((3.38,9.6,3.38,13.2),(3.38,9.6,7.2,9.6)):pw_(9.1,22.2,*q)
for q in((2.,0,2.,4.32),(2.,4.32,8.25,4.32)):pw_(25.15,18.5,*q)
for i in range(10):a,b=V8[i],V8[(i+1)%10];wall(a,b,FG-1.5,FG+3.2)
# 大石阶
mx_=(sx0+sx1)/2;w_=sx1-sx0;P4=[(mx_,fy,DZ),(mx_,FG-10*rs,DZ+9*.34+.05),(mx_,FG-10*rs,DZ+9*.34+1.5),(mx_,FG-3.5,SE)]
for a,b in zip(P4,P4[1:]):
    slope(a,b,w_)
    for x in(sx0,sx1):cq((x,FG-5,a[2]),(x,FG-5,b[2]),(x,b[1],b[2]),(x,a[1],a[2]))
_Q=list(PZO.exterior.coords)[:-1]
for _k in range(1,len(_Q)-1):cq(*[(_Q[i][0],PZY,_Q[i][1]) for i in(0,_k,_k+1,_k+1)])          # 小广场
# 天桥
strip([BX-BW-.1,BX+BW+.06],Z0,Z1,lambda x,z:B5);RUNS=[[(q[0],q[1],q[2]) for q in P4],[(STC,p,a) for a,p in prof[1:]]]
for zc in(SZW,SZI):
    x=BX-BW-.1;P=[(x,B5,zc),(x-5.1,B5/2,zc),(x-6.45,B5/2,zc),(x-11.55,0.,zc)];RUNS.append(P)
    for a,b in zip(P,P[1:]):slope(a,b,SW)
    for z in(zc-SW/2,zc+SW/2):cq((P[2][0],0,z),(P[3][0],0,z),(P[3][0],0,z),(P[2][0],B5/2,z))
    wall((P[2][0],zc-SW/2),(P[2][0],zc+SW/2),0,B5/2)
wall((-75,EWZ),(88,EWZ),-2.4,.45)
for P,h in RLOG:fence(P,h)
gray(CT,TR,OUTD+'/碰撞.glb')
fl=lambda x,z:0. if z<WB else FG
PK={};PK['盒子_东西']=boxes(M,['things','cw','cin','cis'],fl,TR)+boxes(M,['porch','front'],lambda x,z:FG,TR)+boxes(M,['hallf'],lambda x,z:YF,TR,maxa=8.)+boxes(M,['teaf'],lambda x,z:YF,TR,maxa=8.)+boxes(M,['lugf'],lambda x,z:YF,TR,maxa=8.)+boxes(M,['sigf'],lambda x,z:YF,TR)
def bxx(x0,x1,y0,y1,z0,z1):q=TR([(x0,y0,z0),(x1,y1,z1)]);PK['盒子_东西'].append([np.round(q.min(0),3).tolist(),np.round(q.max(0),3).tolist()])
bxx(fx,fxx,FG,FG+2.9,fz0,fz1)
for u,v in [(a,b) for b in TV for a in(-2.05,2.05,6.4)]:bxx(hc+u-.2,hc+u+.2,FG,FG+2.6,HZ1-v-.2,HZ1-v+.2)
for u,v in((-2.4,4.6),(2.4,4.6),(-2.4,8.8),(2.9,8.8)):bxx(9.1+u-.2,9.1+u+.2,FG,FG+2.6,22.2-v-.2,22.2-v+.2)
for u in(-4.9,-.9,5.):bxx(25.15+u-.2,25.15+u+.2,FG,FG+2.6,18.5-4.5-.2,18.5-4.5+.2)
for x in(BX-BW,BX+BW):[bxx(x-.24,x+.24,0,B5-.5,z-.24,z+.24) for z in(IE+2.6,-3.9,3.9,8.08)]
for x in np.arange(DX0+.3,DX1,3.35):[bxx(x-.16,x+.16,FG-6.5,FG-.2,z-.16,z+.16) for z in(DZ-.15,DZ-3.2)]
for x in(STX0-.17,STX1+.17):bxx(x-.17,x+.17,0,2.6,9.08,9.42)
PK['灯罩']=GLW;PK['吊灯']=LI
T=[]
for ze,s in((1.9,-1),(IE,-1),(IW,1)):z=ze-s*.805;T+=along(lambda x:(x,0.,z),PX0+.1,PX1-.1,.30,TR)
PK['盲道']=T;PK['碎石']=sum([along(lambda x:(x,-1.10,z),-54.56,71.3,6.2,TR,False) for z in(0.,-12.4,-17.)],[])
PK['楼梯']=[np.round(TR(p),3).tolist() for p in RUNS]
pt=lambda x,y,z:np.round(TR([[x,y,z]])[0],3).tolist()
PK['按钮']=[[*pt(*q[:3]),-q[5],q[4],q[3]] for q in lkit.BTNS]
PK['点']={'电梯1':pt(-32.4,FG,9.62),'电梯2':pt(49.68,0,7.15),'电梯3':pt(49.68,0,CI)}
PK['门']=[[*pt(*q[0]),-q[1][1],q[1][0],*q[2:]] for q in DOORL]
PK['窗']=[[*pt(*P((q[0]+q[1])/2,q[2],0)),-float(o[1]),float(o[0]),round(q[1]-q[0],3),round(q[3]-q[2],3),tg,bool(up)] for P,o,q,tg,up in WINL]
json.dump(PK,open(OUTD+'/../pack.json','w'),ensure_ascii=False);print('盒子',len(PK['盒子_东西']),'灯',len(GLW),'盲道',len(T),'碎石',len(PK['碎石']),PK['点'],PK['楼梯'])
json.dump(dict(signs=[[*pt(q[0],q[1],q[2]),q[3]] for q in SIGNS],clocks=[[*pt(*q[:3]),q[3],*[float(v) for v in TR([q[4:7]])[0]]] for q in CLOCKS],exit=pt(*EXIT),board=pt(*SB),sign3=[[t,*pt(x,y,z),a,h] for t,x,y,z,a,h in SIGN3],lamps=[pt(*q) for q in STL]),open(OUTD+'/../signs.json','w'),ensure_ascii=False)
