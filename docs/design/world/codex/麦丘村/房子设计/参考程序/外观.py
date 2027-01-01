# 麦丘村外观：照用户看过的样子。米白石灰墙、田里捡的石头墙脚、小片红瓦、旧漆窗板、石头烟囱。只有一层，屋顶高度照地图
import random,numpy as np,json
from core import r2
from PIL import Image
from pl import WLD,D as DD,U
from gr import gz
_Z=np.asarray(Image.open(DD+'高度图_16位.png')).astype(float);X0,Y0=7050,8286
def gz_old(x,y):
    a,b=(x-X0)/6-.5,(y-Y0)/6-.5;i,j=int(a),int(b);f,g=a-i,b-j;z=lambda i,j:_Z[min(max(j,0),_Z.shape[0]-1),min(max(i,0),_Z.shape[1]-1)]/50-200
    return z(i,j)*(1-f)*(1-g)+z(i+1,j)*f*(1-g)+z(i,j+1)*(1-f)*g+z(i+1,j+1)*f*g
LIME=['#f1e6cc','#f3ead4','#ede0c4','#f1e6cc'];FIELD='#cbbd9c'
SHUT=['#5f8f78','#5f8f78','#6b9680','#6f8a96','#5f8f78','#8a6a4a','#5f8f78','#a8583f','#567f6b']
SGT={'hat':'草帽','bees':'蜂巢','smith':'马蹄铁','spin':'纺锤','broom':'扫帚','cider':'苹果'}
_o=sorted(U);NO={i:k for k,i in enumerate(_o)}
def ext(o,h,hs,z,wins,outd,sc,pz,knee=0):
    i=o['id'];r1=random.Random(i*37+9);fl=o['fl'];W,Dp=o['W'],o['D'];k=NO[i];stone=k%5==2 and not o['use'];wall=FIELD if stone else LIME[i%4];m=('田里捡的石头 ' if stone else '石灰墙 ')+wall;col=o['color'];farm=13590<i<13620
    front=Dp>W or o['use']=='杂货铺';rd=W if front else Dp;rise=r2(rd/2*(.7 if min(W,Dp)>4.7 else .95));top=r2(z[-1]+knee);hip=o['roof']=='hip';E={}
    E['层']=[dict(层=q+1,底=z[q],高=hs[q],料=m,前墙伸出=0) for q in range(fl)]
    E['屋顶']=dict(形='四面坡' if hip else '两面坡',脊='山墙朝街' if front else '跟街平行',檐口=top,脊高=r2(top+rise),升高=rise,出檐=.42,山墙出檐=.22,厚=.14,瓦=('干草色小瓦 ' if farm else '小片红瓦 ')+col,檐下多出的墙=knee)
    if hip:E['屋顶']['屋脊两头缩进']=r2(rd*.4)
    if r1.random()<.55:E['屋顶']['补过的瓦']=r1.randint(3,9)
    E['阁楼']=dict(地板=z[-1],中间净高=r2(max(.3,rise-.25)),用='放麦秆和洋葱的阁楼，从外面山墙的小门用梯子上去；人物不进去' if rise>2.4 else '太矮，不用')
    E['山墙窗']=[]
    if front and not hip and W>6.5:
        E['山墙窗']=[dict(中=0,底=r2(top+rise*.3-.3),宽=.6,高=.6,形='圆')] if k%3==0 or o['use']=='杂货铺' else [dict(中=0,底=r2(top+rise*.3-.4),宽=.7,高=.85)] if k%3==1 else []
    E['老虎窗']=[]
    ht=next((q for m_ in h.floors[0]['rooms'] for q in m_['家具'] if q['东西'] in('壁炉','瓷砖炉','小铁炉')),None);kt=next((m_ for m_ in h.floors[0]['rooms'] if 'kitchen' in m_['k']),h.floors[0]['rooms'][0])
    if ht:u,vc=(ht['r'][0]+ht['r'][2])/2,(ht['r'][1]+ht['r'][3])/2;u={'W':-W/2+.45,'E':W/2-.45}.get(ht['背'],u);vc={'S':.45,'N':Dp-.45}.get(ht['背'],vc)
    else:u=(1 if (kt['r'][0]+kt['r'][2])>0 else -1)*(W/2-.45);vc=max(.8,min(Dp-.8,(kt['r'][1]+kt['r'][3])/2))
    if i==11059:u,vc=W/2-.45,Dp*.72
    rh=(1-abs(u)/(W/2)) if front else (1-abs(vc-Dp/2)/(Dp/2));E['烟囱']=[dict(u=r2(u),v=r2(vc),宽=.8,深=.62,顶=r2(max(top+rise*max(rh,0)+.9,top+rise+.35)),料='田里捡的石头 #c4b591',陶管=1,说明='石头壁炉和厨房的灶接这里')]
    pc=SHUT[(i*7)%9];E['窗板颜色']=pc;E['门颜色']=pc if r1.random()<.6 else '#8a6a48';E['墙颜色']=wall
    E['石脚']=dict(高=r2(r1.choice([.7,.8,.8,.95])),料='田里捡的石头 '+FIELD,说明='最上一层水平，一条直线，凸出墙面 2 到 3 厘米，每块长 0.2 到 0.4，同一层一样高')
    fw=[w for w in wins if w['面']=='S' and not w.get('块') and w['宽']>.8 and w['式']=='白框十字窗'];gap=min([abs(a['中']-b['中']) for a in fw for b in fw if a is not b] or [9])
    for w in fw:
        if w['宽']+.98<gap and abs(w['中'])+w['宽']/2+.5<W/2 and not any(d['面']=='S' and abs(d['中']-w['中'])<w['宽']/2+.5+d['宽']/2 for d in outd):w['窗板']=pc
        if r1.random()<.32:w['花箱']=1
    x=r1.random();sd=1 if o['door']<W/2-1.5 else -1
    if x<.3 and not o['use']:E['两截门']='上半截开着，下半截关着，高 1.05'
    if r1.random()<.45 and not o['use']:E['门罩']=dict(宽=1.8,伸出=1.0,高=2.55,瓦=col,说明='两根斜撑托着，没有柱子')
    if r1.random()<.5:E['门灯']=dict(中=r2(o['door']+sd*.95),高=2.2,亮=r1.random()<.94)
    q=r1.random()
    if q<.34:E['门边']=dict(东西='木长凳',中=r2(o['door']+sd*1.75))
    elif q<.5:E['门边']=dict(东西='两双胶鞋和一把扫帚',中=r2(o['door']+sd*.95))
    elif q<.64:E['门边']=dict(东西='一堆劈好的柴，靠墙，高 1.2',中=r2(-sd*(W/2-1.0)))
    elif q<.74:E['门边']=dict(东西='接雨水的木桶',中=r2(-sd*(W/2-.45)))
    if r1.random()<.09:E['麦环']='门上挂一圈编好的麦子，直径 0.4'
    if r1.random()<.1:E['藤']=dict(从=r2(-W/2+.1),到=r2(-W/2+1.3),高=r2(r1.uniform(2,3.1)),叶='#6f9a4d')
    if o['use']=='杂货铺':
        wins[:]=[w for w in wins if w['面']!='S']+[dict(层=1,面='S',中=-2.6,底=.95,宽=2.9,高=1.25,式='白框十字窗，横着四格',间='店面',窗板=pc),dict(层=1,面='S',中=3.95,底=.95,宽=1.1,高=1.2,式='白框十字窗',间='店面',窗板=pc)];E['山墙窗']=[dict(中=0,底=r2(top+rise*.33),宽=.85,高=.85,形='圆')]
        E['店面']=dict(颜色='#5f8f78',高=0,说明='没有木店面，墙跟住家一样。门分上下两截，上半截开着；山墙的圆窗下面挂一大捆麦子，高 1.1；窗下一条长凳；大窗前面一辆旧板车，放鸡蛋和南瓜');E['两截门']='上半截开着，下半截关着，高 1.05';E['门边']=dict(东西='木长凳',中=-2.6);E.pop('门罩',None)
    if o['use']=='面疙瘩小馆':
        E['店面']=dict(颜色='#a8583f',高=0,说明='没有木店面。窗边墙上挂一口大木勺和一只旧铁锅；门口两张不一样的小桌子，一圆一方，各两张凳；烟囱一直冒热气');E.pop('门边',None);E.pop('门罩',None)
    elif o.get('work') in SGT:E['招牌']=dict(样子=SGT[o['work']],中=r2(o['door']+sd*.95),铁杆高=2.7,伸出=.7,牌子='宽 0.5 高 0.42 的旧木板，两面都画着'+SGT[o['work']]+'，没有字',颜色='#efe0c0');E.pop('门灯',None)
    sp={13599:'门右边墙上并排挂三把旧镰刀，一把比一把小',13602:'门口躺着一只狗，头朝着路',13605:'路口那边放一只大筐，里面有当季的菜，旁边一张小凳',13607:'前面屋檐下有一只燕子窝，窝下面的窗用木楔子顶着，一直开着',13612:'烟囱歪向右边 4 度，用了四种不同的石头',13616:'侧墙上一排量身高的横线，孩子的和羊的'}
    if i in sp:E['这一家才有']=sp[i]
    if i==13612:E['烟囱'][0]['歪']=4
    t=r1.random()
    if t<.05:E['坏掉的']='一片窗板少了一个铰链，歪着挂'
    elif t<.09:E['坏掉的']='墙角掉了一块石灰，露出里面的石头，宽 0.6'
    elif t<.12:E['坏掉的']='屋檐的雨水槽断了一截，下面放着一只木桶'
    E['块屋顶']=[]
    for q in h.st:
        a=q['r'];w,d=a[2]-a[0],a[3]-a[1];sp_=min(w,d);rs=r2(min(rise-.3 if rise>1 else 9,sp_*.35));E['块屋顶'].append(dict(范围=a,层=q['fl'],檐口=z[1] if len(z)>1 else 3.2,脊='u' if w>=d else 'v',升高=max(.4,rs),新加=False,料=m))
    dx,dy=WLD(o,o['door'],-.5);gd=gz(dx,dy);E['一楼地板海拔']=r2(pz);E['门前台阶']=max(1,min(6,round((pz-gd)/.17))) if pz-gd>.1 else 0
    return E
