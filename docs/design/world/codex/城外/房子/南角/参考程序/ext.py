# 南角外观：海角风最大。白石灰石墙，瓦顶上罩一张补不动的旧渔网，网边坠着玻璃浮球；门口一间挡风的小玻璃门廊
import random,math,sys
from core import r2
from look import PAINT
from pl import WLD,G,GT
from shapely.geometry import Point,box
from shapely.affinity import rotate
import fl as _f
_f.OR['/tmp/s']=(0,0);gz,ROAD,_=_f.load('/tmp/s')
MAT={'l0':'石头墙，刷白石灰 #efe9dc','l1':'石头墙，刷白石灰，旧一点 #e6decd','l2':'石头墙，石灰里加了一点赭土 #ead8bd','l3':'石头墙，石灰里加了一点靛蓝 #cdd8d8'}
ROOF={'s':('蓝灰石板','#5f93ab'),'w':('刷过石灰的石板','#e7e2d3'),'r':('红陶瓦','#c0705a')}
NET=['#4f7f7a','#6f7f6a','#8a7a5e','#4a6a80'];BALL=['#3fa58c','#3f8fb0','#7fbf8a','#c98a3a']
WIND=(-.86,.5)       # 海在西边和西南边，风从那里来
def ext(o,h,hs,z,wins,outd,sc,pz,knee=0):
    R=random.Random(o['id']*131+17);r1=random.Random(o['id']*37+5);W,D=o['W'],o['D'];E={}
    m=R.choices(['l0','l1','l2','l3'],[10,6,2,1.4])[0];ru=o['ru'] if o.get('ru') is not None else W>=D
    if min(W,D)>9.5:ru=W>=D
    top=3.2;rise=r2(max(1.5,min(3.0,o['tall']-3.2)));c=o['color'].lower();k='r' if c in('#c96f4f','#bb6749') else 's' if c in('#5f93ab','#87b3bf','#7ea6b2','#58899f') else 'w'
    E['层']=[dict(层=1,底=0,高=hs[0],料=m,前墙伸出=0)];E['墙料']=MAT[m];E['墙脚']='没有刷石灰的灰石头 #a9a49a，高 0.35，凸出 0.06'
    E['屋顶']=dict(形='两面坡',脊='跟街平行' if ru else '山墙朝街',檐口=top,脊高=r2(top+rise),升高=rise,出檐=.28,山墙出檐=.1,厚=.16,瓦=k,料=ROOF[k][0]+' '+(c if k!='r' else ROOF[k][1]),檐下多出的墙=r2(top-hs[0]),屋脊='一条粗石灰脊 #efe9dc，宽 0.3、高 0.16，两头封住山墙')
    E['阁楼']=dict(地板=z[-1],中间净高=0,用='太矮，不用，也没有开口');E['老虎窗']=[]
    kt=next((q for q in h.floors[0]['rooms'] if 'kitchen' in q['k']),h.floors[0]['rooms'][0]);vc=(kt['r'][1]+kt['r'][3])/2
    if ru:cu,cv=(1 if (kt['r'][0]+kt['r'][2])>0 else -1)*(W/2-.5),D/2
    else:cu,cv=0,max(.6,min(D-.6,vc if vc<D/2 else D-.6))
    E['烟囱']=[dict(u=r2(cu),v=r2(cv),宽=.8,深=.65,顶=r2(top+rise+.75),料=m,陶管=1,说明='又矮又粗，风才吹不倒；炉子和灶都接这里')]
    # 迎风面：窗上装厚木板
    n={'S':(0,-1),'N':(0,1),'W':(-1,0),'E':(1,0)};a=o['a'];wd=lambda F:(n[F][0]*math.cos(a)+n[F][1]*math.sin(a))*WIND[0]+(n[F][0]*math.sin(a)-n[F][1]*math.cos(a))*WIND[1]
    for w in wins:
        if w['面']=='S':w['窗板']=PAINT[sc][1]
        if wd(w['面'])>.6 and not w.get('块'):w['窗板']=PAINT[sc][1];w['挡风']='大风天把木板关上，窗边两只铁钩'
    # 旧渔网
    x,y=WLD(o,0,D/2);sea=x<4235;P=.96 if sea else .8 if x<4300 else .45
    if R.random()<P:E['屋顶的渔网']=dict(颜色=R.choice(NET),网眼=.55,线粗=.026,盖到='四边盖过檐口 0.12',浮球=dict(每隔=r2(R.choice([.55,.6,.7])),直径=[.16,.2,.24],颜色=[R.choice(BALL),R.choice(BALL[:3])]),压绳=dict(每隔=2.2,粗=.064,颜色='#e0d0a6'),铁环='每条压绳两头绑在墙上的铁环，铁环在檐口下 0.75',重一点=1 if sea else 0,说明='补不动的旧网，铺在瓦上压着，玻璃浮球坠在檐边，太阳照过来是绿的蓝的')
    # 玻璃门廊
    fr=lambda u,v:not any(G[j][1]!=o['id'] and G[j][0].contains(Point(WLD(o,u,v))) for j in GT.query(Point(WLD(o,u,v))))
    e,hr=ROAD(*WLD(o,o['door'],0));room=e if e<30 else 9;de=o['door'];sd=1 if wd('E')<wd('W') else -1
    c=max(-W/2+1.15,min(W/2-1.15,de));ok=room>2.1 and W>4.2 and abs(c-de)<.55 and all(fr(c+u,-v) for u in(-1.4,0,1.4) for v in(.4,1.5))
    if ok and R.random()<.72:
        lo,hi=c-1.0,c+1.0
        for w in list(wins):
            if w['面']=='S' and not w.get('块') and w['中']-w['宽']/2<hi+.08 and w['中']+w['宽']/2>lo-.08:w['在门廊里']=1;w.pop('窗板',None)
        E['玻璃门廊']=dict(范围=[r2(lo),-1.3,r2(hi),0],高=2.3,矮墙=.75,门=dict(面='E' if sd>0 else 'W',在=r2(hi if sd>0 else lo),中=-.68,宽=.95,高=2.1),框=PAINT[sc][1],顶='跟屋顶同一种料，往前斜 0.35',里面=['一排挂钩，挂着湿雨衣','一双到三双雨靴，朝外','一盏小灯，晚上最后才关'],说明='先进门廊，把外面的门关上，再开屋里的门，风才不会跟进来。门开在背风那边')
    elif room>1.2:E['门檐']=dict(中=r2(de),宽=1.5,伸出=.7,高=2.35,料='一块厚石板，两只铁托')
    E['窗板颜色']=PAINT[sc][1];E['门颜色']=PAINT[sc][1] if PAINT[sc][0]!='旧白' else PAINT[0][1]
    if '玻璃门廊' not in E and r1.random()<.5:E['门灯']=dict(中=r2(de+(.85 if de<W/2-1.2 else -.85)),高=2.0,亮=1)
    bl=o['a'];L=[]
    if r1.random()<.4:L.append(('靠墙放的船桨和鱼竿',.9))
    if r1.random()<.35:L.append(('装满浮球的木箱',.7))
    if r1.random()<.3:L.append(('晒着小鱼的竹匾，架在两只木箱上',1.2))
    if r1.random()<.25:L.append(('一盆耐海风的海石竹 #d98aa0',.4))
    E['门口的东西']=[];pr=E.get('玻璃门廊');bz=(pr['范围'][0]-(1.15 if sd<0 else 0),pr['范围'][2]+(1.15 if sd>0 else 0)) if pr else (de-.8,de+.8);sl=[(-W/2+.2,bz[0]-.15),(bz[1]+.15,W/2-.2)]
    for nme,w_ in L[:2]:
        for q in range(2):
            if sl[q][1]-sl[q][0]>w_+.1 and room>1.1:E['门口的东西'].append(dict(东西=nme,从=r2(sl[q][0]),宽=w_));sl[q]=(sl[q][0]+w_+.2,sl[q][1]);break
    E['块屋顶']=[]
    for q in h.st:
        b=q['r'];w,d=b[2]-b[0],b[3]-b[1];sp=min(w,d);E['块屋顶'].append(dict(范围=b,层=q['fl'],檐口=2.75,脊='u' if w>=d else 'v',升高=r2(min(1.9,max(.6,sp*.36))),新加=False,料=m,瓦=k))
    E['一楼地板海拔']=r2(pz);g=hr if e<7 else gz(*WLD(o,de,-.9));dz=pz-g;n=max(1,math.ceil(dz/.19)) if dz>.1 else 0;E['门前台阶']=n
    if n and e<7 and e>n*.32+(2.2 if pr else .9):E['门前路']=dict(长=r2(e),级数=n,每级高=round(dz/n,3),每级深=r2((e-(1.9 if pr else .6))/n),宽=1.4,料='灰石板 #a9a49a',说明='从路边到门口，一级一级分开慢慢上')
    if dz<-.1:E['比路低']=r2(-dz)
    return E
