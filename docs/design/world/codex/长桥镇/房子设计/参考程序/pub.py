# 长桥镇的公共房子：每间房、每件家具用手排。跑法 HP=/tmp/h/长桥镇/公共 python3 pub.py ，写出 spec.json（格式和住家一样）
import json,math,os,sys,collections
import numpy as np
from collections import deque
P_='/tmp/p740/docs/design/world/codex/长桥镇/地图/';G={f['properties']['id']:f['properties'] for f in json.load(open(P_+'房子.geojson'))['features']};HT={h[0]:h for h in json.load(open(P_+'房子高度.json'))['房子']}
SZ={'铁柱':(.4,.4,4.98),'大盆栽':(.6,.6,1.3),'消防车':(7.0,2.4,2.9),'消防服架':(3.0,.5,2.0),'水带架':(1.8,.6,2.0),'滑杆':(1.2,1.2,2.6),'检查长台':(2.6,.9,.95),'地磅':(2.2,2.2,1.5),'货堆':(1.4,1.2,1.7),'铁丝笼':(3.0,2.4,2.4),'平板车':(1.5,.8,1.0),'大楼梯':(3.0,16.0,8.6),'大楼梯口':(3.0,1.2,1.1),'电梯':(2.2,2.0,2.8),'越野车':(4.2,1.9,1.8),'升降台车':(4.4,2.4,3.2),'轮胎架':(2.0,.6,2.0),'雪链架':(1.6,.3,2.0),'变压器':(2.2,1.5,2.3),'开关柜':(.8,.6,2.1),'蓄电池架':(2.0,.6,1.4),'售票窗':(2.0,.9,2.3),'时刻表墙':(3.0,.15,2.3),'背靠背长椅':(2.4,1.2,.9),'黑板':(1.6,.12,1.9),'地图墙':(2.4,.12,2.0),'站务台':(2.4,2.4,1.1),'隔间':(1.0,1.5,2.1),'大隔间':(1.9,1.9,2.1),'洗手长台':(1.8,.5,1.1),'单车架':(1.7,.6,1.1),'石狐狸':(.8,.8,1.3),'酱桶':(.8,.8,.95),'果酒桶':(1.3,.8,.95),'花摊':(2.0,1.0,1.9),'验票口':(.4,1.2,1.05),'广播桌':(1.8,.8,1.5),'房子模型桌':(1.6,1.0,1.0),'钥匙板':(1.4,.12,1.9),'电话和档案':(1.2,.45,1.9),'诊床':(1.9,.75,.9),'沉淀池':(2.0,4.4,.3),'菜坛架':(1.8,.6,1.5),'果箱堆':(1.4,1.0,1.4),'梯子架':(1.8,.4,2.3),'长饭桌':(2.6,1.5,.75),
 '上下铺':(.95,2.0,1.7),'写字桌':(1.1,.55,.76),'工作台':(1.8,.7,.9),'工具墙':(1.5,.3,2.0),'货架':(1.6,.38,2.1),'架子':(1.1,.4,1.9),'柜台':(1.7,.6,1.0),'小铁炉':(.55,.55,1.0),'灶台和水槽':(2.0,.6,.9),'碗柜':(1.0,.42,1.9),'马桶':(.45,.68,.8),'洗手台':(.65,.45,.85),'淋浴':(.85,.85,2.0),'站台长椅':(1.8,.6,.85),'站台大钟':(.5,.4,2.4),'寄物格':(2.0,.5,2.0),'行李车':(1.2,.7,.95),'行李磅':(.6,.6,1.3),'挂衣钩和鞋':(.9,.3,1.8),'铁皮柜':(1.0,.5,1.9),'书架':(1.0,.32,2.0),'卧车沙发':(1.7,.7,.85),'圆几':(.5,.5,.52),'头等车座椅':(.8,.8,.95),'大汤锅':(1.0,.8,1.1),'箱子堆':(1.0,.6,1.0),'两人座':(1.6,.8,.9),'餐车吧台':(2.0,1.2,1.1),'信号拉杆':(.5,.36,1.7),'煤桶和铲':(.6,.4,.6),'矮柜':(1.1,.42,.85),'双人床':(1.5,2.0,.95),'衣柜':(1.1,.55,2.0),'花架':(1.0,.38,1.0),'篮子':(.4,.4,.45),'盖布的旧家具':(1.4,.7,1.05),'毛巾架':(1.1,.4,1.9),'小衣柜':(.8,.5,1.9),'装螺丝的铁箱':(.7,.5,.6),'运行图板':(2.2,.8,1.9),'摇椅':(.65,.9,1.0),'饭桌':(1.4,.8,.75),'单人床':(.95,2.0,.9)}
S={}
r2=lambda v:round(v,2)
def frame(i,front,whole=None):
    i=int(str(i).rstrip('左中右'))
    p=G[i]['parts'][0];x,y,w,d,a=whole or (p['x'],p['y'],p['w'],p['d'],p['angle']);n=(-math.sin(a),math.cos(a));t=(math.cos(a),math.sin(a));o,W,D={'+d':(n,w,d),'-d':((-n[0],-n[1]),w,d),'+w':(t,d,w),'-w':((-t[0],-t[1]),d,w)}[front];ix,iy=-o[0],-o[1]
    return dict(门面正中=[r2(x+o[0]*D/2),r2(y+o[1]*D/2)],往右=[round(-iy,4),round(ix,4)],往屋里=[round(ix,4),round(iy,4)],一楼地板海拔=HT[i][1],门前台阶=0),r2(W),r2(D)
def B(i,front,name,use,who,say,floors,h,roof,wall,doorc,doors,wins,stair=None,traces=(),whole=None,key='iron',tr='signal',ceil=('#efe6d4','#3f8a78'),beds=0,extra=None):
    pos,W,D=frame(i,front,whole);F=[]
    for f,(gm,wc,rooms,ds) in enumerate(floors):
        R=[]
        for m in rooms:
            nm,k,rc=m[:3];its=[]
            for q in m[3] if len(m)>3 else []:
                n,u,v,bk=q[:4];L,Dp,H=SZ[n];w,d=(L,Dp) if bk in'前后' else (Dp,L)
                if n=='滑杆':H=h[f]-.25
                its.append(dict(东西=n,范围=[r2(u),r2(v),r2(u+w),r2(v+d)],背靠=bk,高=H,型号=f"{n}_{q[4] if len(q)>4 else 'ABC'[(int(str(i).rstrip('左中右'))+len(its))%3]}@桥"))
            R.append(dict(名=nm,类=k,范围=[r2(x) for x in rc],家具=its,镜头='跟在后面 2 米' if min(rc[2]-rc[0],rc[3]-rc[1])>3 else '用人物眼睛的高度看'))
        # 隔墙 = 屋里没有被房间、楼梯占着的地方
        xs=sorted({-W/2+.4,W/2-.4,*[x for m in R for x in(m['范围'][0],m['范围'][2])],*([stair[0],stair[2]] if stair else [])});ys=sorted({.4,D-.4,*[y for m in R for y in(m['范围'][1],m['范围'][3])],*([stair[1],stair[3]] if stair else [])})
        xs=[r2(x) for x in xs];ys=[r2(y) for y in ys];cov=[m['范围'] for m in R]+([stair] if stair else []);free={(a,b) for a in range(len(xs)-1) for b in range(len(ys)-1) if not any(c[0]<=xs[a]+.005 and xs[a+1]<=c[2]+.005 and c[1]<=ys[b]+.005 and ys[b+1]<=c[3]+.005 for c in cov)};Q=[]
        while free:                                     # 先并成横的长条，再并竖的
            best=None
            for a,b in free:
                for sx in(1,0):
                    a1,b1=a,b
                    if sx:
                        while (a1+1,b) in free:a1+=1
                    else:
                        while (a,b1+1) in free:b1+=1
                    l=(xs[a1+1]-xs[a])+(ys[b1+1]-ys[b])
                    if best is None or l>best[0]:best=(l,a,b,a1,b1)
            _,a,b,a1,b1=best;Q.append([xs[a],ys[b],xs[a1+1],ys[b1+1]])
            for x in range(a,a1+1):
                for y in range(b,b1+1):free.discard((x,y))
        Q=[q for q in Q if q[2]-q[0]>.02 and q[3]-q[1]>.02]
        F.append(dict(层=f+1,净高=r2(h[f]-.22),地面=gm,墙色=wc,房间=R,隔墙=Q,内门=[dict(向=d[0],在=d[1],中=d[2],宽=d[3] if len(d)>3 else .95,高=d[4] if len(d)>4 else 2.15,种='门' if len(d)<4 or d[3]<1.3 else '通口') for d in ds]))
    z=0;lay=[]
    for f,x in enumerate(h):lay.append(dict(层=f+1,底=r2(z),高=x,料=wall[0],前墙伸出=0));z+=x
    X=dict(层=lay,墙料=wall[1],墙脚='灰石 #c3bcb8，高 0.95',屋顶=dict(roof,檐口=r2(z)),门颜色=doorc,窗框颜色='#fbf3e2',窗板颜色='#3f8a78',天窗=(extra or {}).get('天窗',[]),窗=[dict(层=w[0],面=w[1],中=w[2],底=w[3],宽=w[4],高=w[5],式=w[6] if len(w)>6 else '木框窗') for w in wins],门=[dict(层=1,面=d[0],中=d[1],宽=d[2],高=d[3],种=d[4]) for d in doors],烟囱=(extra or {}).get('烟囱',[]),块屋顶=[],老虎窗=[],**{k:v for k,v in (extra or {}).items() if k not in('天窗','烟囱')})
    s=dict(编号=int(str(i).rstrip('左中右')),地方='长桥镇',开着门做事=False,街='',门牌='',名字=name,用途=use,住的人=dict(谁=who,一句=say,床位=beds),位置=pos,宽=W,深=D,层数=len(h),总高=r2(roof['脊高']),左边贴着同一栋=False,右边贴着同一栋=False,外观=X,旁边的块=[],风格='长桥镇',天花=list(ceil),里面=F,料=key,行=tr,痕迹=list(traces))
    if stair:
        n=math.ceil(h[0]/.185);n+=n%2;s['楼梯']=dict(种='回转',范围=list(stair),每层=[dict(从=1,升=h[0],级数=n,每级高=round(h[0]/n,3),踏面=round((stair[3]-stair[1]-1)/(math.ceil(n/2)-1),2))],说明='前半段靠过道、后半段靠墙，中间转角平台 1 米深')
    if len(floors)>1 or W*D>90:s['护墙']={'shop':'#7fa99a','work':'#8a9b97'}.get(floors[0][2][0][1],'#8fae9f')
    if X.get('桥架'):s['桥架']=X.pop('桥架')
    if X.get('高间'):s['高间']=X.pop('高间')
    S[str(i)]=s
def wr(L,n):return [(f,s,c,*q) for f,s,cs,*q in L for c in cs]
SAW=lambda n,h,t:dict(形='锯齿',格数=n,说明=f'{n} 格，每格一面斜、一面直；直的一面是朝北的玻璃，斜的一面红铁皮 #cf6a54；格的山墙是绿铁桥架',料='红铁皮 #cf6a54',瓦='rf0',升高=r2(t-h),脊高=t,出檐=.3)
FLAT=lambda h:dict(形='平顶，女儿墙高 0.5',料='灰石板 #a9a4a0，女儿墙压顶米色 #f6ead2',瓦='sto',升高=.5,脊高=r2(h+.5),出檐=.15)
GAB=lambda h,t,k='跟街平行':dict(形='两面坡',脊=k,料='红铁皮 #cf6a54',瓦='rf0',升高=r2(t-h),脊高=t,出檐=.45)
CREAM=('wa0','抹灰，米白 #f6e8cf');RUST=('wa1','抹灰，暖米 #e9dccb');SLP=('slp','横木板（旧枕木），深褐 #80604f')
CONC='水泥地 #c9c4bb';BRK='红陶方砖 #b8705a 和 #a86450';HEX='米色六角砖 #d9cdb8';WD='宽木板 #a98262';FLG='灰石板 #bfb8b2'
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lou.py')).read())
# —— 检查：家具不叠、不出房间、不挡门；0.58 米宽的身体从大门走到每一间、每一件前面
bad=[];ov=lambda a,b,e=.01:a[0]<b[2]-e and b[0]<a[2]-e and a[1]<b[3]-e and b[1]<a[3]-e
def walk(i,s,f):
    g=.05;W,D=s['宽'],s['深'];nx,ny=int(W/g),int(D/g);ok=np.zeros((nx,ny),bool);F=s['里面'][f];body=.29
    X,Y=np.meshgrid((np.arange(nx)+.5)*g-W/2,(np.arange(ny)+.5)*g,indexing='ij')
    for m in F['房间']:
        r=m['范围'];ok|=(X>r[0]+body)&(X<r[2]-body)&(Y>r[1]+body)&(Y<r[3]-body)
    for d in F['内门']:
        c,q=d['中'],d['宽']/2-body+.02;a=d['在'];ok|=((abs(X-c)<q)&(abs(Y-a)<.42)) if d['向']=='u' else ((abs(Y-c)<q)&(abs(X-a)<.42))
    st=s.get('楼梯')
    if st:
        r=st['范围'];ok|=(X>r[0]+body)&(X<r[2]-body)&(Y>r[1]-.4)&(Y<r[1]+.2)
        # 楼梯前面要走得到
    op=[(a,b) for k,a in enumerate(F['房间']) for b in F['房间'][:k]]
    for a,b in op:                                    # 直接相连、没有隔墙的房间
        p,q=a['范围'],b['范围']
        for ax in(0,1):
            for u,v in((p,q),(q,p)):
                if abs(u[ax+2]-v[ax])<.02:
                    o=1-ax;l0,l1=max(u[o],v[o]),min(u[o+2],v[o+2])
                    if l1-l0>.7:Z,T=(X,Y) if ax==0 else (Y,X);ok|=(abs(Z-v[ax])<.35)&(T>l0+body)&(T<l1-body)
    for m in F['房间']:
        for q in m['家具']:
            r=q['范围'];dx=np.maximum(np.maximum(r[0]-X,X-r[2]),0);dy=np.maximum(np.maximum(r[1]-Y,Y-r[3]),0);ok&=~(np.hypot(dx,dy)<(body if q['东西'] not in('地磅','滑杆') else 0))
    if f==0:d=next(d for d in s['外观']['门'] if '人走' in d['种'] or d['宽']<2.6);p0={'S':(d['中'],.75),'N':(d['中'],D-.75),'W':(-W/2+.75,d['中']),'E':(W/2-.75,d['中'])}[d['面']]
    else:r=st['范围'];p0=((r[0]+r[2])/2,r[1]-.35)
    c=np.argwhere(ok);k=c[np.argmin(np.hypot((c[:,0]+.5)*g-W/2-p0[0],(c[:,1]+.5)*g-p0[1]))]
    if np.hypot((k[0]+.5)*g-W/2-p0[0],(k[1]+.5)*g-p0[1])>.5:bad.append((i,f+1,'进门就挡住'))
    see=np.zeros_like(ok);see[tuple(k)]=1;Q=deque([tuple(k)])
    while Q:
        a,b=Q.popleft()
        for x,y in((a+1,b),(a-1,b),(a,b+1),(a,b-1)):
            if 0<=x<nx and 0<=y<ny and ok[x,y] and not see[x,y]:see[x,y]=1;Q.append((x,y))
    if st and f==0:
        r=st['范围']
        if not see[(abs(X-(r[0]+r[2])/2)<.6)&(abs(Y-r[1]+.3)<.35)].any():bad.append((i,1,'走不到楼梯'))
    for m in F['房间']:
        r=m['范围'];I=(X>r[0])&(X<r[2])&(Y>r[1])&(Y<r[3])
        if m['类']!='void' and not (see&I).any():bad.append((i,f+1,m['名'],'走不进去'))
        elif m['类']!='void':
            for q in m['家具']:
                z=q['范围'];n=(X>z[0]-.75)&(X<z[2]+.75)&(Y>z[1]-.75)&(Y<z[3]+.75)
                if not (see&I&n).any():bad.append((i,f+1,m['名'],q['东西'],'碰不到'))
for s in S.values():                          # 外面的东西：漆过的墙脚、楼层的铁梁、灯、落水管、长椅和花桶
    X=s['外观'];W=s['宽'];o=[]
    if s['深']<4 or '开着' in X['墙料'] or '没有墙' in X['墙料'] or X['屋顶']['形'][:2]=='草顶' or W<5 or '白灰' in X['墙料'] or '桥架' in X['屋顶']['形']:continue
    fr=[d for d in X['门'] if d['面']=='S'];sw=[w for w in X['窗'] if w['面']=='S' and w['层']==1];z1=X['层'][0]['底']+X['层'][0]['高'];EV=X['屋顶']['檐口']
    if '抹灰' in X['墙料']:o.append(dict(东西='漆过的墙脚',颜色=X['门颜色'],到=.95,说明='四面都有，遇到门和窗断开'))
    if W>14:o.append(dict(东西='绿铁桥架横梁',面='S',底=r2(z1-.18 if s['层数']>1 and EV>z1+1 else EV-.62),高=.55,厚=.12,说明='旧桥拆下来的，从墙的一头到另一头，斜撑每 1.1 米一格'))
    o+=[dict(东西='落水管',面='S',中=u,颜色='#3f8a78') for u in(r2(-W/2+.22),r2(W/2-.22))]
    for d in fr:
        if d['宽']<2.7:o.append(dict(东西='双头灯',面='S',中=r2(d['中']+(d['宽']/2+.55)*(1 if d['中']<=0 else -1)),底=2.35))
    fre=lambda u,l:abs(u)+l/2<W/2-.4 and all(abs(u-d['中'])>(d['宽']+l)/2+.6 for d in fr) and all(abs(u-w['中'])>(w['宽']+l)/2 or w['底']>.8 for w in sw)
    n=0;u=-W/2+1.4
    while u<W/2-1.2 and n<max(1,W/7):
        if fre(u,1.9) and n%2==0:o.append(dict(东西='站台长椅',面='S',中=r2(u),离墙=.15));n+=1;u+=4.5
        elif fre(u,.7) and n%2:o.append(dict(东西='花桶',面='S',中=r2(u),离墙=.2,直径=.6));n+=1;u+=3.5
        else:u+=.4
    if s['名字'] and W>7:X['招牌']=dict(面='S',中=0,说明='圆牌子，画图不写字',样子={'长桥货场':'箱子','长桥消防站':'水滴','长桥巡守所':'提灯','坡羊越野车行':'轮胎','两边房屋行':'钥匙','长桥巴士总站':'巴士','长桥变电站':'闪电'}.get(s['名字'],'箱子'))
    X['外面的东西']=o
for i,s in S.items():
    for f,F in enumerate(s['里面']):
        for m in F['房间']:
            r=m['范围'];g=m['家具']
            for a,q in enumerate(g):
                z=q['范围']
                if z[0]<r[0]-.02 or z[1]<r[1]-.02 or z[2]>r[2]+.02 or z[3]>r[3]+.02:bad.append((i,f+1,m['名'],q['东西'],'出了房间',z,r))
                for p in g[:a]:
                    if ov(z,p['范围']):bad.append((i,f+1,m['名'],q['东西'],p['东西'],'叠'))
                if q['高']>F['净高'] and '车' not in q['东西']:bad.append((i,f+1,q['东西'],'比天花高'))
                for d in F['内门']:
                    c,h=d['中'],d['宽']/2;b=[c-h,d['在']-.6,c+h,d['在']+.6] if d['向']=='u' else [d['在']-.6,c-h,d['在']+.6,c+h]
                    if ov(z,b):bad.append((i,f+1,m['名'],q['东西'],'挡内门'))
                if f==0:
                    for d in s['外观']['门']:
                        c,h=d['中'],d['宽']/2;b={'S':[c-h,0,c+h,1.0],'N':[c-h,s['深']-1,c+h,s['深']],'W':[-s['宽']/2,c-h,-s['宽']/2+1,c+h],'E':[s['宽']/2-1,c-h,s['宽']/2,c+h]}[d['面']]
                        if ov(z,b) and '车' not in q['东西']:bad.append((i,1,m['名'],q['东西'],'挡大门'))
                for w in s['外观']['窗']:
                    if w['层']==f+1 and q['高']>w['底']+.1 and q['东西']!='信号拉杆' and not (w['式'][:2]=='店面' and q['高']<1):
                        c,h=w['中'],w['宽']/2;b={'S':[c-h,.4,c+h,.6],'N':[c-h,s['深']-.6,c+h,s['深']-.4],'W':[-s['宽']/2+.4,c-h,-s['宽']/2+.6,c+h],'E':[s['宽']/2-.6,c-h,s['宽']/2-.4,c+h]}[w['面']]
                        if ov(z,b,.03):bad.append((i,f+1,m['名'],q['东西'],'挡窗',w['面'],w['中']))
        for a,m in enumerate(F['房间']):
            for n in F['房间'][:a]:
                if ov(m['范围'],n['范围']):bad.append((i,f+1,m['名'],n['名'],'房间叠'))
    for f in range(s['层数']):walk(i,s,f)
for s in S.values():                          # 高大的屋子里，小房间另有一层矮顶
    for F in s['里面']:
        for m in F['房间']:
            r=m['范围']
            if F['净高']>3.6 and (r[2]-r[0])*(r[3]-r[1])<46 and m['类']!='void':m['矮顶']=2.8;m['家具'].append(dict(东西='矮顶',范围=r,背靠='前',高=2.9,型号='矮顶_A@桥'))
json.dump(S,open(os.path.dirname(os.path.abspath(__file__))+'/spec.json','w'),ensure_ascii=False);print(len(S),'栋',sum(len(m['家具']) for s in S.values() for F in s['里面'] for m in F['房间']),'件');[print(b) for b in bad] or print('没有问题')
