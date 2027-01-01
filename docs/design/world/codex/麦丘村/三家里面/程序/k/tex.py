# 画材质：全部可以无缝接，1024 像素；同时出凹凸的法线图
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf,map_coordinates as mc
N=1024
def hx(h):return np.array([int(h[i:i+2],16)/255 for i in(1,3,5)])
def no(s,sx,sy=None,b=0):
    r=np.random.default_rng(s);sy=sy or sx;a=gf(r.normal(size=(N,N)),(sy,sx),mode='wrap');a-=a.mean();return a/a.std()
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
Y,X=np.mgrid[0:N,0:N].astype(float)
def warp(a,dx,dy):return mc(a,[Y+dy,X+dx],order=1,mode='grid-wrap')
def ramp(t,cs):
    t=np.clip(t,0,1)*(len(cs)-1);i=np.clip(t.astype(int),0,len(cs)-2);f=(t-i)[...,None];C=np.array([hx(c) for c in cs]);return C[i]*(1-f)+C[i+1]*f
def save(n,c,h=None,k=3.):
    Image.fromarray((np.clip(c,0,1)*255+.5).astype('u1')).save(f'tex/{n}.png')
    if h is not None:
        gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;v=np.stack([-gx,gy,np.ones_like(h)],-1);v/=np.linalg.norm(v,axis=-1,keepdims=True);Image.fromarray(((v*.5+.5)*255+.5).astype('u1')).save(f'tex/{n}_n.png')
def wood(n,cs,s,line=.5,knots=5,ring=11):
    # 木纹沿 X：宽的色带、弯的年轮线、几个节疤
    r=np.random.default_rng(s);f=Y/N*ring+.55*no(s,190,34)+.16*no(s+1,120,9)
    kd=np.zeros((N,N));kn=np.zeros((N,N))
    for i in range(knots):
        cx,cy=r.integers(0,N,2);dx=(X-cx+N/2)%N-N/2;dy=(Y-cy+N/2)%N-N/2;R=r.uniform(8,17);d=np.hypot(dx/2.1,dy)/R
        f+=1.5*np.exp(-(d/2.6)**2)*np.sign(dy)*(1-np.exp(-(dy/R)**2));kn=np.maximum(kn,1-ss(.55,1.05,d));kd=np.maximum(kd,np.exp(-(d/1.9)**2))
    p=f-np.floor(f);band=.5-.5*np.cos(2*np.pi*f);ln=np.exp(-((p-.5)/.045)**2)*ss(-.6,.9,no(s+3,90,14));fine=no(s+4,70,1.3);st=ss(1.2,2.3,no(s+5,46,1.2))
    t=.50+.17*no(s+6,160,46)+.20*(band-.5)+.05*fine-.20*ln*line-.16*st*line-.24*kd;c=ramp(t,cs);c=c*(1-.42*kn[...,None]*.9)
    save(n,c,gf(-ln*.5*line-st*.5*line+.12*fine-.4*kn,.6,mode='wrap'),1.1)
wood('oak',['#8a5a30','#b57f48','#d3a066','#e6bd84'],1,.55)
wood('oaktop',['#a06c3a','#c48e53','#dcae74','#ecc891'],21,.45,4,9)
wood('darkoak',['#4a3021','#654430','#7d573c','#94694a'],3,.75,7)
wood('pine',['#c69a62','#dab37a','#e8c890','#f2dbab'],5,.45,6,10)
# 上漆的木：笔刷的痕迹，漆薄的地方透一点木纹
def paint(n,c,d,l,s):
    b=.5+.14*no(s,150,5)+.12*no(s+1,120,90)+.05*no(s+2,60,1.4);save(n,ramp(b,[d,c,l]),gf(.25*no(s,150,5)+.2*no(s+2,60,1.4),.7,mode='wrap'),.8)
paint('blue','#7f9aa3','#6b8792','#96afb4',7);paint('cream','#eee3c6','#e0d2b0','#f8f0da',8);paint('sage','#a3b193','#8fa081','#b6c2a6',9)
# 灰泥：手抹的弧形起伏
a=no(11,95)*.6+no(12,38)*.3;sw=warp(no(13,60,7),40*no(14,110),40*no(15,110));pit=ss(2.1,3.,no(16,2.2))
save('plaster',ramp(.55+.10*a+.025*sw-.10*pit,['#dfd2b6','#f4ebd6','#fdf8ec']),gf(a*2.6+sw*.22+no(17,16)*.16-pit*.45,1.,mode='wrap'),1.0)
# 石头
def stone(n,cs,s,k=1.):
    a=no(s,90)*.6+no(s+1,30)*.45+no(s+2,9)*.25;sp=ss(1.5,2.6,no(s+3,2.6));ve=np.exp(-(warp(no(s+4,70),30*no(s+5,50),30*no(s+6,50))/.05)**2)
    save(n,ramp(.5+.15*a+.05*no(s+7,1.5)-.16*sp+.06*ve,cs),gf(a*1.8+no(s+2,9)*.5-sp*.8,1.,mode='wrap'),1.1*k)
stone('flag',['#8f8062','#b3a382','#ccbd99','#e0d4b4'],31);stone('soap',['#6b746f','#87918a','#a3aca3','#bcc4ba'],41,.6);stone('mortar',['#8d7f65','#a39478','#b9ab8e'],51,1.6);stone('cotto',['#a56c4a','#bd835f','#cc9873','#dcb08c'],63,.7);stone('field',['#a08d6a','#c0ad85','#d6c6a0','#e8dbba'],61)
# 布：经线纬线看得见
def cloth(n,base,dark,s,stripe=None,thr=8):
    w=(.5+.5*np.sin(2*np.pi*X/thr))*(((Y//thr).astype(int)+(X//thr).astype(int))%2==0)+(.5+.5*np.sin(2*np.pi*Y/thr))*(((Y//thr).astype(int)+(X//thr).astype(int))%2==1)
    t=w*.5+.25+.10*no(s,60,1.5)+.10*no(s+1,1.5,60)+.05*no(s+2,80);c=ramp(t,[dark,base,base])
    if stripe is not None:m,q=stripe;c=c*(1-m[...,None])+ramp(t,[q[1],q[0],q[0]])*m[...,None]
    save(n,c,gf(w,.9 if thr>4 else .5,mode='wrap'),1. if thr>4 else .6)
cloth('linen','#f2e7ca','#d8c8a2',71);cloth('oat','#d9bf92','#b4976a',72)
e=lambda v,a,b:((v%N)>=a)&((v%N)<b)
u=X%256;cloth('ticking','#f0e6cc','#d6c8a6',73,(((u<84)|((u>110)&(u<118))|((u>222)&(u<230)))*.92,('#7a97a8','#5d7a8c')),thr=4)
v=((X%256<128)*.5+(Y%256<128)*.5);cloth('check','#f3e8cf','#dac9a4',74,(v*.9,('#c1664a','#a04c36')),thr=4)
v=((X%128<64)*.5+(Y%128<64)*.5);cloth('gingham','#f3ead2','#dccdaa',76,(v*.9,('#88a06a','#6d8554')),thr=4)
cloth('mustard','#d9a548','#b47f2c',75);cloth('sack','#cdb07c','#9f8050',77,thr=16)
# 搪瓷、釉：几乎平，只有很淡的流动；铁、铜有手打的坑
def soft(n,cs,s,a=.10,h=.0,big=70,k=1.):x=no(s,big);save(n,ramp(.5+a*x+.03*no(s+1,8),cs),gf(x*h+.15*no(s+1,8)*h,1,mode='wrap'),k)
soft('enamel',['#e4d9ba','#f4ecd6','#fdf9ec'],81,.05);soft('glaze',['#dfd6c2','#f3eddd','#fffaf0'],82,.05);soft('glazeblue',['#3f6280','#5b81a0','#83a6bd'],83,.05);soft('glazegreen',['#55704f','#789470','#a0b893'],84,.045);soft('terra',['#a85c3a','#c77a52','#dc9670'],85,.09,.5);soft('crock',['#8f6a45','#b58a5c','#cfa877'],86,.09,.4)
soft('white',['#e8e8e8','#ffffff','#ffffff'],87,.06)
d=np.full((N,N),9.);r=np.random.default_rng(5)
for i in range(420):
    cx,cy=r.integers(0,N,2);R=r.uniform(20,34);q=np.hypot((X-cx+N/2)%N-N/2,(Y-cy+N/2)%N-N/2)/R;d=np.minimum(d,q)
ham=1-np.clip(d,0,1)**2
save('copper',ramp(.45+.16*no(91,70)+.16*(ham-.5),['#8a4526','#bd6a3c','#de9560','#f5bf8c']),gf(-ham*2.2,1.5,mode='wrap'),.9);save('brass',ramp(.5+.15*no(92,70),['#9a7430','#c69c4c','#e5c278']),None);save('iron',ramp(.5+.03*no(93,60)+.035*no(94,3),['#2d3034','#43474b','#5b5f62']),gf(no(94,3)*.5,.8,mode='wrap'),.9);save('steel',ramp(.5+.1*no(95,90,2),['#9aa3a5','#bcc4c5','#dde3e2']),None)
# 面包皮
a=no(96,26)*.6+no(97,7)*.3;save('crust',ramp(.5+.2*a-.25*ss(1.,2.,no(98,16)),['#8c4f22','#c17f3d','#e0ab66','#f2d4a0']),gf(a*1.6,1,mode='wrap'),1.2);save('crumb',ramp(.6+.1*no(99,20)-.3*ss(1.2,2,no(100,5)),['#d4b47e','#f0dcae','#fbf0d0']),gf(-ss(1.2,2,no(100,5)),1,mode='wrap'),2)
# 叶子：中间一条脉
def leaf(n,cs,s):
    c=np.abs(Y/N-.5)*2;vein=np.exp(-(c/.03)**2);f=(X/N*9+c*2.3);side=np.exp(-((f-np.round(f))/.07)**2)*(c<.9);save(n,ramp(.5+.16*no(s,120)+.13*vein+.09*side-.12*c,cs),gf(-vein-side*.5,2,mode='nearest'),1.5)
# 一颗颗挤在一起的豆子
r=np.random.default_rng(8);B=np.zeros((N,N));Cc=np.full((N,N),.12)
for i in range(620):
    cx,cy=r.integers(0,N,2);an=r.random()*pi_ if 0 else r.random()*3.14;dx=(X-cx+N/2)%N-N/2;dy=(Y-cy+N/2)%N-N/2;a=(dx*np.cos(an)+dy*np.sin(an))/46;b=(-dx*np.sin(an)+dy*np.cos(an))/27;q=1-a*a-b*b;z=np.sqrt(np.clip(q,0,1));m=q>0;k=r.uniform(.55,.95);B=np.where(m,z,B*.999);Cc=np.where(m,k*(.45+.55*z)+.12*(np.exp(-((a+.3)**2+(b+.35)**2)/.05)),Cc)
save('rice',ramp(Cc,['#c9bfae','#e6dfd0','#f6f0e4','#ffffff']),B*9,.4);save('bean',ramp(Cc,['#3a3030','#8c8484','#d8d2cc','#ffffff']),B*9,.5)
leaf('leaf',['#3f6b35','#5f8f45','#86b25a','#b2d07e'],101);leaf('leaf2',['#5b7a5c','#7d9b78','#a5bb98','#c8d6b6'],102);leaf('dry',['#7e7a45','#a39c5e','#c4ba7c','#dcd39c'],103)
save('straw',ramp(.5+.2*no(104,120,3)+.1*no(105,90,40),['#a57c3e','#cda35a','#e6c684','#f6e2ae']),gf(no(104,120,3),.7,mode='wrap'),1.2)
save('skin',ramp(.5+.16*no(106,60,8)+.12*no(107,90),['#c9c9c9','#f0f0f0','#ffffff']),gf(no(106,60,8)*.4,1,mode='wrap'),.8)
ims=[Image.open(f'tex/{n}.png').resize((230,230)) for n in('oak','oaktop','darkoak','pine','blue','cream','plaster','flag','soap','field','linen','ticking','check','copper','iron','crust','leaf','straw')]
sh=Image.new('RGB',(6*240,3*240))
for i,m in enumerate(ims):sh.paste(m,(i%6*240,i//6*240))
sh.save('out/tex.jpg')
