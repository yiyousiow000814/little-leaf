"""每个地方空地的样子。类型：grass 草地 / dry 干地（沙和土，草只长成一丛一丛）/ snow 雪地。
底色、草高倍数、疏密倍数、枯草多少(0-1)、花的颜色。没有写的地方用 DEFAULT。"""
Y,W,V,P,B,R,O='f6dc58','f7f5ea','b9a6e0','f0b4c6','8fb4e6','dc5a48','f0a24a'
DEFAULT=('grass','9dbb70',1.,1.,.15,[Y,W,Y,V])
T={
'小叶镇':('grass','a2c074',1.,1.,.14,[Y,W,Y,V]),'麦丘村':('grass','a9bf6d',1.1,1.,.24,[Y,R,W,B]),'麦笛村':('grass','abbf6e',1.1,1.,.24,[Y,W,B,Y]),
'旧城区':('grass','a9b677',.9,.9,.2,[Y,W,Y,P]),'星川':('grass','97b378',.8,.85,.12,[W,Y,W,W]),'枫林城':('grass','a4ab6e',.85,.9,.28,[W,V,Y,W]),
'白鹤城':('grass','93ac75',.8,.95,.12,[W,V,W,Y]),'樱花小镇':('grass','9bbb74',.85,1.,.1,[W,P,Y,W]),'染井村':('grass','9bbb74',.9,1.,.12,[P,W,Y,W]),
'竹里村':('grass','8fb06b',.8,.85,.1,[W,V,W,Y]),'千层湾':('grass','9db96c',1.05,1.1,.12,[Y,W,Y,O]),'鹿鸣原':('grass','a6be70',1.25,1.1,.26,[Y,W,V,Y]),
'长桥镇':('grass','9eaf75',1.,.95,.2,[Y,W,Y,V]),'雾泉乡':('grass','94af73',.9,.95,.1,[W,V,W,B]),'雪笠村':('grass','98b56a',.85,.9,.25,[W,W,Y,B]),
'灯河港':('grass','92a57a',.8,.75,.2,[Y,W,Y,W]),'精灵森林':('grass','709852',.75,1.05,.05,[W,B,W,V]),'森林小镇':('grass','86a563',.9,1.,.1,[W,Y,V,W]),
'苔径口':('grass','84a46a',.7,1.,.06,[W,W,Y,B]),'杉下村':('grass','8cab66',.8,.95,.1,[W,V,Y,W]),'枫脚村':('grass','a0ad68',.9,.95,.26,[W,Y,O,V]),
'云端城市':('grass','98af82',.6,.95,.15,[W,B,V,W]),'雪山村庄':('snow','f1f2ed',.7,.35,.8,[W]),'雾松哨':('snow','eef1ee',.7,.4,.8,[W]),'极光湾':('snow','eef1f0',.6,.3,.8,[W]),
'北角渔港':('grass','a3b083',.8,.8,.35,[W,V,Y,P]),'雪口驿':('grass','a9b588',.7,.8,.35,[W,Y,V,W]),'松林牧场':('grass','9db56f',.75,1.05,.16,[Y,W,Y,V]),
'海边小镇':('grass','a7ba74',1.,.9,.28,[Y,P,R,W]),'海门村':('grass','a8b277',.9,.9,.3,[P,V,W,Y]),'西湾村':('grass','93aa6e',.9,.9,.2,[Y,P,W,Y]),'长滩村':('grass','adc17f',.95,.85,.28,[Y,W,P,Y]),
'东角村':('grass','a2b878',.95,.9,.24,[Y,W,P,Y]),'东望港':('grass','9fb27a',.85,.85,.24,[Y,W,W,P]),'潮见村':('grass','a0b777',.95,.9,.2,[Y,W,V,Y]),'鹭湾村':('grass','99b67c',1.05,1.,.14,[W,Y,W,V]),
'盐田村':('grass','c6c081',.75,.6,.5,[P,W,V,P]),'石滩':('grass','a8b282',.7,.7,.35,[P,W,Y,W]),'椰影岛':('grass','97bb72',1.,.95,.12,[O,P,W,Y]),'热带岛屿':('grass','9abb73',1.1,1.05,.1,[O,P,W,R]),'贝壳岛':('grass','a3bf7d',.85,.85,.16,[W,P,V,W]),
'青榄村':('grass','b5bb76',.9,.8,.42,[R,Y,W,V]),'南灯村':('grass','c1bd79',.95,.8,.45,[Y,O,W,Y]),'南麦村':('grass','b4bf70',1.1,1.,.3,[Y,R,B,W]),'风草村':('grass','bbb969',1.35,1.1,.5,[Y,W,Y,V]),
'茶坡':('grass','95b568',.8,1.,.08,[W,W,Y,V]),'半山驿':('grass','9fad71',.8,.85,.24,[V,W,Y,W]),'渡口村':('grass','9cb974',1.05,1.,.15,[Y,W,Y,B]),'风渡村':('grass','a5bc74',1.15,1.,.24,[Y,W,V,Y]),
'湖尾村':('grass','96b672',1.05,1.05,.12,[W,Y,B,W]),'落羽村':('grass','9cb670',1.,1.,.2,[W,Y,V,W]),'桥头村':('grass','9fb971',1.,1.,.16,[Y,W,Y,V]),'东岔口':('grass','aab574',.95,.85,.3,[Y,W,Y,O]),
'红岩村':('dry','c5845c',.8,.5,.75,[Y,O]),'盐湾':('dry','d7b991',.6,.4,.6,[P,V]),'风沙驿':('dry','dfb784',.75,.4,.8,[Y,W]),'沙漠绿洲':('dry','e0bd88',.8,.5,.65,[P,Y]),
}
def get(n):
    k,c,h,d,s,f=T.get(n,DEFAULT);return dict(kind=k,base=c,height=h,density=d,straw=s,flowers=f)

def maps(rects,out,colour,step=48,W=28008,H=17604):
    """整个岛的两张小图，一格 48 米：空地底色.png（RGB），空地性质.png（R 草高倍数/2，G 疏密/2，B 干草多少，A 255-第几种花色表）。
    地区范围里是它自己的；范围外按离最近三个地区的远近混合，所以边线上看不到接缝。"""
    import numpy as np
    from PIL import Image
    nx,ny=W//step+1,H//step+1;X,Y=np.meshgrid((np.arange(nx)+.5)*step,(np.arange(ny)+.5)*step)
    names=[n for n in rects];D=np.stack([np.hypot(np.maximum(0,np.maximum(r[0]-X,X-r[2])),np.maximum(0,np.maximum(r[1]-Y,Y-r[3]))) for r in rects.values()])
    wt=1/(D+30)**2.4;top=np.sort(wt,0)[-3];wt=np.where(wt>=top,wt,0);wt/=wt.sum(0)
    L=[get(n) for n in names];g=lambda f:np.tensordot(np.array([f(l) for l in L],float),wt,(0,0))
    # 颜色：地区里七成是自己的底色，往外两三百米慢慢换成地图的地面颜色图
    im=Image.open(colour).convert('RGB').resize((nx,ny),Image.BOX);c=np.array(im).astype(float)
    k=None
    # 离边线多远（里面是负的，角是圆的），再加一点弯弯曲曲，免得从高处看见一个个方块
    q=[(np.maximum(abs(X-(r[0]+r[2])/2)-(r[2]-r[0])*.32,0),np.maximum(abs(Y-(r[1]+r[3])/2)-(r[3]-r[1])*.32,0),min(r[2]-r[0],r[3]-r[1])*.18) for r in rects.values()]
    sd=np.min([np.hypot(a,b)-m for a,b,m in q],0)
    from scipy.ndimage import gaussian_filter as gf
    z=gf(np.random.default_rng(3).normal(size=X.shape),4);z/=z.std();k=np.clip(.55-(sd+z*90)/520,0,1)[...,None];k=k*k*(3-2*k)*.72;w2=1/(D+4)**4;w2/=w2.sum(0)
    c=c*(1-k)+k*np.stack([np.tensordot(np.array([int(l['base'][i*2:i*2+2],16) for l in L],float),w2,(0,0)) for i in range(3)],-1)
    Image.fromarray(c.clip(0,255).astype('uint8')).save(out+'/空地底色.png')
    near=D.argmin(0);p=np.stack([g(lambda l:l['height'])*127,g(lambda l:l['density'])*127,g(lambda l:l['straw'])*255,255-near],-1)
    Image.fromarray(p.clip(0,255).astype('uint8'),'RGBA').save(out+'/空地性质.png')
    return names
