"""Household floor, entry and stair details. Coordinates stay local to a building.
Only visual motifs are added. A wear scuff is not a geometry change or a sound.
"""
from math import cos, sin, pi, tau
from random import Random
import shapely as sh
from mesh import Frame, shade
from trace_models import ring, vessel, CLOTH, GOLD, INK

# s: actual step, a: beside stair, p: workpiece, r: rug, h: bathroom
RULES = """
p tread 织机下面的地板
p pedal 织机踏板左边 织布机的踏板磨成脚
p polish 镜子前面的地板
p clay 水盆边干了一圈泥印
s torch 楼梯口挂着一只手电筒
s gloss 楼梯的土级中间都凹
s gallery 楼梯边一排照片
s can 喷水壶放在楼梯第一级
r pair 地毯上两个浅脚印
p tile 图桌一角垫着旧瓦片
f heirloom 地上铺的那张最旧
h water 浴室门口有水脚印
s duck 楼梯第三级老是有一只木头鸭子
a heads 楼梯口站着两个
f sand 地上铺着细沙 地板上的沙 地板缝里都是沙
a bottles 楼梯下面一排瓶子
a oar 船桨晾在楼梯边
d hat 门口有一根绳
w pincers 两把剪票钳
w coats 门边挂着两件厚棉衣
w aprons 一大一小的围裙
w wallboots 门边竹钩上挂着四双
w chopsticks 门边放着一双筷子
e seven 门边七双胶靴
e hose 门口一条水管
e mushroom 门口的胶鞋里长过
a shoes 旧的排在楼梯下
p pair 砧边的地上有两个脚印
w flags 门边的小黑板
f camel 地毯是骆驼毛织的
p polish 木栏边的地板
e paddle 门口的桨磨得
a water 脚印从楼梯一直湿到厨房
a stack 十二只小垫子
e shoes 两双沾泥的鞋
w hooks 门边的绳钩分三排
s glove 一只手套掉在楼梯上
p shim 旧的那块拿来垫桌脚 桌子都有一只脚垫着木片
p burn 炉子前面的地板有一块黑的
f shavings 地上的刨花 地板缝里都有锯末
r polish 地毯中间磨薄 地毯都被站薄
e nine 门口的伞有九把
f twig 地上永远有一小截枝条
f circles 一圈一圈刷油
f clay 一圈一圈缸底
f pink 一圈洗不掉的粉色
e can 门边的水壶 门口多了一只浇水壶
e sticks 门边的长杖
e broom 秃扫帚靠在门边
e water 门边一双卷着裤脚印
e slippers 门口一排拖鞋
e umbrella 门口的雨伞 一把伞一直挂在门边
e boots 门边一排靴子
f polish 地板磨出一个圆 地板的中间比四边亮 地板，被面粉袋磨得发亮
f pegs 地上两排钉子
f copper 地板补过一块铜
p chalk 锅炉前面的地上画着
e basin 温水盆，盆就摆在门口
f trails 地上有两道亮的线
w low 门边一排低一点的挂钩 门边的钩子比较低
e brushes 门口两把刷子
f straw 地上铺着粗草垫
a parcels 囤的货堆到楼梯
j measure 门边一排刻痕 门边画着每次开仓 门边贴着翻奶酪
f bunny 地上的颜料点
f wax 地上一条蜡痕 地板有一条来回走 毛线球在地上
f tyres 地上两道轮胎印 地上有两道车轮压
e gloves 手套放在门边
e paws 地上有一排小爪印 狗的脚印从门口
e logs 门边一小堆自己捡的柴
e polish 门口的木地板比别处亮 门口的木地板被鞋钉
e tiles 门边排着三片
f filings 地上，铁粉扫不干净
f dents 地上有四个浅浅的坑
d feather 粘着一根白色的羽毛
f crane 有鹤站过的爪印
f limit 地上画了一圈白线
s gloss 楼梯第三级特别亮 楼梯第三级的漆磨
f chalk 上个夏天贴过的白线
f circles 地上一圈圈轮胎印
d lantern 门边挂着一盏小灯
e shoots 门口的秧多出来
s pair 楼梯最下一级磨出两个
e grassmat 狗的草垫
s bowl 台阶边放着一碗
f water 地板上一串干了又湿
e paints 门边放着两桶
e cushion 门边的小垫子
f pair 苔地中间有两个脚印
s tea 楼梯中间有一只小茶盘
e bowls 门边排着十几只
f sheet 地上铺着一张旧报纸
d envelope 信封裱起来
f clay 一圈圈干掉的泥
e catfish 小橘来 鱼放在门边的碗里
w rail 一截短铁轨挂在门边
f sugar 糖粉的脚印
d bell 门边一只铜铃
e copper 门槛上补过一块铜
e pump 门口的打气筒
f circles 一圈圆的油印
p flour 擀面台四周的地板
e three 门口的桶里永远插着三把
"""
RULES=[(t,s,'M/floor_'+m) for s,m,*tokens in (v.split() for v in RULES.strip().splitlines()) for t in tokens]


def steps(h,key):
    st=h.get('楼梯') or {}
    base=h['里面'][0].get('底',0)
    if st.get('种')=='弯楼梯' and key=='M/floor_torch':
        first=h['里面'][0]
        q=first.get('上楼')
        if not q:return []
        x,y=q['心']
        dist=q['外']-.204
        theta=(q['起']+(q['止']-q['起'])*.5/q['级数'])*pi/180
        return [[key,x+dist*cos(theta),base+first['层高']/q['级数']+.002,-(y+dist*sin(theta)),theta]]
    if st.get('种') not in ('回转','直楼梯','土楼梯','螺旋') or '范围' not in st:return []
    a,b,c,d=st['范围']
    turn=st['种']=='回转'
    level=(st.get('每层') or [st])[0]
    n=level.get('级数',0)
    if n<6 or not level.get('升'):return []
    count=(n+1)//2-1 if turn else n-1
    run=(d-b-int(turn))/count
    width=(c-a-.06)*.5 if turn else c-a
    if width<.77:return []
    name=key[8:]
    ids={'gallery':range(1,min(5,count)),'duck':[2],'gloss':[2],'glove':[1],'tea':[count//2]}.get(name,[0])
    if st['种']=='土楼梯':
        sign=1 if st['口']=='W' else -1
        run=(c-a-1)/((n+1)//2-1)
        if run<.19:return []
        y=b+(d-b-.16)/4 if name in ('gloss','pair') else b+.188
        return [[key,(a if sign==1 else c)+sign*run*(i+.5),base+(i+1)*level['升']/n+.002,-y,-sign*pi/2] for i in ids]
    if st['种']=='螺旋':
        dist=(c-a)/2-(.365 if name in ('gloss','pair') else .204)
        if (dist-.16)*sin(338*pi/360/n)<.098:return []
        out=[]
        for i in ids:
            theta=(-90+338*(i+.5)/n)*pi/180
            out.append([key,(a+c)/2+dist*cos(theta),base+(i+1)*level['升']/n+.002,-(b+d)/2-dist*sin(theta),theta])
        return out
    if run<.193:return []
    side=c-.174 if a<0 else a+.174
    mid=c-width*.5 if a<0 else a+width*.5
    if turn:side=c-width+.16 if a<0 else a+width-.16
    x=mid if name in ('gloss','pair') else side
    return [[key,x,base+(i+1)*level['升']/n+.002,-(d-(i+.5)*run if st.get('上去')=='往前' else b+(i+.5)*run),0] for i in ids]


def custom(h,site,key):
    name=key[8:]
    floor=h['里面'][0]
    st=h.get('楼梯') or {}
    targets={'polish':'镜 人台 挂衣 木栏 木栅 布卷 缝纫 衣杆','tread':'织机 织布 工作台 线筐','pedal':'织机 织布 工作台 线筐','clay':'水盆 陶轮 转盘 陶 工作台','tile':'图桌 画桌 工作台','shim':'桌 工作台','burn':'炉 灶','chalk':'锅炉 炉','flour':'面台 工作台','pair':'砧'}
    for room in floor.get('房间',[]):
        if '范围' not in room:continue
        a,b,c,d=room['范围']
        rug=(room.get('地毯') or {})
        mat=sh.box(*rug['范围']) if isinstance(rug,dict) and '范围' in rug else None
        furn=[q for q in (room.get('家具') or [v for v in floor.get('家具',[]) if v.get('房间')==room.get('名')]) if '范围' in q]
        uvs=[]
        if site=='a' and '范围' in st:
            l,m,r,t=st['范围']
            uvs.extend((x,y,0) for x,y in ((l-.24,m+.22),(r+.24,m+.22),(l-.25,m-.25),(r+.25,m-.25),(l+.2,m-.25),(r-.2,m-.25)))
        if site=='h' and room.get('类') in ('bath','wc'):
            for gate in floor.get('内门',[]):
                if not isinstance(gate.get('中'),(int,float)):continue
                u,v=(gate['中'],gate['在']) if gate.get('向')=='u' else (gate['在'],gate['中'])
                if sh.box(a,b,c,d).distance(sh.Point(u,v))<.19:
                    uvs.extend([(u,v+.23,0),(u,v-.23,pi),(u+.23,v,-pi/2),(u-.23,v,pi/2)])
            uvs.append(((a+c)/2,(b+d)/2,0))
        if site=='r' and mat:
            l,m,r,t=mat.bounds
            uvs.extend((l+i*(r-l),m+j*(t-m),0) for i in (.5,.25,.75) for j in (.5,.25,.75))
        if site=='p':
            for token in targets[name].split():
                for q in furn:
                    if token not in q['东西']:continue
                    l,m,r,t=q['范围']
                    x,y=(l+r)/2,(m+t)/2
                    if name in ('tile','shim'):
                        uvs.extend([(l+.052,m+.052,0),(r-.052,t-.052,pi)])
                    else:
                        uvs.extend([(x,m-.225,pi),(x,t+.225,0),(l-.225,y,pi/2),(r+.225,y,-pi/2)])
        for x,y,ang in uvs:
            size=.09 if name in ('shim','tile') else .2
            if min(x-a,c-x,y-b,d-y)<size:continue
            patch=sh.box(x-size,y-size,x+size,y+size)
            if site=='r' and not mat.contains(patch):continue
            if site=='a' and name not in ('water',) and any(patch.distance(sh.Point(g['中'],g['在']) if g.get('向')=='u' else sh.Point(g['在'],g['中']))<g['宽']*.5+.23 for g in floor.get('内门',[]) if isinstance(g.get('中'),(int,float))):continue
            if name not in ('shim','tile') and any(sh.box(*q['范围']).intersects(patch) for q in furn):continue
            z=.021 if mat and mat.contains(sh.Point(x,y)) else .005
            yield [key,x,z+room.get('抬高',0)+floor.get('底',0),-y,ang]


def supplement(h,used,rows,notes,counters,api):
    from trace_lived import recover
    for line in notes:
        if line[3]!='待处理':continue
        rule=next(((s,k) for t,s,k in RULES if t in line[2]),None)
        if not rule:continue
        site,key=rule
        trial=used.copy()
        line[3]='待定位'
        if site=='s':
            found=steps(h,key)
        elif site in ('p','h','a','r'):
            def free(r):
                return not any(abs(r[1]-q[1])<.39 and abs(r[3]-q[3])<.39 and abs(r[2]-q[2])<.4 for q in rows)
            found=[r for r in custom(h,site,key) if free(r)][:1]
            if found:trial.add((found[0][1],-found[0][3]))
            elif site in ('r','p') and key[8:] not in ('tile','shim','burn','flour','chalk'):
                found=recover(h,'f',key,trial,rows,api)
            elif site=='a' and not h.get('楼梯'):line[3]='待处理'
        else:found=recover(h,site,key,trial,rows,api)
        if not found:continue
        used.update(trial)
        rows.extend(found)
        for i,r in enumerate(found):
            if key=='M/floor_gallery' and i:r[0]=key+str(i)
            counters[r[0]]+=1
        line[3]='已放置局部细节'


def draw(key):
    k=key[8:]
    f=Frame(key=key)
    R=Random(377)
    wood='97613c'
    flax='dec291'
    def disk(x,y,z,r,c,stretch=1):
        f.ball(x,y,z,r,c,ry=stretch,rz=.001/r,n=10)
    if k in ('polish','clay','circles','pink','limit','burn','flour','gloss','tread'):
        col=dict(polish='d2a974',clay='966341',circles='b78e5b',pink='bc7165',limit='efe2be',burn='694535',flour='ecddbb',gloss='d8ae72',tread='99714e')[k]
        if k=='limit':
            ring(f,0,0,.001,.68,col,wire=.010)
            return
        # Broken concentric scuffs with a few companions along the grain.
        for j in range(3 if k=='circles' else 1):
            rr=.119 if k=='circles' else .18
            for i in range(44):
                if R.random()<.21:continue
                a=tau*i/44
                ratio=.45 if k=='gloss' else .94
                x=rr*cos(a)+(j-1)*.164 if k=='circles' else rr*cos(a)
                y=rr*sin(a)*ratio+.04*j
                f.b(x,y,.001+j*.0005,.028,R.uniform(.003,.013),.001,shade(col,R.uniform(.91,1.1)),rot=a+pi/2)
                if i%3==0:disk(x*.81,y*.82,.002,R.uniform(.004,.014),col,.57)
        if k in ('clay','burn','flour'):
            vessel(f,0,0,'a25436',.159) if k=='clay' else disk(0,0,.001,.133,col,.72)
        if k in ('gloss','tread','polish'):
            for i in range(18):
                f.b(R.uniform(-.069,.069),R.uniform(-.056,.056),.001,.074+.09*R.random(),.004,.001,shade(col,.9+R.random()*.22))
    elif k in ('pair','pedal','water','sugar'):
        count=5 if k in ('water','sugar') else 2
        for i in range(count):
            x=(-1)**i*.073
            y=(i-(count-1)*.5)*(.135 if count>2 else .021)
            color=dict(water='756655',sugar='e4d5b1',pedal='d4ac74' if x<0 else 'b38758',pair='a17b57')[k]
            if k=='pedal':
                f.b(x,0,.019,.113,.292,.038,wood)
                f.b(x,-.088,.037,.083,.055,.007,GOLD)
            h=.04 if k=='pedal' else .001
            disk(x,y-.042,h,.029,color,.92)
            disk(x+.006,y+.018,h,.039,color,1.27)
            for j in range(4):disk(x-.024+j*.016,y+.073-.003*j,h,.008,shade(color,.94))
    elif k in ('crane','paws'):
        for i in range(6):
            x,y=.061*(-1)**i,.092*(i-2.5)
            if k=='paws':
                disk(x,y,.001,.022,wood)
                for j in range(-1,2):disk(x+.019*j,y+.029-j*j*.008,.001,.007,wood)
            else:
                for j in range(-1,2):f.b(x+.021*j,y,.001,.006,.071,.002,wood,rot=-j*.68)
    elif k in ('tile','shim','copper','tiles'):
        for i in range(3 if k=='tiles' else 1):
            color={'tile':'bb6848','tiles':CLOTH[i],'shim':wood,'copper':'b87748'}[k]
            x=(i-1)*.16 if k=='tiles' else 0
            f.b(x,0,.011,.123,.159,.022,color,rot=.035*i)
            if k=='copper':
                for a in (-1,1):
                    for b in (-1,1):disk(a*.046,b*.06,.023,.006,INK)
            else:
                for a in (-1,1):f.b(x+a*.053,0,.024,.012,.159,.008,shade(color,.82))
    elif k in ('sand','shavings','filings','bunny'):
        for i in range(95):
            x=R.uniform(-.22,.22)
            y=R.uniform(-.32,.32)
            if k=='bunny':
                angle=tau*i/31
                if i<31:x,y=.147*cos(angle),-.08+.136*sin(angle)
                else:x,y=.058*(-1)**i+.04*cos(angle),.161+.136*sin(angle)
            c={'sand':flax,'shavings':'d9ab74','filings':'9c543b','bunny':CLOTH[i%8]}[k]
            if k=='shavings':f.b(x,y,.004,.01,.056,.006,shade(c,R.uniform(.76,1.04)),rot=i*.8)
            else:disk(x,y,.001,R.uniform(.003,.014),shade(c,R.uniform(.82,1.09)))
    elif k in ('trails','tyres','wax','chalk','pegs','dents'):
        n=1 if k in ('chalk','wax') else 2
        for j in range(n):
            for i in range(2 if k=='dents' else 14):
                x=(j-.5*(n-1))*.302
                y=(i-6.5)*.044
                if k=='dents':disk(x,(i-.5)*.38,.001,.053,wood)
                elif k=='pegs':f.rod((x,y,0),(x,y,.046),.006,INK)
                else:f.b(x,y,.001,.042,.04,.001,shade('715646' if k=='tyres' else flax,R.uniform(.86,1.06)))
    elif k in ('heirloom','camel','straw','grassmat','cushion','stack'):
        if k=='grassmat':
            for i in range(11):ring(f,0,0,.008,i*.016+.009,shade(flax,.8+i*.016),wire=.009,ratio=.86)
        elif k in ('stack','cushion'):
            for i in range(12 if k=='stack' else 1):
                t=f.sub(.006*sin(i),0,i*.041,.058*sin(i))
                t.b(0,0,.022,.312,.287,.044,CLOTH[i%8])
                t.b(0,0,.023,.314,.29,.004,flax)
                t.ball(0,0,.044,.013,GOLD,rz=.49)
        else:
            c={'heirloom':'9e5545','camel':'aa8158','straw':'ab9153'}[k]
            f.b(0,0,.004,.68,.86,.008,c)
            for j in (-1,1):
                for i in range(30):
                    f.b((i-14.5)*.022,j*.435,.005,.012,R.uniform(.029,.084),.008,flax)
                for i,col in enumerate((flax,INK,flax)):
                    f.b(0,j*(.394-i*.021),.009,.657,.012,.002,col)
            for i in range(5):
                for j in range(4):
                    x=(j-1.5)*.145
                    y=(i-2)*.143
                    f.b(x,y,.01,.074,.074,.002,shade(flax,.84+.12*R.random()),rot=.785)
                    f.b(x,y,.012,.046,.046,.002,'547371' if k=='heirloom' else c,rot=.785)
    elif k.startswith('gallery'):
        portrait=int(k[7:] or '0')
        f=f.sub(0,0,0,sin(portrait*3.5)*.105)
        wood=(wood,'7c5654','8b8072','83573a')[portrait]
        f.b(0,0,.114,.167,.024,.228,wood)
        for s in (-1,1):
            f.b(0,s*.014,.114,.146,.005,.206,flax)
            f.b(0,s*.018,.121,.126,.004,.17,'65605d')
            f.ball(0,s*.020,.139,.036,'cdac7d',ry=.13,rz=1.11)
            f.ball(0,s*.021,.171,.036,INK,ry=.12,rz=.55)
            f.ball(0,s*.022,.072,.053,CLOTH[portrait+1],ry=.1,rz=.59)
            if portrait==1:f.b(0,s*.025,.166,.112,.011,.018,GOLD)
            if portrait==2:f.ball(.025,s*.022,.177,.029,INK,ry=.15)
            if portrait==3:f.b(0,s*.023,.091,.093,.009,.02,flax)
        f.rod((0,.009,.159),(0,.078,.008),.009,wood)
    elif k=='torch':
        # Bent stand hooks around the top of a short turned post.
        f.rod((-.067,0,0),(-.067,0,.59),.015,wood)
        f.rod((-.067,0,.59),(.045,0,.59),.011,GOLD)
        f.rod((.038,0,.59),(.038,0,.475),.003,wood)
        f.rod((.038,0,.478),(.038,0,.335),.023,'42605a')
        f.rod((.038,0,.34),(.038,0,.291),.024,'40504b',.038)
        ring(f,.038,0,.29,.038,GOLD)
        f.rod((.038,0,.29),(.038,0,.286),.032,flax)
        f.b(-.066,0,.007,.103,.105,.014,wood)
    elif k=='duck':
        f.b(0,0,.021,.149,.086,.036,wood)
        f.ball(0,0,.076,.079,'dc9e42',ry=.6,rz=.7,n=10)
        f.ball(.048,0,.138,.046,'f1be5f',n=10)
        f.ball(.091,0,.132,.033,'ba5529',rz=.36,ry=.74)
        for s in (-1,1):
            f.ball(.066,s*.039,.151,.006,INK)
            f.ball(-.017,s*.041,.073,.042,flax,ry=.25,rz=.61)
    elif k=='can':
        f.rod((0,0,.004),(0,0,.139),.081,'4c8074',.066,n=12)
        ring(f,0,0,.14,.067,GOLD)
        ring(f,.076,0,.093,.048,'52766b',True,.009,1.21)
        f.rod((-.047,0,.044),(-.132,0,.162),.028,'639a8a',.014)
        f.rod((-.13,0,.16),(-.148,0,.184),.012,GOLD,.036)
        for i in range(6):f.ball(-.149,.023*cos(tau*i/6),.186+.017*sin(tau*i/6),.003,INK)
    elif k=='heads':
        for i in (-1,1):
            x=i*.099
            f.b(x,0,.036,.148,.124,.072,wood)
            c='c89d79' if i>0 else 'd7c6ac'
            f.ball(x,0,.106,.085,c,ry=.64,rz=.81)
            f.ball(x,0,.206,.064,c,ry=.91,rz=1.29,n=9)
            f.ball(x,-.058,.201,.013,c,rz=1.51)
            f.ball(x,.006,.255,.068,shade(c,.77),rz=.56)
    elif k=='bottles':
        for i in range(5):
            x=.075*(i-2)
            c=('68877a','55736e','a67d46')[i%3]
            z=.11+.034*sin(2*i)
            f.rod((x,0,0),(x,0,z),.032,c)
            f.rod((x,0,z),(x,0,z+.028),.032,c,.013)
            f.rod((x,0,z+.028),(x,0,z+.08),.013,c)
            f.rod((x,0,z+.08),(x,0,z+.092),.014,wood)
    elif k in ('oar','paddle','sticks','broom','pump'):
        for i in range(3 if k=='sticks' else 1):
            x=.07*(i-1) if k=='sticks' else 0
            height=1.17+i*.178 if k!='pump' else .65
            f.rod((x,0,0),(x,.079,height),.019,wood,.014)
            if k in ('oar','paddle'):
                f.ball(x,.01,.189,.075,'b67943',ry=.4,rz=2.5,n=10)
                f.b(x,.079,height,.106,.028,.026,wood)
            if k=='broom':
                for j in range(14):f.rod((x+.007*(j-6),0,.001),(x,.013,.202),.006,shade(flax,.7+.05*(j%6)))
            if k=='pump':
                f.rod((0,0,0),(0,.04,.32),.044,'456869')
                f.b(0,.036,.281,.12,.1,.029,CLOTH[0])
                f.b(0,.079,height,.214,.033,.032,wood)
        if k=='oar':disk(0,0,.001,.164,'827567',.72)
    elif k in ('shoes','boots','mushroom','slippers','seven'):
        for i in range(14 if k=='seven' else (2 if k=='mushroom' else 4)):
            x=(i-(6.5 if k=='seven' else .5 if k=='mushroom' else 1.5))*.092
            col=CLOTH[(i//2+1)%8]
            f.ball(x,0,.021,.043,wood,ry=2.02,rz=.48)
            f.ball(x,-.027,.041,.04,col,ry=1.45,rz=.8)
            if k!='slippers':
                z=.181 if k in ('mushroom','boots','seven') else .066
                f.rod((x,.032,.022),(x,.032,z),.039,col)
                ring(f,x,.032,z,.039,flax)
                disk(x,.032,z+.001,.034,INK)
                if k=='mushroom' and i:
                    f.rod((x,.032,z),(x+.02,.032,z+.065),.01,flax)
                    f.ball(x+.02,.032,z+.065,.044,CLOTH[0],rz=.48)

    elif k in ('umbrella','three','nine'):
        count={'umbrella':1,'three':3,'nine':9}[k]
        f.rod((0,0,0),(0,0,.295),.086,wood,.118,n=12)
        for z,r in ((.06,.093),(.272,.116)):ring(f,0,0,z,r,INK,wire=.009)
        for i in range(count):
            a=tau*i/count
            x,y=.172*cos(a),.172*sin(a)
            z=.697+.047*sin(3*i)
            f.rod((x*.37,y*.37,.249),(x,y,z),.012,CLOTH[i%8],.052)
            f.rod((x,y,z),(x,y,z+.118),.01,wood)
            ring(f,x+.022,y,z+.117,.023,wood,True,.008)
    elif k in ('bowl','tea','catfish','paints','basin','bowls','shoots'):
        if k=='tea':
            f.b(0,0,.009,.229,.147,.018,wood)
            for i in (-1,1):vessel(f.sub(0,0,.018),i*.056,0,CLOTH[1],.042,True)
        elif k=='bowls':
            for i in range(15):
                vessel(f.sub((i%3-1)*.141,0,.025*(i//3)),0,0,CLOTH[i%8],.063)
        elif k=='paints':
            for i in (-1,1):
                vessel(f,i*.106,0,wood,.09)
                disk(i*.106,0,.085,.079,CLOTH[i+1])
                ring(f,i*.106,0,.082,.091,INK,True)
        else:
            r=.145 if k=='basin' else .081
            vessel(f,0,0,'427776',r)
            if k=='basin':disk(0,0,.138,.129,'77a9b4')
            if k=='catfish':
                for j in (-1,1):
                    f.ball(0,j*.021,.079,.049,'889d9b',ry=.29,rz=.26)
                    f.ball(.032,j*.021,.091,.003,INK)
            if k=='shoots':
                for i in range(9):f.rod((0,0,.074),(.08*cos(i),.08*sin(i),.211+.04*sin(i)),.013,shade('71874c',.86+.035*i),.002)
    elif k in ('gloves','glove'):
        for i in range(2 if k=='gloves' else 1):
            x=.086*i
            f.b(x,0,.009,.06,.081,.018,CLOTH[1])
            f.b(x,-.04,.011,.064,.019,.022,flax)
            for j in range(4):f.ball(x+.014*(j-1.5),.049,.009,.008,CLOTH[1],ry=2.7-.18*j)
            f.ball(x-.032,.012,.009,.01,CLOTH[1],ry=2.35)
    elif k=='hose':
        for i in range(4):ring(f,0,0,.013+i*.021,.136-.004*i,'437261',wire=.013)
        f.rod((.124,0,.079),(.124,-.152,.045),.012,'527660')
        f.rod((.124,-.143,.047),(.124,-.18,.037),.016,GOLD)
    elif k=='logs':
        for i in range(9):
            x=(i%3-1)*.094
            z=.044+(i//3)*.086
            f.rod((x,-.133,z),(x,.144,z),.044-i*.0013,wood)
            f.rod((x,-.137,z),(x,-.131,z),.033-i*.001,flax)
    elif k=='parcels':
        for i in range(3):
            x=.012*i
            z=.078+i*.15
            f.b(x,0,z,.278,.246,.15,shade(flax,.96-.035*i))
            f.b(x,0,z,.011,.25,.153,wood)
            f.b(x,0,z,.28,.009,.153,wood)
    elif k=='twig':
        f.rod((-.142,.041,.013),(.137,-.04,.009),.012,wood,.006)
        f.rod((-.04,.013,.014),(.034,.091,.015),.007,wood,.003)
        f.ball(.032,.094,.014,.022,'7f8941',ry=.48,rz=.22)
    elif k=='sheet':
        for i in (-1,1):
            f.b(i*.09,0,.001,.178,.245,.002,'d9c8a8')
            f.b(i*.091,.05,.003,.125,.087,.001,'b8a889')
    elif k=='brushes':
        for s in (-1,1):
            f.b(s*.067,0,.049,.092,.181,.021,wood)
            for i in range(10):f.b(s*.067,(i-4.5)*.017,.019,.086,.012,.038,flax)
    elif k in ('hooks','low'):
        for i in range(3 if k=='hooks' else 1):
            z=-.159*i if k=='hooks' else -.54
            f.b(0,.012,z,.379,.024,.047,wood)
            for j in range(4):
                x=(j-1.5)*.089
                f.rod((x,.016,z),(x,.082,z+.013),.009,GOLD)
                f.rod((x,.082,z+.013),(x,.089,z+.046),.009,GOLD)
    elif k in ('pincers','coats','aprons','wallboots','chopsticks'):
        count=8 if k=='wallboots' else 2
        f.b(0,.012,.014,.102*count,.024,.053,wood)
        for i in range(count):
            x=(i-(count-1)/2)*.091
            f.rod((x,0,.013),(x,.066,.027),.007,GOLD)
            t=f.sub(x,.061,.016)
            if k=='pincers':
                for j in (-1,1):
                    t.rod((0,0,0),(.025*j,0,-.109),.008,INK)
                    t.rod((.025*j,0,-.109),(-.018*j,0,-.167),.007,'89867a')
                t.ball(0,0,-.141,.012,GOLD)
            if k in ('coats','aprons'):
                dx=(i-.5)*.249
                height=.63 if i==0 or k=='coats' else .48
                t.rod((0,0,0),(dx,0,-.184),.008,flax)
                t.b(dx,0,-height*.5-.151,.25,.032,height,CLOTH[i+1])
                t.b(dx,0,-height*.5-.139,.256,.036,.028,flax)
                if k=='coats':
                    for j in (-1,1):t.rod((dx+.084*j,0,-.18),(dx+.139*j,0,-.562),.047,CLOTH[i+1])
            if k=='wallboots':
                height=.125+.032*(i//2)
                t.rod((0,0,.008),(0,0,-height),.037,CLOTH[i//2])
                t.ball(0,.018,-height,.038,CLOTH[i//2],ry=1.66)
            if k=='chopsticks':
                t.rod((0,0,0),(i*.012,0,-.259),.005,wood,.003)
    elif k=='flags':
        f.b(0,.014,0,.523,.028,.407,wood)
        f.b(0,.031,0,.473,.009,.357,'364341')
        f.b(0,.037,0,.268,.005,.161,flax)
        f.b(0,.041,0,.084,.006,.161,'ac4a39')
    elif k=='rail':
        for s in (-1,1):f.b(0,.034,s*.057,.569,.062,.022,'585058')
        f.b(0,.034,0,.563,.016,.115,'514f4e')
        for s in (-1,1):f.b(s*.189,.042,0,.018,.084,.153,wood)
    elif k=='measure':
        for i in range(8):
            f.b(0,.002,i*.074+.58,.056 if i%3 else .079,.004,.005,wood)
    elif k=='feather':
        f.rod((0,.008,0),(.03,.008,.111),.002,wood)
        for i in range(9):f.ball(.006+.003*i,.011,.022+i*.01,.016,flax,ry=.32,rz=.87)
    elif k=='envelope':
        f=f.sub(.058,0)
        f.b(0,.014,0,.239,.028,.173,wood)
        f.b(0,.031,0,.208,.01,.146,flax)
        f.ball(0,.041,0,.024,CLOTH[0],ry=.29)
    elif k in ('hat','bell','lantern'):
        if k=='hat':f=f.sub(.054,0)
        f.rod((0,0,0),(0,.083,0),.008,GOLD)
        f.rod((0,.083,0),(0,.083,-.143),.004,wood)
        if k=='hat':
            f.ball(0,.071,-.23,.119,flax,ry=.12)
            f.ball(0,.094,-.23,.074,wood,ry=.84)
            ring(f,0,.104,-.23,.069,CLOTH[0],True,.008)
        elif k=='bell':
            f.rod((0,.083,-.135),(0,.083,-.224),.021,GOLD,.06)
            f.rod((0,.083,-.218),(0,.083,-.708),.005,wood)
            f.ball(0,.083,-.704,.022,GOLD)
        else:
            f.rod((0,.083,-.148),(0,.083,-.262),.061,'edbb6a')
            for z in (-.148,-.262):ring(f,0,.083,z,.061,INK,wire=.011)
    else:raise KeyError(key)
