# 小叶镇外观：照用户看过的样子。奶油色灰泥、陡的瓦顶、白框窗、旧绿灰蓝的窗板、花箱、刷漆的木店面、条纹布棚
import random,numpy as np
from core import r2
from PIL import Image
from look import PAINT
from pl import WLD,D as DD,by,U
_Z=np.asarray(Image.open(DD+'高度图_16位.png'));I0,J0=7692//6,6060//6
def gz(x,y):
    a,b=x/6-.5-I0,y/6-.5-J0;i,j=int(a),int(b);f,g=a-i,b-j;z=lambda i,j:float(_Z[min(max(j,0),_Z.shape[0]-1),min(max(i,0),_Z.shape[1]-1)])/50-200
    return z(i,j)*(1-f)*(1-g)+z(i+1,j)*f*(1-g)+z(i,j+1)*(1-f)*g+z(i+1,j+1)*f*g
WALL=['#f1e4c6','#efdfbd','#f4ead2','#f5efe0','#ecdcb8','#f1e4c6']
SHUT=['#5f8f78','#5c7d95','#6f8a55','#a8583f','#77664a','#5f8f78'];AWN=['#c8553d','#3f7f63','#d9a13f','#4f7f9c','#efe4cc','#b8658a'];FRONT=['#4a8069','#5d8ba3','#bb604a','#d3a24c','#7d6b90','#94674c','#6b9672','#e4d6b4']
PAL={'站前街':['#4a8069','#e4d6b4','#5d8ba3'],'早市街':['#d3a24c','#bb604a','#6b9672','#e4d6b4'],'匠人巷':['#a9764a','#94674c','#b98a56','#7d8f7a'],'灯火巷':['#a5472f','#8f5a3c','#c58f33','#6d4a52'],'河岸路':['#5d8ba3','#e8e2d0','#4f7f9c','#6f9ea6'],'学堂坡':['#e4d6b4','#7ba0b8','#d9b45a','#6b9672'],'公园路':['#6b9672','#e4d6b4','#b9869a'],'旧楼巷':['#94674c','#6b9672','#bb604a']}
SG={'面包店':'麦穗结面包','餐厅':'汤碗和勺','圆桌饭馆':'汤碗和勺','面馆':'汤碗和筷子','馄饨店':'汤碗和筷子','小吃铺':'蒸笼','早餐店':'蒸笼','快餐店':'汤碗和勺','花店':'一枝花','杂货店':'篮子','修理铺':'齿轮','电器修理铺':'收音机','服装店':'衬衫','裁缝铺':'剪刀','旧书店':'打开的书','药铺':'研钵','茶馆':'茶壶','点心铺':'杯子蛋糕','甜点店':'杯子蛋糕','水果铺':'梨','菜摊':'胡萝卜','文具店':'铅笔','理发店':'剪刀和梳子','手工作坊':'线团','房屋行':'钥匙','修鞋铺':'靴子','牙科诊所':'牙齿','钢琴教室':'音符','兽医':'狗爪印','伞铺':'雨伞','陶器铺':'陶罐','木匠铺':'刨子','椅子铺':'椅子','锁匠铺':'钥匙','乐器铺':'提琴','鱼铺':'鱼','银行':'一叠硬币','出租车站':'车头灯','点灯人的工作间':'提灯','电台':'收音机','邮局':'信封','照相馆':'相机'}
SGT={'potter':'陶罐','carp':'刨子','bike':'车轮','lantern':'灯笼','tailor':'剪刀','knit':'线团','candy':'糖果','jam':'果酱罐','kite':'风筝','baker':'麦穗结面包'}
# 店面颜色：左右两家不同；同一家照地图编号固定
FC={}
for st,v in by.items():
    la=[]
    for _,i in v:
        P=PAL.get(st,FRONT);k=i%len(P);q=P[k:]+P[:k];c=next((x for x in q if x not in la[-1:]),q[0]);FC[i]=c;la.append(c)
def ext(o,h,hs,z,wins,outd,sc,pz,knee=0):
    r1=random.Random(o['id']*37+5);i=o['id'];fl=o['fl'];W,Dp=o['W'],o['D'];st=o['street'] or '';old=bool(st)
    wall=WALL[i%6] if i%7 else '#c98b74' if i%14 else '#e6c9a4';m=('石墙 #cfc0a0' if st=='匠人巷' else '红砖色灰泥 #c98b74' if wall=='#c98b74' else '抹灰 '+wall);col=o['color']
    front=Dp>W;rd=W if front else Dp;rise=r2(rd/2*(1.0 if front and rd<8.6 else .86 if old or front else .76));rise=min(rise,4.4);top=r2(z[-1]+knee);E={};hip=o['roof']=='hip'
    E['层']=[dict(层=k+1,底=z[k],高=hs[k],料=m,前墙伸出=0) for k in range(fl)]
    E['屋顶']=dict(形='四面坡' if hip else '两面坡',脊='山墙朝街' if front else '跟街平行',檐口=top,脊高=r2(top+rise),升高=r2(rise),出檐=.35,山墙出檐=.16,厚=.14,瓦='平瓦，下边圆的 '+col,檐下多出的墙=knee)
    if hip:E['屋顶']['屋脊两头缩进']=r2(rd*.38)
    E['阁楼']=dict(地板=z[-1],中间净高=r2(rise-.25),用='放过冬东西的阁楼，从楼梯口天花板拉下来的活梯上去；平时关着，人物不进去' if rise>2.1 else '太矮，不用')
    E['山墙窗']=[]
    if front and W>8 and not hip:E['山墙窗']=[dict(中=0,底=r2(top+rise*.36-.6),宽=.85,高=1.2)]
    E['老虎窗']=[dict(中=0 if W<9 else r2(r1.choice([-1,1])*W*.2),底=r2(top+rise*.3),宽=1.7,高=1.6)] if not front and rise>2.4 and r1.random()<.4 else []
    kt=next((m_ for m_ in h.floors[0]['rooms'] if 'kitchen' in m_['k']),h.floors[0]['rooms'][0]);s=-1 if (h.kind and h.stair[0]>0) else 1;vc=(kt['r'][1]+kt['r'][3])/2 if not kt.get('strip') else Dp*.7
    vc=max(.8,min(Dp-.8,vc));u=s*(W/2-.55);rh=(1-abs(u)/(W/2)) if front else (1-abs(vc-Dp/2)/(Dp/2))
    E['烟囱']=[dict(u=r2(u),v=r2(vc),宽=.6,深=.6,顶=r2(max(top+rise*rh+1.1,top+rise*.9)),料='石块 #c9a58c',陶管=1,说明='瓷砖炉和厨房的灶接这里')]
    pc=SHUT[i%6];E['窗板颜色']=pc;E['门颜色']=pc if r1.random()<.7 else '#a9764a';E['墙颜色']=wall;E['石脚']=dict(高=.35,料='石块 #d6ccb4')
    for f in range(1,fl+1):
        fw=[w for w in wins if w['层']==f and w['面']=='S' and not w.get('块') and w['式']=='白框十字窗' and w['宽']>.8];gap=min([abs(a['中']-b['中']) for a in fw for b in fw if a is not b] or [9])
        for w in fw:
            if w['宽']+.98<gap and abs(w['中'])+w['宽']/2+.52<W/2 and not any(d['面']=='S' and abs(d['中']-w['中'])<w['宽']/2+.5+d['宽']/2 for d in outd if f==1):w['窗板']=pc
            if f>1 and r1.random()<.42 or f==1 and not o['use'] and r1.random()<.2:w['花箱']=1
    if old and int(o['x']*7)%5==0 and fl>1:E['木架']=dict(从=z[1],颜色='#7b5b42',说明='二楼以上露出木架：每层一条横木，窗和窗之间一根直木')
    if r1.random()<.5 and not o['use']:E['门罩']=dict(宽=1.7,伸出=.9,高=2.62,瓦=col)
    if r1.random()<.5:E['门灯']=dict(中=r2(o['door']+(.95 if o['door']<W/2-1.4 else -.95)),高=2.3,亮=r1.random()<.92)
    if r1.random()<.5:E['门边花盆']=[r2(o['door']+(1.0 if o['door']<W/2-1.4 else -1.0))]
    if o['use']:
        fc=FC[i];E['店面']=dict(颜色=fc,高=3.1,说明='一楼正面整片刷漆木板，上面一条横楣');E.pop('门边花盆',None)
        g=SG.get(o['use'],'篮子');sw=[w for w in wins if w['式']=='店面宽窗' and w['面']=='S'];sd=1 if o['door']<0 else -1;c=o['door']+sd*.95
        if abs(c)>W/2-.25:c=o['door']-sd*.95
        E['招牌']=dict(样子=g,中=r2(c),铁杆高=3.35,伸出=.85,牌子='宽 0.62 高 0.5 的小木牌，两面都画着'+g+'，没有字',颜色=['#f4ead2','#6b4a32','#e4d6b4'][i%3])
        if sw and r1.random()<.62:
            a,b=min(w['中']-w['宽']/2 for w in sw)-.15,max(w['中']+w['宽']/2 for w in sw)+.15;E['布棚']=dict(从=r2(max(a,-W/2+.1)),到=r2(min(b,W/2-.1)),高=2.95,伸出=1.4,低边=2.4,颜色=[AWN[i%6] if AWN[i%6]!='#efe4cc' else '#c8553d','#fbf4e4'],宽条=.6)
        E['店外']=r1.choice(['三只菜箱','两盆花','一条木长凳','没有'])
    elif o.get('work') in SGT:E['招牌']=dict(样子=SGT[o['work']],中=r2(o['door']+(.9 if o['door']<W/2-1.2 else -.9)),铁杆高=2.75,伸出=.7,牌子='宽 0.5 高 0.42 的小木牌，两面都画着'+SGT[o['work']]+'，没有字',颜色='#f4ead2');E.pop('门灯',None)
    if r1.random()<.1:E['藤']=dict(从=r2(-W/2+.1),到=r2(-W/2+1.3),高=r2(min(top*.85,r1.uniform(3,5.5))),叶='#5f9a48')
    # 偶尔有坏掉的东西
    k=r1.random()
    if k<.035:E['坏掉的']='一片窗板少了一个铰链，歪着挂'
    elif k<.06:E['坏掉的']='屋顶三片瓦颜色不一样，补上去的'
    elif k<.075:E['坏掉的']='门灯不亮，玻璃罩裂了一条'
    E['块屋顶']=[]
    for q in h.st:
        a=q['r'];w,d=a[2]-a[0],a[3]-a[1];sp=min(w,d);f_=min(q['fl'],fl);rs=r2(min(rise-.3 if f_==fl else 9,sp*.4));E['块屋顶'].append(dict(范围=a,层=q['fl'],檐口=z[f_],脊='u' if w>=d else 'v',升高=max(.4,rs),新加=False,料=m))
    dx,dy=WLD(o,o['door'],-.5);gd=gz(dx,dy);E['一楼地板海拔']=r2(pz);E['门前台阶']=max(1,min(6,round((pz-gd)/.17))) if pz-gd>.1 else 0
    return E
