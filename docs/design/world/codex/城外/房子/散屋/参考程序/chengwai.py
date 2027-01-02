# 城外的房子：同一种房子，按附近那个地方的盖法和过日子的办法变
import math,json,collections,random
import lao
from lao import B,KS,FILL
from geo import houses as HS,turn
PL='城外';Pq,Hq=HS(PL);RF=lambda c:'t:'+c
P=lambda n,u,v,F='S':('P',n,u,v,F)
def pv(*r,m='slab'):return dict(k='pave',r=list(r),m=m)
def bx(r,z,h,m,**o):return dict(k='box',r=list(r),z=z,h=h,m=m,**o)
def rod(a,b,r,m,**o):return dict(k='rod',a=list(a),b=list(b),r=r,m=m,**o)
def cyl(u,v,z,r,h,m,r2=None,**o):return dict(k='cyl',u=u,v=v,z=z,r=r,h=h,m=m,r2=r if r2 is None else r2,**o)
def fu(n,u,v,F='S',i=0,z=0):
    w,d,h,_=KS[n];w,d=(d,w) if F in'WE' else (w,d);return dict(k='furn',n=n,r=[u-w/2,v-d/2,u+w/2,v+d/2],F=F,h=h,i=i,z=z)
WHO=lambda u,v,a=2.4,h=1.82,c=None:(u,v,a,h,{'coat':c}) if c else (u,v,a,h)
# —— 附近是哪个地方，照哪一种盖法 ——
CEN={}
for f in json.load(open('/tmp/cw/城外/全图/地名.geojson'))['features']:
    q=f['properties']
    if q['kind'] in('ham','place','town') and f['geometry']['type']=='Point':CEN[{'麦丘':'麦丘村','欧洲旧城区':'旧城区'}.get(q['name'],q['name'])]=f['geometry']['coordinates'][:2]
SY_OF={}
for k,v in dict(林='森林小镇 半山驿',精='精灵森林 苔径口 雾松哨',叶='小叶镇 湖尾村 桥头村 落羽村 渡口村',麦='麦丘村 南麦村 东岔口',旧='旧城区 盐田村 茶坡',海='海边小镇 西湾村 石滩 南角',榄='青榄村',滩='长滩村',鹭='鹭湾村',南='南灯村',盐='盐湾',门='海门村',草='风草村',贝='东望港',沙='沙漠绿洲 风沙驿 红岩村',雪='雪山村庄 雪口驿 极光湾 北角渔港',云='云端城市 松林牧场',岛='热带岛屿 椰影岛 贝壳岛',桥='长桥镇 风渡村',笠='雪笠村',雾='雾泉乡',枫='枫林城 枫脚村 星川',鹿='鹿鸣原 麦笛村',鹤='白鹤城 杉下村',灯='灯河港 东角村',湾='千层湾 竹里村',樱='樱花小镇 潮见村 染井村').items():
    for n in v.split():SY_OF[n]=k
def near(i):
    p=Pq[i]['parts'][0];return min(CEN,key=lambda n:math.hypot(CEN[n][0]-p['x'],CEN[n][1]-p['y']))
REG={};PLACE_={}
for i in Pq:
    n=near(i);PLACE_[i]=n;s=SY_OF[n]
    if Pq[i]['kind']=='adobe':s='沙'
    elif s=='沙' and any(k['roof'] in('gable','hip','thatch','grassroof') for k in Pq[i]['parts'][:1]) and Pq[i]['kind'] in('house','barn','cabin','shed'):s='坡'      # 沙漠外缘的草坡：红土墙、旧红瓦
    REG[i]=s
# 墙、屋顶、线脚、窗框、门、石脚、屋里的墙、地、天花、暖和的东西、床（大、小）、坐的
_=dict
S_=_(
林=_(w=['v:#a67a4e','v:#8c8068','#b0855a'],r=['#776650','#6d6a4c','#83705a'],t='#6f5138',f='#e6d3ae',d=['#7c3f30','#40605c','#b98a3e','#56704a'],s='#8f8d80',i='#ecd9b6',fl='wood',hot='小铁炉',b=('双人床','单人床'),sit=['饭桌','摇椅','书架','柴堆'],ov=.5,win=(1.0,1.15,.9,'cross'),e='v:#5d4633'),
精=_(w=['v:#8a7355','v:#7d6a4e','v:#947d5c'],r=['#6b7350','#5f6b4c','#7a7a58'],t='#5f4d38',f='#cdb88e',d=['#6f8a5a','#4f6f6a','#8a6a48'],s='#87897a',i='#e3dcc0',fl='pale',hot='小铁炉',b=('双人床','单人床'),sit=['小圆桌','木榻','架子·herb','草药的小抽屉柜'],ov=.6,win=(.9,1.1,.95,'cross'),e='v:#4f4433'),
叶=_(w=['#f1e4c6','#f5efe0','#ecdcb8','#efdfbd'],r=['#c96f4f','#7f8d98','#a86a55','#8f9aa0'],t='#d6ccb4',f='#fbf4e2',d=['#a9764a','#5f8f78','#6f8a55','#5c7d95'],sh=['#5f8f78','#a8583f','#77664a','#5c7d95'],s='#cfc0a0',i='#f3e8cf',fl='wood',hot='壁炉',b=('双人床','单人床'),sit=['饭桌','扶手椅','书架','五斗柜'],ov=.4,win=(1.0,1.25,.85,'cross'),e='v:#8a6a48'),
麦=_(w=['#f1e6cc','#f3ead4','s:#cbbd9c','#ede0c4'],r=['#b95f45','#a9553f','#c0704f','#d98a5f'],t='#e2d3ae',f='#f6ecd2',d=['#8a6a48','#5f8f78','#6f8a96','#6b9680'],sh=['#5f8f78','#6b9680','#8a6a4a'],s='#cbbd9c',i='#f0e2c0',fl='tile',hot='短灶台',b=('双人床','单人床'),sit=['长饭桌和长凳','木沙发','碗柜','矮柜'],ov=.35,win=(1.0,1.2,.9,'cross'),e='v:#8a6a48'),
旧=_(w=['s:#cbb894','#e0d2b4','#d9b99a','#cfc7b0'],r=['#8a5f4c','#7a6354','#96705a','#6f675c'],t='#cfc3a8',f='#efe6d0',d=['#7a5d42','#4f6f62','#3f5668','#5a4433'],s='#b3a78f',i='#e8dcc0',fl='tile',hot='壁炉',b=('双人床','单人床'),sit=['小饭桌','书架','扶手椅','立钟'],ov=.3,win=(.95,1.35,.85,'sash'),e='v:#6b4a32'),
海=_(w=['#f3e8d2','#f6f0e2','#ecdcbc','#f1d8bc'],r=['#c4694a','#b8604a','#cf7d58'],t='#e4d6b8',f='#fbf6e8',d=['#2f6f86','#3f7a5e','#d9a03c','#8a6a4b'],sh=['#2f6f86','#3f7a5e','#274a66'],s='#c9bda4',i='#f6efdd',fl='pale',hot='短灶台',b=('双人床','单人床'),sit=['长饭桌和一排矮凳','藤椅','贝壳柜','矮柜'],ov=.3,win=(1.0,1.3,.85,'cross'),e='v:#8a6a4b'),
沙=_(w=['#c79c6a','#d0a877','#bf9260','#d6b487'],r=['#a5563c','#b5714f'],t='#e4d3b2',f='#6d4a2f',d=['#4f8c96','#6d4a2f','#7a8f5a','#9a4f36'],s='#b58a60',i='#ecd9b4',fl='tile',hot='一口灶',b=('矮床','单人矮床'),sit=['矮桌和坐垫','坐垫地台','水缸','坛子'],ov=.2,win=(.6,.9,1.3,'arch'),e='v:#8a6a4b'),
坡=_(w=['#e2c49c','#d9b48a','s:#c9a880','#e8cfa8'],r=['#a5563c','#b5684a','#9a5a44'],t='#efe0c0',f='#f1e2c2',d=['#4f8c96','#7a8f5a','#9a4f36','#8a6a48'],sh=['#4f8c96','#7a8f5a','#8a6a48'],s='#b8906a',i='#efdcb8',fl='tile',hot='短灶台',b=('双人床','单人床'),sit=['小饭桌','木长凳','水缸','矮柜'],ov=.45,win=(.85,1.0,1.0,'cross'),e='v:#8a6a4b'),
雪=_(w=['v:#98412f','v:#7a6a58','v:#a5513a','v:#5e4a3a'],r=['#6a6c72','#74757a'],t='#e8dcc4',f='#efe6d2',d=['#c29a45','#dfd3bb','#41617f','#3f6f63'],s='#8f8c88',i='#ecd8b4',fl='wood',hot='瓷砖炉',b=('双人床','单人床'),sit=['饭桌','窗边坐榻','柴堆','挂衣钩和鞋'],ov=.6,win=(.95,1.05,1.0,'cross'),e='v:#4a3a30',snow=.22),
云=_(w=['#f1ebe1','#d9e0e6','#efe4d0','#ecd9cf'],r=['#7f93a8','#93889c','#9aa0a6','#7c9a9b'],t='#a7a39b',f='#e9e4d8',d=['#a8473a','#d09a3c','#3f7f80','#5b7f58'],s='#a7a39b',i='#f1e9da',fl='pale',hot='小铁炉',b=('双人床','单人床'),sit=['小圆桌','扶手椅','望远镜','书架'],ov=.35,win=(.85,1.15,.95,'arch'),e='v:#7a6a58'),
岛=_(w=['#e9e0cd','#dfe0cb','#e8d5c2'],r=['#a89d88','#b8aa8c','#978b76'],t='#b08a56',f='#c79a58',d=['#c79a58','#a59676'],s='#cfc4ab',i='#efe6cf',fl='pale',hot='一口灶',b=('矮床','单人矮床'),sit=['矮桌和坐垫','吊床','藤椅','水缸'],ov=.8,win=(1.5,1.35,.88,'lat'),e='v:#a58658'),
桥=_(w=['#f6e8cf','#e9dccb','#cfdad0','w:#80604f'],r=['#cf6a54','#b45c4c'],t='#5f8f78',f='#5f8f78',d=['#3f8a78','#c8553f','#d9a441','#3f7f8c'],s='#c3bcb8',i='#efe5cf',fl='plank',hot='小铁炉',b=('双人床','单人床'),sit=['饭桌','船舱座','工具墙','矮书架'],ov=.4,win=(1.3,1.25,.9,'glass'),e='m:#5f8f78'),
笠=_(w=['w:#a07a64','w:#92705e'],r=['#957d6a'],t='#6b5450',f='#d9c09a',d=['#3f6f98','#c8503f','#7a4a78'],s='#8f8c88',i='#ead6b2',fl='wood',hot='围炉和坐垫',b=('矮床','单人矮床'),sit=['坛子','架子·jars','衣箱柜'],ov=.7,win=(.9,.85,1.25,'lat'),e='v:#6b5450',snow=.26,th=1),
雾=_(w=['w:#8a6154','#eadcc4'],r=['#97857a','#8d7c7a','#7d7078'],t='#5a4246',f='#c9a27a',d=['#b8443c','#2f7f8a','#e0773a'],s='#9a9490',i='#eee0c4',fl='pale',hot='围炉和坐垫',b=('矮床','单人矮床'),sit=['木榻','茶柜和棋盒','架子·cloth'],ov=.7,win=(1.3,1.35,.7,'lat'),e='v:#5a4246'),
枫=_(w=['#efdfc2','#eddab8','#fbf4e4'],r=['#66789a','#5f7194','#7383a2'],t='#6b4636',f='#6b4636',d=['#6b4636','#8a4a36'],s='#d3ccbd',i='#f3e8d0',fl='pale',hot='围炉和坐垫',b=('矮床','单人矮床'),sit=['木榻','蒸笼和点心模子','放图纸和小灯的柜子'],ov=.6,win=(1.3,1.35,.7,'lat'),e='v:#5b3d28'),
鹿=_(w=['s:#d8c39a','#efe2c0','v:#b98d63'],r=['#93b85c','#a3c27a'],t='#b98d63',f='#d3ad80',d=['#6f8fa3','#d98a4a','#6f8a4e'],s='#d2bd94',i='#f0e2c2',fl='wood',hot='围炉和坐垫',b=('矮床','单人矮床'),sit=['矮长桌','竹扫帚和叶篓','架子·basket'],ov=.6,win=(1.2,1.1,.85,'lat'),e='v:#b98d63',gr=1),
鹤=_(w=['#f3f0e8','#ebe6da','#fbfaf6'],r=['#5a678a','#4f5c80','#687498'],t='#4a4f66',f='#4a4f66',d=['#4a4f66','#7a4a3e'],s='#cfccc6',i='#f4f0e4',fl='pale',hot='围炉和坐垫',b=('矮床','单人矮床'),sit=['抄书的矮桌和书匣','木榻','衣箱柜'],ov=.6,win=(1.25,1.4,.7,'lat'),e='v:#4a4f66'),
灯=_(w=['b:#d08a74','b:#e0a88e','#f3e8d6','b:#bb6e5e'],r=['#5f7f8c','#577283','#6c8792'],t='#f2d2be',f='#f3e8d6',d=['#d9a441','#3f6f7c','#a8493c'],s='#a99a8c',i='#efe2cc',fl='plank',hot='小铁炉',b=('双人床','单人床'),sit=['桶桌','船舱座','玻璃灯架','矮衣箱'],ov=.3,win=(1.0,1.35,.85,'sash'),e='v:#74523f'),
湾=_(w=['#efdfc0','#e2c69c'],r=['#b69a72','#dab466','#94867a'],t='#7c5f50',f='#c9a27a',d=['#3f7fae','#e8ab3e','#3f9a8c','#d1583f'],s='#c4bcab',i='#f1e4c6',fl='wood',hot='围炉和坐垫',b=('矮床','单人矮床'),sit=['长饭桌和一排矮凳','坛子','架子·basket'],ov=.7,win=(1.1,1.15,.85,'cross'),e='v:#5f5358',th=1,wb='v:#5f5358'),
樱=_(w=['#fbf4e8','#f6ead8','#fffbf4'],r=['#a3c9bd','#93bdb2','#b6d3c6'],t='#d8ae82',f='#d8ae82',d=['#d8ae82','#b5727e'],s='#d6d0c8',i='#faf2e4',fl='pale',hot='短灶台',b=('矮床','单人矮床'),sit=['圆矮桌','木榻','花架'],ov=.55,win=(1.25,1.4,.7,'lat'),e='v:#a87a58',cu=1))
del _
for k_,a_,o_ in(('榄','旧',dict(w=['s:#dcc896','#ead7a4','s:#d6c08c'],r=['#c9794a','#bd6d44'],d=['#8a9a7e','#76876c'],sh=['#93a189','#8a9a7e'],s='#cdb98a',i='#f0e4c4',win=(.9,1.1,.95,'cross'),sit=['饭桌','坛子','木长凳','矮柜'])),
 ('滩','海',dict(w=['w:#e6d9bd','w:#cfdcd8','w:#e3cfae'],r=['#8fa7ab','#9aa9a4','#b0906e'],t='#f3ecdc',d=['#d98a4a','#3f8f98','#c8604a'],s='#a08a6a',e='v:#8a6a4b',mt=1,ov=.55,sit=['长饭桌和一排矮凳','藤椅','靠墙的浪板和桨','矮柜'])),
 ('鹭','精',dict(w=['v:#9a9a94','v:#8d8f8a','v:#a6a39a'],r=['#b09a72'],t='#f1eee4',f='#f4f1e8',d=['#6f8a94','#8a6a5a'],s='#9b9a92',i='#ece6d6',th=1,ov=.7,win=(.75,.95,1.05,'cross'),sit=['小圆桌','望远镜','书架','矮书架'],e='v:#6f6a60')),
 ('南','云',dict(w=['#efebe0','#f3efe6','#e9dfc6'],r=['#6f8794','#7c93a0'],t='#efebe0',d=['#2f5f86','#a8503c','#c99a3a','#4f7f62'],sh=None,s='#b9b2a2',i='#f4efe2',win=(.8,1.05,1.0,'cross'),ft=1,ov=.18,sit=['饭桌','扶手椅','守夜灯架','书架'],b=('双人床','单人床'))),
 ('盐','沙',dict(w=['#f1ece0','#e9e0cc','#d8c096'],s='#a99a86',i='#f3ecdc',d=['#4f8c96','#c98a4a'],win=(.6,.9,1.3,'cross'),t='#d9d0bc')),
 ('门','灯',dict(w=['b:#b5604c','b:#a8574a','b:#bd6c55'],r=['#6f7c86','#66737d'],t='#e6d8b8',f='#f1e6cc',d=['#3f7f8c','#d9a441','#5f8a5a','#8a4a6a'],s='#a59a8a',sit=['饭桌','工具墙','扶手椅','矮柜'])),
 ('草','鹿',dict(w=['s:#aaa598','s:#b5ae9e','s:#9d998e'],r=['#8a9a5c','#93a266'],t='#efe9da',f='#f4efe2',d=['#3f6f8c','#a8503c','#d6a546'],s='#9a968a',i='#ece4d0',hot='壁炉',b=('双人床','单人床'),win=(.75,.9,1.0,'cross'),sit=['饭桌','扶手椅','矮书架'],e='v:#7a6a50')),
 ('贝','海',dict(w=['s:#e0dacb','s:#d6d0c4','s:#e6ded0'],r=['#8c7a6a','#7f8f92','#a5705a'],t='#d8cfba',d=['#3f7f8c','#c8604a','#d9a441'],s='#b0a894',mt=1,ov=.35,sit=['小饭桌','船舱座','浮球和网','矮柜']))):
    S_[k_]={**S_[a_],**o_}
    if S_[k_].get('sh',1) is None:S_[k_].pop('sh')
CNT=collections.Counter()
from geo import Fr
def tn(i,front):
    t0=turn(PL,i,front);P0=Pq[i]['parts']
    if Pq[i].get('door') or len(P0)<2:return t0
    for d in(0,1,3,2):
        f=Fr(P0[front],(t0+d)%4)
        if all(n==front or not(r[1]<-.5 and r[3]>-1 and r[0]<1.1 and r[2]>-1.1) for n,r in((n,f.rect(k)) for n,k in enumerate(P0))):return (t0+d)%4
    return t0
def new(i,nm,use,who,ln,tr,front=0,t=None,**o):
    s=REG[i];S=S_[s];n=CNT[s];CNT[s]+=1;d=S['d'][n%len(S['d'])];pick=lambda k:S[k][(i*7+n)%len(S[k])]
    k=dict(place=PL,trim=S['t'],frame=S['f'],beam=S['e'],eave=S['e'],ceil=S['e'] if S['e'][0]=='v' else 'v:#dcc39a',iron='#4a5254',shut=pick('sh') if 'sh' in S else None,idoor='#a58d6b',nl=6,plain=1,door=d,inw=S['i'],win=S['win'],gap=2.1,H=(3.2,3.0,3.0,3.0),lat=S['t'] if S['t'][1]==':' else 'v:'+S['t'])
    k.update(o)
    if k['key'] if 'key' in k else 0:pass
    H_=k.pop('H');key=f'{nm} {i}';b=B([i],nm,use,who,ln,front=front,turn=tn(i,front) if t is None else t,key=key,traces=tr,H=H_,**k);b.sy=s;b.S=S;b.wall=k.get('wall') or pick('w');b.rf=pick('r');b.col_=d;b.near=PLACE_[i];b.fr_=front;return b
def roofm(b,k,W,D,h,th=None):
    S=b.S;ov=S['ov'];x=k['roof'];ax='u' if W>=D else 'v'
    m='c:'+('#d2ab62' if b.sy=='岛' else S['r'][0] if S.get('th') else '#b69a72') if x=='thatch' or S.get('th') and x in('gable','hip') else 'c:'+S['r'][0] if False else ('#93b85c' if x=='grassroof' or S.get('gr') and x in('gable','hip') else 'm:'+b.rf if b.sy=='桥' or S.get('mt') else RF(b.rf))
    if x=='flat':return ('flat',max(.35,h),'t:#8f5a44',ax,0)
    if x=='thatch':return ('hip',h,m,ax,ov+.1)
    if x=='grassroof':return ('gable',h,'#8fae5c',ax,ov)
    if x=='glass':return ('glass',h,'gl',ax,.1)
    return (x if x in('gable','hip') else 'gable',h,m,ax,ov)
def body(b,walls=None,ms=None,plinth=.35,roof=None,skip=(),ovh=None):
    "照地图的每一块盖起来"
    i=b.id;_,z0,nf,ea,to=Hq[i][:5];M=[];S=b.S
    for n,k in enumerate(Pq[i]['parts']):
        if n in skip or (i,n) not in b.parts:continue
        r=b.parts[i,n];W,D=r[2]-r[0],r[3]-r[1];first=n==0
        h=(to-ea) if first else min(to-ea,(to-ea)*min(W,D)/max(1,min(Pq[i]['parts'][0]['w'],Pq[i]['parts'][0]['d'])))
        q=k['roof'];kk=dict(k);ea_0=ea;ea=getattr(b,'low',{}).get(n,3.9 if not first and q=='flat' and ea>5 and Pq[i]['kind'] in('factory','ware') and i not in(13313,13314,13315,13316,13317) else ea);h=.4 if not first and q=='flat' else h
        if q in('cone','dome','round'):
            R_=min(W,D)/2;m=b.mass([(r[0]+r[2])/2-R_,(r[1]+r[3])/2-R_,(r[0]+r[2])/2+R_,(r[1]+r[3])/2+R_],ea,walls or [b.wall],({'round':'cone'}.get(q,q),h,('c:#b69a72' if S.get('th') else RF(b.rf)) if q!='dome' else b.wall,'u',.35),round_=24,band=0,plinth=0)
        else:
            rr=roof or roofm(b,kk,W,D,h)
            if not first and h<1.2 and rr[0]!='flat':rr=(rr[0],max(h,.9),*rr[2:])
            m=b.mass(r,ea-(0 if first else .02),walls or [b.wall],rr,band=0,plinth=0)
        ea=ea_0;M.append(m);b.ex+=foot(m,S['s'])
        if q in('gable','hip','thatch','grassroof') and m['roof']['k'] in('gable','hip'):dress(b,m,n)
    b.M=M;return M
def foot(m,c):
    r=m['r']
    if m['round']:return [cyl((r[0]+r[2])/2,(r[1]+r[3])/2,-1.2,(r[2]-r[0])/2+.06,1.55,'s:'+c)]
    return [bx([r[0]-.06,r[1]-.06,r[2]+.06,r[3]+.06],-1.4,1.4,'s:'+c),*[bx(q,0,.32,'s:'+c) for q in([r[0]-.06,r[3]-.02,r[2]+.06,r[3]+.06],[r[0]-.06,r[1],r[0]+.02,r[3]],[r[2]-.02,r[1],r[2]+.06,r[3]])]]
def Tl(m):
    r=m['r'];u=m['roof']['ax']=='u';return (r[0],r[2],r[1],r[3],lambda l,q,z:(l,q,z)) if u else (r[1],r[3],r[0],r[2],lambda l,q,z:(q,l,z))
def dress(b,m,n):
    "屋顶和屋角上，每个地方自己的做法"
    L0,L1,S0,S1,T=Tl(m);h=m['roof']['h'];o=m['roof']['ov'];z=m['z1'];mid=(S0+S1)/2;sl=h/((S1-S0)/2);oe=o*.7;hip=m['roof']['k']=='hip';run=min((S1-S0)/2,(L1-L0)/2-.01) if hip else 0;s=b.sy;E=b.ex;R=random.Random(b.id+n)
    X0,X1=(L0+run,L1-run) if hip else (L0-oe,L1+oe);rz=lambda q:z+h-abs(q-mid)*sl
    if b.S.get('snow'):
        t=b.S['snow'];q0,q1=S0-o*.8,S1+o*.8
        for e,qa in((-1,q0),(1,q1)):
            a,c=(L0-oe,L1+oe);p=[T(a+.05,qa,rz(qa)+t*.55),T(c-.05,qa,rz(qa)+t*.55),T(X1-.05,mid,z+h+t),T(X0+.05,mid,z+h+t)]
            u=m['roof']['ax']=='u'
            if (e>0)==u:p=[p[1],p[0],p[3],p[2]]
            E.append(dict(k='slope',m='#f4f6f8',p=p));E.append(rod(T(a+.05,qa,rz(qa)+t*.3),T(c-.05,qa,rz(qa)+t*.3),t*.33,'#f4f6f8'))
        if hip:
            for l,x in((L0-oe,X0),(L1+oe,X1)):
                p=[T(l,q0,rz(q0)+t*.55),T(l,q1,rz(q1)+t*.55),T(x,mid,z+h+t)]
                E.append(dict(k='slope',m='#f4f6f8',p=p));E.append(dict(k='slope',m='#f4f6f8',p=[p[1],p[0],p[2]]))
        E.append(rod(T(X0,mid,z+h+t*.6),T(X1,mid,z+h+t*.6),t*.62,'#f4f6f8'))
    elif s in('枫','鹤'):
        E.append(rod(T(X0,mid,z+h+.1),T(X1,mid,z+h+.1),.13,'#fffaf0' if s=='枫' else '#f3f0e8'))
        if s=='鹤' and not hip:
            for l,e in((X0,-1),(X1,1)):E.append(rod(T(l,mid,z+h+.1),T(l+e*.35,mid,z+h+.34),.1,'#f3f0e8'))
    elif s=='樱':
        E.append(rod(T(X0,mid,z+h+.03),T(X1,mid,z+h+.03),.16,'m:'+b.rf))
        for _ in range(int((L1-L0)*2.2)):
            l,q=R.uniform(X0,X1),R.uniform(S0-o*.5,S1+o*.5);E.append(dict(k='ball',u=T(l,q,0)[0],v=T(l,q,0)[1],z=rz(q)+.03,r=.055,m=R.choice(['#ffd3de','#ffb7ca']),s=.25))
    elif s=='雾' :
        for q in(S0+.1,mid-(mid-S0)*.45,mid+(mid-S0)*.45,S1-.1):
            a,c=(X0,X1) if not hip else (L0+run*.7,L1-run*.7)
            if c-a<.5:continue
            E.append(rod(T(a,q,rz(q)+.06),T(c,q,rz(q)+.06),.035,'v:#6b5a50'))
            for j in range(int((c-a)/1.3)+1):
                l=a+.4+j*1.3
                if l<c:E.append(dict(k='ball',u=T(l,q,0)[0],v=T(l,q,0)[1],z=rz(q)+.13,r=.12+R.random()*.05,m='s:#8f8a88',s=.7))
    elif s in('湾','岛') or m['roof']['m'].startswith('c:'):
        E.append(rod(T(X0,mid,z+h+.03),T(X1,mid,z+h+.03),.2,'c:#a88a5c'))
        for j in range(max(2,int((X1-X0)/1.1))):
            l=X0+.35+j*1.1
            if l<X1-.2:
                for e in(-1,1):E.append(rod(T(l,mid-e*.02,z+h+.24),T(l,mid+e*.5,rz(mid+e*.5)+.05),.03,'v:#7c5f50'))
        if s=='湾' and h>1.4:
            for k in(.36,.68):
                q=(mid-S0)*(1-k)
                for e in(-1,1):E.append(rod(T(L0-oe+run*k,mid+e*q,rz(mid+q)+.04),T(L1+oe-run*k,mid+e*q,rz(mid+q)+.04),.07,'c:#d2ab62'))
    elif s in('林','精'):
        for _ in range(int((L1-L0)*(1.2 if s=='林' else 2.6))):
            l,q=R.uniform(X0,X1),R.uniform(S0-o*.5,mid) if R.random()<.7 else R.uniform(mid,S1);E.append(dict(k='ball',u=T(l,q,0)[0],v=T(l,q,0)[1],z=rz(q)+.01,r=R.uniform(.12,.3),m=R.choice(['#7d8f4e','#6f8148','#8d9a58']),s=.22))
        E.append(rod(T(X0,mid,z+h+.03),T(X1,mid,z+h+.03),.09,'v:#5d4633'))
    elif s=='桥' and not hip:
        g='m:#5f8f78'
        for l in(L0-oe-.04,L1+oe+.04):
            A,C,D_=T(l,S0-.05,z-.05),T(l,S1+.05,z-.05),T(l,mid,z+h-.12);E+=[rod(A,C,.07,g),rod(A,D_,.07,g),rod(C,D_,.07,g)]
            for k in(-.5,0,.5):q=mid+k*(S1-S0)/2;E.append(rod(T(l,q,z-.05),T(l,q,rz(q)-.1),.04,g))
    elif s in'鹿草':
        for _ in range(int((L1-L0)*2.5)):
            l,q=R.uniform(X0,X1),R.uniform(S0-o*.6,S1+o*.6);E.append(dict(k='flowers',u=T(l,q,0)[0],v=T(l,q,0)[1],z=rz(q),r=.3,c=R.choice([['#9fbf62','#f4efe2'],['#a9c66c','#f0d060'],['#8fae5c','#e8a9a0']]),n=9))
        E.append(rod(T(X0,mid,z+h),T(X1,mid,z+h),.12,'#93b85c'))
    elif s in '旧叶麦坡海云灯榄滩南门贝':
        E.append(rod(T(X0,mid,z+h+.04),T(X1,mid,z+h+.04),.09,RF(b.rf)))
        if s=='麦' and R.random()<.6:      # 补过的瓦
            l,q=R.uniform(X0+.6,X1-.8),S0+(mid-S0)*.5
            E.append(dict(k='slope',m=RF('#dd9a72'),p=[T(l,q-.35,rz(q-.35)+.03),T(l+.9,q-.35,rz(q-.35)+.03),T(l+.9,q+.35,rz(q+.35)+.03),T(l,q+.35,rz(q+.35)+.03)] if m['roof']['ax']=='u' else [T(l+.9,q-.35,rz(q-.35)+.03),T(l,q-.35,rz(q-.35)+.03),T(l,q+.35,rz(q+.35)+.03),T(l+.9,q+.35,rz(q+.35)+.03)]))
def posts(b,n=0,g=2.7):
    "露在外面的木柱（枫、鹤、雾、湾、樱）或转角石（旧、灯）"
    m=b.M[n];r=m['r'];z=m['z1'];s=b.sy
    if m['round']:return
    if s in('枫','鹤','雾','湾','樱','岛'):
        c='v:'+(b.S['t']);w=.16
        for F,a,c0,c1 in(('S',r[1],r[0],r[2]),('N',r[3],r[0],r[2]),('W',r[0],r[1],r[3]),('E',r[2],r[1],r[3])):
            for p in(c0+w/2,c1-w/2):b.ex.append(bx([p-w/2,a-.05,p+w/2,a+.05] if F in'SN' else [a-.05,p-w/2,a+.05,p+w/2],0,z,c))
            b.ex.append(bx([c0,a-.045,c1,a+.045] if F in'SN' else [a-.045,c0,a+.045,c1],z-.22,.18,c))
        if b.S.get('wb') :
            for q in([r[0]-.03,r[3]-.01,r[2]+.03,r[3]+.03],[r[0]-.03,r[1],r[0]+.01,r[3]],[r[2]-.01,r[1],r[2]+.03,r[3]]):b.ex.append(bx(q,.32,.45,b.S['wb']))
    elif s in'旧坡榄门贝' :
        for u,e in((r[0],1),(r[2],-1)):
            for k in range(int(z/.36)):
                w=.46 if k%2 else .3;b.ex.append(bx(sorted([u-e*.04,u+e*w])[:1]+[r[1]-.04]+sorted([u-e*.04,u+e*w])[1:]+[r[1]+.02],k*.36,.33,{'旧':'#dccdae','榄':'#e8d9ae','门':'#e6d8b8','贝':'#e9e4d6'}.get(s) if s!='坡' else '#e6d2aa'))
    elif s=='南':
        c={'#2f5f86':'#3f6f96','#a8503c':'#b5604a','#c99a3a':'#d0a548','#4f7f62':'#5f8f72'}.get(b.col_,'#3f6f96')
        for q in([r[0]-.03,r[1]-.03,r[2]+.03,r[1]+.01],[r[0]-.03,r[3]-.01,r[2]+.03,r[3]+.03],[r[0]-.03,r[1],r[0]+.01,r[3]],[r[2]-.01,r[1],r[2]+.03,r[3]]):
            if q[1]<r[1]:du=b.o.get('du',0);b.ex+=[bx([q[0],q[1],r[0]+.5,q[3]],.3,.65,c),bx([r[2]-.5,q[1],q[2],q[3]],.3,.65,c)]
            else:b.ex.append(bx(q,.3,.65,c))
    elif s in'沙盐':
        for j in range(int((r[2]-r[0])/.95)):b.ex.append(rod([r[0]+.55+j*.95,r[1]+.1,z-.32],[r[0]+.55+j*.95,r[1]-.28-(j*7%4)*.05,z-.32],.06,'v:#7a5a3c'))
def chim(b,n,u,v,h=1.1):
    m=b.M[n];b.ex.append(dict(k='chimney',u=u,v=v,z=m['z1']-.3,h=m['roof']['h']+h-.2 if m['roof']['k']!='flat' else h+.7,m={'灯':'br0','雪':'s:#8f8c88','林':'s:#8f8d80','沙':b.wall}.get(b.sy,'s:'+b.S['s'])))
def I(b,n=0,t=.25):r=b.parts[b.id,n];return [r[0]+t,r[1]+t,r[2]-t,r[3]-t]
ROT={'S':(0,-1),'N':(0,1),'W':(-1,0),'E':(1,0)}
GR_=dict(榄='#c3bd86',滩='#dccfa2',鹭='#b3b98a',盐='#dccba6',贝='#b9bf8a',沙='#d8b98a',坡='#c2bd84',雪='#eef1f3',笠='#eef1f3',雾='#b9bd98',精='#86a266',林='#8fa86a',海='#a9bd7c',岛='#b5c47c',云='#a9b98c')
def look(b,rooms=(),yard=(),k=1.0,side=1,who=True,tz=None,z=None):
    M=b.M;r=[min(m['r'][0] for m in M),min(m['r'][1] for m in M),max(m['r'][2] for m in M),max(m['r'][3] for m in M)];W,D=r[2]-r[0],r[3]-r[1];H=max(m['z1']+(m['roof'].get('h') or 0) for m in M);c=(r[0]+r[2])/2;f=b.parts[b.id,b.fr_][1]
    L=max(W*.95,D*.8,H*1.35,5)*k;b.cx=dict(paint=[('#cfc4ae' if b.S.get('snow') is None else '#dfe3e6',list(q)) for q in yard],grass=GR_.get(b.sy,'#a6bd78'),flat=6)
    b.out=[dict(p=(c+side*(W*.42+L*.42),r[1]-L*1.02,(z or 2.2+H*.22)),t=(c,r[1]+D*.32,tz or H*.44),f=50,R=max(24,L*2),who=[WHO(c+side*W*.3+.8,f-1.7)] if who else [])]
    b.see=[(q[0],dict(q[2]) if len(q)>2 else dict(room=q[1],c='SE' if i%2==0 else 'SW',f=84),q[1]) for i,q in enumerate(rooms)]
def yd(b,d=2.6,w=1.2):r=b.parts[b.id,b.fr_];return [r[0]-w,r[1]-d,r[2]+w,r[1]]
def fdoor(b,u,w=1.0,h=2.15,kind=None,n=None,**o):
    n=b.fr_ if n is None else n;r=b.parts[b.id,n];y=r[1]
    bad=lambda x:any(k[1]!=n and q[0]<x+w/2+.25 and q[2]>x-w/2-.25 and q[1]<y-.3 and q[3]>y-1.0 for k,q in b.parts.items()) or not any(m['r'][0]+w/2-.02<=x<=m['r'][2]-w/2+.02 and m['r'][1]<y+.8 and m['k'] in('living','kitchen','work','shop','hall','ware','store','pass','dorm') for m in b.f['rooms'])
    if bad(u):
        c=[r[0]+.8+k*.1 for k in range(int((r[2]-r[0]-1.6)*10))];c=[x for x in c if not bad(x)]
        if c:u=min(c,key=lambda x:abs(x-u))
    b.d(u,y+.12,w,h,kind=kind,**o);b.du=u;return u
# —— 几种常用的平面 ——
def wingrect(b,n=1,t=.25):
    r0,r1=b.parts[b.id,0],b.parts[b.id,n];q={'E':r1[2]-r0[2],'W':r0[0]-r1[0],'N':r1[3]-r0[3],'S':r0[1]-r1[1]};F=max(q,key=q.get);r=[r1[0]+t,r1[1]+t,r1[2]-t,r1[3]-t]
    if q[F]<1.2:return None,F,None
    if F=='E':r[0]=max(r[0],r0[2]+.02)
    if F=='W':r[2]=min(r[2],r0[0]-.02)
    if F=='N':r[1]=max(r[1],r0[3]+.02)
    if F=='S':r[3]=min(r[3],r0[1]-.02)
    a,c=(max(r[1],r0[1]+t),min(r[3],r0[3]-t)) if F in'EW' else (max(r[0],r0[0]+t),min(r[2],r0[2]-t));w={'E':r0[2]-.12,'W':r0[0]+.12,'N':r0[3]-.12,'S':r0[1]+.12}[F]
    return [round(x,2) for x in r],F,(a,c,w)
def wing(b,name,kind,items,n=1,at=None,open_=0,**o):
    r,F,d=wingrect(b,n)
    if r is None or d[1]-d[0]<.9:return False
    b.rm(name,kind,r,items,opt=1,nofill=1,**o);c=at if at is not None else (d[0]+d[1])/2;w=min(1.0,d[1]-d[0]-.05)
    b.d(*((d[2],c) if F in'EW' else (c,d[2])),w if not open_ else min(open_,d[1]-d[0]-.1),2.15 if not open_ else 2.4,kind='open' if open_ else None);return True
def one(i,nm,use,who,ln,tr,rn,kind,items,door=(1.0,2.1,None),du=0,win=None,fl=None,ceil='beam',wing_=None,ro={},walls=None,look_=1.0,ex=(),roof=None,dcol=None,**o):
    if win:o['win']=win
    b=new(i,nm,use,who,ln,tr,**o);w0=(walls or [b.wall])[0];b.inw=o.get('inw') or ({'v':'v:#b5936a','w':'v:#b5936a','s':'#e2d8c2','m':'#e6e0d0'}.get(w0[0] if w0[1:2]==':' else '',b.S['i']) if kind in('store','ware','work') else b.S['i']);body(b,walls,roof=roof);posts(b);ea=Hq[i][3];b.floor(min(ea,3.2),fl or b.S['fl'],ceil);r=I(b);b.rm(rn,kind,r,items(b,r) if callable(items) else items,opt=1,**dict(dict(nofill=1),**ro));fdoor(b,du,door[0],door[1],door[2],**(dict(col=dcol) if dcol else {}))
    if wing_:wing(b,*wing_)
    elif len(Pq[i]['parts'])>1:wing(b,'放东西的小间','store',['木箱','架子'])
    b.ex+=[pv(*yd(b))]+list(ex(b) if callable(ex) else ex);look(b,[(0,rn)],[yd(b,4,2)],k=look_);return b
def hot(b):return b.S['hot']
def big(b):return b.S['b'][1 if b.id in(13085,) else 0]
def sml(b):return b.S['b'][1]
KIT=lambda b:['一口灶','水缸','矮柜'] if b.sy in'沙岛盐' else ['短灶台','碗柜','水缸'] if b.sy in'精笠雾湾鹿草鹭' else ['灶台和水槽','碗柜']
JP='笠雾枫鹤湾樱鹿'
def home(i,nm,who,ln,tr,own=(),beds=2,use='住家',extra=None,wg=None,live='吃饭和坐的大间',fr=(),**o):
    "一家人的平房：前面做饭吃饭，后面睡觉；很浅的房子就一间挨一间"
    b=new(i,nm,use,who,ln,tr,**o);body(b);posts(b);S=b.S;r=I(b);W,D=r[2]-r[0],r[3]-r[1];t=.15;own=list(own);ea=min(Hq[i][3],3.2);b.floor(ea,S['fl'],'beam');par=len(Pq[i]['parts']);du=0
    WR,WF,WD=wingrect(b) if par>1 else (None,None,None);WB=WR is not None and min(WR[2]-WR[0],WR[3]-WR[1])>=2.3 and WD[1]-WD[0]>.9;sit=S['sit'][:2 if W*D>44 else 1]+([S['sit'][2]] if W*D>60 else []);K=KIT(b);H=[S['hot']] if S['hot'] not in K else []
    sofa=[] if b.sy in'沙岛盐'+JP else ['木沙发' if i%2 else '扶手椅'];lk=live
    bb=['马桶','洗手台','木浴桶' if b.sy in JP else '淋浴'];bb1=['马桶','小洗手盆','小淋浴']
    if D>=6.2:
        bd=2.75 if D<7.4 else min(3.4,D*.42);fd=D-bd-t;y=r[1]+fd+t;back=[r[0],y,r[2],r[3]]
        if W<5.6:L=[('睡觉的房间','bed1',None,[big(b),'小衣柜']),('洗澡间','bath',1.75,bb1)]
        elif W<8.6:L=[('大人的房间','bed1',None,[big(b),'衣柜']),('洗澡间','bath',1.9,bb)]+([('小孩的房间','bed1',2.4,[sml(b),'小衣柜','写字桌'])] if W>7.4 else [])
        else:L=[('大人的房间','bed1',None,[big(b),'衣柜','床头桌']),('洗澡间','bath',2.1,bb)]+([('放粮和工具的小间','store',1.9,['架子·jars','麻袋'])] if W>10.6 else [])+[('小孩的房间' if beds>1 else '客人的房间','bed1',3.0 if W<12 else 3.4,[sml(b),'小衣柜','写字桌']+(['书架'] if W>12 else []))]
        if i%2:L=L[::-1]
        b.row(back,'u','S',L,two=0);fz=[r[0],r[1],r[2],r[1]+fd]
        if W>=11.4 and fd>=3.2:
            kw=min(4.6,W*.36);kw=next(k for k in [kw+s*d*.1 for d in range(30) for s in(1,-1)] if k>2.6 and all(abs(q['p'][0]-(fz[2]-k if i%3 else fz[0]+k))>.72 for q in b.f['doors']));x=fz[2]-kw if i%3 else fz[0]+kw;A=[fz[0],fz[1],x-t/2,fz[3]] if i%3 else [x+t/2,fz[1],fz[2],fz[3]];C=[x+t/2,fz[1],fz[2],fz[3]] if i%3 else [fz[0],fz[1],x-t/2,fz[3]]
            b.rm(lk,'living',A,H+S['sit']+sofa+own,opt=1);b.rm('厨房','kitchen',C,K+['备菜台'],opt=1);b.d(x,fz[1]+fd*.42,1.1);du=(A[0]+A[2])/2
        else:b.rm(lk,'living',fz,K+H+sit+own+sofa,opt=1);du=min(1.2,W*.12) if W<8 else 0
        first=lk
    else:
        # 浅长的房子：左边睡觉，中间吃饭，右边洗澡和放东西
        e=r[0];q=r[2];lw=0
        if W>=7.6:
            lw=min(3.3,W*.27) if W<14.5 else 3.4
            b.rm('大人的房间' if beds>1 else '睡觉的房间','bed1',[e,r[1],e+lw,r[3]],[big(b),'小衣柜' if D<4.6 else '衣柜','床头桌'],opt=1);b.d(e+lw+t/2,r[1]+min(1.1,D*.3));e+=lw+t
        rw=1.9 if W<10.4 else 2.3
        if W>=5.6:
            if D>=5.2:b.rm('洗澡间','bath',[q-rw,r[3]-2.3,q,r[3]],bb if rw>2 else bb1,opt=1);b.d(q-rw-t/2,r[3]-1.15);b.rm('放粮和工具的小间','store',[q-rw,r[1],q,r[3]-2.3-t],['架子·jars','麻袋'],opt=1);b.d(q-rw-t/2,r[1]+(D-2.3-t)/2);q-=rw+t
            else:b.rm('洗澡间','bath',[q-rw,r[1],q,r[3]],bb,opt=1);b.d(q-rw-t/2,r[1]+D*.5);q-=rw+t
        if q-e>7.4 and beds>1 and not WB:
            x=q-2.5;b.rm('小孩的房间','bed1',[x,r[1]+1.15+t,q,r[3]],[sml(b),'小衣柜'],opt=1);b.rm('过道','pass',[x,r[1],q,r[1]+1.15]);b.d(x-t/2,r[1]+.58,.95);b.d(x+.8,r[1]+1.15+t/2);q=x-t
        b.rm(lk,'living',[e,r[1],q,r[3]],K+H+sit+own+sofa,opt=1);du=(e+q)/2;first=lk
    if WB:
        k=(wg or (('小孩的房间' if W<8.6 or D<6.2 else '老人的房间'),'bed1',[sml(b),'小衣柜','写字桌','床头桌']))
        ok=[m for m in b.f['rooms'] if m['n']==lk][0]['r'];a,c,w=WD
        if WF in'EW':a,c=max(a,ok[1]),min(c,ok[3])
        else:a,c=max(a,ok[0]),min(c,ok[2])
        hit=[m for m in b.f['rooms'] if (WF=='E' and m['r'][2]>r[2]-.1 or WF=='W' and m['r'][0]<r[0]+.1 or WF=='N' and m['r'][3]>r[3]-.1 or WF=='S' and m['r'][1]<r[1]+.1)]
        # 门开在能走的房间：先找客厅或厨房
        best=None
        for m in hit:
            a,c=(max(WD[0],m['r'][1]),min(WD[1],m['r'][3])) if WF in'EW' else (max(WD[0],m['r'][0]),min(WD[1],m['r'][2]))
            s=(m['k'] in('living','kitchen','pass'))*10+(m['k']=='store')*4+(m['k']=='bed1')*2+min(c-a,2)
            if c-a>1.0 and (best is None or s>best[0]):best=(s,a,c)
        if best:
            s,a,c=best;b.rm(k[0],k[1],WR,k[2],opt=1,nofill=1);p=a+.6 if c-a>2.4 else (a+c)/2;b.d(*((WD[2],p) if WF in'EW' else (p,WD[2])),min(1.0,c-a-.05))
    du=fdoor(b,du,1.05,2.15);m=b.M[0];h=m['roof']['h']
    if b.sy not in'沙岛鹿盐':
        u=r[2]-.75 if i%2 else r[0]+.75;v=(r[1]+r[3])/2+(.7 if m['roof']['ax']=='u' else 0);chim(b,0,u if m['roof']['ax']=='u' else u,v,.9)
    b.ex+=[pv(du-1.3,b.parts[i,0][1]-2.6,du+1.3,b.parts[i,0][1])]+porchlet(b,du)+[fu(n,u,v,F) for n,u,v,F in fr]+front(b,du);look(b,[(0,first)],[[du-1.6,b.parts[i,0][1]-5,du+1.6,b.parts[i,0][1]]]);return b
def porchlet(b,u,w=1.9):
    "门口的小顶，每个地方不一样"
    y=b.parts[b.id,b.fr_][1];s=b.sy;z=2.55;m={'桥':'m:'+b.rf,'樱':'m:'+b.rf,'滩':'m:'+b.rf,'贝':'m:'+b.rf,'鹭':'c:#b09a72','草':'#8a9a5c','岛':'c:#b69a72','湾':'c:#dab466','笠':'c:#957d6a','鹿':'#93b85c'}.get(s,RF(b.rf));pw='v:'+b.S['t'] if b.S['t'][0]=='#' else b.S['t'];E=[]
    if s in'沙盐':return [fu('坛子',u+1.1,y-.4),*[rod([u+k*w/2,y-1.5,0],[u+k*w/2,y-1.5,2.35],.05,'v:#8a6a4b') for k in(-1,1)],rod([u-w/2-.2,y-1.5,2.35],[u+w/2+.2,y-1.5,2.35],.045,'v:#8a6a4b'),*[bx([u-w/2-.2,y-1.7+j*.24,u+w/2+.2,y-1.56+j*.24],2.4+j*.03,.03,'c:#c9a86a') for j in range(8)]]
    if s in'枫鹤雾笠樱鹿湾':        # 门帘
        for k in range(4):E.append(bx([u-.52+k*.27,y-.1,u-.52+k*.27+.24,y-.075],1.55+(k==3)*.18,.62-(k==3)*.18,b.col_ if s in'枫鹤樱' and 0 else {'枫':'#8a4a5a','鹤':'#4a5a86','雾':'#b8443c','笠':'#3f6f98','樱':'#d98fa6','鹿':'#6f8fa3','湾':'#3f7fae'}[s]))
        E.append(rod([u-.66,y-.09,2.18],[u+.66,y-.09,2.18],.022,pw))
    d=1.1;E+=[dict(k='slope',m=m,p=[(u-w/2,y-d,z),(u+w/2,y-d,z),(u+w/2,y+.02,z+.5),(u-w/2,y+.02,z+.5)]),dict(k='slope',m=b.S['e'],p=[(u+w/2,y-d,z-.05),(u-w/2,y-d,z-.05),(u-w/2,y+.02,z+.45),(u+w/2,y+.02,z+.45)])]
    if s in'林精叶麦坡雪云桥海榄滩鹭南门草贝':E+=[rod([u+k*(w/2-.1),y-.02,1.75],[u+k*(w/2-.1),y-d+.12,z+.02],.045,pw) for k in(-1,1)]
    else:E+=[rod([u+k*(w/2-.1),y-d+.1,0],[u+k*(w/2-.1),y-d+.1,z],.05,pw) for k in(-1,1)]
    if b.S.get('snow'):E.append(dict(k='slope',m='#f4f6f8',p=[(u-w/2,y-d,z+.12),(u+w/2,y-d,z+.12),(u+w/2,y+.02,z+.62),(u-w/2,y+.02,z+.62)]))
    return E
def front(b,du):
    "门前自己种的、坐的：一家两三样，靠墙，不挡路"
    y=b.parts[b.id,b.fr_][1];r=b.parts[b.id,b.fr_];i=b.id;sd=-1 if i%2 else 1;C={'沙':['#7f9a6a','#d98a5a'],'盐':['#8fa27a','#d97a8a'],'岛':['#5f9a5a','#e8702c','#f0c040'],'雪':['#c9d2c4','#a8493c']}.get(b.sy,[['#e8a9a0','#f4efe2'],['#8f7fc0','#f0d060'],['#d9603f','#f0c050'],['#f4efe2','#9fc0d8']][i%4]);E=[]
    for u in(du+sd*2.6,du+sd*3.6):
        if r[0]+.4<u<r[2]-.4:E.append(dict(k='flowers',u=u,v=y-.4,r=.42,c=C,n=16))
    u=du-sd*(3.4 if i%3 else 3.0)
    if r[0]+1<u<r[2]-1:E.append(dict(k='bench',u=u,v=y-.42) if i%3 else (dict(k='flowers',u=u,v=y-.45,r=.5,c=C,n=20)))
    return E
def shelter(i,nm,use,who,ln,tr,items=(),yard_=(),rn=None,g=None,wall=0,kind='pass',flr='slab',**o):
    "有顶、没有墙的棚。柱和顶照地方变"
    b=new(i,nm,use,who,ln,tr,**o);s=b.sy;S=b.S;ea,to=Hq[i][3:5];r=b.parts[i,0];W,D=r[2]-r[0],r[3]-r[1];q=Pq[i]['parts'][0]['roof'];ax='u' if W>=D else 'v'
    if q in('gable','hip','thatch'):rf=roofm(b,Pq[i]['parts'][0],W,D,to-ea);rf=(*rf[:4],min(rf[4],.4))
    elif s in'樱':rf=('vault',.6,'m:'+b.rf,ax)
    elif s in'桥灯海沙旧滩贝盐榄南门':rf=('slab',.16,{'桥':'m:'+b.rf,'灯':'m:'+b.rf,'海':'#f3ead6','沙':'c:#c9a86a','盐':'c:#c9a86a','滩':'m:'+b.rf,'贝':'m:'+b.rf}.get(s,RF(b.rf)),ax,.25)
    else:rf=('gable',min(.6,max(.45,to-ea)),roofm(b,dict(roof='gable'),W,D,.6)[2],ax,.3)
    m=b.mass((i,0),ea,[b.wall],rf,band=0,plinth=0);m['open']=1;b.shel=1;b.M=[m]
    if rf[0]=='gable' or rf[0]=='hip':dress(b,m,0)
    pm={'桥':'m:#5f8f78','灯':'m:#3f6f7c','樱':'v:#d8ae82','海':'#efe9dc','沙':'v:#8a6a4b'}.get(s,'v:'+S['t']);g=g or 4.4;L=W if ax=='u' else D;n=max(1,round((L-.4)/g));f=b.floor(ea,flr,'none');f['nb']=[0];b.rm(rn or nm,kind,[r[0]+.02,r[1]+.02,r[2]-.02,r[3]-.02],list(items),opt=1,nofill=1,nowin=1,lamp=0)
    f['enter']=[((r[0]+r[2])/2,r[1]+.45)]+([((r[0]+r[2])/2+k,r[1]+.45) for k in(-1,1)] )
    rr=.13 if s in'林精云' else .09;S0,S1=(r[1]+.2,r[3]-.2) if ax=='u' else (r[0]+.2,r[2]-.2);single=min(W,D)<=3.6 and s in'桥灯樱叶海鹤枫' and L>12
    for k in range(n+1):
        l=(r[0] if ax=='u' else r[1])+.25+(L-.5)*k/n;T=(lambda q,z:[l,q,z]) if ax=='u' else (lambda q,z:[q,l,z])
        for q_ in([(S0+S1)/2+.55] if single else [S0,S1]):
            u,v,_=T(q_,0);b.col(u,v,rr,ea,pm,0);b.ex.append(cyl(u,v,-.4,rr*1.7,.62,'s:'+S['s']));b.ex.append(cyl(u,v,0,rr,ea,pm))
            for e in((-1,1) if single else ((1,) if q_==S0 else (-1,))):b.ex.append(rod(T(q_,ea-.85),T(q_+e*.8,ea-.05),rr*.6,pm))
        if not single or 1:b.ex.append(rod(T(S0-.1,ea-.06),T(S1+.1,ea-.06),rr*.8,pm))
    for q_ in(S0,S1):b.ex.append(rod(*[([l,q_,ea-.04] if ax=='u' else [q_,l,ea-.04]) for l in((r[0],r[2]) if ax=='u' else (r[1],r[3]))],rr*.8,pm))
    if wall:       # 背风的一面：半截墙
        h=1.15 if wall==1 else 2.4;q_=[r[0]+.1,r[3]-.16,r[2]-.1,r[3]-.02];b.ex+=[bx(q_,0,h,b.wall if s not in'沙' else S['w'][0])]
    b.ex+=[bx([r[0]-.1,r[1]-.1,r[2]+.1,r[3]+.1],-.9,.88,'s:'+S['s'])]+list(yard_(b) if callable(yard_) else yard_);look(b,[],[[r[0]-1,r[1]-3,r[2]+1,r[1]]],k=.8 if L<20 else .55,z=2.3);return b
IDS=[i for i in Pq if Pq[i].get('place')!='南角'];DONE=set()
def G(use=None,name=None,kind=None,start=False):
    o=[i for i in IDS if i not in DONE and (use is None or (Pq[i].get('use') or '')==use or start and (Pq[i].get('use') or '').startswith(use)) and (name is None or (Pq[i].get('name') or '')==name) and (kind is None or Pq[i]['kind']==kind)]
    assert o,(use,name,kind);DONE.update(o);return o
ea=lambda i:Hq[i][3]
rnd=lambda i,L:L[(i*5+i//7)%len(L)]
# ———— 农家：地图上每家已经有一句话，照那句话摆东西 ————
Q_={'从不吵架':(['办事的写字桌'],'两兄弟和他们的太太',['记账的本子一人写左页，一人写右页','门口有两双一样的靴子，绳子的颜色不同']),
'钥匙早就丢了':(['挂衣钩和鞋'],'一对老夫妻，和来来去去的邻居',['门上的锁孔里长了一小撮青苔','桌上总多放一副碗筷']),
'时间都是这样对的':(['望远镜'],'爸爸、妈妈和一个会背时刻表的儿子',['后窗的窗台磨出了一块手肘的印子','厨房的钟停在三点十分，没有人急着修']),
'信都贴在谷仓里':(['文具格柜'],'爸爸、妈妈，女儿放假才回来',['女儿的床每个星期都换干净的被单','门边的篮子里放着下一封要寄的信']),
'借来就没还':(['大灶台'],'一家五口，星期天变成二十口',['大锅的锅底刻着邻居的名字','靠墙叠着十几张不一样的椅子']),
'一扇旧船门':(['救生圈和船钟架'],'从前跑船的爷爷和两个孙子',['井盖上的门把还能转','爷爷下雨天会说“浪来了”']),
'一块一块捡出来的':(['五斗柜'],'夫妻俩和三个孩子',['窗台上放着犁地时翻出来的漂亮石头','门槛是最大的一块，五个人才搬动']),
'后来舍不得换':(['抄书的矮桌和书匣'],'写错字的爸爸，和每天路过都要笑一次的女儿',['错字的门牌擦得最亮','桌上压着当年写坏的另外三块']),
'也给羊量':(['五斗柜'],'一家四口和一只以为自己是人的羊',['墙上有两排横线，低的那排是羊的','门边有一只小小的铃，羊会自己碰']),
'不准关窗':(['花架'],'养燕子的奶奶和儿子一家',['开着的那扇窗下垫了一张旧报纸','屋檐下的旧窝补过很多次']),
'先跟它说一声':(['工具墙'],'夫妻俩和一辆叫小灰的拖车',['挂钥匙的钉子下面画了一张笑脸','拖车的旧坐垫洗干净了，铺在门口的凳子上']),
'走夜路的人':(['守夜灯架'],'一位婆婆和她的外孙',['灯下面放着一小壶水和一只杯子','灯油的钱是走夜路的人悄悄留下的']),
'只改过两次':(['旧东西架'],'种了三十年地的夫妻',['门板上的旧数字刮掉了，还看得见','计算用的豆子装在一只糖罐里']),
'每一年的雨':(['水缸'],'老奶奶、儿子、媳妇和孙女',['墙边排着一列小瓶，每年一瓶雨水','孙女把奶奶说的雨画成了图']),
'三把旧镰刀':(['工具墙'],'祖孙三代，一人一把',['最小的那把早就不利了，还是每年磨一次','晒谷的日子全家在门口吃饭']),
'搬来那天种的':(['摇椅'],'一家三口',['从窗口看出去，树刚好在正中间','树干上绑着三段不同颜色的布，记它长了多高']),
'只会带路':(['狗窝和毛巾'],'夫妻俩和一只不叫的狗',['狗的毛巾挂得比人的低','迷路的人留下的谢卡塞满一个抽屉']),
'做工的人':(['上下铺'],'一家四口，冬天多一两个做工的人',['借出去的房间，枕头底下放着一双新袜子','走的人会在门后写一个日期']),
'还是歪的':(['小铁炉'],'爸爸、妈妈和两个爱爬屋顶的孩子',['每次修烟囱换下来的砖，铺成了门口的小路','烟总是往左边走，全家都坐右边']),
'猫比人多':(['猫窝','猫窝'],'两个人和七只猫',['每张椅子上都有一只猫，客人坐箱子','晒谷的时候猫负责看麻雀，看得很认真']),
'最小的孩子选':(['箱子堆'],'爸爸、妈妈和四个孩子',['刷剩的油漆一罐一罐排着，看得出每年选了什么','今年的颜色还沾在小孩的鞋上'])}
CROP=dict(果树=(['篮子'],'果树'),菜=(['坛子'],'菜'),麦子=(['麻袋'],'麦子'))
for i in [i for i in IDS if '的人家，' in (Pq[i].get('use') or '')]:
    u=Pq[i]['use'];crop,q=u.split('的人家，',1);crop=crop.replace('种','');k=next((k for k in Q_ if k in q),None);assert k,u;it,who,tr=Q_[k];DONE.add(i);it=it if i!=13792 else ['长椅']
    it=[{'办事的写字桌':'写字桌'}.get(x,x) for x in it];s=REG[i];out={'果树':[('木箱',-1.6)],'菜':[('水桶和浇壶',-1.9)],'麦子':[('麻袋',-1.7)]}[crop]
    if k=='猫比人多' or s in'沙盐岛' :pass
    b=home(i,f'种{crop}的人家',who,q+'。',tr,own=it+CROP[crop][0],beds=3 if '四' in who or '三' in who else 2);y=b.parts[i,0][1];hw=b.fr.W/2
    b.ex+=[fu(n,b.du+u0*(1 if i%2 else -1),y-.55) for n,u0 in out if abs(b.du+u0*(1 if i%2 else -1))<hw]
# ———— 有手艺的人家 ————
CR=[('做奶酪的人家',None,'一家四口','天没亮就挤奶，中午以前奶酪已经压好。',['奶酪的模子当成花盆用','小女儿能闭着眼睛分出六种奶酪'],['蜂蜜和奶酪架','搅奶油'],dict()),
('养蜂人的家',None,'养蜂的夫妻，说话很轻','蜜蜂不喜欢吵，所以这家人吵架用写的。',['写着吵架内容的小黑板，最后一行永远是“吃饭了”','门边挂着两顶有网的帽子'],['蜂蜜和奶酪架','摇蜜的木桶'],dict(beds=1)),
('养马的人',None,'驯马的女儿和退休的骑手爸爸','马不听话的时候，她先听马的话。',['马鞍挂得比画还正','门口的苹果是给马的，客人别拿'],['箱子堆','工具墙'],dict()),
('养鹅的人',None,'一位怕鹅的养鹅人','养了二十年，还是怕领头的那一只。',['后门边放着一把伞，是用来挡鹅的','鹅毛枕头又厚又轻'],['缝纫台','篮子'],dict(beds=1)),
('养骆驼的人',None,'三代赶骆驼的人','骆驼记得路，人只要记得骆驼的名字。',['墙上一排钩子，每只骆驼的铃各挂各的','坐垫是旧鞍毯剪的'],['骆驼鞍架','地毯桌椅'],dict()),
('凿石头的人',None,'石匠和学徒','家里的墙是自己凿的，所以一直在改。',['每一块石头背面都有一个小记号','饭桌是一整块凿坏的墓碑……其实是磨盘，他喜欢吓学徒'],['砖堆','工作台·iron'],dict()),
('做风铃的人',None,'做风铃的姐姐','哪一天的风好听，她就把那天的风铃留给自己。',['窗边挂着的那只没有声音，是等人来配的','玻璃碎片装在罐里，下次再熔'],['工作台·glass','玻璃灯架'],dict(beds=1)),
('割芦苇的人家',None,'一家五口','涨水的日子，从前门划船去后门。',['柱子上刻着每一年的水位','晒干的芦苇捆靠墙放，当成椅背'],['篮子堆','编到一半的大竹篮','小船和桨'],dict()),
('打铁的人',None,'铁匠和他的妈妈','铺子很热，所以家里什么都是凉的。',['勺子都是他打的，每一只弯的方向不同','窗边有一只铁做的小鸟，会转'],['工具墙','旧东西架'],dict()),
('捡漂流木的人',None,'捡木头的叔叔','海还给他什么，他就用什么盖屋子。',['没有两扇窗是一样大的','床是一扇旧船门'],['木料架','船模和海图桌'],dict(beds=1)),
('晒鱼干的人家',None,'夫妻俩和一个来帮忙的外甥','一年里有两个月，全家闻起来都像晚饭。',['晾衣服的绳子和晾鱼的绳子分得很清楚','屋檐下的猫比邻居家的胖'],['晾鱼的木架','三只大酱缸'],dict(beds=1)),
('木匠',None,'木匠和两个孩子','孩子的床每年都要加长一次。',['床脚接过三次，木头的颜色一段一段','每个抽屉都拉得很顺'],['半成的椅子','木料架'],dict()),
('守林人',None,'守林的伯伯','他说树林里最吵的是他的收音机。',['挂在门边的哨子有三种，声音不同','桌上摆着今天捡到的一片叶子'],['收音机和天线桌','柴堆'],dict(beds=1)),
('烧炭人',None,'烧炭的夫妻','窑一点上火，两个人就轮流睡。',['毛巾本来都是白的','墙上的木片记着每一窑烧了几天'],['柴堆','短床'],dict(beds=1)),
('熬果酱的人',None,'两姐妹','楼下熬果酱，楼上睡得很甜。',['楼梯扶手有点黏','二楼地板有一条缝，专门闻火候'],['架子·jars','货架·jars'],dict()),
('熬枫糖的人',None,'一家四口','只忙一个月，忙的那个月不睡觉。',['勺子上永远有一点糖','小孩的雪人是用枫糖画眼睛的'],['架子·jars','酱缸排'],dict()),
('牧羊人的石屋',None,'牧羊人和一只很老的狗','羊在外面睡，狗在里面睡。',['火边最好的位置是狗的','门口的石头被坐得很光滑'],['狗窝和毛巾','羊毛'],dict(beds=1)),
('画画的人',None,'画画的人和她的模特儿，一只鹅','朝北的窗最大，因为那边的光不会跑。',['地板上的颜料已经比画还好看','画坏的都拿去糊墙'],['画板','画架和颜料柜','画板'],dict(beds=1)),
('看星星的老人',None,'退休的星象老师','他白天睡觉，晚上教路过的人认一颗星。',['每个星期只教一颗，教过的写在门后','望远镜旁边放着两只杯子'],['望远镜','书墙'],dict(beds=1)),
('种草药的人',None,'种草药的婆婆','哪里不舒服，她先叫你去拔草。',['门口的草药闻一闻就知道是哪一种','小抽屉上画着叶子，没有写字'],['草药的小抽屉柜','架子·herb'],dict(beds=1)),
('织布的人',None,'织布的母女','织机在朝南的那间，因为冬天也晒得到太阳。',['窗帘是织错的那一匹，大家都说好看','线头装满一只大罐，用来塞枕头'],['大裁布台','布卷架','缝纫台'],dict()),
('补渔网的人',None,'补网的老夫妻','洞补好了，鱼还是会从旁边游过去。',['墙上的梭子从大到小排着','他们的窗帘也是渔网'],['挂着补的渔网','绞绳的木轮'],dict(beds=1)),
('陶匠',None,'陶匠和她的弟弟','家里的碗都是烧歪的，好的拿去卖了。',['没有一只碗放得平','门口的水缸裂了，用来种花'],['拉坯的台子','窑里的陶坯架'],dict()),
('养山羊的人',None,'一家三口','羊爬得比人高，所以屋顶上也要扫。',['屋顶角落有一撮羊毛','孩子的书包格里有一只睡着的小羊'],['搅奶油','羊毛'],dict()),
('养雪橇狗的人',None,'赶雪橇的一家四口','十二只狗，每只有自己的名字和自己的碗。',['门边挂着十二条小皮带','睡前要跟每只狗说晚安，要说很久'],['雪橇','挂衣钩和鞋','狗窝和毛巾'],dict()),
('磨坊主的家',None,'磨面的一家','楼板上总有一层很细的白。',['黑猫在这个家是灰的','面包刀挂在最顺手的位置'],['麦袋堆','揉面台'],dict()),
('找水的人',None,'看井的爷爷','他把耳朵贴在地上，说下面有一条河。',['桌上那块平石头，是用来听水的','门口的水罐谁都可以喝'],['水缸','水缸','坛子'],dict(beds=1))]
OK_={'搅奶油':'冰桶','羊毛':'麻袋'}
def fixit(L):return [x for x in ({'搅奶油':'坛子','羊毛':'毛线篮'}.get(x,x) for x in L) if x in KS]
HOME2={}
for nm,_,who,ln,tr,own,o in CR:
    i=G(name=nm)[0]
    if nm=='凿石头的人':tr=[tr[0],'饭桌是一块凿坏的磨盘，坐的人都要绕着圆边']
    HOME2[nm]=(i,who,ln,tr,fixit(own),o)
def up2(b,L,dn=1):
    f=b.floor(3.0,b.S['fl'],'beam');return f
for nm,(i,who,ln,tr,own,o) in HOME2.items():
    if Hq[i][2]>=2 or Pq[i]['parts'][0]['roof'] in('cone','dome'):continue
    home(i,nm,who,ln,tr,own=own,**o)
# 两层的几家：楼下做活和吃饭，楼上睡
def two(i,nm,who,ln,tr,down,back,ups,use='住家',**o):
    fl_=o.pop('flip',0);b=new(i,nm,use,who,ln,tr,**o);body(b);posts(b);r=I(b);W,D=r[2]-r[0],r[3]-r[1];S=b.S;t=.15;sw=2.35
    left=(i+fl_)%2;sr=[r[0],r[3]-3.3,r[0]+sw,r[3]] if left else [r[2]-sw,r[3]-3.3,r[2],r[3]]
    b.floor(3.2,S['fl'],'beam')
    if D<5.4:      # 很浅：楼梯靠一头
        sr=[r[0],r[1]+1.0,r[0]+sw,r[3]] if left else [r[2]-sw,r[1]+1.0,r[2],r[3]];m=[r[0]+sw+t,r[1],r[2],r[3]] if left else [r[0],r[1],r[2]-sw-t,r[3]]
        for k in(0,1):
            if k:b.floor(3.0,S['fl'],'beam')
            b.st(sr,'E' if left else 'W',up=1-k,dn=k,room='楼梯',kind='U') if 0 else b.st(sr,'S',up=1-k,dn=k);b.rm('楼梯口','pass',[sr[0],r[1],sr[2],r[1]+1.0-t]);b.d((sr[2]+t/2) if left else sr[0]-t/2,r[1]+.45,.85)
            L=down if not k else ups;q=m
            if k:b.row(q,'u','S',L,two=0) if 0 else None
            if k:
                x=q[0];ws=[a[2] for a in L];fw=(q[2]-q[0]-t*(len(L)-1)-sum(w or 0 for w in ws))/max(1,sum(1 for w in ws if not w));pw=1.05;b.rm('过道','pass',[q[0],r[1],q[2],r[1]+pw])
                b.row([q[0],r[1]+pw+t,q[2],q[3]],'u','S',L,two=0)
            else:
                bw=1.8;xx=[m[2]-bw,m[2]] if left else [m[0],m[0]+bw];b.rm(back[0],back[1],[xx[0],m[1],xx[1],m[3]],back[2],opt=1);b.d(xx[0]-t/2 if left else xx[1]+t/2,(m[1]+m[3])/2)
                g=[m[0],m[1],xx[0]-t,m[3]] if left else [xx[1]+t,m[1],m[2],m[3]];b.rm(down[0],down[1],g,down[2],opt=1);du=(g[0]+g[2])/2
    else:
        fd=D-3.3-t;b.rm(down[0],down[1],[r[0],r[1],r[2],r[1]+fd],down[2],opt=1);bk=[r[0]+sw+t,r[3]-3.3,r[2],r[3]] if left else [r[0],r[3]-3.3,r[2]-sw-t,r[3]]
        b.st(sr,'S',up=1);b.row(bk,'u','S',[(back[0],back[1],None,back[2]),('厕所','wc',1.35,['马桶','小洗手盆'])][::-1 if fl_ else 1],two=0)
        b.floor(3.0,S['fl'],'beam');b.st(sr,'S',dn=1,up=0)
        if D-3.3-t>2.6:b.rm('楼梯口','pass',[r[0],r[3]-3.3-t-1.1,r[2],r[3]-3.3-t]);b.row([r[0],r[1],r[2],r[3]-3.3-2*t-1.1],'u','N',ups[:2],two=0) if len(ups)>1 else b.row([r[0],r[1],r[2],r[3]-3.3-2*t-1.1],'u','N',ups[:1],two=0);b.row(bk,'u','S',ups[2:] or [('放被子的小间','store',None,['架子','衣箱柜'] if '衣箱柜' in KS else ['架子'])],two=0)
        du=0
    b.f=b.fl[0]
    if len(Pq[i]['parts'])>1:
        wing(b,'放东西的小间','store',['木箱','架子','柴堆'])
    du=fdoor(b,du,1.05,2.15);chim(b,0,r[0]+.8 if not left else r[2]-.8,(r[1]+r[3])/2+.6,.8);b.ex+=porchlet(b,du)+[pv(*yd(b,3,0))];look(b,[(0,down[0]),(1,ups[0][0])],[yd(b,5,1)]);return b
bath=lambda b=None:('洗澡间','bath',2.0,['马桶','洗手台','淋浴'])
def H2(nm):return HOME2[nm]
i,who,ln,tr,own,o=H2('养山羊的人');two(i,nm:='养山羊的人',who,ln,tr,('吃饭和做奶酪的大间','living',['瓷砖炉','饭桌','坛子','三只大酱缸','毛线篮','灶台和水槽','碗柜']),('放奶酪的凉间','store',['蜂蜜和奶酪架','木箱']),[('大人的房间','bed1',None,['双人床','衣柜','床头桌']),bath(),('孩子的房间','bed1',None,['单人床','写字桌','书包格'])])
i,who,ln,tr,own,o=H2('养雪橇狗的人');two(i,'养雪橇狗的人',who,ln,tr,('吃饭和烤火的大间','living',['瓷砖炉','长饭桌和长凳','雪橇','狗窝和毛巾','灶台和水槽','碗柜','挂衣钩和鞋']),('放狗粮和皮带的房间','store',['挂衣钩和鞋','麻袋','架子·rope']),[('大人的房间','bed1',None,['双人床','衣柜','床头桌']),bath(),('两个孩子的房间','bed1',None,['单人床','单人床','写字桌'])])
i,who,ln,tr,own,o=H2('熬果酱的人');two(i,'熬果酱的人',who,ln,tr,('熬果酱的厨房','kitchen',['大灶台','大工作台','货架·jars','架子·jars','灶台和水槽']),('放果子的小间','store',['菜箱斜架','木箱']),[('姐姐的房间','bed1',None,['单人床','衣柜']),bath(),('妹妹的房间','bed1',None,['单人床','衣柜'])],use='住家和果酱作坊')
i,who,ln,tr,own,o=H2('画画的人');b=two(i,'画画的人',who,ln,tr,('吃饭的地方','living',['短灶台','碗柜','圆饭桌','画架和颜料柜','木沙发']),('放画的小间','store',['画板','箱子堆']),[('朝北的画室','work',None,['画板','画架和颜料柜','梯凳','画板']),bath(),('睡觉的房间','bed1',None,['双人床','衣柜','床头桌'])],use='住家和画室')
i,who,ln,tr,own,o=H2('守林人');b=two(i,'守林人',who,ln,tr,('烤火和吃饭的地方','living',['短灶台','小铁炉','小饭桌','挂衣钩和鞋']),('放柴的小间','store',['柴堆']),[('睡觉的阁楼','bed1',None,['单人床','收音机和天线桌','衣柜'])])
# 圆屋：石匠式的圆墙，中间留给人走
def roundh(i,nm,use,who,ln,tr,rn,items,**o):
    b=new(i,nm,use,who,ln,tr,**o);m=body(b)[0];r=m['r'];R_=(r[2]-r[0])/2;cu,cv=(r[0]+r[2])/2,(r[1]+r[3])/2;f=b.floor(min(3.2,ea(i)),b.S['fl'],'beam');I_=R_-.35;b.rm(rn,'living',[cu-I_,cv-I_,cu+I_,cv+I_],items,round=24,nofill=1,nowin=1,opt=1);b.d(cu,cv-R_+.2,.95,2.0,kind='arch')
    for F,at in(('W',cu-R_),('E',cu+R_)):b.w(F,cv,1.05,.6,.95,'arch',at=at)
    if len(Pq[i]['parts'])>1:
        q=b.parts[i,1];b.rm('放水罐的小间','store',[q[0]+.25,q[1]+.25,q[2]-.25,q[3]-.25] if q[1]<r[1]+2 or 1 else q,['水缸'],opt=1,nofill=1);WR_,F_,D_=wingrect(b);b.f['rooms'][-1]['r']=WR_;b.d(*(((q[0]+q[2])/2,q[1]+.12) if F_!='S' else (q[0]+.12,(q[1]+q[3])/2)),.9,2.05)
    b.ex.append(pv(cu-1.3,cv-R_-2.6,cu+1.3,cv-R_+.3));b.du=cu;look(b,[(0,rn,dict(p=(cu+.3,cv-I_+.35,2.0),t=(cu-.2,cv+I_*.7,.7),f=92,who=[(cu-.5,cv+.3,.3)]))],[[cu-1.5,cv-R_-4,cu+1.5,cv-R_]]);return b
i,who,ln,tr,own,o=H2('做风铃的人');roundh(i,'做风铃的人','住家和风铃作坊',who,ln,tr,'做活、吃饭和睡觉的圆屋',['工作台·glass','单人床','一口灶','玻璃灯架','圆凳'])
i,who,ln,tr,own,o=H2('找水的人');roundh(i,'找水的人','住家',who,ln,tr,'听水的圆屋',['单人矮床','一口灶','水缸','小圆桌','坛子'])
# ———— 岛上的草顶屋：一半的墙是编的窗板，风从屋里穿过去 ————
HUT=[('打鱼的一家','夫妻和两个女儿','退潮就出门，涨潮就睡觉。',['吊床边上的绳结是大女儿打的','鱼篓反过来就是小凳'],['挂着补的渔网']),('剥椰子的人家','祖孙两个','一天剥两百个，最后一个留给自己。',['门边的椰壳堆成一座小山','孙子会用椰壳敲出一首歌'],['篮子堆']),
('做木船的人','船匠和学徒','船做好那天，屋里会空出一大块。',['墙上画着一条船的样子，比例都是手掌','木屑扫成一堆，猫睡在上面'],['倒扣着刷漆的小船']),('晒海盐的婆婆','一个人和三只鸡','她说盐要听太阳的话，也要听鸡的话。',['小碟子一排，每碟是不同一天的盐','鸡有自己的小门'],['熬盐的平锅灶']),
('编席子的姐妹','三姐妹','一张席子三个人编，花样在中间碰头。',['脚下这张席子的花样，左右差了一格','窗板坏了也是自己编'],['编到一半的大竹篮']),('采珍珠贝的人','夫妻俩','下水以前先听一下海的声音。',['窗台上一排没有珍珠的贝壳，他觉得更好看','门口有一桶清水，进屋先洗脚'],['贝壳柜']),
('种芋头的人家','一家五口','雨来了不用收衣服，反正明天又干。',['锅大得要两个人抬','孩子的脚印一直通到床边'],['麻袋']),('修浪板的哥哥','两个朋友','浪好的日子，门上挂着一只拖鞋。',['断掉的浪板做成了长椅','墙上写着借板子的人的名字，用画的'],['浪板架']),
('晒鱼干的一家','外婆、妈妈和儿子','海鸟每天下午四点来检查一次。',['竹架上有一条鱼是专门留给鸟的','屋檐下挂着一串小铃'],['晾鱼的木架'])]
for n,i in enumerate(sorted(G(kind='hut',use='')) ):
    nm,who,ln,tr,own=HUT[(n*4+n//9)%9];home(i,nm,who,ln,tr,own=own,beds=1+(n%3>0),live='吹得到风的大间')
WAT=[('看湖水的老师','退休的老师','湖面平的日子，她改作业，虽然已经没有学生了。',['窗下放着一根钓竿，从来没有钩'],['书架','望远镜']),('捞菱角的一家','夫妻俩和小儿子','门前的水就是菜园。',['小船停在台阶旁边，跟单车一样'],['篮子堆']),('做木桨的人','做桨的爷爷','一根桨要试三次水，第三次才算好。',['屋梁上架着十几根还没有主人的桨'],['桨架']),
('来写信的人','一个写信的人','这里没有别的声音，写错字也听得见。',['桌子正对着水，抬头就忘了要写什么'],['写字桌']),('养水鸟的姐姐','一个人，和自己来的鸟','她没有养，是鸟觉得这里是它们的。',['窗台边缘被鸟踩得发白'],['鸟笼架']),('租给客人的水屋','轮流来的客人，和打扫的阿姨','钥匙挂在水上的一根木桩上。',['客人留下的本子，每一页都画了同一片湖'],['拼图桌']),
('晒荷叶的夫妻','一对夫妻','夏天采，秋天晒，冬天泡来喝。',['满屋子都是青青的味道'],['竹匾架']),('会吹笛子的人','吹笛子的弟弟和听笛子的哥哥','隔着水听，才刚刚好。',['笛子放在窗边，风大的时候自己会响一声'],['唱机柜']),('记湖水高低的人','记水位的伯伯','他每天早上看一次木桩，写一个数字。',['本子已经写到第四十一本'],['自己画潮水线的圆筒'])]
def stilts(b,h=1.6):
    for m in b.M[:]:
        r=m['r'];nx,ny=max(2,round((r[2]-r[0])/2.6)+1),max(2,round((r[3]-r[1])/2.6)+1);b.ex+=[cyl(r[0]+.2+(r[2]-r[0]-.4)*a/(nx-1),r[1]+.2+(r[3]-r[1]-.4)*c/(ny-1),-3.2,.13,3.1,'v:#6f5a45') for a in range(nx) for c in range(ny)]
    b.ex=[e for e in b.ex if not(e['k']=='box' and e['z']==-1.4)]+[bx([m['r'][0]-.15,m['r'][1]-.15,m['r'][2]+.15,m['r'][3]+.15],-.26,.24,'w:#8a6f52') for m in b.M]
for n,i in enumerate(sorted(G('水上的木屋'))):
    nm,who,ln,tr,own=WAT[n];b=home(i,nm,who,ln,tr,own=own,beds=1,live='看得见水的大间');b.wood=1;b.M[0]['walls']=[['v:#9a7b58','v:#8c8068','v:#a98a62'][n%3]];[m.update(walls=b.M[0]['walls']) for m in b.M];stilts(b);y=b.parts[i,0][1]
    b.ex+=[bx([-b.fr.W/2,y-1.9,b.fr.W/2,y],-.2,.18,'w:#a98a62'),*[rod([u,y-1.8,-3],[u,y-1.8,.95],.06,'v:#6f5a45') for u in(-b.fr.W/2+.1,-1.1,1.1,b.fr.W/2-.1)],*[rod([a,y-1.8,.9],[c,y-1.8,.9],.04,'v:#a98a62') for a,c in((-b.fr.W/2+.1,-1.1),(1.1,b.fr.W/2-.1))]];b.ex=[e for e in b.ex if e['k']!='pave']
for n,i in enumerate(G(kind='adobe',use='')):
    q=[('卖水罐的人家','夫妻俩和一个奶奶','罐子要敲一敲才知道好不好，奶奶听得最准。',['门口的破罐子种了仙人掌'],['坛子','坛子','三只大酱缸']),('织毯子的一家','两兄弟和他们的家人','毯子的花样是走过的路，转弯的地方织成红色。',['每条毯子都故意织错一处，好让人记得是手织的','二楼的窗总开着，晾毯子'],['木织机','线筐']),('种椰枣的人家','一家四口','树在外面晒太阳，人在里面睡午觉。',['枣核串成的门帘，走过会响'],['篮子堆','麻袋'])][n]
    if Hq[i][2]<2:home(i,*q[:4],own=q[4])
    else:two(i,q[0],q[1],q[2],q[3],('织毯子和吃饭的大间','living',['木织机','线筐','矮桌和坐垫','一口灶','水缸','坛子']),('放毛线的小间','store',['架子·thread','麻袋']),[('哥哥一家的房间','bed1',None,['矮床','小衣柜']),bath(),('弟弟一家的房间','bed1',None,['矮床','小衣柜'])],use='住家和织毯子的地方')
# ———— 农场的棚和小屋：做的事一样，东西和摆法照地方 ————
# 每个地方工具棚里多的一件、一句痕迹
TCH=dict(林=('原木堆','斧头插在一段树桩上，树桩已经换到第四个'),精=('草药的小抽屉柜','门边一只小瓷碟，每晚放一点牛奶，早上是空的'),叶=('修单车的架子','墙上照着每样工具画了影子，少一样马上知道'),麦=('麻袋','门后刻着每一年第一天割麦的日子'),旧=('旧东西架','锁是从城里旧门上拆下来的，比屋子老'),海=('绳卷','钉子都是铜的，因为铁的三年就烂'),沙=('坛子','门槛垫高了一块，沙子进不来'),坡=('水缸','红土把所有东西的脚都染成同一个颜色'),雪=('雪橇','门是往里开的，下大雪那天才推得动'),云=('收好的阳伞和折椅','门闩特别长，山上的风会自己开门'),桥=('修铁件的大台','架子是桥上换下来的铁件焊的'),笠=('坛子','铲雪的木铲挂在最外面，因为每天第一个用它'),雾=('坛子','工具都包着油布，不然一个星期就长锈'),枫=('竹扫帚和叶篓','扫帚有六把，秋天全部出动'),鹿=('篮子堆','门的下半截可以单独开，鹿会探头进来'),鹤=('竹扫帚和叶篓','每样东西下面压一张纸，画着该放哪里'),灯=('绳卷','地板是旧船板，下雨前会响'),湾=('蒸笼和点心模子','门口挂两双长靴，借谁都可以'),樱=('花架','屋角的花瓣每年春天都扫不完'),榄=('坛子','油罐按高矮排，最小那罐留给客人'),滩=('靠墙的浪板和桨','门口有一桶水冲脚上的沙'),鹭=('守夜灯架','门轴每个星期上油，怕吵到鸟'),南=('油泵','工具的把手都用灯塔剩下的油漆刷过'),盐=('坛子','铁做的东西全收在高处，盐爬不上去'),门=('修铁件的大台','螺栓装在三十个小罐里，大小没有乱过'),草=('柴堆','门漆和主人家同一个颜色'),贝=('浮球和网','门把是一只大蚝壳'))
TCH.setdefault('岛',('篮子堆','晾着的毛巾，早上收晚上又湿'))
def T1(i):return TCH.get(REG[i],('木箱','门边的钩子上，永远挂着一件不知道是谁的外套'))
AN=lambda i,L:L[(IDS.index(i)*3+i)%len(L)]
def many(ids,nm,use,who,ln,rn,kind,items,trs=(),**o):
    for n,i in enumerate(ids):
        x,t1=T1(i);W,D=Pq[i]['parts'][0]['w'],Pq[i]['parts'][0]['d'];it=items(i) if callable(items) else list(items);it=it+([x] if W*D>24 and x in KS else []);o2={k:(v(i) if callable(v) and k in('door','roof','walls','du','ex_') else v) for k,v in o.items()}
        one(i,nm,use,who[n%len(who)] if isinstance(who,(list,tuple)) else who,ln[n%len(ln)] if isinstance(ln,(list,tuple)) else ln,[t1]+([trs[n%len(trs)]] if trs else []),rn,kind,it,**o2)
BIG=(2.4,2.55,'double');SM=(1.0,2.05,None)
FAM=['隔壁那一家','两家人合用','最早起床的那一个']
many(G('农具房'),'农具房','放农具',FAM,['铲子用完要洗，这是全家唯一的家规。','少了一把锄头，后来在稻草人手里找到。','每样东西都有一颗自己的钉子。','下雨天，农具比人先进屋。'],'放农具的地方','store',lambda i:['工具墙','园艺工具','手推车','木箱','水桶和浇壶'][:3+i%3],['手柄磨亮的那一把最好用','窗台上有一窝没人敢动的鸟蛋'],door=lambda i:(1.5,2.1,'double'),win=(.6,.6,1.45,'cross'))
many(G('放农具的草棚'),'放农具的草棚','放农具',FAM,['草顶每三年换一次，换下来的给羊睡。'],'放农具的地方','store',['工具墙','手推车','干草堆','园艺工具'],door=BIG,win=(.6,.6,1.45,'cross'))
many(G('放工具的小间'),'放工具的小间','放工具','守林人','斧头、锯子和一瓶给自己的糖。','放工具的地方','store',['工具墙','木箱'],door=SM,win=(.6,.6,1.4,'cross'))
many(G('装工具的小屋'),'装工具的小屋','放工具',['修步道的人','修篱笆的人'],['步道断了，他们比路人先知道。','篱笆是修不完的，所以这里一定有人。'],'放工具的地方','store',['工具墙','工作台·wood','柴堆','木箱','挂衣钩和鞋'],door=SM)
many(G('梯子和剪刀的小屋'),'梯子和剪刀的小屋','果园的工具房','剪枝的人',['冬天剪枝，剪错一刀，明年少一篮。','梯子有五把，最高的那把只有奶奶敢爬。','剪刀按手的大小挂。'],'放梯子和剪刀的地方','store',['叠好的瓦和短梯','工具墙','篮子堆','木箱'],['剪下来的好看枝子插在一只破罐里'],door=SM,win=(.6,.7,1.35,'cross'))
many(G('放果子的棚'),'放果子的棚','放果子','熬果酱的两姐妹','坏的先吃，好的先卖，刚刚好的先偷吃。','放果子的地方','store',['菜箱斜架','木箱','木箱','架子·basket'],door=BIG)
many(G('放菜车和木箱的屋子'),'放菜车和木箱的屋子','放菜车',['送菜的叔叔','两家轮流用'],['菜车天没亮出去，中午前回来，回来的时候车上只剩叶子。'],'放菜车和木箱的地方','ware',['三轮车','菜箱斜架','木箱','木箱','手推车'],door=BIG)
many(G('榨果汁的房子'),'榨果汁的房子','榨果汁','果园的几家人',['一篮苹果一瓶汁，谁家的果子榨谁家的瓶。','榨汁的日子，蜜蜂比人还多。'],'榨汁的地方','work',['压葡萄机','洗手长台','货架·jars','桶堆','木箱'],['地板缝里是甜的，蚂蚁都知道'],door=BIG,fl='slab')
many(G('熬果酱的厨房'),'熬果酱的厨房','熬果酱','果园的奶奶们',['果酱好不好，滴一滴在冷碟子上就知道。'],'熬果酱的地方','kitchen',['短灶台','洗手长台','备菜台','架子·jars'],['标签是孙女画的，画什么就是什么味'],fl='tile')
many(G('腌菜坊'),'腌菜坊','腌菜','村里会腌菜的几个人',['每一缸的石头都是固定的，换了石头味道会变。','萝卜要听，敲起来闷的就好了。'],'腌菜的大间','work',['酱缸排','三只大酱缸','洗手长台','大工作台','坛子'],['缸盖上放着写了日子的木片'],door=BIG,fl='slab',win=(.7,.7,1.4,'cross'))
many(G('磨面的小屋'),'磨面的小屋','磨面','几家人轮流',['石磨转一圈是一碗，一个早上转三百圈。'],'磨面的地方','work',['石磨','麦袋堆','架子·basket'],door=BIG,fl='slab')
many(G('存果子的凉屋，墙特别厚'),'存果子的凉屋','存果子','果园的人',['墙厚半米，夏天进来要穿外套。','关门以前要数一遍人，去年关了一个在里面，他吃得很开心。'],'存果子的凉间','ware',lambda i:['高货架' if 0 else '货架·basket' if '货架·basket' in KS else '架子·basket','架子·basket','木箱','菜箱斜架','箱子堆','磅秤'],['冬天的苹果用纸一颗一颗包着'],door=BIG,win=(.5,.4,2.1,'cross'),fl='slab',gap=4)
many(G('存土豆和萝卜的地窖'),'存土豆和萝卜的地窖','地窖','隔壁那一家',['上面长草，下面睡土豆。'],'放土豆和萝卜的地窖','store',['麻袋','木箱','菜箱斜架'],['最里面藏着一瓶给过年的酒'],door=(1.1,2.0,None),fl='earth',ro=dict(nowin=1),walls=lambda i:['s:'+S_[REG[i]]['s']])
many(G('酿果酒的地窖'),'酿果酒的地窖','酿酒','两位老朋友',['两个人为了哪一桶比较好，争了十一年。'],'放酒桶的地窖','store',['半成的大酒桶','酒桶','酒桶','木长凳','架子·jars'],['桶上画着正字，是试喝的次数'],door=(1.1,2.0,None),fl='slab',ro=dict(nowin=1),walls=lambda i:['s:'+S_[REG[i]]['s']])
many(G('存奶酪的凉窖'),'存奶酪的凉窖','放奶酪','做奶酪的人家','每一块奶酪每个星期翻一次身，像照顾婴儿。','放奶酪的凉窖','store',['蜂蜜和奶酪架','蜂蜜和奶酪架','蜂蜜和奶酪架','大工作台'],door=SM,fl='slab',ro=dict(nowin=1),walls=['s:#c9bda4'])
def gh(i,nm,who,ln,tr):
    s=REG[i];r_=Pq[i]['parts'][0];b=one(i,nm,'暖房',who,ln,[tr,T1(i)[1]],'种苗的地方','work',lambda b,r:([('P','苗床',.0,.0,'E'),('P','苗床',-.01,.0,'W')] if 0 else ['花盆台阶','花盆台阶','水桶和浇壶','园艺工具'] if min(r[2]-r[0],r[3]-r[1])<4.7 else [P('苗床',.9,2.6),P('苗床',3.6,2.6),P('苗床',6.3,2.6),'水桶和浇壶','花盆台阶']),door=(1.0,2.05,'glass'),fl='earth',ceil='glass',walls=['gl'],ro=dict(nowin=1));m=b.M[0];b.ex+=[bx([m['r'][0]-.03,m['r'][1]-.03,m['r'][2]+.03,m['r'][1]+.05],.32,.35,'s:'+b.S['s'])] if 0 else [];return b
for n,i in enumerate(G('育苗的小暖房')):gh(i,'育苗的小暖房','种菜的人家',['每一盆插一根小木片，写着猜它哪天发芽。','外面下霜，里面在流汗。','晚上给苗盖报纸，讲究的人会挑有趣的那一版。'][n%3],'玻璃上有一只手印，是量过天气的人留下的')
for n,i in enumerate(G('暖房，冬天也有青菜')):gh(i,'冬天也有青菜的暖房','种菜的人家',['冬天的第一棵生菜，全家分着吃。','暖房里住着一只不冬眠的青蛙。'][n],'最暖的角落放着一把椅子')
# —— 谷仓和牛棚 ——
def barn(i,nm,use,who,ln,tr,rn,items,door=(2.8,2.75,'double'),**o):
    s=REG[i];b=one(i,nm,use,who,ln,tr+[T1(i)[1]],rn,'ware',items,door=door,fl='earth',ceil='truss',win=o.pop('win',(.7,.6,1.75,'cross')),gap=o.pop('gap',3.2),**o);return b
def stall(n):
    def f(b,r):
        W,D=r[2]-r[0],r[3]-r[1]
        if D>W:return [P('牛栏和食槽',.0,1.35+j*2.75,'E') for j in range(max(1,int((D-1.2)/2.75)))]+([P('牛栏和食槽',-.01,1.35+j*2.75,'W') for j in range(1,max(1,int((D-1.2)/2.75)))] if W>7.2 else [])+n
        k=max(1,int((W-.4)/2.75));L=[P('牛栏和食槽',1.35+j*2.75,-.01,'S') for j in range(k) if D>5.0 or abs(1.35+j*2.75-W/2)>2.0];return L+n
    return f
for n,i in enumerate(G('牛棚和草料')):
    W,D=Pq[i]['parts'][0]['w'],Pq[i]['parts'][0]['d'];barn(i,'牛棚','养牛','挤奶的人和'+['四头','三头','五头','四头'][n%4]+'牛',['牛认得每个人的脚步声，陌生人来，它们先不出声。','每头牛的位置是自己选的。','挤奶的时候要唱歌，唱错词奶会少。','最老的那头不挤奶了，负责教别的牛。'][n%4],['食槽边缘被舔得很光滑'],'牛睡觉的大间',stall(['干草堆','手推车','木箱']))
i=G('牛棚')[0];barn(i,'做奶酪人家的牛棚','养牛','十二头牛','十二头牛，十二种味道，奶酪上看得出是谁。',['梁上挂着十二只铃，大小不同'],'牛睡觉的长屋',stall(['干草堆','干草堆','磅秤']))
i=G(name='松林牛棚')[0];barn(i,'松林牛棚','养牛','牧场的六头牛','牧场的牛只认松林的水。',['墙角的松针垫每天换新的'],'牛睡觉的大间',stall(['干草堆','手推车','园艺工具']))
def sheep(b,r):
    W=r[2]-r[0];D=r[3]-r[1]
    if D>W:return [P('羊栏和草架',.0,1.3+j*2.55,'E') for j in range(max(1,int((D-1.2)/2.55)))]+['干草堆','木箱']
    return [P('羊栏和草架',1.25+j*2.55,-.01,'S') for j in range(max(1,int((W-.2)/2.55)))]+['干草堆','木箱']
i=G('下雨时羊躲在这里')[0];barn(i,'羊躲雨的棚','羊棚','牧羊人的羊','羊进来的次序每天都一样，最胆小的排第三。',['门框两边蹭得又黑又亮'],'羊躲雨的大间',sheep)
i=G('羊棚')[0];barn(i,'羊棚','羊棚','山上的八只羊','雾来的时候，它们自己会回家。',['墙上挂着灯，雾天整天点着'],'羊睡觉的大间',sheep)
i=G('羊棚，冬天和住处连着')[0];barn(i,'山羊棚','羊棚','养山羊的人家的羊','冬天从屋里就能进来，羊的热气会飘进厨房。',['山羊爬上了草堆，谁也赶不下来'],'羊睡觉的大间',sheep)
i=G('马厩')[0];barn(i,'马厩','马厩','七匹马','每匹马的门上挂一只旧马掌，方向看它的脾气。',['最里面那间空着，等一匹还没出生的'],'马睡觉的长屋',lambda b,r:[P('牛栏和食槽',.0,2.0+j*3.4,'E') for j in range(7) if 2.0+j*3.4<r[3]-r[1]-1.3]+['干草堆','工具墙','水桶和浇壶'])
i=G('停车和拴马的棚')[0];barn(i,'停车和拴马的棚','小旅店的停车棚','过夜的车和马','车灯和马的眼睛，晚上看起来差不多。',['柱子上的铁环磨出了一道亮边'],'停车和拴马的地方',[P('汽车',2.0,3.0),P('牛栏和食槽',-.01,-.01,'S'),'干草堆','水桶和浇壶'],door=(3.4,2.8,'gate'))
for n,i in enumerate(G('剪羊毛的棚')):barn(i,'剪羊毛的棚','剪羊毛','剪毛的季节才来的四个人',['一只羊三分钟，剪完它会不认得自己。','剪下来的毛堆得比人高，孩子会跳进去。'][n],['墙上贴着每年的纪录，都是同一个人'],'剪羊毛的大间',lambda b,r:[P('羊栏和草架',1.3,-.01,'S'),P('羊栏和草架',3.9,-.01,'S'),'大工作台','麻袋','麻袋','磅秤','布卷架' if 0 else '麻袋'])
for n,i in enumerate(G('大谷仓，门高得能开进拖车')):barn(i,'大谷仓','谷仓','附近几家合用',['秋天满到梁上，春天空得有回音。','拖车开进来的时候，猫已经先坐在副座。','孩子在草堆里挖了一条秘密的路。'][n],['梁上刻着盖谷仓那天来帮忙的人'],'停拖车和堆草的大间',lambda b,r:[P('干草堆',.0,-.01,'S'),P('干草堆',1.9,-.01,'S'),P('干草堆',-.01,-.01,'S'),P('干草堆',-1.9-.9,-.01,'S'),P('粮食堆',-.01,2.4,'S') if r[3]-r[1]>7.5 else '麦袋堆','麦袋堆','麦袋堆','工具墙','汽车' if 0 else '三轮车'],door=(3.4,2.85,'gate'))
BN=[('堆草的谷仓','干草要晒三天，早收一天，冬天会发热。',['干草堆','干草堆','干草堆','叠好的瓦和短梯','手推车']),('放木料的谷仓','木头在这里慢慢干，两年以后才舍得用。',['木料架','木料架','原木堆','工作台·wood','手推车']),('放旧马车的谷仓','车没有坏，只是现在没有人赶时间。',['三轮车','旧东西架','旧物箱堆','干草堆','工具墙']),('打谷的谷仓','地板特别平，过节的时候拿来跳舞。',['粮食堆','麦袋堆','磅秤','工具墙','木长凳'])]
BT=['猫头鹰住在最高的梁上，付的房租是老鼠','门板换过一片，颜色比较新','后墙有一块松掉的板，孩子都知道是哪一块','燕子比主人早回来三天']
for n,i in enumerate(G(kind='barn',use='')):q=BN[(n*3+n//4)%4];barn(i,q[0],'谷仓','附近那一家',q[1],[BT[n%4]],{'堆草的谷仓':'堆草的大间','放木料的谷仓':'放木料的大间','放旧马车的谷仓':'放旧马车的大间','打谷的谷仓':'打谷的大间'}[q[0]],q[2],door=(2.5,2.7,'double'))
# —— 粮仓：圆的 ——
def silo(i,nm,ln,small):
    b=new(i,nm,'存粮','附近几家合用',ln,[T1(i)[1]],win=(.4,.4,2.3,'cross'));s=b.sy;w={'林':'v:#9a7048','精':'v:#7d6a4e','桥':'m:#a9b4b0','枫':'v:#7a5a44','鹤':'#f3f0e8','樱':'#f6ead8','鹿':'s:#d8c39a','滩':'v:#cfdcd8','叶':'#ecdcb8','麦':'s:#cbbd9c'}.get(s,b.wall);b.wall=w;m=body(b)[0];r=m['r'];R_=(r[2]-r[0])/2;cu,cv=(r[0]+r[2])/2,(r[1]+r[3])/2;I_=R_-.3
    b.floor(ea(i),'plank','beam');b.rm('放粮的圆间','store',[cu-I_,cv-I_,cu+I_,cv+I_],[('A','粮食堆',cu,cv+math.sqrt(I_*I_-1.3*1.3)-1.36,'S')]+(['麻袋'] if not small else []),round=24,nofill=1,nowin=1,opt=1);b.d(cu,cv-R_+.17,1.0,2.0)
    c={'桥':'m:#7f8f8a'}.get(s,'v:#6b4a32')
    for z in(.9,1.8,2.7):b.ex.append(dict(k='cyl',u=cu,v=cv,z=z,r=R_+.035,r2=R_+.035,h=.07,m=c,n=36)) if s not in'鹤樱' else None
    b.ex=[e for e in b.ex if not(e['k']=='cyl' and e['r']>R_ and e['z']<2 and e['z']>0)]
    b.ex+=[pv(cu-1.2,cv-R_-2.2,cu+1.2,cv-R_+.3),*[rod([cu+R_*.98*math.cos(-.5)+k*.0,cv+R_*math.sin(-.5)+k*.0,0],[cu+R_*.98*math.cos(-.5),cv+R_*math.sin(-.5),3.2],.03,'v:#8a6a4b') for k in(0,)]];look(b,[(0,'放粮的圆间',dict(p=(cu+.2,cv-I_+.3,2.1),t=(cu,cv+1,.8),f=92,who=[]))],[[cu-1.4,cv-R_-3,cu+1.4,cv-R_]]);b.ex=[e for e in b.ex if e];return b
for n,i in enumerate(G('粮仓')):silo(i,'粮仓',['麦子要高过去年画的那条线，才可以放假。','敲一敲墙，听声音就知道还剩多少。','里面很暗，可是闻起来是太阳。','这一仓够全村吃一个冬天，还能请一次客。'][n%4],0)
for n,i in enumerate(G('留种子的小粮仓')):silo(i,'留种子的小粮仓',['再饿也不能吃这一仓。','种子睡在这里，等春天叫它们。','每一种留三把，一把给鸟，一把给虫，一把给自己。'][n],1)
# ———— 山里、路边、水边的小屋 ————
BK=lambda b:[sml(b)]
def hutx(ids,nm,use,who,ln,rn,items,trs=(),kind='living',**o):
    for n,i in enumerate(ids):
        g=lambda L:L[n%len(L)] if isinstance(L,(list,tuple)) else L
        def it(b,r,items=items,n=n):
            L=items(b,n) if callable(items) else list(items);A=(r[2]-r[0])*(r[3]-r[1]);x=T1(b.id)[0];return L+([x] if A>32 and x in KS and x not in L else [])+(['圆矮桌' if b.sy in JP+'沙盐岛' else '地毯桌椅','摇椅'] if A>38 else [])+(['矮书架','木长凳'] if A>52 else [])
        b=one(i,g(nm),use,g(who),g(ln),([trs[n%len(trs)]] if trs else [])+[T1(i)[1]],g(rn),kind,it,**o);m=b.M[0]
        if kind=='living' and m['roof']['k'] in('gable','hip') and not m['round'] and b.sy not in'岛':r=I(b);chim(b,0,r[2]-.7,(r[1]+r[3])/2+(.6 if m['roof']['ax']=='u' else 0),.7)
        b.ex+=porchlet(b,b.du,1.5) if (b.parts[i,0][2]-b.parts[i,0][0])>4 and kind=='living' else []
SHB=lambda b,n:[sml(b),'一口灶',hot(b) if hot(b) not in('围炉和坐垫','短灶台','一口灶') else '小铁炉','小饭桌','挂衣钩和鞋','水缸']
hutx(G('牧人的草顶小屋'),'牧人的草顶小屋','牧人过夜',['赶羊的人','赶牛的人','走远路的牧人'],['草顶上长出了一棵小树，舍不得拔。','晚上数羊，数到自己睡着。','走的时候留一把干柴给下一个人。'],'睡觉和烤火的一间',SHB,['羊毛毯叠在床脚，谁来谁盖'])
hutx(G('两家合用的割草棚'),'两家合用的割草棚','割草的人歇脚','山上和山下的两家人',['镰刀一边挂一排，从来不会拿错。','草割完那天，两家在这里吃同一锅。'],'歇脚和放草的一间',lambda b,n:['干草堆','干草堆','工具墙','长饭桌和长凳','一口灶','水缸'],['长凳的两头磨得最亮，因为中间留给菜'])
hutx(G('装工具的小屋') if 0 else G('护林人的屋子'),'护林人的屋子','护林人的住处',['护林的姐姐','护林的爷爷'],['她认得每一棵树，树也假装认得她。','巡一圈要四个小时，他走六个小时。'],'住和写记录的一间',lambda b,n:[sml(b),'写字桌','一口灶','小铁炉','书架','挂衣钩和鞋','收音机柜'],['窗边的本子写着今天听到的鸟'])
hutx(G('长草的屋顶，远看像个小土包'),'长草的土包屋','住处',['一对不爱出门的兄妹','晒太阳的老人','从前的牧羊人'],['有人在屋顶上野餐，他们在下面听完了整顿饭。','羊会爬上屋顶吃草，等于免费修剪。','下雨听不见，下雪也不知道。'],'住的一间',lambda b,n:[big(b),'短灶台','碗柜','饭桌','摇椅',hot(b) if '炉' in hot(b) else '小铁炉','衣柜'],['门上画了一朵小花，好让人找得到'],roof=('gable',.55,'#8fae5c','u',.5))
hutx(G('伐木工歇脚的小屋'),'伐木工歇脚的小屋','歇脚',['三个伐木工','锯木厂的人','一个老伐木工和学徒'],['手套烤干以前，谁都不想走。','咖啡煮得很浓，勺子立得住。','砍一棵种两棵，种的那两棵有名字。'],'烤火和喝咖啡的一间',lambda b,n:['小铁炉','长饭桌和长凳','上下铺','挂衣钩和鞋','一口灶','柴堆','工具墙'],['桌面刻满了日子和名字'])
hutx(G('周末来住的小屋'),'周末来住的小屋','度假的小屋',['城里来的一家','一对爱走路的夫妻','两个老同学'],['星期五晚上开灯，星期天下午关灯。','带来的书从来没看完过。','钥匙放在第三个花盆下面，大家都知道。'],'住的一间',lambda b,n:[big(b),'短灶台','小圆桌','木沙发','矮书架','小铁炉'],['冰箱上贴着下次要带的东西'])
hutx(G('一个画画的人的小屋'),'一个画画的人的小屋','画室',['画海的人','画云的人'],['同一片海，她画了一百二十张。','云走得快，他画得慢。'],'画画和睡觉的一间',lambda b,n:['画板','画架和颜料柜',sml(b),'一口灶','扶手椅'],['窗台上一排颜色试过的小木片'])
hutx(G(use='',kind='cabin'),['采石头的人','钓鱼的人','写歌的人'],'住处',['捡漂亮石头的人','等大鱼的人','写歌的人'],['他只捡圆的，因为圆的走过比较多路。','那条大鱼他见过三次。','一首歌改了一个冬天，只改一句。'],'住的一间',lambda b,n:[sml(b),'一口灶','小饭桌','小铁炉',['五斗柜','鱼竿架','谱架椅'][n]],[['床下排着一整列石头','墙上画着鱼的大小，每年大一点','灶边的墙上写满了划掉的词'][k] for k in range(3)])
hutx(G('观鸟人的小屋'),'观鸟人的小屋','看鸟和过夜',['看鹰的人','看小鸟的人'],['他不说话，用手指回答。','她为了一只鸟，等过十九天。'],'看鸟和睡觉的一间',lambda b,n:['望远镜',sml(b),'写字桌','一口灶','书架','扶手椅'],['墙上每一根羽毛下面都有日期'],win=(1.6,.7,1.2,'cross'))
hutx(G('看鸟的小屋'),'看鸟的小屋','看鸟','谁都可以进来',['进来要小声，出去也要小声。','窗是一条一条横的，鸟只看见影子。'],'看鸟的一间',lambda b,n:['望远镜','木长凳','木长凳','矮书架'],['本子上写着今天看见什么，最后一行是“松鼠一只，不算”'],win=(1.7,.45,1.25,'cross'),kind='hall')
hutx(G('看鸟的小木棚'),'看鸟的小木棚','看鸟','谁都可以进来','只坐得下两个人，刚好不用说话。','看鸟的一间',['木长凳','圆凳'],['窗框上刻着一只很小的鸟'],win=(1.5,.45,1.2,'cross'),kind='hall',door=(.85,2.0,None))
hutx(G('修路工人的两间小屋'),'修路工人的小屋','修路的人住','两个修路的人',['路修好了，他们就搬去下一段。','补过的路面，他们闭着眼都踩得出来。'],'睡觉和吃饭的一间',lambda b,n:['上下铺','小铁炉','小饭桌','工具墙','挂衣钩和鞋'],['橙色的背心挂在门边，袖口补过'])
hutx(G('赶集人过夜的小屋'),'赶集人过夜的小屋','赶集的路上过夜',['来来去去的赶集人'],['卖鸡的和卖蛋的常常在这里碰面。','天不亮就走，床都还是暖的。'],'过夜的一间',lambda b,n:['上下铺','上下铺','小铁炉','长饭桌和长凳','行李架' if 0 else '木箱','水缸'],['墙上钉着一张画的地图，走错的路都打了叉'])
hutx(G('采蘑菇的人用的小屋'),'采蘑菇的人用的小屋','晒蘑菇和歇脚','采蘑菇的几个人',['不认识的蘑菇放在红碟子里，谁都不准碰。','哪里长得多，问谁谁都不说。'],'晒蘑菇和歇脚的一间',lambda b,n:['竹匾架','竹匾架','小铁炉','小饭桌','短床','架子·basket'],['门后有一排小篮子，一人一个'])
hutx(G('山上避风的石屋'),'山上避风的石屋','避风','走山路的人',['风大到讲不了话，就进来坐一坐。','墙是干砌的，没有一点泥。'],'避风的一间',['木长凳','小铁炉','柴堆'],['石缝里塞着写了名字的小木片'],walls=['s:#9a9894'],win=(.5,.5,1.3,'cross'),kind='hall',door=(.95,2.0,None))
hutx(G(name='牧羊人的石屋') if 0 else G('只剩夏天有人的小屋'),'只剩夏天有人的小屋','夏天的住处','夏天才来的一家','冬天住在里面的是一只睡鼠。','住的一间',lambda b,n:['双人床','短床','小铁炉','饭桌','盖布的旧家具','一口灶'],['床单收在铁盒里，盒上压着石头，怕老鼠'])
hutx(G('滑雪巡逻和救护站'),'滑雪巡逻和救护站','救护站','两个巡逻的人和一只大狗','狗的脖子上挂的是热可可。','救护和守望的一间',['检查床','药柜','小铁炉','雪橇','望远镜'],['墙上的地图插着小旗，哪里雪软一看就知道'])
hutx(G('雪顶小食堂，热汤和烤饼'),'雪顶小食堂','食堂','煮汤的叔叔','汤里放什么，看早上缆车带上来什么。','喝汤的地方',['面案和汤锅','长饭桌和长凳','长饭桌和长凳','瓷砖炉'],['窗边的位置要早一点来，雪山从那里最近'],kind='hall')
hutx(G('坡顶暖手屋') if 0 else G('炉子整天烧着，门口有借雪橇的架子'),'坡顶暖手屋','暖手','看炉子的伯伯','手暖了才准再滑一次。','烤火的一间',['瓷砖炉','木长凳','木长凳','雪橇','雪橇','挂衣钩和鞋'],['炉边的绳子上挂满了别人的手套'],kind='hall')
hutx(G('只在夏天开门的避风屋'),'白绒山小屋','避风屋','登山的人','门牌上写的字，每年冬天都被雪埋掉。','歇脚的一间',['上下铺','小铁炉','小饭桌','柴堆'],['墙角叠着十条厚毯子'])
for n,i in enumerate(G('山屋')):
    nm=Pq[i]['name'];DONE.add(i);hutx([i],nm,'山屋',['看山屋的夫妻','一个人，和一只会送信的狗'][n],['北坡的雪最晚化，所以汤也煮得最久。','坐着听风，听得出明天的天气。'][n],'烤火和过夜的大间',lambda b,n_:['上下铺','上下铺','上下铺','长饭桌和长凳',hot(b),'一口灶','挂衣钩和鞋'],['屋外的竿子标着去年雪有多深' if n==0 else '屋檐下挂了五只铃，风从哪里来，哪只先响'])
hutx(G('登山避难屋'),'避难小屋','避难','谁都可以推门进来','门从来不锁，门边有一把铲子，里外各一把。','避难的一间',['上下铺','上下铺','小铁炉','木长凳','架子'],['架子上的罐头，吃了一罐就补一罐'])
for n,i in enumerate(G('石头圆屋')):roundh(i,'石头圆屋','住处',['养羊的老人','编篮子的人','一位不说话的先生'][n],['没有角落，所以什么都掉不进角落。','火在边上，人在中间。','雨打在尖顶上，声音往下滑。'][n],[T1(i)[1]],'住的一间',['单人床','一口灶','圆凳',['羊毛','篮子堆','书堆'][n] if ['羊毛','篮子堆','书堆'][n] in KS else '木箱'],walls_=None)
i=G('摇蜜的圆棚')[0];roundh(i,'摇蜜的圆棚','摇蜜','养蜂的夫妻','摇蜜的日子关门关窗，蜜蜂还是知道。',['地板有一块永远黏黏的'],'摇蜜的圆间',['摇蜜的木桶','架子·jars','圆凳'])
# 树林里的茶屋、邮亭
i=G('只在有落叶的时候开门')[0];two(i,'林中茶屋','泡茶的人和一只红毛狐狸','落叶掉完的那一天，她把门关上，去别的地方过冬。',['茶单只有一行，写着今天的叶子','二楼的窗朝着最红的那棵树'],('喝茶的大间','hall',['茶水台','围炉和坐垫','圆矮桌','圆矮桌','坐垫地台','花架','屏风','茶柜和棋盒']),('洗杯子的小间','kitchen',['短灶台','茶罐柜']),[('看落叶的房间','living',None,['圆矮桌','坐垫地台']),('放茶叶的小间','store',2.0,['茶罐柜']),('泡茶的人睡觉的房间','bed1',None,['单人床','小衣柜'])],use='茶屋')
hutx(G('桌上有纸和铅笔，墙上没有钟'),'林中邮亭','写信寄信','路过的人写，邮差星期三来收','收信人的地址写不完整也没关系，这里的邮差很会猜。','写信的一间',['写字桌','分信墙' if 0 else '文具格柜','木长凳','小铁炉'],['铅笔很短，都是有人写完一封长信留下的'],kind='hall')
# —— 工作的小屋 ——
WK_=lambda *a,**o:many(*a,**o)
WK_(G('烧炭人的棚子'),'烧炭人的棚子','看窑','烧炭人',['看烟的颜色：白的不行，蓝的就好了。','火不等人，所以床就在门边。'],'看窑和放炭的地方','work',['炭窑里的炭','炭窑里的炭','柴堆','短床','木长凳'],door=(1.6,2.1,'double'),fl='earth')
for n,i in enumerate(G('炭窑')+G('柴窑')):
    q=n==3;b=new(i,'柴窑' if q else '炭窑','烧陶' if q else '烧炭','陶匠和弟弟' if q else '烧炭的夫妻','一年开三次窑，开窑那天全村都来看。' if q else ['封窑七天，第八天才知道好不好。','这一口是爷爷砌的，火走得最顺。','裂过一次，补的泥颜色比较红。'][n],['窑门的砖编了号，拆了还能照样砌回去' if q else '窑顶长不出草，因为永远是暖的'],inw='#7a5a4a');b.wall='b:#b5765a' if q else 's:#b09a82';m=body(b)[0];m['roof']['m']='#a9785a' if q else '#a58a6c';r=m['r'];R_=(r[2]-r[0])/2;cu,cv=(r[0]+r[2])/2,(r[1]+r[3])/2;I_=R_-.6;b.floor(2.6,'earth','flat');b.rm('窑里','store',[cu-I_,cv-I_,cu+I_,cv+I_],['窑里的陶坯架','窑里的陶坯架','窑里的陶坯架'] if q else ['炭窑里的炭','炭窑里的炭','炭窑里的炭'],round=24,nofill=1,nowin=1,opt=1,lamp=0);b.d(cu,cv-R_+.3,1.0,1.95,kind='archopen')
    b.ex+=[pv(cu-1.6,cv-R_-2.6,cu+1.6,cv-R_+.3,m='earth'),cyl(cu,cv,Hq[i][4]-.35,.32,1.75,'b:#9a6a54'),fu('柴堆',cu-R_-.1+.3,cv-R_-.1),*[cyl(cu+math.cos(a)*R_*.99,cv+math.sin(a)*R_*.99,.5,.1,.2,'#4a3a32') for a in(.3,2.8,3.6,5.8)]];look(b,[(0,'窑里',dict(p=(cu+.2,cv-I_+.25,1.9),t=(cu,cv+I_,.9),f=88,who=[]))],[[cu-2,cv-R_-4,cu+2,cv-R_]])
WK_(G('柴房'),'柴房','放柴','守灯人的家','够烧一个冬天，再多一个星期。','放柴的地方','store',['柴堆','柴堆','柴堆','柴堆','手推车'],door=BIG)
WK_(G('熏鱼的棚'),'熏鱼的棚','熏鱼','晒鱼干的人家','烟往上，鱼往下，人站旁边流眼泪。','熏鱼的大间','work',['晾鱼的木架','晾鱼的木架','晾鱼的木架','柴堆','大工作台'],door=BIG,fl='slab')
WK_(G('熬糖的棚'),'熬糖的棚','熬枫糖','熬枫糖的人家','四十桶树汁，熬成一桶糖。','熬糖的地方','work',['熬盐的平锅灶','酱缸排','柴堆','架子·jars','木长凳'],door=BIG,fl='slab')
WK_(G('烧玻璃的小间'),'烧玻璃的小间','烧玻璃','做风铃的姐姐','每一只风铃先在这里红一次。','烧玻璃的地方','work',['玻璃熔炉','吹玻璃的长凳','架子·glass'],door=(1.4,2.1,'double'),fl='slab',win=(.7,.45,2.35,'cross'))
WK_(G('拉坯的工坊'),'拉坯的工坊','拉坯和卖陶','陶匠和她的弟弟','转得太快，碗会飞出去，飞过两次。','拉坯的大间','work',['踢脚陶轮','踢脚陶轮','窑里的陶坯架','窑里的陶坯架','大工作台','货架·pots','洗手长台','坛子'],door=BIG,fl='slab')
WK_(G('木匠的工坊'),'木匠的工坊','做木工','木匠和两个学徒','量两次，锯一次，叹气零次。','做木工的大间','work',['刨木头的长台','大工作台','木料架','木料架','工具墙','半成的椅子','锯木台','提琴架'],door=BIG)
WK_(G('打铁铺，也修犁和车轮'),'打铁铺','打铁','铁匠','铁要趁热，话要等凉。','打铁的大间','work',['锻炉','铁砧','工具墙','修铁件的大台','轮胎架','水缸'],door=(2.8,2.7,'double'),fl='slab')
WK_(G('烤饼的炉子') if 0 else G('挑苹果装箱的棚子'),'挑苹果装箱的棚子','挑苹果','果园的人和放学的小孩','有疤的最甜，所以有疤的自己留着。','挑苹果的大间','ware',['分拣的传送带','货架·basket' if '货架·basket' in KS else '架子·basket','菜箱斜架','木箱','木箱','磅秤','手推车'],door=BIG,fl='slab')
for n,i in enumerate(G('烤饼的炉子')):b=new(i,'烤饼的炉子','烤饼','赶骆驼的人家和邻居','一炉烤二十张，路过的人拿一张，留一枚硬币，或者一个故事。',['炉口一圈黑，像抹了眼线']);b.wall='#c79c6a';m=body(b)[0];r=m['r'];cu,cv=(r[0]+r[2])/2,(r[1]+r[3])/2;R_=(r[2]-r[0])/2;b.floor(2.2,'earth','flat');b.rm('炉子里','store',[cu-1.2,cv-1.2,cu+1.2,cv+1.2],['柴堆'],round=20,nofill=1,nowin=1,opt=1,lamp=0,nowalk=1);b.d(cu,cv-R_+.35,.9,1.9,kind='archopen');b.ex+=[pv(cu-2,cv-R_-2.2,cu+2,cv-R_+.2,m='earth'),cyl(cu,cv,Hq[i][4]-.3,.25,.6,'#a5805a'),fu('揉面台',cu+R_+.2,cv-R_-.3),fu('坛子',cu-R_,cv-R_-.2)];look(b,[],[[cu-2,cv-R_-3,cu+2,cv-R_]])
# 狗屋：养雪橇狗的人家的六间
for n,i in enumerate(G('狗屋')):
    nm_=['云朵','二号','年糕','大将军','跳跳','慢慢'][n];b=one(i,f'雪橇狗的小屋（{nm_}）','狗屋',f'两只雪橇狗，领头的叫{nm_}',['云朵睡觉会打呼，二号睡在它隔壁。','二号其实跑得最快。','年糕只听奶奶的话。','大将军怕打雷。','跳跳的门板换过两次。','慢慢从来没有迟到过。'][n],['门边挂着两条小皮带'],'狗睡觉的地方','store',['狗窝和毛巾','水桶和浇壶'],door=(.9,1.5,'open'),win=(.4,.4,1.7,'cross'),fl='wood',ro=dict(nowalk=1),shut=None,walls=['v:'+['#d9c09a','#cdb088','#c4a47c','#d9c09a','#cdb088','#c4a47c'][n]]);c=['#c8553f','#3f7f8c','#d9a441','#5f8a5a','#8f7fc0','#d98fa6'][n];r=b.parts[i,0];b.ex+=[bx([-.62,r[1]-.05,.62,r[1]-.01],1.52,.16,'v:'+c)]

b=lao.ALL['割芦苇的人家 13059'];b.z0=round(b.z0+.86,2);b.o['zfix']={13059:b.z0};b.o['znote']='整栋架在木桩上，比地高 0.86 米，门前有木台和五级木台阶';stilts(b);y=b.parts[13059,0][1];u=b.du
b.ex=[e for e in b.ex if e['k'] not in('pave','flowers','bench')]+[bx([u-1.6,y-1.5,u+1.6,y],-.12,.1,'w:#a98a62'),*[bx([u-.7,y-1.5-(k+1)*.3,u+.7,y-1.5-k*.3],-.17*(k+1)-.06,.06,'w:#a98a62') for k in range(5)],*[rod([u+e*1.5,y-1.4,-1.2],[u+e*1.5,y-1.4,1.0],.06,'v:#6f5a45') for e in(-1,1)]]
# ———— 铁路和公路边的东西 ————
LN={'海':'叔叔把鱼放在长椅下，站名就不用看了','叶':'柱子上量身高的线，已经量到第三代','麦':'秋天收割的人在这里吃饭团','沙':'每天早上扫一次沙，扫出来的都一样多','林':'松鼠把果子藏在梁上，忘了一半','精':'柱脚长了一圈小蘑菇，没有人舍得拔','旧':'石柱是从旧站搬过来的，每根不一样粗','雪':'屋顶的雪每天下午三点准时滑下来一块','桥':'柱子是桥上换下来的钢','樱':'春天屋顶上的花瓣比雪厚','笠':'柱子上绑着去年雪深的红布','灯':'晚上的灯像一排小船','鹤':'柱子两边的地磨得发亮，大家都靠同一边','枫':'落叶扫成一堆，隔天又回来','云':'雾大的日子，只看得见三根柱子','坡':'影子落在哪里，老人就搬到哪里坐'}
def tl(s):return LN.get(s,'长椅中间那一块坐得最亮')
for n,i in enumerate(G('站台雨棚')):shelter(i,'站台雨棚','等火车','等火车的人',['下雨天，大家会自动站得近一点。','最后一根柱子下面，信号最好，也最安静。','火车进站以前，先看见的是风。'][n%3],[tl(REG[i])],[P('候车长椅',3.6,1.35),P('候车长椅',10.4,1.35),P('候车长椅',17.4,1.35),P('候车长椅',24.2,1.35)] if (lambda p:p['w']>p['d'])(Pq[i]['parts'][0]) else [],g=5.6 if REG[i] in'桥灯樱' else 4.6)
for n,i in enumerate(G('避险站台的雨棚，下面有长椅、饮水和毯子箱')):
    shelter(i,'避险站台的雨棚','风大时下车等的地方','停在桥头等风的人',['长椅之间隔得刚好，躺下来也可以。','毯子洗过很多次，越洗越软。','水桶的杯子有八只，永远干净。','风停以前，陌生人已经交换了零食。'][n%4],['毯子箱里夹着一张谢谢的画' if n%2 else '柱子上刻着等过的分钟数'],['候诊长椅','候诊长椅','候诊长椅','水桶和浇壶','箱凳','箱凳'],wall=2,g=3.7)
for n,i in enumerate(G('候车棚')):shelter(i,'候车棚','等巴士','等巴士的人',['四个站台，四种等法。','司机开门前会先按一声很短的喇叭。','末班车走以后，这里归猫。','早上第一班，大家都还没醒。'][n],[tl(REG[i])],[P('候车长椅',4+k*7.4,1.4) for k in range(6)],g=5.6)
for n,i in enumerate(G('加油和充电的棚')):
    b=shelter(i,'加油和充电的棚','加油和充电','路过的车',['油枪擦得很亮，因为等的人会照镜子。','充电要一杯茶的时间，茶在隔壁。','冬天排队的人会先把手放在引擎盖上。'][n],[tl(REG[i])],(),g=4.0);r=b.parts[i,0];m_=b.f['rooms'][0]
    m_['items']=[P('油泵',(r[2]-r[0])/2-.6,(r[3]-r[1])/2-2.2,'W'),P('油泵',(r[2]-r[0])/2-.6,(r[3]-r[1])/2,'W'),P('充电桩',(r[2]-r[0])/2+.6,(r[3]-r[1])/2-1.6,'E'),P('充电桩',(r[2]-r[0])/2+.6,(r[3]-r[1])/2+.8,'E')]
    b.ex.append(bx([(r[0]+r[2])/2-1.0,(r[1]+r[3])/2-3,(r[0]+r[2])/2+1.0,(r[1]+r[3])/2+2],0,.0,'con')) if 0 else None
for n,i in enumerate(G('停拖车和犁的棚')):shelter(i,'停拖车和犁的棚','停拖车和犁','几家人合用',['拖车倒车进来，全村只有两个人一次成功。','犁一排一排挂着，最旧的那把最靠门。'][n],[tl(REG[i])],['三轮车','手推车','园艺工具','木箱'],flr='earth',wall=2,g=3.4)
for n,i in enumerate(G('挑果子、装木箱的棚')):shelter(i,'挑果子、装木箱的棚','挑果子','摘果子的人',['大的放左边，好看的放右边，好吃的放嘴里。','装满一箱，在柱子上画一笔。'][n],[tl(REG[i])],['分拣的传送带','木箱','木箱','菜箱斜架','磅秤'],wall=1,g=3.5)
for i in G('洗菜和装箱的棚'):shelter(i,'洗菜和装箱的棚','洗菜','种菜的几家人','水从山上来，冰得手会红，菜会脆。',[tl(REG[i])],['洗手长台','洗手长台','菜箱斜架','木箱','木箱','手推车'],wall=1,g=3.2)
for i in G('洗车的棚，一次洗一辆'):shelter(i,'洗车的棚','洗巴士','洗车的阿姨','一次洗一辆，洗完的那辆会骄傲一整个早上。',['水沟里有一片枫叶，绕着排水口转'],['洗衣槽','水桶和浇壶','地上的水沟'] if '地上的水沟' in KS else ['洗衣槽','水桶和浇壶'],wall=2,g=4)
for n,i in enumerate(G(use='',kind='canopy')):
    q=[('村口的长棚','聊天的老人','下午三点以后，这里没有空位。',['木长凳','木长凳','棋桌','小圆桌']),('等船的棚','等船的人','船晚了，就把昨天的事再讲一次。',['木长凳','木长凳','水桶和浇壶']),('看花的棚','散步的人','花开的时候坐满人，花谢了坐一只猫。',['木长凳','木长凳'])][n];shelter(i,q[0],'歇脚',q[1],q[2],[tl(REG[i])],q[3],g=3.4)
# 露天车位的平台：樱花小镇 17298
i=G(kind='pdeck')[0];b=shelter(i,'树下的停车平台','停车','来看花的人','停好车先抬头，再下车。',['车顶上的花瓣，看得出停了几天'],(),g=7.5,flr='slab');r=b.parts[i,0]
b.f['rooms'][0].update(k='ware',items=[('G','汽车',7,4,2.75,10.4,'S',[1.4,1.0,r[2]-r[0]-1.4,r[3]-r[1]-1.0],((3,0),(3,1),(3,2),(3,3)),1)]);b.see=[]
for n,i in enumerate(G('路边的凉亭')):shelter(i,'路边的凉亭','歇脚','走路的人',['走到这里，刚好走累。','凉亭是修路剩下的木头盖的。','雨下多久，故事就讲多久。'][n],[tl(REG[i])],[],g=2.3,rn='坐着看路的地方');b=lao.ALL['路边的凉亭 %d'%i];r=b.parts[i,0];b.f['rooms'][0]['items']=[P('木长凳',1.6,r[3]-r[1]-.5,'S'),P('木长凳',3.3,r[3]-r[1]-.5,'S'),P('木长凳',.45,2.6,'E')]
for n,i in enumerate(G('避雨的长棚')):shelter(i,'避雨的长棚','避雨','谁都可以',['雨停了，还是有人不想走。','单车也可以进来。'][n],[tl(REG[i])],['木长凳','木长凳','柴堆'],wall=2,g=2.8)
for n,i in enumerate(G('采茶人歇脚的茶棚')):shelter(i,'采茶人歇脚的茶棚','歇脚','采茶的人',['第一泡给土地，第二泡给自己。','茶叶在竹匾里晒太阳，人在棚里躲太阳。','草帽挂成一排，都长得一样，都没拿错。','唱歌的那个人，采得最慢。'][n],[tl(REG[i])],['长饭桌和长凳','竹匾架','木长凳','水缸'],wall=1,g=2.9,flr='plank')
for i in G('货运线等车的小棚'):shelter(i,'货运线等车的小棚','等货车','盐田的工人','只有三个人会在这里等车，三个人都认识。',[tl(REG[i])],['木长凳','木箱'],wall=2,g=3)
# —— 进站口：左边买票，右边候车，走过中间就是站台 ——
GQ=['左手给票，右手给糖，是这一站的规矩。','验票的剪刀，剪出来的洞是一片叶子。','赶车的人从这里跑过去，等人的人从这里走回来。','晚来的人，伯伯会替他把门多开十秒。']
for n,i in enumerate(G('进站口：左边买票，里面候车，过了验票口就是站台')):
    r_=Pq[i]['parts'][0];b=shelter(i,'进站口','买票和进站','剪票的人',GQ[n%4],[tl(REG[i])],[],g=2.6,rn='验票口');r=b.parts[i,0];s=REG[i];c=b.S['d'][n%len(b.S['d'])]
    b.ex+=[bx([-1.75,.9,-1.55,1.9],0,1.0,'v:'+c),bx([1.55,.9,1.75,1.9],0,1.0,'v:'+c),bx([-.1,.9,.1,1.9],0,1.0,'v:'+c),*[bx([x-.45,1.35,x+.45,1.4],.75,.07,'m:#c2a052') for x in(-.55,.55)],dict(k='box',r=[-1.4,r[1]-.05,1.4,r[1]+.03],z=2.75,h=.36,m='v:'+c)]
# —— 厕所 ——
WCQ=['给翅膀大的人的那一间，门有两米宽。','小孩的洗手台低一截，有一张小凳子。','镜子挂得有高有矮，每个人都照得到。','天窗开着，听得见鸟。']
def toil(i,nm,ln,face=0):
    b=new(i,nm,'厕所','来来往往的人，和早晚各扫一次的阿姨',ln,[{'沙':'水龙头旁边写着用画的：一滴水','雪':'水管包着厚厚的草绳，怕冻','岛':'洗手的水直接流去浇花'}.get(REG[i],'窗台上永远有一小瓶野花')],win=(.6,.45,2.1,'cross'),gap=2.6,front=0);body(b);posts(b);r=I(b);W,D=r[2]-r[0],r[3]-r[1];b.floor(min(3.2,ea(i)),'tile','beam');t=.12
    cw=1.75;wd=2.1 if W>4.4 else 1.75;c=max(1,int((W-wd)/1.17));NN=['小孩的一间','一间','一间 二','一间 三','一间 四','一间 五']
    b.rm('洗脸和洗手的地方' if face else '洗手的地方','wc',[r[0],r[1],r[2],r[3]-cw-.15],(['洗手长台','洗手长台','镜台','木长凳'] if face else ['小洗手盆','小洗手盆'] if W<4.4 else ['洗手台','洗手台']),opt=1,nofill=1)
    b.row([r[0],r[3]-cw,r[2],r[3]],'u','S',[('翅膀大的人用的一间','wc',wd,['马桶','小洗手盆'],dict(dw=1.1))]+[(NN[k],'wc',None,['马桶'],dict(dw=.8)) for k in range(c)],two=0)
    fdoor(b,0,1.2,2.15);b.ex+=porchlet(b,b.du,1.7)+[pv(*yd(b,2.4,.4))];look(b,[(0,b.f['rooms'][0]['n'])],[yd(b,3,1)]);return b
for n,i in enumerate(G('厕所，有给小孩和翅膀大的人用的隔间')):toil(i,'小站的厕所',WCQ[n%4])
for n,i in enumerate(G('厕所和洗脸的地方，有给小孩和翅膀大的人用的隔间')):toil(i,'休息站的厕所',['开了一夜车的人，在这里把脸洗回来。','热水是真的热。','毛巾挂在外面晒，一排像旗子。','洗手的水声，盖过了大笑的声音。','有一格的门上，画了一只很小的狐狸。','五格都干净，所以没有人记得哪一格好。'][n],1)
for i in G('厕所'):toil(i,'渡口的厕所','等船的人都会来一次，不一定是要上厕所。')
# —— 休息站：司机的小屋和吃饭的大厅 ——
for n,i in enumerate(G('司机休息的小屋，六张床，闹钟由掌柜负责')):
    b=one(i,'司机休息的小屋','睡觉','开长途的人',['闹钟响以前，掌柜先来敲门，很轻。','六张床，六种打呼。','靴子放门口，梦放枕头下。','被子一人一条，颜色都不同，好认。','窗帘很厚，白天也是晚上。','床头的灯很暗，刚好看完一封信。'][n],[tl(REG[i])],'六张床的房间','dorm',lambda b,r:[P('上下铺',.0,.0,'E') if 0 else '上下铺','上下铺','上下铺','挂衣钩和鞋','小铁炉'],win=(.8,.8,1.2,'cross'));b.ex+=porchlet(b,b.du,1.5)
RS=dict(精=('林中休息站','菜单只有四样，全部是汤。',['熬汤的锅从来没有熄过火','屋子中间那盆小树，是开张那天种的，已经碰到梁了'],['大灶台','面案和汤锅','酱缸排']),海=('望海休息站','窗户朝海，司机都坐同一边。',['玻璃上有鼻子印，高的矮的都有','卖得最好的是鱼汤和一杯看海的茶'],['大灶台','冰台','冰箱']),雪=('风雪休息站','炉子在正中间，雪大的日子，陌生人坐成一圈。',['炉边烤着一排手套，走的时候各拿各的','门有两道，先关一道，再开一道'],['大灶台','面案和汤锅','柴堆']),云=('半云休息站','窗外常常是一片白，所以大家只好看着对方。',['本子上记着哪一天看得见山','汤碗特别厚，山上冷得快'],['大灶台','面案和汤锅']),旧=('紫潮休息站','石楠开的时候，山坡是紫的，派也是紫的。',['蓝莓派切八块，最后一块永远要猜拳','椅垫的紫色晒浅了一半'],['大烤炉','揉面台','面包斜架']),坡=('紫潮休息站','石楠开的时候，山坡是紫的，派也是紫的。',['蓝莓派切八块，最后一块永远要猜拳','椅垫的紫色晒浅了一半'],['大烤炉','揉面台','面包斜架']),沙=('紫潮休息站','石楠开的时候，山坡是紫的，派也是紫的。',['蓝莓派切八块，最后一块永远要猜拳'],['大烤炉','揉面台','面包斜架']),樱=('枫影休息站','吃面不准说话，因为面会糊。',['汤一直滚，锅盖一直跳','柜台的木头被手肘磨出一排凹痕'],['面案和汤锅','面案和汤锅','大灶台']))
for use in('吃饭的大厅，菜单只有四样，全部是汤','吃饭的大厅，窗户朝海','吃饭的大厅，炉子在正中间','吃饭的大厅，窗外常常是一片白','吃饭的大厅，卖蓝莓派','吃面的大厅，汤一直滚着'):
    i=G(use)[0];s=REG[i];nm=Pq[i]['name'];q=next(v for v in RS.values() if v[0]==nm)
    b=new(i,nm,'吃饭和歇脚','掌柜、煮汤的师傅，和一路开车过来的人',q[1],q[2],gap=1.35 if s!='雪' else 2.2,win=(1.7,1.6,.75,'shop' if s not in JP else 'lat') if s!='雪' else S_['雪']['win']);body(b);posts(b,g=3);r=I(b);W=r[2]-r[0];D=r[3]-r[1];b.floor(3.2,b.S['fl'],'truss' if b.M[0]['roof']['k']=='gable' else 'beam');kd=3.3;h=[r[0],r[1],r[2]-5.2,r[3]-kd-.15];jp=s in JP
    TB='长饭桌和长凳' if not jp else '长餐桌';nx=int((h[2]-h[0]-2)/3.3);mid=(h[0]+h[2])/2-r[0];hw=h[2]-h[0];it=[('G',TB,nx,2,3.3,3.1,'S',[1.0,1.4,hw-1.0,h[3]-h[1]-.8],tuple((c,k) for c in range(nx) for k in(0,1) if abs(1.0+(hw-2)/2+(c-(nx-1)/2)*3.3-(b.o.get('dd',hw/2)))<1.2),1)]
    if s=='雪':it+=[P('瓷砖炉',hw/2-.4,3.9,'S'),P('瓷砖炉',hw/2+.45,3.9,'S'),'挂衣钩和鞋','挂衣钩和鞋','雪橇']
    elif s=='精':it+=['花草台','柴堆','小铁炉']
    elif s=='海':it+=['望远镜','热饮车','报纸架']
    elif s=='云':it+=['望远镜','小铁炉','热饮车']
    elif jp:it+=['茶水台','伞架']
    else:it+=['点心玻璃柜','热饮车','报纸架']
    b.rm('吃饭的大厅','hall',h,it,opt=1,nofill=1);x=h[2]+.15
    b.rm('卖路上吃的东西','shop',[x,r[1],r[2],r[3]-kd-.15],['柜台·sweet','货架·jars','货架·bread' if '货架·bread' in KS else '货架·home','冰淇淋柜','报纸架'],opt=1,nofill=1);b.d(h[2]+.075,(h[1]+h[3])/2,1.8,2.4,kind='open')
    b.row([r[0],r[3]-kd,r[2],r[3]],'u','S',[('厨房','kitchen',W*.42,q[3]+['备菜台','灶台和水槽','碗柜','冰箱']),('放菜和面粉的房间','store',3.0,['架子·jars','菜箱斜架','麻袋']),('掌柜睡觉的房间','bed1',3.6,['单人床','衣柜','写字桌']),('洗澡间','bath',2.2,['马桶','洗手台','淋浴']),('记账和放钥匙的房间','work',None,['写字桌','保险柜','钥匙墙'])],two=0)
    fdoor(b,(h[0]+h[2])/2,1.8,2.35,kind='glass');chim(b,0,r[0]+4,r[3]-1.6 if b.M[0]['roof']['k']=='flat' else (r[1]+r[3])/2+1.4,1.0);b.ex+=porchlet(b,b.du,3.2)+[pv(*yd(b,4,1))];look(b,[(0,'吃饭的大厅'),(0,'卖路上吃的东西'),(0,'厨房')],[yd(b,8,3)],k=.72)
for n,i in enumerate(G('司机休息室：六张床、一口大锅、一块写着明早谁开哪一班的黑板')):
    b=new(i,'巴士司机休息室','司机歇脚','开巴士的人',['明早谁开哪一班，今晚猜拳决定。','锅里的汤，早班的人喝浓的，晚班的人喝淡的。','黑板角落的小狗，画了三年，每天长一点。'][n],[tl(REG[i])]);body(b);posts(b);r=I(b);b.floor(3.2,b.S['fl'],'beam');x=r[0]+4.3 if n%2==0 else r[2]-4.3;A,C=([r[0],r[1],x-.07,r[3]],[x+.08,r[1],r[2],r[3]]) if n%2==0 else ([x+.08,r[1],r[2],r[3]],[r[0],r[1],x-.07,r[3]])
    b.rm('六张床的房间','dorm',A,['上下铺','上下铺','上下铺','挂衣钩和鞋'],opt=1,nofill=1,win=(.7,.6,1.6,'cross'));b.rm('喝汤和看黑板的地方','living',C,['短灶台','黑板','长饭桌和长凳','碗柜','扶手椅'],opt=1,nofill=1);b.d(x,(r[1]+r[3])/2);fdoor(b,(C[0]+C[2])/2);b.ex+=porchlet(b,b.du)+[pv(*yd(b))];look(b,[(0,'喝汤和看黑板的地方')],[yd(b,4,2)])
# ———— 水、电、海上的小机房 ————
HI=(.7,.45,2.35,'cross')
def mach(i,nm,use,who,ln,tr,rn,items,door=(1.8,2.35,'double'),kind='work',**o):
    o.setdefault('shut',None)
    return one(i,nm,use,who,ln,tr+[T1(i)[1]],rn,kind,items,door=door,fl=o.pop('fl','slab'),**o)
for n,i in enumerate(G('海缆登陆小屋')):mach(i,'海缆登陆小屋','海底电缆上岸','巡线的人，一个月来一次',['隔着海的人说话，声音从这间屋子底下经过。','电缆比手臂粗，摸起来有一点温。','巡线的人进来先说一声“喂”。','下面那一根，通到最远的那座岛。','墙上的灯是绿的，就表示两边都有人在讲话。'][n%5],['地板的铁盖上刻着一条鱼'],'电缆上岸的屋',['仪表柜','仪表柜','变压器','圆凳','守夜灯架'],door=(1.1,2.1,None),win=HI)
one_=lambda use,nm,u,who,ln,tr,rn,it,**o:mach(G(use)[0],nm,u,who,ln,[tr],rn,it,**o)
one_('海里来的电在这里换成地上的电线','海底电缆登岸房','变电','巡线的人','海里的电是安静的，上了岸才开始嗡嗡叫。','进门的垫子是一段旧电缆的皮','换电的屋',['变压器','仪表柜','工具墙'])
one_('两地之间的电话和电灯都从这间屋子经过','海缆房','电话和电','住在海缆屿的两个人','全世界最长的一句悄悄话，从这里过去。','两张椅子，一张对着东边，一张对着西边','电缆的大间',['仪表柜','仪表柜','仪表柜','变压器','控制台','发电机','写字桌','短床'])
one_('海底电缆从这里上岸，埋在一条石头路底下。','白鹤滨海变电站','变电','值班的老师傅','他把开关擦得很亮，说电也喜欢干净。','门口那条石头路，中间一排石板比较新','换电的大间',['变压器','变压器','仪表柜','仪表柜','工具墙'])
one_('给整个厂供电的变电房','厂里的变电房','变电','厂里的电工','他一拉闸，整座工厂都会看他。','墙上画着一只被电到的猫，提醒大家','换电的大间',[P('变压器',4,4),P('变压器',9.5,4),P('变压器',15,4),P('变压器',4,9.5),P('变压器',9.5,9.5),P('变压器',15,9.5),'仪表柜','仪表柜','仪表柜','仪表柜','控制台','工具墙'],door=(2.8,2.7,'double'))
one_('白天存起来的电，晚上再放出去','蓄电房','存电','扫沙的人','把太阳放在盒子里，晚上再拿出来。','数字最高的那天，墙上画了一个太阳','放电池的大间',[('G','充电架',3,5,4.2,2.3,'S',[1.5,2.5,12.6,13.5],(),1),'仪表柜','仪表柜','变压器'],door=(2.0,2.4,'double'))
i=G(name='扫沙屋')[0];home(i,'扫沙屋','扫沙的两个人','沙子每天早上要扫一次，不扫就少一半电。',['门边一排扫把，磨得最短的那把最好用','今天扫了几块板，画在墙上，一块一笔'],own=['竹扫帚和叶篓'],beds=2)
one_('三台水轮机，平常只开两台','发电站','发电','三个值班的人','第三台不是坏的，是在等春天的雪水。','地板一直在轻轻抖，杯子要放在布上','水轮机的大厅',[P('水轮机',5,6),P('水轮机',12.5,6),P('水轮机',20,6),'控制台','控制台','仪表柜','仪表柜','仪表柜','工具墙'],door=(3.0,2.9,'double'),win=(1.6,3.6,1.6,'arch'),H=(6.0,)) if 0 else None
def highhall(i,nm,use,who,ln,tr,rn,items,H=None,side=None,door=(3.2,3.4,'gate'),win=None,ceil='truss',fl='slab',look_=.8,yard_=6,**o):
    "一个高大的厂房；side=[(名,类,宽,家具)…] 是后面或旁边的小房间"
    b=new(i,nm,use,who,ln,tr,gap=o.pop('gap',2.6),win=win or (1.8,min(2.4,ea(i)-2.1),min(1.7,ea(i)*.42),'glass'),glassframe='m:#4f6a62',shut=None,**o);body(b);posts(b);r=I(b);H=ea(i);door=(door[0],min(door[1],H-.4),*door[2:])
    b.floor(H,fl,ceil,ms=None);q=list(r)
    if side:
        w=side[0];L=side[1];q[2]=r[2]-w-.15;b.row([r[2]-w,r[1],r[2],r[3]],'v','W',L,two=0)
        for m in b.f['rooms']:m['ch']=min(3.2,H);m['nofill']=1
        for m in b.f['rooms'][-len(L):]:m['win']=(1.1,1.4,.95,'cross')
    b.rm(rn,'ware',q,items(b,q) if callable(items) else items,opt=1,nofill=1);fdoor(b,(q[0]+q[2])/2,*door);m_=b.f['rooms'][-1];A_=(q[2]-q[0])*(q[3]-q[1]);m_.update(lg=11 if A_>900 else 7,lh=min(H-.8,5.4) if H>5 else 3.0) if A_>150 else None
    b.ex+=[pv(*yd(b,yard_,1))];look(b,[(0,rn)]+([(0,side[1][0][0])] if side else []),[yd(b,yard_+3,2)],k=look_)
    for n in range(1,len(Pq[i]['parts'])):
        at_=None;w_r,F_,d_=wingrect(b,n)
        if side and F_=='E' and d_:c_=[(max(d_[0],m['r'][1])+min(d_[1],m['r'][3]))/2 for m in b.f['rooms'] if m['k'] not in('wc','bath') and m['r'][0]>q[2] and min(d_[1],m['r'][3])-max(d_[0],m['r'][1])>1.2];at_=c_[-1] if c_ else None
        wing(b,['放零件的房间','歇脚的房间','放料的房间'][n%3-1],'store',['货架·iron','架子·iron','木箱','工具墙'],n=n,at=at_)
    return b
DUO=lambda *L:list(L)
highhall(G('三台水轮机，平常只开两台')[0],'发电站','发电','三个值班的人','第三台不是坏的，是在等春天的雪水。',['地板一直在轻轻抖，杯子要放在布上'],'水轮机的大厅',lambda b,q:[P('水轮机',(q[2]-q[0])*(k+.5)/3,(q[3]-q[1])*.52) for k in range(3)]+['控制台','控制台','仪表柜','仪表柜','仪表柜','工具墙'],side=(4.2,[('看数字的房间','work',5.0,['控制台','写字桌','档案柜']),('厕所','wc',1.6,['马桶','小洗手盆']),('歇脚的房间','living',None,['短灶台','小饭桌','扶手椅'])]))
# —— 污水处理 ——
i=G(name='进水房')[0];b=highhall(i,'进水房','污水处理','值班的叔叔','捞起来的鞋子排在窗台上，等人来认。',['窗台上左脚的鞋比右脚多'],'捞东西的大间',lambda b,q:[P('沉水的池子',3,3.4),P('沉水的池子',3,6.6),P('沉水的池子',3,9.8),P('水泵',7.4,3.4),P('水泵',7.4,6.6),P('水泵',7.4,9.8),'仪表柜','仪表柜','工具墙','手推车','旧东西架'],side=(4.6,[('看水的房间','work',4.6,['控制台','写字桌','档案柜']),('厕所','wc',1.6,['马桶','小洗手盆']),('换靴子的房间','store',None,['鞋架','衣帽架','洗手长台'])]))
i=G(name='压渣房')[0];highhall(i,'压渣房','污水处理','两个力气很大的人','压干的沙子可以铺路，压干的布可以塞枕头，她是开玩笑的。',['压实机上贴了一张小狗的画，因为它咬得很用力'],'压干东西的大间',['压实机','压实机','分拣的传送带','手推车','桶堆','洗手长台','工具墙'],H=3.2)
i=G(name='发酵罐')[0]
def tank(i,nm,use,ln,tr,H,rn,items,walls,metal=1,door_=1):
    b=new(i,nm,use,'巡管子的人',ln,[tr]);b.wall=walls;m=body(b)[0];m['roof']['m']=walls;r=m['r'];R_=(r[2]-r[0])/2;cu,cv=(r[0]+r[2])/2,(r[1]+r[3])/2;I_=R_-.4;b.floor(3.2,'slab','flat');b.rm(rn,'ware',[cu-I_,cv-I_,cu+I_,cv+I_],items(cu,cv,I_),round=24,nofill=1,nowin=1,opt=1);b.d(cu,cv-R_+.2,1.1,2.15)
    e=Hq[i][3];b.ex+=[pv(cu-1.6,cv-R_-3,cu+1.6,cv-R_+.3)]+[dict(k='cyl',u=cu,v=cv,z=z,r=R_+.05,r2=R_+.05,h=.12,m='m:#7f8f8a',n=40) for z in [k*1.5+1.2 for k in range(int((e-1)/1.5))] if z>2.4]
    for k in range(int(e/.35)):a=.55;b.ex.append(rod([cu+(R_+.12)*math.sin(a),cv-(R_+.12)*math.cos(a),k*.35+.3],[cu+(R_+.12)*math.sin(a+.45/R_),cv-(R_+.12)*math.cos(a+.45/R_),k*.35+.3],.022,'m:#4a5254'))
    look(b,[(0,rn,dict(p=(cu+.3,cv-I_+.4,2.2),t=(cu,cv+I_*.6,1.0),f=86))],[[cu-2,cv-R_-5,cu+2,cv-R_]]);return b
tank(i,'发酵罐','污水处理','里面咕噜咕噜，像肚子饿，冒出来的气拿去发电。','听罐子的声音，好的那天墙上画一个笑脸',6.2,'罐子底下看管子的一圈',lambda u,v,I_:[('A','桶堆',u-1.2,v,'S'),('A','桶堆',u+1.2,v,'S'),('A','水泵',u-4,v+.6,'E'),('A','水泵',u+4,v+.6,'W'),('A','仪表柜',u,v+I_-1.1,'S')],'#cfd6cd')
i=G('存气的球')[0];tank(i,'存气的球','存气','球鼓起来的日子，全镇的灯都特别亮。','外面画了一条线，气有多满看线就知道',3.2,'看气表的小间',lambda u,v,I_:[('A','仪表柜',u,v+I_-1.0,'S'),('A','圆凳',u-1,v,'S')],'#e6dfcf')
i=G(name='化验室')[0];b=two(i,'化验室','验水的两位老师和一缸金鱼','鱼没事，水就没事。',['金鱼有名字，叫“合格”和“再等等”','每只瓶子上画着是哪一条河的水'],('验水的大间','work',['实验台','实验台','实验台','药柜','鱼缸柜','鱼缸柜','洗手长台']),('放瓶子的小间','store',['架子·glass','架子·jars']),[('看本子的房间','study',None,['写字桌','档案柜','书架']),bath(),('开会和吃饭的房间','living',None,['大圆桌','热饮车'])],use='化验室')
one_('三格地下池，粪水先在里面沉三天','三格池的小屋','污水处理','每三天来一次的人','第一格最浑，第三格能看见自己的脸。','门口放着一瓶薄荷油，进去前抹在鼻子下面','看池子的屋',['沉水的池子','仪表柜','水桶和浇壶'])
one_('渗水处理间。池子里的黑水在这里过滤，干净了才送去污水处理中心','渗水处理间','污水处理','值班的姐姐','黑的进来，黄的出去，明天再洗一次就透明了。','三只玻璃瓶排在窗边，从黑到清','过滤的大间',['沉水的池子','沉水的池子','水泵','桶堆','仪表柜','工具墙','写字桌'])
i=G('洗车身和喷漆的水先在这里洗干净，再流去污水处理厂')[0];b=one(i,'废水预处理房','污水处理','三个穿长靴的人','今天的水是蓝的，因为今天喷蓝色。',['墙上一排小瓶，每种车漆的颜色一瓶'],'洗水的大间','ware',lambda b,r:[('G','沉水的池子',4,3,5.4,5.2,'S',[2,3,r[2]-r[0]-6,r[3]-r[1]-4],(),1),P('水泵',-1.2,5),P('水泵',-1.2,9),P('水泵',-1.2,13),'仪表柜','仪表柜','仪表柜','桶堆','桶堆','控制台','工具墙'],door=(2.8,2.7,'double'),fl='slab',win=(1.2,.5,2.35,'glass'))
# —— 净水 ——
i=G(name='分水房')[0];one(i,'分水房','分水','看水的人','一条水变三条：一条给镇上，一条给车站，一条给过海的火车。',['三只轮子漆成三个颜色，最小的给火车'],'分水的大间','work',['水泵','水泵','水泵','仪表柜','仪表柜','工具墙'],door=(1.8,2.3,'double'),fl='slab')
i=G('半埋在坡里的清水池，水从这里自己流下山，不用泵')[0];b=one(i,'清水池','存水','看水的人','水从这里自己走下山，不用人推。',['进去说话会有回音，大家都忍不住喊一声'],'看水面的地方','work',lambda b,r:[P('沉水的池子',3.4,8),P('沉水的池子',7.2,8),P('沉水的池子',11,8),P('沉水的池子',3.4,10.6),P('沉水的池子',7.2,10.6),P('沉水的池子',11,10.6),'仪表柜','守夜灯架','木长凳'],door=(1.6,2.3,'double'),fl='slab',ro=dict(nowin=1),walls=['s:#9a9490'],roof=('gable',Hq[i][4]-Hq[i][3],'#9fb06a','u',.6))
i=G('守水的人住的小屋')[0];hutx([i],'守水人的小屋','住处','守水的人','他的茶是全岛最好喝的，因为水是第一口。','住的一间',lambda b,n:[sml(b),'短灶台','小圆桌','水缸'],['门口的石头杯子谁都可以用'])
one_('水在这里' ,'','','','','','',[]) if 0 else None
home(G('看水位的小屋')[0],'看水位的小屋','记水位的一家三口','孩子学会的第一个数字，是河的高度。',['门框上的刻度是河水的，不是孩子的'],own=['自己画潮水线的圆筒'],beds=2)
# —— 灯塔旁边 ——
LQ=[('海鸟撞上玻璃的晚上，全家都会起来。',['墙上钉着捡到的第一百根羽毛']),('雪大的日子，灯照出去只有五米，还是要点。',['门前绑着一条通到塔下的绳子，雪大时摸着走']),('信一个月来一次，读完要读第二遍。',['晒衣服的绳子特别粗，因为风']),('他的爸爸、他的爷爷，都住过这张床。',['床头刻着三代人的名字缩成的小记号']),('夏天看船，冬天看云。',['窗台上排着孩子捡的浮木']),('一家人的时钟，就是那盏灯。',['吃饭的位置正好看见塔门'])]
for n,i in enumerate(sorted(G('守灯人的家'))):home(i,'守灯人的家',['守灯的夫妻和女儿','守灯人和他的哥哥','守灯的夫妻','守灯人一家四口','守灯的奶奶和孙女','守灯人和一只瘸腿的海鸥'][n],*LQ[n],own=[['望远镜'],['挂衣钩和鞋'],['收音机和天线桌'],['船模和海图桌'],['救生圈和船钟架'],['守夜灯架']][n],beds=2)
one_('存灯芯和旧镜片的屋子','存灯芯和旧镜片的屋子','放灯具','守灯人','旧镜片舍不得丢，晴天拿出来，屋里全是彩虹。','地上有一道固定的彩虹印子，下午两点出现','放灯具的大间',['旧的灯塔镜片','旧的灯塔镜片','架子·lamp','架子·lamp','玻璃灯架','木箱'],door=(1.4,2.2,'double'))
one_('雾笛房','雾笛房','雾天响的大喇叭','守灯人','雾笛一响，全村的狗跟着唱。','耳塞挂在门边，一共四副','放雾笛的大间',['发电机','桶堆','仪表柜','工具墙','圆凳'],door=(1.6,2.3,'double'),win=HI)
b=lao.ALL[[k for k in lao.ALL if k.startswith('雾笛房')][0]];z=Hq[b.id][4]
for x in(-.55,.55):
    b.ex+=[bx([x-.3,2.6,x+.3,3.4],z-.4,.9,'m:#4a5254')]+[rod([x,2.8-k*.3,z+.3+k*.05],[x,2.5-k*.3-.02,z+.35+k*.05],.09+.05*k+.012*k*k,'m:#b8483c') for k in range(5)]+[rod([x,1.3-.02,z+.55],[x,1.27,z+.55],.36,'#3a2c2a')]
one_('敲雾钟的棚子','敲雾钟的棚子','雾天敲钟','守灯人的哥哥','雾天每两分钟敲一下，他一边敲一边背诗。','钟绳的握把包着旧毛衣的袖子','敲钟的地方',['吊钟和绳','木长凳'],door=(1.8,2.4,'open'))
i=G('等船的小屋')[0];hutx([i],'等船的小屋','等船','去岛上送信的人','船晚了，就把信先念给炉子听。','等船的一间',lambda b,n:['小铁炉','木长凳','木长凳','小饭桌','报纸架','救生圈和船钟架'],['窗玻璃上刮了一小块干净的，用来看船'],kind='hall')
# ———————— 第三批：没有名字的小棚、小店、车站、避险屋、办公室 ————————
T=.15
def fb(i,nm,use,who,ln,tr,main,L=(),door=(1.2,2.15,'double'),side=0,bd=2.7,wg=None,du=None,H=None,fl=None,ceil='beam',porch=1,yard_=4,see=None,roof=None,walls=None,main_o={},wing_o={},**o):
    "一间大的在前面，小房间排在后面（浅的房子排在旁边）；wg=[(名,类,家具)…] 是旁边接出去的部分"
    b=new(i,nm,use,who,ln,tr,**o);body(b,walls,roof=roof);posts(b);r=I(b);W,D=r[2]-r[0],r[3]-r[1];side=3.5 if L and not side and sum(x[2] or 2.4 for x in L)+T*len(L)>W+.6 else side;b.floor(H or min(3.2,ea(i)),fl or b.S['fl'],ceil);du_=0
    if not L:m=r
    elif side:
        m=[r[0],r[1],r[2]-abs(side)-T,r[3]] if side>0 else [r[0]-side+T,r[1],r[2],r[3]];q=[r[2]-side,r[1],r[2],r[3]] if side>0 else [r[0],r[1],r[0]-side,r[3]];b.row(q,'v','W' if side>0 else 'E',list(L),two=0);du_=(m[0]+m[2])/2
    else:m=[r[0],r[1],r[2],r[3]-bd-T];b.row([r[0],r[3]-bd,r[2],r[3]],'u','S',list(L),two=0)
    b.rm(main[0],main[1],m,main[2](b,m) if callable(main[2]) else main[2],opt=1,nofill=1,**main_o);fdoor(b,du_ if du is None else du,*door)
    for n,g in enumerate(wg or [('放东西的小间','store',['木箱','架子'])]*(len(Pq[i]['parts'])-1)):wing(b,*g[:3],n=n+1,**(g[3] if len(g)>3 else {}))
    if porch:b.ex+=porchlet(b,b.du,max(1.9,door[0]+.8))
    b.ex+=[pv(*yd(b,yard_,1))];look(b,[(0,main[0])]+[(0,x) for x in (see or [])],[yd(b,yard_+2,2)]);return b
wc_=lambda w=1.4:('厕所','wc',w,['马桶','小洗手盆'])
# 没有名字的小棚：按大小和地方给一件事做
SH={13255:('晒鱼网的屋子','补网的老伯','破的网比新的网会抓鱼，他说的。','挂网和补网的地方',['挂着补的渔网','浮球和网','绳卷','木长凳']),13289:('放柴和蘑菇筐的小棚','采蘑菇的人','认得的才采，不认得的跟它打个招呼。','放柴和筐的地方',['柴堆','篮子堆','竹匾架','木长凳']),13264:('放麦袋和秤的小棚','两家人合用','秤有点偏，两家都知道，所以很公平。','放麦袋的地方',['麦袋堆','磅秤','手推车']),13226:('放潜水衣的小棚','赶海的姐妹','冷的日子，潜水衣自己站着。','放潜水衣的地方',['挂着的潜水衣和水桶','浮球和网','木长凳']),13223:('修篱笆的小棚','修篱笆的人','每一段篱笆都在等下一头牛。','放木桩和工具的地方',['工具墙','木料架','木箱']),13217:('稻草人过冬的小棚','做稻草人的人','冬天稻草人站在里面，门关着，怕吓到人。','稻草人过冬的地方',['干草堆','衣帽架','木箱']),16581:('放风铃材料的小棚','捡贝壳的人','会响的贝壳要晒三天。','放贝壳和线的地方',['架子·jars','工作台·rope','木长凳']),13214:('放蜜桶的小棚','养蜂的人','走路要慢，说话要轻，蜜蜂在算账。','放蜜桶的地方',['摇蜜的木桶','架子·jars','木箱']),13243:('放灯油和渔火的小棚','出夜海的人','天黑前点好，挂到船上，海就近一点。','放灯和油的地方',['玻璃灯架','坛子','绳卷']),
9867:('放椰子的小棚','隔壁的一家人','椰子滚走了，会自己滚回海边。','放椰子的地方',['篮子堆','架子·basket']),9880:('放浪板的小棚','两个冲浪的朋友','浪大的日子，这里是空的。','放浪板的地方',['浪板架']),9894:('放渔具的小棚','一位老渔夫','鱼钩按鱼的脾气分类。','放渔具的地方',['鱼竿架','木箱']),9904:('放扫帚和水桶的小棚','扫沙滩的人','每天早上，沙滩是新的。','放扫帚和水桶的地方',['竹扫帚和叶篓','水桶和浇壶'])}
for i,(nm,who,ln,rn,it) in SH.items():
    G_=[j for j in IDS if j==i];DONE.add(i);one(i,nm,'放东西',who,ln,[T1(i)[1]],rn,'store',it,door=(1.5,2.1,'double') if Pq[i]['parts'][0]['w']>5 else (1.0,2.05,None),win=(.6,.6,1.45,'cross'))
def D_(i):DONE.add(i);return i
b=shelter(D_(17275),'放单车的小棚','放单车','上山的人','单车在这里等人，人在山上不想下来。',['柱子上绑着一只忘了拿的手套'],[P('架起来的单车',1.3,1.2)] if 0 else ['单车'],g=2.2)
# —— 路边的小店：一个窗口、一张长凳、一件拿手的事 ——
def kiosk(i,nm,use,who,ln,tr,rn,items,awn=1,door=(1.0,2.1,'glass'),kind='shop',**o):
    b=one(D_(i),nm,use,who,ln,[tr,T1(i)[1]],rn,kind,items,door=door,win=o.pop('win',(1.35,1.25,.95,'shop')),gap=o.pop('gap',1.7),**o)
    b.ex+=porchlet(b,b.du,2.0);r=b.parts[i,0];y=r[1];sd=-1 if b.du>0 else 1;u=b.du+sd*1.9
    if r[0]+.6<u<r[2]-.4:b.ex.append(dict(k='bench',u=u,v=y-.45))
    return b
kiosk(16629,'热豆汤的小窗口','卖热豆汤','煮豆汤的阿姨','豆子昨晚就泡下去了，你的火车也刚好晚点。','勺子挂在窗边，碗底画着一片叶子','煮豆汤的一间',['柜台·pots','一口灶','架子·jars','圆凳'],kind='kitchen')
kiosk(16641,'晒鱼片的小铺','卖干鱼片和海带','老板和一只很有耐心的猫','猫每天坐在同一个位置，等同一片鱼。','鱼片夹在绳子上，风大的日子会拍手','卖鱼片的一间',['柜台·fish','架子·fish','晾鱼的木架','坛子'])
kiosk(16632,'修单车的小亭','修单车','修车的哥哥','补一个洞，送一句“慢慢骑”。','墙上挂着一排掉下来的铃铛，都没有人来认','修单车的一间',['修单车的架子','工具墙','工具车','圆凳'],door=(1.5,2.2,'double'),kind='work',win=HI)
kiosk(16657,'借雨伞的旧工棚','借雨伞','以前修桥的伯伯','伞借出去，桥就安心了。','墙上还挂着修桥那年的安全帽，一人一顶','借雨伞的一间',['伞架','伞架','短柜台','衣帽架','修到一半的伞架','扶手椅','报纸架'])
kiosk(16644,'称盐和寄盐的窗口','卖盐和寄盐','称盐的婆婆','她抓一把就是半斤，秤是用来给客人看的。','柜台的木头被盐磨得发白','称盐的一间',['柜台·jars','磅秤','麻袋','货架·jars','包裹架'])
kiosk(16635,'换车等候室','等车','换车的人','两条线的车在这里打招呼，差七分钟。','两张时刻表中间，有人画了一只跑步的兔子','等车的一间',['候车长椅','候车长椅','翻牌时刻表','小铁炉','报纸架'],kind='hall')
kiosk(16638,'挡沙的厚墙茶室','喝茶','煮薄荷茶的老板','茶倒得越高，风沙越小。','门口一只大碗，给沙舟的司机洗手','喝茶的一间',['矮桌和坐垫','矮桌和坐垫','坐垫地台','一口灶','坛子','水缸'],kind='living',win=(.6,.9,1.3,'arch'))
kiosk(16647,'等渡轮的茶亭','喝茶等船','泡茶的爷爷','茶凉了，船就到了。','窗边的椅子都朝着水','喝茶的一间',['短灶台','茶罐柜','小圆桌','小圆桌','藤椅','望远镜'],kind='living')
kiosk(16672,'灯塔模型和灯油铺','卖模型和灯油','做模型的夫妻','一屋子灯塔，每一座都会亮，除了最像的那一座。','橱窗里的小灯塔，跟真的那座同一秒亮','卖灯塔的一间',['柜台·lantern','货架·lantern','工作台·lamp','架子·lamp','坛子'])
kiosk(16675,'借雪靴的小店','借雪靴','借靴子的姐姐','靴子还回来的时候是湿的，借出去的时候是暖的。','炉子边一排袜子，谁都可以换','借靴子和烤袜子的一间',['小铁炉','鞋架','鞋架','木长凳','雪橇','短柜台'],win=(1.0,1.0,1.0,'cross'))
kiosk(16599,'试新茶的小店','试茶','茶山的女儿','今年的茶有一点雨的味道，因为四月下得多。','试过的茶叶铺在竹匾里，最后做成枕头','试茶的一间',['柜台·tea','茶罐柜','茶柜和棋盒','围炉和坐垫','竹匾架'])
b=kiosk(16690,'避风的小屋','避风','上山顶的人','墙上写着今天的风有多大，大到一定就写“快进来”。','门把手绑着红布，雾里也找得到','避风的一间',['木长凳','木长凳','小铁炉','气象架','水缸'],kind='hall',door=(1.0,2.05,None),win=(.8,.8,1.2,'cross'))
kiosk(16689,'换车喝热水的小屋','歇脚','在半山换缆车的人','热水不要钱，书看到一半也可以带走，下次带回来。','书里夹着缆车票，都停在好看的那一页','喝热水的一间',['一口灶','水缸','矮书架','小饭桌','窗边坐榻','木长凳'],kind='living',door=(1.0,2.05,None))
i=D_(13180);b=shelter(i,'路边的水果摊','卖水果','果园谷的奶奶','没有人在的时候，钱放在苹果旁边。',['钱罐里常常有人多放，也有人放一颗糖'],['蔬果台','菜箱斜架','菜箱斜架','木箱','磅秤','圆凳'],wall=1,g=3.6)
i=D_(13168);b=fb(i,'雁来船屋','租小船','船屋的老板，会学雁叫','天黑以后不收钱，只要答应慢慢划。',['借船的本子上，回来的时间都写“看完月亮”','桨柄上绑着不同颜色的布，好认'],('放船和借桨的大间','ware',[P('小船和桨',1.4,4.6),P('小船和桨',3.6,4.6),'桨架','短柜台','救生圈和船钟架']),[('烧茶的小间','living',None,['短灶台','圆矮桌','坐垫排'])],door=(2.4,2.4,'double'),bd=2.6)
# —— 小站：中间是穿过去的大厅，前门对着村子，后门就是站台 ——
STN={1930:(0,'半山驿站','站长和两匹退休的驿马','以前这里换马，现在换车，马还是每班都来送。',['大厅的柱子上还钉着拴马的铁环','马槽改成了花槽'],0,('寄邮包的房间','work',['邮局柜台','分信墙','包裹架']),['小铁炉','柴堆'],90.0),
1932:(1,'落羽站','站长和一群不买票的鹅','鹅比旅客先到，也比旅客先走。',['站长的帽子上插着一根羽毛','长椅底下常常有一颗蛋'],1,('放羽毛和鹅食的房间','store',['麻袋','篮子堆','架子·basket']),['花草台'],None),
1934:(0,'东岔口站','站长和卖三明治的小弟','三条路、两条铁路，迷路的人都会来这里问。',['问路的窗口，木头被手指磨出三个方向的凹痕'],0,('换车的人睡一觉的房间','dorm',['墙床','墙床','衣帽架']),['路线图墙','热饮车'],98.0),
1936:(1,'风沙站','站长和扫沙的伯伯','沙子也想搭车，他每天把它们请出去四次。',['门有两道，中间铺着抖沙子的格子','大厅的水缸，谁都可以喝'],1,('避风沙的茶间','living',['一口灶','矮桌和坐垫','坛子']),['水缸','坛子'],94.4),
1938:(0,'西湾站','站长和她的收音机','火车进站的声音，跟浪差不多，要听第二声。',['伞桶里插着三把沙滩伞','地板的缝里永远有一点沙'],0,('放沙滩东西的房间','store',['收好的阳伞和折椅','靠墙的浪板和桨']),['贝壳柜','报纸架'],102.5),
1940:(1,'盐田站','站长，以前是晒盐的','风把盐吹到窗上，他说这是全岛最咸的站。',['每一扇窗的角落都有一点白','长椅给放工的人留了最近门的一张'],0,('放盐袋等货车的房间','store',['麻袋','磅秤','手推车']),['旧东西架'],None),
1942:(0,'渡口站','站长夫妻，一个看火车一个看船','船晚了火车等船，火车晚了船等火车。',['墙上两只钟，一只写着船，一只写着车'],1,('行李换船的房间','work',['行李架','行李秤','行李架']),['船模和海图桌','翻牌时刻表'],None),
1950:(1,'桥头站','站长，修桥的人留下来的','桥修好了，他没有走，因为桥要有人看。',['墙上挂着修桥那年用过的铆钉','窗边的位置看得见整座桥'],1,('桥的老照片房间','hall',['报纸架','小火车台','木长凳']),['镇子模型'],None),
1960:(0,'南灯站','站长和三个轮流来玩的小孩','最后一班车到的时候，灯塔刚好亮。',['大厅的地板有一道光，是灯塔照进来的'],0,('借渔灯的房间','store',['玻璃灯架','架子·lamp']),['望远镜','小火车台'],47.7),
1964:(1,'雪笠站','站长和铲雪的叔叔','雪大的日子，车厢门开了，先进来的是雪。',['炉子上永远有一壶姜茶，杯子自己拿','门边一排雪鞋，都是客人留下来的'],1,('烤火换袜子的房间','living',['围炉和坐垫','挂衣钩和鞋','坐垫排']),['瓷砖炉','柴堆'],None),
35:(0,'茶山站','站长和采茶的人','清早第一班，整节车厢都是新茶的味道。',['采茶的草帽挂在一边，回程再拿'],0,('等车喝茶的房间','living',['茶罐柜','围炉和坐垫','茶水台']),['竹匾架','伞架'],16.2)}
FR_={1930:2,1932:2,1934:0,1936:2,1938:0,1940:0,1942:2,1950:0,1960:0,1964:2,35:2}
for i,(mir,nm,who,ln,tr,typ,sp,own,zp) in STN.items():
    S=S_[REG[i]];o=dict(zfix={i:zp}) if zp else {};b=new(D_(i),nm,'车站',who,ln,tr,t=FR_[i],H=(4.0,3,3),nl=9,**o);body(b);posts(b,g=3.2);r=I(b);p=b.parts[i,1];W=r[2]-r[0];b.floor(3.2,'tile' if S['fl']!='wood' else 'wood','beam');s=REG[i]
    hw=7.45 if typ==0 else 8.1;sg=-1 if mir else 1
    # 大厅：typ 0 在正中，typ 1 靠一边（中间的突出部分两头都通）
    a,c=(-3.75,3.75);h=[a,p[1]+.25,c,p[3]-.25]
    b.rm('穿过去就是站台的大厅','hall',h,[P('候车长椅',h[2]-h[0]-1.0,4.6,'W'),P('候车长椅',h[2]-h[0]-1.0,7.4,'W'),P('售票窗',.55,5.0,'E'),P('翻牌时刻表',.4,8.2,'E')]+own,opt=1,nofill=1,mi=1) if 0 else b.rm('穿过去就是站台的大厅','hall',h,['售票窗','候车长椅','候车长椅','翻牌时刻表']+own+['伞架'],opt=1,nofill=1)
    A=[('站长和卖票的房间','work',4.4,['写字桌','档案柜','钥匙墙','扶手椅','保险柜']),('站长睡一下的房间','bed1',None,['单人床' if s not in JP+'沙' else '单人矮床','小衣柜','短灶台','圆凳'])]
    C=[(sp[0],sp[1],5.6,sp[2]),('翅膀大的人也进得去的厕所','wc',1.8,['马桶','小洗手盆']),('厕所','wc',None,['马桶','小洗手盆'])]
    if typ:C=[(sp[0],sp[1],None,sp[2]),('厕所','wc',1.8,['马桶','洗手台'])];A=[('站长和卖票的房间','work',None,['写字桌','档案柜','钥匙墙','扶手椅']),('放行李的房间','store',2.6,['行李架','行李秤']),('烧水的小间','kitchen',2.2,['短灶台','水缸'])]
    LL=[r[0],r[1],a-T,r[3]];RR=[c+T,r[1],r[2],r[3]];b.row(RR if mir else LL,'v','W' if mir else 'E',A,two=0);b.row(LL if mir else RR,'v','E' if mir else 'W',C,two=0)
    y0,y1=b.parts[i,1][1],b.parts[i,1][3];b.d(0,y0+.12,2.0,2.4,kind='glass');b.d(0,y1-.12,2.0,2.4,kind='glass');b.du=0
    # 后面靠站台的一条长屋檐
    L=r[2]-r[0];pm=S['e'] if S['e'][0]=='v' else 'v:#7a5d42';rf='m:'+b.rf if b.S.get('mt') else 'c:'+S['r'][0] if S.get('th') else RF(b.rf);yb=b.parts[i,0][3]
    b.ex+=[pv(r[0]-1.5,yb,r[2]+1.5,yb+4.2),pv(r[0]-1,y0-4,r[2]+1,b.parts[i,0][1]),dict(k='bench',u=-6 if 1 else 0,v=yb+.5),dict(k='bench',u=6,v=yb+.5),bx([-1.9,y0-.1,1.9,y0-.02],2.75,.5,'v:'+b.col_),cyl(0,y0-.12,3.6,.02,.02,'#f6f0e2')]
    if REG[i] in'叶麦海旧林南':b.ex+=front(b,0)
    look(b,[(0,'穿过去就是站台的大厅'),(0,sp[0])],[[r[0]-3,y0-7,r[2]+3,b.parts[i,0][1]]],k=.85)
# —— 巴士总站 ——
def term(i,nm,who,ln,tr,cafe,own,**o):
    b=new(D_(i),nm,'巴士总站',who,ln,tr,t=o.pop('t',None),win=o.pop('win',(1.6,1.6,.8,'shop')),gap=1.5,nl=12,**o);body(b);posts(b,g=4);r=I(b);W=r[2]-r[0];b.floor(3.2,'tile','beam');x0=r[0]+W*.27;x1=r[2]-W*.27;hh=r[3]-r[1]
    b.rm('候车的大厅','hall',[x0,r[1],x1,r[3]],[('G','候车长椅',2,2,(x1-x0)*.42,2.2,'S',[2.0,2.6,x1-x0-2.0,hh-1.4],(),1),'翻牌时刻表','路线图墙','报纸架','小铁炉' if REG[i]!='海' else '热饮车']+own,opt=1,nofill=1)
    b.row([r[0],r[1],x0-T,r[3]],'v','E',[('卖票和问路的房间','work',3.2,['售票窗','写字桌','档案柜']),('寄放行李的房间','store',None,['寄物柜','寄物柜','行李架','行李秤'])],two=0)
    b.row([x1+T,r[1],r[2],r[3]],'v','W',[(cafe[0],cafe[1],3.9,cafe[2]),('翅膀大的人也进得去的厕所','wc',1.9,['马桶','小洗手盆'],dict(dw=1.1)),('厕所','wc',None,['厕格','厕格','洗手台'])],two=0)
    fdoor(b,0,2.0,2.4,'glass');b.d(-3.2,r[3]+.13,1.6,2.4,kind='glass');b.d(3.2,r[3]+.13,1.6,2.4,kind='glass');b.ex+=porchlet(b,b.du,3.2)+[pv(*yd(b,4,1)),pv(r[0]-1,r[3]+.25,r[2]+1,r[3]+4)];look(b,[(0,'候车的大厅'),(0,cafe[0])],[yd(b,8,3)],k=.72);return b
term(13512,'海边巴士总站','调度的姐姐和六位司机','末班车会等到最后一个从沙滩跑回来的人。',['长椅底下扫出来的沙，每个月倒回海边一次','时刻表旁边画着今天的浪'],('卖汽水和三明治的小店','shop',['柜台·sweet','冰淇淋柜','货架·jars','冷柜']),['收好的阳伞和折椅'])
term(13566,'樱花巴士总站','调度的爷爷，会把名字记住','花季的车慢半小时，是司机自己开慢的。',['车顶扫下来的花瓣装在一只大碗里','老位子上有一个绣着花的坐垫'],('卖花见饭盒的小店','shop',['柜台·bread','茶水台','货架·sweet','冷柜']),['伞架','坐垫排'],win=(1.6,1.6,.8,'lat'))
term(13549,'灯河巴士总站','晚班的司机和修灯的学徒','这里的末班车，比第一班车热闹。',['每一条路线在墙上是一盏颜色不同的灯','长椅的扶手是旧船桨'],('卖鱼丸汤的小卖部','shop',['面摊吧台','大灶台','货架·jars','冷柜']),['灯笼架'],t=2,win=(1.6,1.6,.8,'lat')) if 0 else None
i=D_(16691);fb(i,'等船室','等船，也卖樱花汽水','卖汽水的姐姐','汽水打开的那一声，比船笛先响。',['玻璃瓶的弹珠收在一只大碗里，小孩可以拿一颗','墙上贴着晚点的理由，每次都不一样'],('等船的大间','hall',['候车长椅','候车长椅','船模和海图桌','救生圈和船钟架','伞架']),[('卖樱花汽水的柜台','shop',3.4,['柜台·sweet','冷柜','货架·sweet'],dict(dw=1.4)),wc_(None)],side=3.4,door=(1.6,2.3,'glass'),win=(1.4,1.4,.85,'lat'))
# —— 救援、避险、值班 ——
def safe(i,nm,who,ln,tr,cap,own,L,**o):
    return fb(D_(i),nm,'避险屋',who,ln,tr,(cap[0],'hall',cap[1]+own),L,win=o.pop('win',(1.2,1.0,1.2,'glass')),**o)
safe(13429,'验风避险屋','没有人住，监控站的人每天来看一次','装得下一整列车的人，包括司机的午饭。',['干粮每三个月换一次，换下来的大家一起吃掉','墙上有人写：风，谢谢你让我们认识'],('等风停的大间',['候诊长椅']*5+['小铁炉','小铁炉','长饭桌和长凳']),['一口灶','水缸'],[('放毯子和干粮的房间','store',4.6,['架子·cloth','架子·jars','木箱','箱子堆']),('有人不舒服时躺的房间','bed1',3.2,['单人床','药柜']),('厕所','wc',1.7,['马桶','小洗手盆']),('翅膀大的人也进得去的厕所','wc',2.1,['马桶','小洗手盆']),('放电和灯的房间','store',None,['发电机','仪表柜'])],door=(1.8,2.3,'double'))
safe(13435,'桥救避险屋','救援总站的人','三百条毯子，一条也不能少，少了的那条在小明家。',['小孩的画贴了一整面墙，画的都是火车','蜡笔盒里，蓝色永远最短'],('等车来接的大间',['候诊长椅']*4+['长饭桌和长凳','小铁炉','小朋友圆桌']),['积木架'],[('煮汤的厨房','kitchen',4.4,['大灶台','备菜台','灶台和水槽','碗柜']),('放三百条毯子的房间','store',4.6,['架子·cloth','架子·cloth','架子·cloth','架子·cloth']),('有人不舒服时躺的房间','bed1',3.2,['病床','药柜']),wc_(1.7),('翅膀大的人也进得去的厕所','wc',None,['马桶','小洗手盆'])],door=(1.8,2.3,'double'))
safe(13440,'守潮避险屋','没有人看守','门推得开，灯自己会亮，电话那头有人醒着。',['本子上写着谁来过、天气、一句话','用掉的柴，下一个人补上'],('等潮退的一间',['候诊长椅','候诊长椅','小铁炉','柴堆','长饭桌和长凳']),['写字桌','水缸'],[('放水和毯子的房间','store',4.0,['架子·cloth','架子·jars','木箱']),('四张床的房间','dorm',None,['上下铺','上下铺','挂衣钩和鞋']),wc_(1.7)])
safe(13447,'桥工避险屋','修桥的人和等车修好的人','修桥的人说半小时，汤可以喝三碗。',['碗架上每个桥工有自己的碗，多的给客人'],('喝热汤的大间',['长饭桌和长凳','长饭桌和长凳','候诊长椅','候诊长椅','小铁炉']),['报纸架','衣帽架'],[('煮汤的厨房','kitchen',4.8,['大灶台','面案和汤锅','灶台和水槽','碗柜']),('放毯子的房间','store',3.0,['架子·cloth','架子·cloth']),('四张床的房间','dorm',4.6,['上下铺','上下铺','衣帽架']),wc_(1.7),('放工具的房间','store',None,['工具墙','架子·rope'])])
safe(13451,'熄灯避险屋','没有人看守','晚上只亮红灯，鸟不会醒，你也睡得着。',['窗外就是候鸟睡觉的滩，窗边放着一张怎么小声说话的图画'],('只亮红灯的一间',['候诊长椅','候诊长椅','围炉和坐垫','望远镜']),['矮书架'],[('放水和毯子的房间','store',4.0,['架子·cloth','架子·jars']),('睡觉的房间','dorm',None,['单人矮床','单人矮床','衣箱柜']),wc_(1.7)])
def resc(i,nm,who,ln,tr,main,L,**o):return fb(D_(i),nm,'救援点',who,ln,tr,main,L,**o)
resc(13453,'南桥救援点','两个人一班，一共六个人','镜头里最常看到的，是海鸥的脸。',['出动的钟挂在门边，绳子换过三次'],('看镜头和等电话的一间','work',['控制台','电视墙','写字桌','消防衣架','救生圈和船钟架','扶手椅']),[('放绳子和救生衣的房间','store',4.2,['架子·rope','消防衣架','水带架']),('值夜班的房间','dorm',None,['单人矮床','单人矮床','小衣柜']),('洗澡间','bath',2.0,['马桶','洗手台','淋浴'])],win=(1.3,1.1,1.0,'glass'))
resc(13452,'东桥救援点','两个人一班，看着旁边那座桥','没有事的一天，就是最好的一天，他们会在墙上画一朵花。',['一整面墙的小花，中间缺了两朵'],('看桥的一间','work',['控制台','望远镜','写字桌','消防衣架','小铁炉']),[('放绳子和担架的房间','store',3.4,['架子·rope','架子·cloth','工具墙']),('值夜班的房间','dorm',None,['单人矮床','单人矮床']),('洗澡间','bath',2.0,['马桶','洗手台','淋浴'])],win=(1.3,1.1,1.0,'glass'))
fb(D_(13446),'抢修值班室','值班','四个随时会跑出去的人','靴子朝门摆，图纸朝人摆。',['九座桥的图纸上，红笔圈着每一颗换过的螺丝','桌上的棋永远下到一半'],('看图纸和等电话的大间','work',['图纸桌','控制台','消防衣架','消防衣架','工具墙','棋桌','衣帽架','黑板']),[('四张床的房间','dorm',4.6,['上下铺','上下铺','小衣柜']),('煮面的小间','kitchen',3.0,['短灶台','小饭桌','碗柜']),('洗澡间','bath',2.2,['马桶','洗手台','淋浴']),('放灯和绳子的房间','store',None,['架子·lamp','架子·rope','充电架'])],door=(1.8,2.35,'double'),win=(1.3,1.1,1.0,'glass'))
# ———————— 第四批：办公、宿舍、旅馆、观星台、检修库、厂房 ————————
def dbl(b,r,ax,cw,A,B_,dB=None,pn='过道',pi=()):
    "中间一条过道，两边是房间；A 在后（东），B_ 在前（西）"
    if ax=='u':
        dB=dB or (r[3]-r[1]-cw)/2-T;c=[r[0],r[1]+dB+T,r[2],r[1]+dB+T+cw];b.rm(pn,'pass',c,list(pi),opt=1);b.row([r[0],r[1],r[2],r[1]+dB],'u','N',list(B_),two=0);b.row([r[0],c[3]+T,r[2],r[3]],'u','S',list(A),two=0)
    else:
        dB=dB or (r[2]-r[0]-cw)/2-T;c=[r[0]+dB+T,r[1],r[0]+dB+T+cw,r[3]];b.rm(pn,'pass',c,list(pi),opt=1);b.row([r[0],r[1],r[0]+dB,r[3]],'v','E',list(B_),two=0);b.row([c[2]+T,r[1],r[2],r[3]],'v','W',list(A),two=0)
    return c
STR=lambda up,dn,w=2.6:('楼梯','stair',w,(),dict(up=up,dn=dn))
def shell(i,nm,use,who,ln,tr,t=None,g=None,**o):
    b=new(D_(i),nm,use,who,ln,tr,t=t,**o);body(b);posts(b,**(dict(g=g) if g else {}));return b
# 旅馆
i=2530;b=new(D_(i),'温泉旅馆','旅馆','老板娘、烧水的爷爷和两只白猫','客人泡完出来，脸都是同一种红。',['走廊的地板被赤脚磨得发亮','每间房的钥匙上绑着不一样的小石头'],nl=12);b.parts[i,1][0]=13.0;b.low={1:3.4};body(b);posts(b,g=3.4);r=I(b)
b.floor(3.2,'pale','beam');dbl(b,r,'u',1.6,[STR(1,0),('洗衣服和放浴衣的房间','store',4.4,['洗衣槽','架子·cloth','架子·cloth','衣箱柜']),('煮早饭的厨房','kitchen',7.4,['大灶台','备菜台','灶台和水槽','碗柜','冰箱']),('老板娘的房间','bed1',5.2,['双人床','衣柜','梳妆台' if '梳妆台' in KS else '五斗柜']),wc_(1.7),('翅膀大的人也进得去的厕所','wc',None,['马桶','小洗手盆'])],[('客房 一','bed1',5.6,['双人床','小衣柜','窗边坐榻']),('进门登记的大间','hall',9.4,['短柜台','钥匙墙','扶手椅','扶手椅','地毯桌椅','小铁炉','鞋架','报纸架'],dict(dw=1.8)),('客房 二','bed1',5.2,['单人床','单人床','小衣柜']),('客房 三','bed1',None,['双人床','小衣柜'])]);fdoor(b,-2.6,1.8,2.3,'glass');wing(b,'看山吃饭的大厅','hall',[('G','饭桌',2,4,3.6,3.6,'S',[.9,1.4,8.6,18.2],(),1),'热饮车','碗柜','小铁炉'],n=1,at=(r[1]+(r[3]-r[1])/2))
b.floor(3.0,'pale','beam');RM=[['双人床','小衣柜','写字桌'],['单人床','单人床','小衣柜'],['双人床','窗边坐榻','小衣柜'],['双人床','婴儿床','小衣柜']]
dbl(b,r,'u',1.6,[STR(0,1),('客房 四','bed1',None,RM[0]),('客房 五','bed1',None,RM[1]),('洗澡间','bath',2.6,['马桶','洗手台','淋浴']),('放被子的房间','store',2.2,['架子·cloth']),('客房 六','bed1',None,RM[2])],[('客房 七','bed1',None,RM[3]),('客房 八','bed1',None,RM[0]),('看雪喝茶的小厅','living',4.6,['围炉和坐垫','茶罐柜','望远镜']),('客房 九','bed1',None,RM[1]),('客房 十','bed1',None,RM[2])]);b.f=b.fl[0]
b.ex+=porchlet(b,b.du,3)+[pv(*yd(b,4,1))];look(b,[(0,'进门登记的大间'),(0,'看山吃饭的大厅'),(1,'看雪喝茶的小厅')],[yd(b,6,2)],k=.8,side=-1,z=8)
i=13114;b=new(D_(i),'过夜的小旅店','旅馆','掌柜夫妻和整夜守着汤的弟弟','半夜到的人，先给一碗汤，再问名字。',['汤锅旁边的墙被热气熏成了奶油色','六把钥匙，挂着六种贝壳'],nl=12);b.low={1:3.3};body(b);posts(b);r=I(b);b.floor(3.2,b.S['fl'],'beam')
b.rm('进门登记的地方','hall',[r[0],r[1],r[2],r[1]+5.2],['短柜台','钥匙墙','扶手椅','行李架','伞架'],opt=1,nofill=1);dbl(b,[r[0],r[1]+5.2+T,r[2],r[3]],'v',1.3,[('整夜有热汤的厨房','kitchen',6.2,['大灶台','面案和汤锅','灶台和水槽','碗柜','冰箱']),STR(1,0),wc_(None)],[('掌柜夫妻的房间','bed1',5.0,['双人床','衣柜','床头桌']),('弟弟的房间','bed1',4.0,['单人床','写字桌','小衣柜']),('洗衣服和放床单的房间','store',None,['洗衣槽','架子·cloth'])]);b.d(0,r[1]+5.2+T/2,1.2,2.3,kind='open');fdoor(b,0,1.4,2.25,'glass');wing(b,'喝汤的大间','living',['长饭桌和长凳','长饭桌和长凳','热饮车','小铁炉','扶手椅','报纸架'],n=1,at=r[1]+3.4,open_=1.8)
b.floor(3.0,b.S['fl'],'beam');dbl(b,r,'v',1.4,[('客房 一','bed1',None,['双人床','小衣柜','写字桌']),('客房 二','bed1',None,['单人床','单人床','小衣柜']),STR(0,1),('洗澡间','bath',2.6,['马桶','洗手台','淋浴'])],[('客房 三','bed1',None,['双人床','小衣柜','窗边坐榻']),('客房 四','bed1',None,['上下铺','单人床','小衣柜']),('客房 五','bed1',None,['双人床','小衣柜']),('客房 六','bed1',None,['单人床','写字桌','小衣柜'])]);b.f=b.fl[0]
# 楼梯在两层要同一格：下层楼梯从 v=r1+5.35+6.2+.15 开始
b.ex+=porchlet(b,b.du,2.6)+[pv(*yd(b,3,1))];look(b,[(0,'喝汤的大间'),(0,'进门登记的地方'),(1,'客房 二')],[yd(b,6,2)],k=.85)
i=16574;fb(D_(i),'更衣和洗身的屋子','泡温泉前洗身','管木牌的奶奶','先洗干净，再下去，这是对水的礼貌。',['竹篮叠成一座小山，最底下那只是第一天的','木牌戴在手腕上，泡完会有一圈白印'],('放衣服和拿木牌的大间','hall',['番台','寄物柜','衣帽架','木长凳','木长凳','篮子堆']),[('洗身的地方 一','bath',None,['冲澡位','冲澡位','冲澡位']),('洗身的地方 二','bath',None,['冲澡位','冲澡位','冲澡位']),wc_(1.6)],bd=3.0,win=(.9,.6,1.8,'cross'),door=(1.4,2.2,'double'))
# 观星台：一座圆楼，最上面整层是圆顶
i=2515;b=new(D_(i),'观星台','看星星','两位看星星的老师和一只白天睡觉的猫头鹰','白天写信，晚上看信寄到了没有。',['楼梯的墙上画着一年四季的天，走一圈是一年','圆顶的轮子每个月上一次油，猫头鹰会闭眼'],win=(.8,1.3,.95,'arch'),gap=3.2,wall='#ece5d6');m=body(b)[0];m['roof']['m']='m:#8fa3a6';R_=8.6;cv=9.0
RN=[('进门看模型的一层','hall',[P('镇子模型',R_,R_-.5),P('地毯桌椅',R_+4.2,R_+2.5),P('地球仪',R_+.2,R_+3.2),P('木长凳',R_-.2,R_-2.8,'S'),'木长凳','木长凳','抄写台','衣帽架','矮书架','望远镜','短柜台'],'tile'),('放星图和写信的一层','work',[P('图纸桌',R_+.4,R_-1),P('大圆桌',R_+1.0,R_+3.0),'图纸桌','大工作台·paper','写字桌','档案柜','矮书架','双面书架' if '双面书架' in KS else '书架','扶手椅','地球仪'],'wood'),('白天睡觉和煮饭的一层','living',[P('地毯桌椅',R_+.6,R_+.4),P('屏风',R_+2.6,R_+3.4,'S'),'单人床','单人床','短灶台','饭桌','屏风','屏风','小衣柜','摇椅','矮书架'],'wood'),('看星星的圆顶','work',[('P','看星星的大镜',R_,R_+.6,'S'),'写字桌','梯凳','守夜灯架','扶手椅'],'plank')]
for k,(n_,kk,it,fl_) in enumerate(RN):
    top=k==3;f=b.floor(6.0 if top else 3.05,fl_,'flat',z=3.05*k);b.rm(n_,kk,[-R_,cv-R_,R_,cv+R_],it,round=32,nofill=1,opt=1,nowin=int(top));b.st([-R_+.7,cv-1,-R_+2.7,cv+1],'E',kind='sp',up=int(not top),dn=int(k>0),H=3.05,room=None)
b.f=b.fl[0];b.d(0,.2,1.4,2.4,'double')if 0 else b.d(0,.22,1.4,2.4);b.ex+=[pv(-2.2,-4,2.2,.6),dict(k='box',r=[-1.0,-.35,1.0,1.2],z=0,h=2.8,m='#e4dccb')] if 0 else [pv(-2.4,-4,2.4,.6)]
to_=Hq[i][4];ea_=Hq[i][3]
for q in range(9):      # 圆顶上打开的一道缝
    a0,a1=math.pi/2*q/10+.35,math.pi/2*(q+1)/10+.35
    if a1<1.62:b.ex.append(dict(k='slope',m='#20242c',p=[(-.95,cv-9.12*math.cos(a0),ea_+(to_-ea_)*1.013*math.sin(a0)),(.95,cv-9.12*math.cos(a0),ea_+(to_-ea_)*1.013*math.sin(a0)),(.95,cv-9.12*math.cos(a1),ea_+(to_-ea_)*1.013*math.sin(a1)),(-.95,cv-9.12*math.cos(a1),ea_+(to_-ea_)*1.013*math.sin(a1))]))
b.ex.append(rod([0,cv-2,ea_+3.2],[0,cv-6.4,ea_+7.6],.55,'m:#b0b6b8'));b.ex.append(dict(k='cyl',u=0,v=cv,z=ea_-.25,r=9.25,r2=9.25,h=.3,m='m:#8f9a9a',n=40));look(b,[(k,RN[k][0],dict(p=(4.6,cv-5.6,2.4),t=(-1.5,cv+1.5,.9),f=88)) for k in range(3)]+[(3,RN[3][0],dict(p=(5.6,cv-5.0,2.6),t=(-.6,cv+1,2.0),f=84))],[[-3,-6,3,1]],k=.9)
i=2516;fb(D_(i),'观星台的磨镜屋','磨镜片和放镜片','磨镜片的老师','镜片磨一年，看一眼星星，刚刚好。',['桌边一排磨坏的镜片，拿来压纸'],('磨镜片的大间','work',['磨玻璃的大台','架着的玻璃片','工作台·glass','架子·glass','小铁炉','圆凳']),[('放旧镜片的房间','store',None,['架子·glass','木箱']),('烧茶的小间','kitchen',2.6,['短灶台','水缸']),wc_(1.5)],bd=2.5)
# 缆车站：下面进门等车，上面一层就是缆车停的地方
def cable(i,nm,who,ln,tr,down,upn,t=None,**o):
    b=new(D_(i),nm,'缆车站',who,ln,tr,t=t,**o);body(b);posts(b);r=I(b);nf=Hq[i][2];sw=2.4
    if nf>1:
        b.floor(3.2,b.S['fl'],'beam');b.row([r[0],r[3]-3.4,r[2],r[3]],'u','S',[STR(1,0),('开缆车的人休息的房间' if r[2]-r[0]>8 else '厕所','living' if r[2]-r[0]>8 else 'wc',None,['短灶台','小饭桌','扶手椅'] if r[2]-r[0]>8 else ['马桶','小洗手盆'])]+([wc_(1.5)] if r[2]-r[0]>8 else []),two=0);b.rm('买票和等车的地方','hall',[r[0],r[1],r[2],r[3]-3.4-T],down,opt=1,nofill=1);fdoor(b,0,1.4,2.2,'double')
        b.floor(3.0,'plank','truss');b.row([r[0],r[3]-3.4,r[2],r[3]],'u','S',[STR(0,1),('放绳子和工具的房间','store',None,['架子·rope','工具墙'])],two=0);b.rm(upn,'ware',[r[0],r[1],r[2],r[3]-3.4-T],['缆车车厢','缆车的大轮','控制台','木长凳'],opt=1,nofill=1);b.d(0,r[1]-.13,3.0,2.5,kind='open');b.f=b.fl[0]
    else:
        b.floor(3.2,'plank','truss');b.rm(upn,'ware',r,['缆车车厢','缆车的大轮','控制台','木长凳'],opt=1,nofill=1);fdoor(b,0,2.6,2.5,'open')
    for n in range(1,len(Pq[i]['parts'])):wing(b,'看缆绳和烤火的小间','work',['控制台','小铁炉','工具墙','木长凳'],n=n)
    b.ex+=[pv(*yd(b,3,.5))];look(b,[(0,b.fl[0]['rooms'][-1 if nf==1 else 2]['n'])]+([(1,upn)] if nf>1 else []),[yd(b,5,2)]);return b
cable(2517,'观星台缆车站','开缆车的叔叔','最后一班等星星出来才开。',['车厢里贴着一张小小的星图'],['短柜台','木长凳','挂衣钩和鞋','小铁炉'],'缆车停的地方')
cable(13163,'白绒山顶站','开缆车的姐姐','上来是一片白，下去也是一片白，中间那段最好看。',['门边一排手杖，借给怕滑的人','墙上每天画一次山有没有露脸'],['短柜台','木长凳','小铁炉','衣帽架','鞋架'],'缆车停的地方')
cable(13162,'半山站','管大轮子的老师傅','两条缆绳在这里碰头，他说像两条河。',['大轮子的油罐上写着他孙子的名字'],['短柜台','木长凳','小铁炉'],'缆车停的地方')
cable(2522,'山顶站','只住夏天的守站人','这里的风，没有遇过别的东西。',['柱子上刻着爬上来的人的身高，最矮的五岁'],[],'缆车停的地方')
# —— 车辆段：一条长库，两股轨，中间可以走 ——
def depot(i,nm,ln,tr,t,own):
    f0=Fr(Pq[i]['parts'][0],t);b=new(D_(i),nm,'修火车','十二个修车的人和一只听声音的老狗',ln,tr,t=t,gap=3.4,win=(1.9,2.6,1.7,'glass'),glassframe='m:#4f6a62',shut=None);b.wall=b.S['w'][-1] if b.sy!='林' else b.S['w'][1];body(b);posts(b,g=6);r=I(b);H=6.2;b.floor(H,'slab','truss');sw=4.4;q=[r[0]+sw+T,r[1],r[2],r[3]];D=r[3]-r[1]
    b.row([r[0],r[1],r[0]+sw,r[3]],'v','E',[('工头的房间','work',None,['写字桌','档案柜','黑板']),('厕所','wc',1.7,['马桶','小洗手盆']),('换衣服和洗手的房间','store',None,['衣帽架','鞋架','洗手长台'])] if D>10.2 else [('工头的房间','work',None,['写字桌','档案柜']),('厕所','wc',1.7,['马桶','小洗手盆']),('洗手的房间','store',2.4,['衣帽架','洗手长台'])],two=0)
    for m in b.f['rooms']:m['ch']=3.2;m['nofill']=1
    L=q[2]-q[0];tv_=(D*.27,D*.73) if D>10.4 else (D*.62,);b.rm('修车的长库','ware',q,[P('修着的火车',12+k*19.5,v,'E') for v in tv_ for k in range(int((L-6)//19.5)) if not(v==tv_[-1] and k==1 and len(tv_)>1)]+[P('火车轮对',L-3,tv_[0],'E'),'磨车轮的床子']+own,opt=1,nofill=1)
    for v in tv_:b.d(r[2]+.125,r[1]+v,3.7,4.6,kind='gate')
    b.d(q[0]+3.2,b.parts[i,0][1]+.12,1.2,2.2);b.du=q[0]+3.2;b.tracks=[r[1]+v for v in tv_]
    b.ex+=[pv(*yd(b,3,1))]+[bx([r[2]+.2,r[1]+v+e*.72-.05,r[2]+7,r[1]+v+e*.72+.05],0,.08,'m:#6d6a66') for v in tv_ for e in(-1,1)];look(b,[(0,'修车的长库',dict(p=(q[2]-2.4,r[1]+D*.5,3.0),t=(q[0]+20,r[1]+D*.5,1.0),f=70)),(0,'工头的房间')],[yd(b,6,2)],k=.42,side=1);return b
depot(1972,'森林停车场检修库','老狗竖起耳朵，就是有一颗螺丝松了。',['墙上照着每辆车的号码钉了一只钉子，挂着它的帽子'],0,['工具墙','工具车','工作台·iron','架子·iron','桶堆','手推车'])
depot(1966,'小叶车辆段检修库','车轮磨圆的声音，像很大的人在哼歌。',['磨下来的铁屑卷成小花，插在窗台的罐子里'],0,['工具墙','工具车','工作台·iron','工作台·iron','架子·iron','桶堆','发电机'])
depot(1975,'绿洲停车场检修库','这里先把沙子请出来，再修车。',['轮子里倒出来的沙，堆在门口给小孩玩'],2,['工具墙','工具车','架子·iron','坛子','手推车'])
CAPS=['第一顶帽子是空的，留给退休的那位。','帽子掉了，就知道今天谁迟到。','帽子里常常藏着糖。']
for n,(i,t) in enumerate(((1973,None),(1967,None),(1976,None))):
    b=fb(D_(i),'司机的休息室','司机歇脚','开火车的人',CAPS[n],['墙上一排帽子，挂的高度就是主人的高度',T1(i)[1]],('喝茶和看班表的大间','living',['长饭桌和长凳','衣帽架','衣帽架','黑板','短灶台','碗柜','扶手椅','扶手椅','报纸架','小铁炉']),[('六张床的房间','dorm',5.2,['上下铺','上下铺','上下铺','小衣柜']),('洗澡间','bath',2.4,['马桶','洗手台','淋浴']),('放灯和雨衣的房间','store',None,['架子·lamp','衣帽架'])],door=(1.2,2.15,None),bd=3.6)
for n,i in enumerate((1974,1968)):fb(D_(i),'洗车和加水的机房','洗火车','管水的阿姨',['火车洗完，她会拍它一下，像拍一头牛。','水压到了，她哼歌；没到，她骂人。'][n],[['水管上晾着三双手套','地上的彩虹是洗车水弄的'][n]],('放水泵的大间','ware',['水泵','水泵','桶堆','仪表柜','水桶和浇壶','工具墙']),[('看水表的小间','work',None,['写字桌','档案柜']),wc_(1.6)],fl='slab',door=(2.0,2.4,'double'),porch=0,win=(.8,.8,1.6,'cross'))
for n,i in enumerate((1971,1989)):fb(D_(i),'调车员的小屋','调车','两个轮班的调车员',['他挥旗的样子，像在指挥一首很慢的歌。','晚上靠灯，雾天靠喊。'][n],[['旗子洗得太多次，红的变成了粉红','窗台上放着一只指南针，其实用不到'][n]],('看轨道和烧茶的一间','living',['控制台','望远镜','短灶台','饭桌','小铁炉','守夜灯架','扶手椅','矮书架']),[('睡一下的房间','bed1',None,['单人床','小衣柜']),wc_(1.5)],bd=3.0,win=(1.2,1.1,1.0,'cross'))
# —— 货场、木材场、港口、盐厂、分拣场：高大的棚屋 ——
def gg(n,a,c,da,dc,F='S',m=(1.2,2.2,1.2,1.4)):return lambda W,D:('G',n,a,c,da,dc,F,[m[0],m[1],W-m[2],D-m[3]],(),1)
def big_(i,nm,use,who,ln,tr,rn,its,side=None,t=None,**o):
    D_(i);b=highhall(i,nm,use,who,ln,tr+([T1(i)[1]] if len(tr)<2 else []),rn,lambda b,q:[x(q[2]-q[0],q[3]-q[1]) if callable(x) else x for x in its],side=side,t=t,**o);return b
OFC=lambda w=4.4,x='放工具的房间':(w,[('记账的房间','work',None,['写字桌','档案柜','保险柜']),('厕所','wc',1.7,['马桶','小洗手盆']),(x,'store',None,['工具墙','架子·iron'])])
big_(1988,'小叶东货场','货仓','三个扛麦袋的人和一只管老鼠的猫','猫的工资是一天两条鱼，写在账本上。',['地板上有一条磨出来的亮路，从门到秤'],'堆麦子和面粉的长仓',[gg('面粉堆',9,2,5.6,5.0),'磅秤','手推车','手推车','叉车','麦袋堆','麦袋堆'],OFC(4.6,'猫和扫把的房间'),t=0,H=3.2,look_=.5)
big_(1990,'森林木材场','锯木','两兄弟，说话都很大声','木头要晾一个冬天，急的人不要来。',['锯屑扫成一堆，隔壁养鸡的人每星期来拿','每根原木的断面写着它几岁'],'锯木和晾木头的长棚',[gg('原木堆',4,1,6.6,1,m=(1.2,6.5,18,1)),P('锯木台',8,3.0,'E'),P('锯木台',17,3.0,'E'),'木料架','木料架','刨木头的长台','手推车','工具墙','半成的椅子'],OFC(4.4,'磨锯子的房间'),t=0,H=3.2,look_=.5)
big_(13178,'果园谷的分拣棚','挑果子','摘果子的几家人','大的给城里，圆的给学校，歪的自己吃，歪的最甜。',['柱子上一格一格的数字，是每年最多的那一天'],'挑果子和装箱的大棚',[P('分拣的传送带',6,4,'E') if 0 else '分拣的传送带','分拣的传送带','菜箱斜架','菜箱斜架','木箱','木箱','木箱','磅秤','手推车','货堆','货堆'],OFC(4.2,'放空箱的房间'),t=None,H=3.2,look_=.65)
i=13179;fb(D_(i),'果酱作坊','熬果酱','村里熬果酱的五个人','夏天整条路都是甜的，蜜蜂会走错门。',['天花板被糖蒸气熏成淡淡的粉红','木勺子有五把，磨短的那把是阿婆的'],('熬果酱的大间','kitchen',['大灶台','大灶台','备菜台','大工作台','洗手长台','货架·jars','货架·jars']),[('晾凉和贴标签的房间','work',None,['大工作台·sweet','架子·jars','架子·jars']),('放糖和果子的房间','store',4.0,['麻袋','菜箱斜架','木箱']),wc_(1.6)],bd=3.2,door=(1.6,2.3,'double'),fl='tile')
i=2535;fb(D_(i),'果园谷合作社','果园的人开会和卖果子','果园谷的七家人','七家人，七种苹果，一张桌子。',['墙上的盘子画着七种苹果，一家一只'],('卖果子和开会的大间','shop',['蔬果台','短柜台','货架·jars','大圆桌','磅秤','报纸架']),[('记账的房间','work',None,['写字桌','档案柜','保险柜']),('烧水的小间','kitchen',2.6,['短灶台','碗柜']),wc_(1.6)],wg=[('放篮子和梯子的房间','store',['篮子堆','叠好的瓦和短梯','木箱'])],bd=3.0,door=(1.6,2.25,'double'))
big_(1981,'旧城货港','货仓','十个搬货的人和一位管钥匙的老太太','怕雨的货住里面，不怕雨的人站外面。',['铁门内侧，刻着一百年来每条船的小图'],'放面粉、茶叶、布和书的大仓',[gg('高货架',7,2,4.6,6.0,m=(1.2,8,1.2,2)),'货堆','货堆','货堆','叉车','手推车','磅秤','桶堆'],OFC(4.8,'管钥匙的房间'),H=3.2,look_=.55) if 0 else big_(1981,'旧城货港','货仓','十个搬货的人和一位管钥匙的老太太','怕雨的货住里面，不怕雨的人站外面。',['铁门内侧，刻着一百年来每条船的小图'],'放面粉、茶叶、布和书的大仓',[gg('面粉堆',5,1,6.0,1,m=(1.2,15.5,1.2,1.5)),gg('货堆',5,1,6.0,1,m=(1.2,8.5,1.2,7.5)),'包裹架','包裹架','叉车','手推车','磅秤','桶堆'],OFC(4.8,'管钥匙的房间'),H=5.2,look_=.55)
big_(1982,'过磅和贴标签的货棚','过磅','贴标签的三姐妹','她们看一眼，就知道重了还是轻了。',['标签上的小船，三个人画得都不一样'],'过磅和贴标签的大棚',[gg('货堆',4,1,6.0,1,m=(1.2,10,1.2,1.4)),'磅秤','磅秤','大工作台·paper','包裹架','包裹架','手推车','行李秤'],OFC(4.4,'放绳子和纸的房间'),H=4.2,look_=.6)
i=1983;b=two(D_(i),'港务室','港务员和报天气的阿姨','每一条船都有一颗钉子，出海了就移一格。',['墙上的海图被手指磨掉了两座岛的名字','窗边一只杯子，专门接屋顶漏的那一滴'],('看船的位置和等消息的大间','work',['控制台','海图桌','写字桌','档案柜','望远镜','船模和海图桌']),('烧茶的小间','kitchen',['短灶台','小饭桌']),[('看海的瞭望室','work',None,['望远镜','写字桌','收音机柜','控制台']),bath(),('值夜班的房间','bed1',None,['单人床','小衣柜'])],use='港务室')
big_(2323,'盐厂','洗盐和磨盐','八个工人，衣服都是白的','流的汗也是咸的，所以没有人浪费。',['木柱被盐吃出一圈一圈的纹路','地上的脚印每天早上都是新的'],'洗盐和磨盐的大间',[gg('沉水的池子',1,3,1,4.2,m=(1,3,8,14)),'石磨','石磨','大齿轮','盐堆','盐堆','盐堆','手推车','磅秤','麻袋','麻袋'],(3.6,[('记盐的房间','work',4.4,['写字桌','档案柜']),('厕所','wc',1.7,['马桶','小洗手盆']),('放盐袋的房间','store',None,['麻袋','麻袋','架子·cloth'])]),H=6.0,look_=.7)
big_(2324,'盐仓','放盐','管盐的老伯','盐怕水，不怕老。',['木地板垫高一截，下面养着一家刺猬'],'堆盐的大仓',[gg('盐堆',3,3,3.6,3.9,m=(1,3.6,1,1)),'磅秤','手推车','麻袋'],H=5.4,fl='plank',look_=.8)
i=2325;fb(D_(i),'晒盐工人的休息屋','歇脚','晒盐的八个工人','中午没有影子的时候，大家都在这里。',['门口的水桶，先冲脚再进来','草帽挂在钉子上，一圈一圈的盐线'],('吃饭和睡午觉的大间','living',['长饭桌和长凳','坐垫地台','短灶台','水缸','衣帽架','扶手椅']),[('洗澡间','bath',2.2,['马桶','洗手台','淋浴']),('放衣服的房间','store',None,['衣帽架','鞋架'])],bd=2.6)
one(D_(2326),'放木耙和木板的工具棚','放工具','晒盐的工人','木耙的齿，一年短一点，都留在盐里了。',['木柄上刻着八个小记号，一人一把'],'放木耙的地方','store',['工具墙','木料架','手推车','竹扫帚和叶篓'],door=(1.6,2.2,'double'),win=(.6,.6,1.4,'cross'))
b=shelter(D_(2327),'把盐送进厂里的提斗','送盐','提斗转一圈，唱一句','盐自己不会爬坡，所以帮它一下。',['斗子有十二只，第七只是补过的'],['盐堆'],g=2.8,wall=0);r=b.parts[2327,0]
b.ex+=[rod([-.5,r[1]+1,.5],[-.5,r[3]+1.2,4.6],.07,'v:#6f5138'),rod([.5,r[1]+1,.5],[.5,r[3]+1.2,4.6],.07,'v:#6f5138')]+[bx([-.36,r[1]+1.2+k*.9,.36,r[1]+1.65+k*.9],.75+k*.62,.34,'w:#a98a62') for k in range(6)]
i=2528;b=big_(i,'旧矿山','停工的矿场，留着给人看','以前的矿工，现在的说故事的人','矿挖完了，故事还没有。',['矿车停在最后一天停的地方','墙上的安全帽一顶不少，这是他最骄傲的事'],'停着矿车的大间',['手推车','手推车','砖堆','大齿轮','绞绳的木轮','工具墙','木箱','盖布的旧家具','木长凳','衣帽架'],OFC(4.2,'看老照片的房间'),H=3.2,look_=.75)
one(D_(2529),'矿山的仓库','放旧东西','说故事的人','一半是工具，一半是舍不得。',['一盏矿灯还能亮，他每年生日点一次'],'放旧工具的大间','ware',['旧东西架','旧东西架','架子·iron','木箱','桶堆','工具墙','架子·lamp','绳卷'],door=(2.2,2.5,'double'),fl='slab')
# 垃圾总收集站
OR_=dict(L='分拣的传送带')
big_(13460,'垃圾总收集站','分拣垃圾','二十四个挑东西的人','一样一样挑出来，就不是垃圾了。',['挑出来的小玩具排在梁上，一共一百零三只','压实机旁边的墙被震出一条缝，补过两次'],'挑东西的大棚',[gg('分拣的传送带',5,2,11.5,6.5,m=(3,6.5,6,12)),gg('压实机',5,1,8,1,m=(6,24,14,1)),'货堆','货堆','桶堆','桶堆','叉车','叉车','手推车','手推车','分类箱','分类箱','仪表柜'],(5.2,[('看机器的房间','work',None,['控制台','写字桌','档案柜']),('厕所','wc',1.9,['马桶','洗手台']),('厕所 二','wc',1.9,['马桶','洗手台']),('换衣服和冲身的房间','bath',None,['冲澡位','冲澡位','衣帽架','鞋架']),('喝水歇手的房间','living',None,['短灶台','长饭桌和长凳','碗柜'])]),H=6.2,look_=.5,door=(4.2,4.6,'gate'))
big_(13461,'焚烧炉','烧掉修不好的东西','两个管火的人','修不好也分不开的，才轮到火。',['三天点一次火，中间两天炉子里睡着一只猫，点火前先请它出来'],'放炉子的大间',[gg('焚烧炉',3,1,8.5,1,m=(3,12,6,1.6)),'控制台','仪表柜','仪表柜','桶堆','手推车','手推车','叉车'],(4.6,[('看火的房间','work',None,['控制台','写字桌','扶手椅']),('厕所','wc',1.7,['马桶','小洗手盆']),('洗烟的机器间','store',None,['水泵','仪表柜'])]),H=6.2,look_=.7)
i=13462;one(D_(i),'过磅的小屋','过磅','过磅的叔叔，两边都有窗','进来的重，出去的轻，中间那个数字就是今天。',['两只窗台都磨凹了，左边比较深'],'看两边地磅的一间','work',['写字桌','控制台','档案柜','圆凳','小铁炉'],win=(1.3,1.1,1.0,'glass'))
i=13463;fb(D_(i),'办公室和司机休息室','办公和歇脚','开垃圾车的十二位司机','早上四点，全岛第一盏灯。',['门口一排洗靴子的水龙头，最左边那只滴水','钥匙挂在画着小动物的钉子上'],('喝豆浆和看班表的大间','living',['长饭桌和长凳','衣帽架','黑板','短灶台','碗柜','扶手椅']),[('记账的房间','work',4.0,['写字桌','档案柜','保险柜']),('四张床的房间','dorm',5.0,['上下铺','上下铺','小衣柜']),('洗澡间','bath',2.6,['马桶','洗手台','淋浴']),wc_(1.6)],side=2.8 if 0 else 0,wg=[('换靴子的房间','store',['鞋架','鞋架','洗手长台'])])
big_(13464,'旧物仓库','旧东西','擦东西的奶奶们','星期六早上，全岛最会挑东西的人都来。',['每一样东西都绑着一张小画，画着它以前住在哪里'],'擦干净等人来挑的大间',['旧东西架','旧东西架','旧东西架','旧物箱堆','旧物箱堆','半成的椅子','摇椅','立钟','地毯桌椅','五斗柜','货架·home','货架·pots','落地灯','短柜台','大工作台'],(4.0,[('擦东西的房间','work',None,['洗手长台','大工作台']),('厕所','wc',1.7,['马桶','小洗手盆'])]),H=3.2,fl='wood',look_=.7,door=(2.2,2.5,'double'))
# 眠风分拣场
big_(2396,'眠风分拣场','分拣','穿围裙的十个人','雨水从屋顶下来，洗箱子，再去浇枫树。',['三面透风，冬天每个人脚边一只小暖炉','地上的水沟里总有一片枫叶'],'三面透风的分拣大棚',[gg('分拣的传送带',2,3,6.2,8,'S',m=(1,5,1,14)),'分类箱','分类箱','洗手长台','货堆','货堆','桶堆','手推车','手推车','磅秤'],H=6.2,look_=.55,door=(4.0,4.4,'gate'))
b=lao.ALL['眠风分拣场 2396'];q=b.parts[2396,0]
for s_ in(-1,1):
    for k in range(3 if s_<0 else 5):b.d((q[0]+.12 if s_<0 else q[2]-.12),q[1]+(20 if s_<0 else 7)+k*10.5,6.4,3.6,kind='open')
b.d((q[0]+q[2])/2,q[3]-.12,6.4,3.6,kind='open')
i=2397;fb(D_(i),'过磅和办公室','过磅和记账','记账的阿姨','她记的不是重量，是谁又舍得丢了什么。',['窗台上一排没有人来认的钥匙'],('过磅和记账的大间','work',['短柜台','写字桌','档案柜','磅秤','控制台','围炉和坐垫']),[('烧茶的小间','kitchen',2.6,['短灶台','水缸']),wc_(None)],side=2.9)
i=2398;fb(D_(i),'修理房','修坏掉的伞、椅子和收音机','三位手很巧的老人','坏掉不是结束，是来这里坐一下。',['架子上每样东西挂着一个日期，最久的等了四年','修好的收音机放在窗边，先唱三天才送回去'],('修东西的大间','work',['工作台·iron','工作台·wood','工作台·cloth','修到一半的伞架','半成的椅子','收音机柜','工具墙','旧东西架','围炉和坐垫']),[('等人来拿的架子间','store',5.2,['架子·home','架子·home','伞架']),('喝茶的房间','living',None,['短灶台','圆矮桌','坐垫排']),wc_(1.7)],bd=3.4,door=(1.8,2.3,'double'))
big_(13303,'焚烧间','烧掉修不了的东西','管火的师傅和学徒','烟要洗三次脸，才准出门。',['门口贴着今天烧了什么，烧之前每样都说一声谢谢'],'放炉子的大间',[gg('焚烧炉',2,1,7.5,1,m=(3,9,5,1.4)),'控制台','仪表柜','桶堆','手推车','分类箱'],(4.2,[('看火的房间','work',None,['控制台','写字桌']),('厕所','wc',1.7,['马桶','小洗手盆']),('洗烟的机器间','store',None,['水泵','仪表柜'])]),H=6.0,look_=.8)
i=13304;one(D_(i),'热水房','用炉子的热气烧水','烧水的学徒','丢掉的东西，最后变成一池热水。',['管子上晒着澡堂的毛巾，三分钟就干','墙上画着水从这里走到澡堂的路'],'烧热水的一间','work',['水泵','水泵','桶堆','仪表柜','仪表柜','木长凳','架子·cloth'],door=(1.6,2.3,'double'),fl='slab')
# 眠风小堂
i=2539;b=new(D_(i),'眠风小堂','安静坐一下的地方','扫地的爷爷和一只三花猫','这里不求什么，只是把风关小一点。',['供桌上放的不是香，是大家捡来的漂亮落叶','坐垫有一只特别扁，猫的'],win=(1.5,1.6,.75,'lat'),gap=1.5);body(b);posts(b,g=2.9);r=I(b);b.floor(4.6,'pale','beam');b.row([r[0],r[3]-2.8,r[2],r[3]],'u','S',[('放鼓和灯的房间','store',5.2,['大鼓','架子·lantern','坐垫排']),('烧茶的小间','kitchen',4.0,['短灶台','茶罐柜']),('抄字的房间','study',None,['抄书的矮桌和书匣','矮书架'])],two=0);b.rm('大家坐着的大间','hall',[r[0],r[1],r[2],r[3]-2.8-T],[P('供桌和灯',8.75,8.3,'S') if 0 else '供桌和灯',('G','坐垫排',3,2,4.6,2.2,'S',[2.0,2.6,15.5,7.0],(),1),'高烛台','高烛台','吊钟和绳'],opt=1,nofill=1);fdoor(b,0,2.0,2.4,'double');b.ex+=[pv(-3,-6,3,0),*[bx([-2.2,-.35-k*.32,2.2,-.02-k*.32],0,.5-k*.17,'s:#a9a49a') for k in range(0)]];look(b,[(0,'大家坐着的大间'),(0,'抄字的房间')],[[-3.4,-9,3.4,0]],k=.9)
i=2540;fb(D_(i),'小堂旁边的住屋','住处','扫地的爷爷和两个来学写字的小孩','他扫地的声音，就是村里的钟。',['竹扫帚靠在门边，换过柄，没换过头','屋檐下挂着柿子'],('吃饭和写字的大间','living',['长餐桌','围炉和坐垫','抄书的矮桌和书匣','短灶台','碗柜','矮书架']),[('爷爷的房间','bed1',None,['单人矮床','小衣柜']),('小孩的房间','bed1',None,['单人矮床','单人矮床']),('洗澡间','bath',2.0,['马桶','洗手台','淋浴'])],bd=3.6)
i=13445;b=big_(i,'桥工厂','锯轨、打螺丝、调油漆','八个修桥的人','九座桥都从这里吃饭。',['油漆溅在地上，看得出每座桥是什么颜色','废螺丝焊成一只小狗，坐在门口'],'锯轨和打螺丝的大间',['锯木台','修铁件的大台','修铁件的大台','锻炉','铁砧','钢卷架','工作台·iron','架子·iron','货架·iron','工具墙','手推车','叉车','桶堆','发电机'],OFC(4.4,'调油漆的房间'),H=6.0,look_=.7)
i=13434;b=big_(i,'海上救援总站','救援','十个人，两条船，一只会游泳的大狗','门一开就是海，钟一响就没有人在里面。',['滑下水的木道磨得像镜子','大狗有自己的救生衣，挂在最低的钩子上'],'放船的大间',[P('救生船',4.0,5.6,'S'),P('救生船',8.4,5.6,'S'),'消防衣架','水带架','救生圈和船钟架','控制台','工具墙'],(4.0,[('看镜头和接电话的房间','work',None,['控制台','写字桌','电视墙']),('厕所','wc',1.7,['马桶','小洗手盆']),('冲热水的房间','bath',None,['冲澡位','衣帽架'])]),H=5.6,look_=.9,door=(6.4,4.2,'gate'))
i=13433;b=two(D_(i),'海上铁路监控中心','九个人，三个一班','九座桥，九扇小窗，他们看了十年的海。',['第五座桥的画面里，常有一只鹭站着，大家叫它同事','直通两边车站的电话是红的，擦得最亮'],('看九座桥的大间','work',['电视墙','电视墙','控制台','控制台','路线图墙','写字桌','扶手椅']),('煮咖啡的小间','kitchen',['短灶台','小饭桌']),[('开会和看图纸的房间','work',None,['会议长桌','档案柜','黑板']),bath(),('值夜班的房间','dorm',None,['上下铺','单人床','小衣柜'])],use='看桥的地方',win=(1.5,1.3,.95,'glass'))
i=13428;b=two(D_(i),'验风监控站','两个人一班，下班坐火车回去','他们跟风很熟，知道它几点来。',['四面墙的屏幕中间，有一扇真的窗','地上贴着一条线，风大到那里就停车'],('四面墙都是屏幕的大间','work',['电视墙','电视墙','控制台','气象架','写字桌','扶手椅']),('煮面的小间','kitchen',['短灶台','小饭桌']),[('放备用机器的房间','store',None,['仪表柜','仪表柜','架子·iron']),bath(),('值夜班的房间','dorm',None,['单人床','单人床','小衣柜'])],use='看风的地方',flip=1,win=(1.5,1.3,.95,'glass'));print(Pq[i]['parts']) if 0 else None
# ———————— 第五批：汽车厂 ————————
def plant(i,nm,use,who,ln,tr,rn,items,side,cols=None,t=None,look_=.4,door=(5.0,5.0,'gate'),see=None,**o):
    b=highhall(D_(i),nm,use,who,ln,tr,rn,items,side=side,t=t,look_=look_,door=door,yard_=8,ceil='truss' if 0 else 'beam',win=(3.0,3.2,3.6,'glass'),gap=3.6,**o)
    q=b.f['rooms'][-1]['r'];H=Hq[i][3]
    for u,v in cols(q) if cols else ():b.col(u,v,.32,H,'m:#5f7f78',1)
    b.wall_=b.wall;r=b.parts[i,0]
    for m in b.M[1:]:m['walls']=['gl'];m['z1']=H+.6 if 0 else m['z1'];m['roof']['h']=2.0
    b.ex+=[bx([r[0]-.05,r[1]-.05,r[2]+.05,r[1]+.02],H-1.5,.7,'v:#cf6f4c')]
    # 门边画着一颗小豆：不写字
    b.ex+=[dict(k='ball',u=b.du-door[0]/2-1.9,v=r[1]+.02,z=3.0,r=.62,m='#f5ecd8',sy=.7) if 0 else cyl(b.du-door[0]/2-1.9,r[1]-.03,3.0,.02,.02,'#f5ecd8')]
    if see:b.see=[(0,s,rn) for s in see]+[(0,dict(room=side[1][0][0],c='SE',f=84),side[1][0][0])]
    return b
SD=lambda a,L:(5.4,[(a,'work',None,L),('喝水歇手的房间','living',None,['短灶台','长饭桌和长凳','碗柜','扶手椅']),('换衣服的房间','store',None,['衣帽架','衣帽架','鞋架','洗手长台']),('厕所','wc',2.6,['厕格','厕格','洗手台']),('翅膀大的人也进得去的厕所','wc',2.2,['马桶','小洗手盆'])])
FW='四根大柱子漆成绿的，抹布挂在同一个高度'
def cg(nu,nv):return lambda q:[(q[0]+(q[2]-q[0])*a/nu,q[1]+(q[3]-q[1])*c/nv) for a in range(1,nu) for c in range(1,nv)]
def its13(b,q):
    W,D=q[2]-q[0],q[3]-q[1];L=[]
    for j in range(2):      # 两条冲压线：钢卷 → 五台冲床 → 车门架；从里往门口走
        u=W*(.27+.46*j);L+=[P('钢卷架',u-2.2,D-4,'S'),P('钢卷架',u+2.2,D-4,'S')]+[P('冲床',u,D-13-k*10.4,'S') for k in range(6)]+[P('慢慢走的地台',u+5.2,D-20-k*13,'S') for k in range(4)]+[P('车门架',u-5.4,D-16-k*10.4,'E') for k in range(5)]
    return L+[P('钢卷架',W*.5,D-4-k*3.2,'S') for k in range(3)]+['叉车','叉车','控制台','控制台','仪表柜','仪表柜','工具墙','桶堆','桶堆','手推车']
plant(13313,'冲压车间','把钢板压成车门','三十个戴耳罩的人','地板跳一下，就多一扇门。',['喝水的杯子都用绳子绑着，因为桌子会跳','压坏的第一扇门挂在墙上，做成了钟'],'压钢板的大间',its13,SD('听机器的房间',['控制台','仪表柜','写字桌','档案柜']),cg(4,6),see=[dict(p=(-20,8,5.0),t=(-9,46,1.2),f=66)])
def its14(b,q):
    W,D=q[2]-q[0],q[3]-q[1];L=[]
    for j in range(2):
        u=W*(.27+.46*j);L+=[P('光铁的车壳',u,D-7-k*6.5,'S') for k in range(10)]+[P('焊枪架',u+e*2.6,D-10.2-k*6.5+3.2*0,'E' if e<0 else 'W') for k in range(9) for e in(-1,1)]
    return L+['车门架','车门架','车门架','工作台·iron','工作台·iron','控制台','仪表柜','仪表柜','工具车','工具车','手推车']
plant(13314,'焊接车间','把铁片焊成车壳','二十六个戴面罩的人','星星也有白天上班的。',['窗玻璃涂成深绿色，只有最高那一格忘了涂','面罩里面都贴着一张小照片'],'焊车壳的大间',its14,SD('试焊的房间',['工作台·iron','焊枪架','写字桌']),cg(3,6),see=[dict(p=(-16,7,4.6),t=(-6,40,1.0),f=66)])
def its15(b,q):
    W,D=q[2]-q[0],q[3]-q[1];n=6
    return [P('喷漆间',4.2+k*(W-8.4)/2,D-6-j*9.5,'S') for k in range(3) for j in range(2)]+[P('刚上漆的车壳',4.2+k*(W-8.4)/3,D-27-j*6.6,'S') for k in range(4) for j in range(4)]+['桶堆','桶堆','桶堆','架子·jars','仪表柜','控制台','洗手长台','工具车']
plant(13315,'喷漆车间','给车喷颜色','十四个人，袖口什么颜色都有','今天喷蓝，连走进来的猫也有一点蓝。',['换颜色那天，剩下的漆拿去漆长椅，所以这条街的长椅有六种颜色','调色的人把每种颜色取了一个水果的名字'],'喷漆和晾干的大间',its15,SD('调颜色的房间',['架子·jars','架子·jars','工作台·jars','洗手长台']),cg(3,4) if 0 else None,see=[dict(p=(-13,5,4.6),t=(-2,34,1.4),f=70)])
def its16(b,q):
    W,D=q[2]-q[0],q[3]-q[1];L=[]
    lu=(W>D);N=W if lu else D
    for j in(.3,.7):
        for k in range(int((N-20)//12.2)):L.append(P('慢慢走的地台',*((13+k*12.2,D*j,'E') if lu else (W*j,13+k*12.2,'N'))))
    return L
def cars16(b,q):
    W,D=q[2]-q[0],q[3]-q[1];lu=W>D;N=W if lu else D;E=[]
    for j in(.3,.7):
        for k in range(int((N-20)//7.2)):
            x=11+k*7.2;st='刚上漆的车壳' if x<N*.42 else '圆角小豆';E.append((x,j,st))
    return E
b=plant(13316,'总装车间','把车装起来','四十个人，一人装一样','走到最后，它自己会按一下喇叭。',['地台走得比散步还慢，猫喜欢坐在上面','每辆车离开前，最后那个人拍一下车顶'],'车子慢慢往前走的大间',its16,SD('试喇叭和灯的房间',['控制台','工作台·lamp','写字桌','架子·lamp']),None,see=None)
q=b.f['rooms'][-1]['r'];W,D=q[2]-q[0],q[3]-q[1];lu=W>D;rm_=b.f['rooms'][-1]
WALK_=[]
for x,j,st in cars16(b,q):rm_['items'].append(P(st,*((x,D*j,'W') if lu else (W*j,x,'S'))))
rm_['items']+=[P('车门架' if k%3==0 else '工具车' if k%3==1 else '架子·iron',*((12+k*9,D*.5,'S') if lu else (W*.5,12+k*9,'E'))) for k in range(int(((W if lu else D)-20)//9))]+['轮胎架','轮胎架','轮胎架','仪表柜','仪表柜','桶堆']
b.see=[(0,dict(p=(q[0]+W*.12,q[1]+4,4.6),t=(q[0]+W*.5,q[1]+44,1.0),f=68) if not lu else dict(p=(q[0]+4,q[1]+D*.12,4.6),t=(q[0]+44,q[1]+D*.5,1),f=68),'车子慢慢往前走的大间'),(0,dict(room='喝水歇手的房间',c='SE',f=84),'喝水歇手的房间')]
plant(13317,'模具房','修模子','五位铁匠出身的师傅','机器压一万次，靠的是他锉一下午。',['锻炉旁边挂着他爷爷打的马蹄铁','每一副模子侧面，都有修过它的人的小记号'],'修模子的大间',lambda b,q:[P('冲床',(q[2]-q[0])*.3,q[3]-q[1]-6,'S'),P('修铁件的大台',(q[2]-q[0])*.3,14,'S'),P('修铁件的大台',(q[2]-q[0])*.62,14,'S'),P('修铁件的大台',(q[2]-q[0])*.62,21,'S'),P('铁砧',(q[2]-q[0])*.3,20,'S'),P('铁砧',(q[2]-q[0])*.4,20,'S'),'锻炉','锻炉','货架·iron','货架·iron','货架·iron','架子·iron','架子·iron','工具墙','工具墙','吊机','叉车','钢卷架'],SD('画模子的房间',['图纸桌','写字桌','档案柜']),cg(3,3) if 0 else None,look_=.6,door=(4.0,4.2,'gate'))
# 办公楼 30×16、设计楼 22×30：中间过道
def tower3(i,nm,use,who,ln,tr,ax,cw,FL,door,see,look_=.85,**o):
    b=shell(i,nm,use,who,ln,tr,g=3.2,nl=12,win=(1.5,1.6,.9,'glass'),gap=1.7,shut=None,**o);r=I(b)
    for k,(A,B_) in enumerate(FL):
        b.floor(3.2 if k==0 else 3.0,'wood' if k else 'tile','beam');n=len(FL);dbl(b,r,ax,cw,[STR(int(k<n-1),int(k>0)) if x=='梯' else x for x in A],[STR(int(k<n-1),int(k>0)) if x=='梯' else x for x in B_],pi=['木长凳'] if cw>1.9 else [])
    b.f=b.fl[0];door(b,r);b.ex+=porchlet(b,b.du,3.2)+[pv(*yd(b,4,1))];look(b,see,[yd(b,7,2)],k=look_);return b
WCS=[('厕所','wc',2.2,['厕格','洗手台']),('翅膀大的人也进得去的厕所','wc',2.0,['马桶','小洗手盆'])]
def dr(b,r):fdoor(b,0,1.8,2.35,'glass')
b=tower3(13319,'办公楼','办公','管账的、接电话的，和看门的老司机','第一辆小豆停在门口，轮胎每年换，位子永远不换。',['小孩坐进去按喇叭，全楼的人都会抬头笑一下','走廊挂着每一年的第一辆车'],'u',2.0,
 [(['梯',*WCS,('接电话的房间','work',None,['写字桌','写字桌','档案柜']),('等人的小厅','living',None,['扶手椅','扶手椅','地毯桌椅','书架'])],[('卖车的房间','shop',9.5,[P('圆角小豆',4.6,3.6,'E'),'短柜台','扶手椅']),('门厅','hall',7.6,['短柜台','木长凳','衣帽架','镇子模型'],dict(dw=1.8,dh=2.3)),('寄信的房间','work',None,['邮局柜台','分信墙','写字桌'])]),
  (['梯',*WCS,('管账的房间','work',None,['写字桌','写字桌','保险柜','档案柜']),('管人的房间','work',None,['写字桌','档案柜','扶手椅'])],[('厂长的房间','study',None,['写字桌','书架','扶手椅','收音机柜']),('开会的大房间','work',11,['会议长桌','黑板','热饮车']),('放本子的房间','store',None,['档案柜','档案柜','架子·books'])]),
  (['梯',*WCS,('买零件的房间','work',None,['写字桌','写字桌','架子·iron']),('写说明书的房间','work',None,['写字桌','大工作台·paper','矮书架'])],[('教新人的教室','class',11,['课桌椅','课桌椅','课桌椅','课桌椅','讲台','黑板']),('晒太阳的休息间','living',None,['木沙发','花架','短灶台','棋桌']),('放旧海报的房间','store',None,['架子·paper','箱子堆'])])],dr,[(0,'门厅'),(0,'卖车的房间'),(1,'开会的大房间')])
b.ex+=[fu('圆角小豆',b.du+6.5,b.parts[13319,0][1]-3.2,'W',0),bx([b.du+4.2,b.parts[13319,0][1]-4.6,b.du+8.8,b.parts[13319,0][1]-1.8],0,.14,'s:#cfc0a0')];b.ex[-2]['z']=.14
DT=lambda n:[('图','G')]
b=tower3(13318,'设计楼','画车','十二个画车的人','没有被选上的车，也有人爱过它。',['二楼的墙上贴着三百多张没被选上的车','泥做的车子上有手指印，不准抹平'],'v',2.2,
 [([('捏泥车的大房间','work',13,[P('圆角小豆',4.6,8.5,'S') if 0 else P('光铁的车壳',4.6,7.5,'S'),'大工作台','架子·pots','洗手长台','工具墙']),'梯',*WCS,('等人的小厅','living',None,['扶手椅','地毯桌椅','矮书架'])],[('做木头样子的房间','work',None,['刨木头的长台','木料架','工具墙','工作台·wood']),('选布和选颜色的房间','work',None,['大裁布台','布卷架','架子·cloth']),('放旧车样子的房间','store',None,['架子·wood','箱子堆','盖布的旧家具'])]),
  ([('画图的大房间','work',13,[('G','图纸桌',2,3,3.6,3.4,'S',[1,1.4,8.6,11.6],(),1),'黑板','架子·paper']),'梯',*WCS,('煮咖啡的小间','kitchen',None,['短灶台','小圆桌','碗柜'])],[('贴着没被选上的车的房间','hall',None,['画板','画板','木长凳','木长凳','画架和颜料柜']),('画座椅的房间','work',None,['图纸桌','缝纫台','扶手椅']),('看书的房间','study',None,['书架','书架','阅读桌'])]),
  ([('开会选车的大房间','work',13,['会议长桌','黑板','画板','画板','热饮车']),'梯',*WCS,('放图纸的房间','store',None,['档案柜','架子·paper'])],[('画灯和小零件的房间','work',None,['图纸桌','工作台·lamp','架子·lamp']),('组长的房间','study',None,['写字桌','书架','扶手椅']),('躺着想事情的房间','living',None,['木沙发','懒人坐垫','花架','唱机柜'])])],dr,[(0,'捏泥车的大房间'),(1,'画图的大房间'),(1,'贴着没被选上的车的房间')])
i=D_(13320);b=shell(i,'工人食堂','吃饭','熊师傅和两个帮忙的人','熊师傅的汤，喝完的人都要自己洗碗。',['大锅的勺子有一米长，柄上包着旧毛巾','十二点整敲一下锅盖，全厂都听得见'],g=4,win=(1.8,2.6,1.2,'glass'),gap=1.9,nl=14,shut=None);r=I(b);b.floor(6.2,'tile','truss');h=[r[0],r[1],r[2],r[3]-8.6]
b.rm('吃饭的大厅','hall',h,[('G','长饭桌和长凳',3,7,4.4,3.0,'S',[1.0,2.6,13.5,h[3]-h[1]-3.4],(),1),P('打饭台',7.25,-.6,'S') if 0 else '打饭台','打饭台','洗手长台','餐车' if '餐车' in KS else '热饮车'],opt=1,nofill=1);b.row([r[0],r[3]-8.45,r[2],r[3]-4.2],'u','S',[('熊师傅的厨房','kitchen',None,['大灶台','大灶台','面案和汤锅','备菜台','灶台和水槽','大烤炉'],dict(dw=1.4)),('洗碗的房间','kitchen',4.2,['洗手长台','洗手长台','碗柜'])],two=0)
b.row([r[0],r[3]-4.05,r[2],r[3]],'u','S',[('放菜和面粉的房间','store',None,['麻袋','菜箱斜架','架子·jars','冰箱']),('熊师傅睡午觉的房间','bed1',4.0,['单人床','小衣柜','摇椅']),wc_(1.8)],two=0)if 0 else None
b.rm('放菜和面粉的房间','store',[r[0],r[3]-4.05,r[0]+6.2,r[3]],['麻袋','菜箱斜架','架子·jars','冰箱'],opt=1,nofill=1);b.rm('后面的小过道','pass',[r[0]+6.35,r[3]-4.05,r[2],r[3]-2.95],[],nofill=1);b.row([r[0]+6.35,r[3]-2.8,r[2],r[3]],'u','S',[('熊师傅睡午觉的房间','bed1',None,['单人床','小衣柜','摇椅']),('厕所','wc',2.0,['厕格','小洗手盆'])],two=0)
b.d(r[0]+3.4,r[3]-4.12,1.0);b.d(r[2]-5.6,r[3]-4.12,1.0);
for m in b.f['rooms'][1:]:m['ch']=3.2
fdoor(b,0,2.4,2.5,'glass');chim(b,0,r[0]+2.2,r[3]-6,1.4);b.ex+=porchlet(b,b.du,3.4)+[pv(*yd(b,4,1))];look(b,[(0,'吃饭的大厅'),(0,'熊师傅的厨房')],[yd(b,7,2)],k=.7)
i=D_(13323);fb(i,'试车员小屋','试车员换鞋','两个试车员，一个只管左转，一个只管右转','新车的第一百个弯，是她拐的。',['门边两排鞋，一排软底的，一排沾着泥的'],('换鞋和写本子的一间','living',['鞋架','鞋架','写字桌','短灶台','小饭桌','扶手椅']),[('放头盔的小间','store',None,['衣帽架','轮胎架']),('洗澡间','bath',2.2,['马桶','洗手台','淋浴'])],bd=2.4,win=(1.6,1.2,.95,'glass'))
# ———————— 第六批：灯塔、木塔、天桥、旧墙 ————————
STONE='s:#c9bda4';WH='#f4f1e8'
def bands(kind,ZT,c):
    if kind=='环':n=7;return [(k*ZT/n,ZT/n,(c if k%2 else WH)) for k in range(n)]
    if kind=='一道':return [(0,ZT*.55,WH),(ZT*.55,ZT*.16,c),(ZT*.71,ZT*.29,WH)]
    if kind=='脚':return [(0,ZT*.3,c),(ZT*.3,ZT*.7,WH)]
    if kind=='头':return [(0,ZT*.78,WH),(ZT*.78,ZT*.22,c)]
    return [(0,ZT,c)]
def light(i,who,ln,tr,kind,c,rm,names,see,t=0,wide=None):
    "圆塔：每层一间圆的，靠西边一道螺旋梯，最上面是灯"
    e,to=Hq[i][3:5];n=Hq[i][2];p=Pq[i]['parts'][0];R0=p['w']/2;V=R0;R1=max(2.42,R0*.72);ZT=e;HH=ZT/n;rl=min(R1-.12,2.35);Rz=lambda z:R0-(R0-R1)*z/ZT
    b=new(D_(i),Pq[i]['name'],'灯塔',who,ln,tr,t=t,inw='#f4efe2',nl=4,shut=None);b.V=V
    for k in range(n):q=Rz((k+1)*HH);b.mass([-q,V-q,q,V+q],(k+1)*HH,[WH],('none',),z0=k*HH,round_=28,band=0,plinth=0);b.masses[-1]['open']=1
    hc=max(1.3,min(3.0,to-ZT-2.6));b.mass([-rl,V-rl,rl,V+rl],ZT+2.6,['gl'],('cone',hc,'m:'+rm),z0=ZT,round_=16,band=0,plinth=0);b.M=[b.masses[0],b.masses[-1]]
    b.ex=[dict(k='cyl',u=0,v=V,z=z,r=Rz(z),r2=Rz(z+h),h=h,m=m,n=40) for z,h,m in bands(kind,ZT,c)]+[dict(k='cyl',u=0,v=V,z=-.6,r=R0+.45,r2=R0+.3,h=.75,m='s:'+b.S['s'],n=32),dict(k='cyl',u=0,v=V,z=ZT-.28,r=rl+.8,h=.26,m='#e9dcc2',n=32),dict(k='ball',u=0,v=V,z=ZT+2.65+hc,r=.18,m='m:#d8b04e'),dict(k='glowb',u=0,v=V,z=ZT+1.5,r=.42,c='#fff0b0',i=2.2)];G_=rl+.62
    for j in range(24):Q=lambda a:(G_*math.cos(a),V+G_*math.sin(a));b.ex.append(dict(k='rail',a=Q(2*math.pi*j/24),b=Q(2*math.pi*(j+1)/24),z=ZT-.02,h=1.1,g=9))
    for k in range(n+1):
        top=k==n;I_=(rl-.12) if top else Rz((k+1)*HH)-.38;f=b.floor(2.6 if top else HH,'plank' if k else 'slab','flat',z=k*HH,ms=[k],nb=[]);nm2,it=names[k] if not top else ('灯',[]);s0=-I_+.55 if I_>2.6 else min(-.3,math.sqrt(max(I_*I_-1.02,.01))-2.02);s0=max(s0,-math.sqrt(max(I_*I_-1.02,.01))+.02) if I_>2.6 else s0
        b.rm(nm2,'work',[-I_,V-I_,I_,V+I_],it,round=16 if top else 28,nowin=1,nofill=1,cm=WH,opt=1);b.st([s0,V-1,s0+2,V+1],'W' if I_<=2.6 else 'E',kind='sp',up=not top,dn=k>0,H=HH,room=None)
        if 0<k<n:
            q=Rz((k+1)*HH)
            for F in(['S','N'] if k%2 else ['W','E','S']):
                b.w(F,0 if F in'SN' else V,1.0,.7,1.3,'arch',at={'S':V-q,'N':V+q,'W':-q,'E':q}[F]);z_=Rz(k*HH+1.0);b.ex.append(dict(k='blind',face=F,at={'S':V-z_,'N':V+z_,'W':-z_,'E':z_}[F],c=0 if F in'SN' else V,z=k*HH+1.0,w=.7,h=1.3,st='arch'))
    ua=-(rl-.12)*.5;b.ex+=[dict(k='cyl',on='in',f=n,u=ua-.1,v=V+1.1,z=0,r=.3,h=1.0,m='m:'+rm),dict(k='glowb',on='in',f=n,u=ua-.1,v=V+1.1,z=1.4,r=.36,c='#fff0b0',i=2)];b.f=b.fl[n];b.col(ua-.1,V+1.1,.32,.1)
    b.f=b.fl[0];rd=V-Rz(HH);b.d(0,rd+.19,.95,2.15);b.ex+=[dict(k='box',r=[-.62,V-R0-.12,.62,V-R0+.5],z=0,h=2.45,m='#e9dcc2'),dict(k='box',r=[-.47,V-R0-.16,.47,V-R0-.1],z=.05,h=2.12,m='v:'+rm),pv(-1.4,-3.2,1.4,.2)]
    H_=to;b.cx=dict(paint=[('#cfc4ae' if b.S.get('snow') is None else '#dfe3e6',[-2,-6,2,.5])],grass=GR_.get(b.sy,'#a6bd78'),flat=6);b.out=[dict(p=(H_*.62,-H_*.86,3.4),t=(0,V,H_*.43),f=54,R=60,who=[WHO(-1.8,-2.6)])]
    b.see=[]
    for k in see:q=Rz((k+1)*HH)-.38;b.see.append((k,dict(p=(q*.35,V-q*.78,2.15),t=(-.1,V+q*.5,.7),f=88,who=[]),names[k][0]))
    b.see.append((n,dict(p=(-.5,V-rl*.7,1.9),t=(-.3,V+rl*.7,1.2),f=90,who=[]),'最高一层，灯在窗边'));b.o['lm']=1;return b
E_=lambda s:(s,[])
light(2511,'一家三代，和一只会报时的鹦鹉','岛太小了，散步一圈是二百一十步，奶奶数过。',['每一层的墙上都量过小孩的身高，一直量到第五层','鹦鹉学会了船笛，常常骗人'],'环','#b8493f','#8f3f38',[('换鞋和放绳子的一层',['挂衣钩和鞋','绳卷','架子·rope','木箱','救生圈和船钟架']),('煮饭吃饭的一层',['短灶台','圆饭桌','碗柜','水缸']),('奶奶的一层',['单人床','摇椅','小衣柜','收音机柜']),('爸爸妈妈的一层',['双人床','小衣柜','床头桌']),('小孩的一层',['单人床','写字桌','玩具箱','地球仪']),('写天气的一层',['写字桌','矮书架','气象架']),('放灯油和灯芯的一层',['架子·lamp','坛子']),('看船的一层',['望远镜','圆凳'])],[1,4,6])
light(2508,'兄弟两个，一个煮饭一个讲笑话','最北边的灯，冬天有两个月不用熄。',['第二层的炉子一年四季都烧着','雪埋到第一层的那年，他们从第二层的窗出门，窗台踩出了一个脚印'],'头','#3f5f7f','#3f5f7f',[('铲雪和放柴的一层',['柴堆','柴堆','挂衣钩和鞋','雪橇']),('煮饭和烤火的一层',['一口灶','小铁炉','圆饭桌','水缸']),('放一个冬天吃的东西的一层',['架子·jars','麻袋','架子·jars']),('哥哥的一层',['单人床','小衣柜','床头桌']),('弟弟的一层',['单人床','书堆','圆凳']),('写天气的一层',['写字桌','气象架']),E_('只有楼梯和窗的一层'),('看冰的一层',['望远镜','圆凳'])],[1,3,5])
light(2501,'守灯的老船长','他说陆地走到这里就没有话说了，换海来说。',['楼梯扶手是一整条旧缆绳'],'一道','#d9a03c','#a8672f',[('放船桨和绳子的一层',['桨架','绳卷','挂衣钩和鞋']),('煮鱼汤的一层',['一口灶','圆凳','水缸']),('睡觉的一层',['短床','小衣箱柜' if '小衣箱柜' in KS else '圆凳']),('放航海本子的一层',['矮书架','书堆']),('做瓶中船的一层',['小圆桌','圆凳']),E_('只有楼梯和窗的一层'),('放灯芯的一层',['架子·lamp']),('看船的一层',['望远镜'])],[1,2,4])
light(2505,'南灯村轮流来守，一家一个月','轮到谁家，那个月村里就闻得到谁家的菜。',['每家来的第一天，在墙上画一条自己家的鱼'],'脚','#3f7a72','#3f7a72',[('放渔灯和绳子的一层',['玻璃灯架','绳卷','挂衣钩和鞋']),('煮饭的一层',['一口灶','圆凳','水缸']),('大人睡的一层',['短床','圆凳']),('小孩睡的一层',['短床','玩具箱']),('画满鱼的一层',['小圆桌','圆凳']),('放灯油的一层',['坛子','架子·lamp']),E_('只有楼梯和窗的一层'),('看渔火的一层',['望远镜','圆凳'])],[1,3,4])
light(2498,'从城里来的年轻守灯人','来的时候说只住一年，现在是第九年。',['窗台上九只贝壳，一年一只'],'环','#5f7f68','#4f6f5a',[('放单车和雨衣的一层',['挂衣钩和鞋','木箱']),('煮饭的一层',['一口灶','圆凳','水缸']),('睡觉的一层',['短床','圆凳']),('弹琴的一层',['谱架椅','唱机柜']),('看书的一层',['矮书架','矮靠椅']),('写信的一层',['写字桌']),('放灯芯的一层',['架子·lamp']),('看日出的一层',['圆凳','望远镜'])],[1,3,5])
light(2495,'旧城最老的守灯人','灯换过四次，人换过七个，影子还是那一个。',['石阶中间凹下去，雨天会积一点水','墙里嵌着一块写不清楚的旧石头'],'石','s:#cbbd9f','#6f5a4c',[('放旧铁环和绳子的一层',['绳卷','木箱']),('煮茶的一层',['一口灶','圆凳']),('睡觉的一层',['短床']),('放旧镜片的一层',['旧的灯塔镜片']),E_('只有楼梯和窗的一层'),('放灯油的一层',['坛子','架子·lamp']),E_('只有楼梯和窗的一层'),('看港口的一层',['圆凳'])],[1,3,5])
light(13454,'每十天换一次班的两个人','三块陆地都看得见它，它也看得见三块陆地。',['换班的船来的那天，两个人会多煮一份'],'一道','#b8493f','#8f3f38',[('放小船和救生圈的一层',['救生圈和船钟架','绳卷','挂衣钩和鞋']),('煮饭的一层',['一口灶','圆凳','水缸']),('上下铺的一层',['上下铺']),('听收音机的一层',['收音机柜','矮靠椅']),('放十天吃的东西的一层',['架子·jars','麻袋']),('放电池的一层',['仪表柜']),('看船的一层',['望远镜','圆凳'])],[1,2,3])
light(13455,'没有人住，春天和秋天各有人来擦一次','它自己亮，自己灭，不用人说谢谢。',['第三层有一窝海鸟，擦灯的人会绕过去'],'头','#5f8fa3','#4f7a8f',[('放梯子和水桶的一层',['水桶和浇壶','绳卷']),('放电池的一层',['仪表柜']),('海鸟住的一层',['圆凳']),E_('只有楼梯和窗的一层'),('擦镜片的一层',['架子·lamp'])],[1,2])
light(13439,'灯由监控中心管，修的人一个月来一次','船看它，它看桥墩，谁也不撞谁。',['塔脚一圈防撞的旧轮胎，补过一只'],'环','#d97a3c','#4f6a62',[('放绳子和修理工具的一层',['工具墙' if 0 else '绳卷','木箱']),('放电的一层',['仪表柜','仪表柜' if 0 else '圆凳']),('看桥墩镜头的一层',['控制台']),('躲风的一层',['短床','圆凳']),E_('只有楼梯和窗的一层'),('放备用灯的一层',['架子·lamp'])],[1,2,3])
# 木塔：四条腿，楼梯沿着四边绕上去，每个角一块平台
def wtower(i,nm,use,who,ln,tr,deck,items,nf=4,glass=0,rf=('hip',1.5),leg='v:#7a5d42',brace=1,rn='楼上看的地方',cx_=None):
    b=new(D_(i),nm,use,who,ln,tr,nl=3,shut=None);r=b.parts[i,0];x0,y0,x1,y1=r;W=x1-x0;sw=1.05;k0=4-nf;S=b.S
    roomr=[x0+sw+.1,y0,x1,y1];m=b.mass(roomr,deck+2.75,['gl' if glass else leg],(rf[0],rf[1],roofm(b,dict(roof='gable'),W,W,1.5)[2] if not S.get('th') else 'c:'+S['r'][0],'u',.35),z0=deck,band=0,plinth=0);m['open']=1;b.M=[dict(m,r=r)]
    f=b.floor(2.75,'plank','beam',z=deck);q=[roomr[0]+.12,roomr[1]+.12,roomr[2]-.12,roomr[3]-.12];b.rm(rn,'work',q,items,opt=1,nofill=1,nowin=1);f['enter']=[(roomr[0]+.7,y0+.6)];f['nb']=[0]
    E=b.ex;h=deck/nf;C=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)];ns=max(1,math.ceil(h/.2));rs=h/ns
    for u,v in C:E.append(rod([u,v,-.5],[u,v,deck+(1.15 if u==x0 else 2.7)],.13 if W<5 else .17,leg));E.append(cyl(u,v,-.7,.3,.95,'s:'+S['s']))
    P0=[(x0+sw/2,y0+sw/2),(x1-sw/2,y0+sw/2),(x1-sw/2,y1-sw/2),(x0+sw/2,y1-sw/2)]
    for j in range(nf):       # 第 j 段：从角 a 走到角 b
        a,c=P0[(k0+j)%4],P0[(k0+j+1)%4];L_=math.hypot(c[0]-a[0],c[1]-a[1])-sw;d=((c[0]-a[0])/(L_+sw),(c[1]-a[1])/(L_+sw));zb=h*j;tr_=L_/(ns-1) if ns>1 else L_
        if j:E.append(bx([a[0]-sw/2,a[1]-sw/2,a[0]+sw/2,a[1]+sw/2],zb-.08,.08,'w:#a98a62'))
        for s_ in range(ns-1):
            p=sw/2+tr_*(s_+.5);u,v=a[0]+d[0]*p,a[1]+d[1]*p;hu,hv=(tr_/2+.02,sw/2) if abs(d[0])>.5 else (sw/2,tr_/2+.02);E.append(bx([u-hu,v-hv,u+hu,v+hv],zb+rs*(s_+1)-.05,.05,'w:#a98a62'))
        nx_,ny_=-d[1],d[0]
        for sd in(-1,1):
            o=(nx_*sw/2*sd,ny_*sw/2*sd);A=[a[0]+d[0]*sw/2+o[0],a[1]+d[1]*sw/2+o[1]];B__=[c[0]-d[0]*sw/2+o[0],c[1]-d[1]*sw/2+o[1]];E.append(rod([*A,zb-.05],[*B__,zb+h-.12],.05,leg));E.append(rod([*A,zb+1.0],[*B__,zb+h+.95],.03,leg))
            for t_ in(0,.33,.66,1):p=[A[0]+(B__[0]-A[0])*t_,A[1]+(B__[1]-A[1])*t_];E.append(rod([*p,zb+h*t_-.05],[*p,zb+h*t_+.98],.025,leg))
        o=(-nx_*sw/2,-ny_*sw/2)     # 角上平台外边的栏杆
        if j:q1=[a[0]-d[0]*sw/2+o[0],a[1]-d[1]*sw/2+o[1]];q2=[a[0]+d[0]*sw/2+o[0],a[1]+d[1]*sw/2+o[1]];E.append(rod([*q1,zb+1.0],[*q2,zb+1.0],.03,leg))
    E.append(bx([x0,y0,x0+sw,y0+sw],deck-.08,.08,'w:#a98a62'));E.append(bx([roomr[0]-.1,y0-.1,x1+.1,y1+.1],deck-.2,.2,'w:#8a6f52'))
    for z in [h*(j+1) for j in range(nf)]:
        for n in range(4):E.append(rod([*C[n],z-.14],[*C[(n+1)%4],z-.14],.07,leg))
    if brace:
        for n in range(4):
            for j in range(max(1,int(deck//4.6))):hh=deck/max(1,int(deck//4.6));E.append(rod([*C[n],hh*j+.1],[*C[(n+1)%4],hh*(j+1)-.25],.045,leg)) if n!=(k0)%4 or j else None
    # 楼上：半截栏板，开着的窗；门口在楼梯上来的那个角
    a_,z_=roomr[0],deck;R2=lambda A,B_:E.extend([rod([*A,z_+1.05],[*B_,z_+1.05],.045,leg),bx([min(A[0],B_[0])-.03,min(A[1],B_[1])-.03,max(A[0],B_[0])+.03,max(A[1],B_[1])+.03],z_,.85,leg)])
    R2((a_,y0),(x1,y0));R2((x1,y0),(x1,y1));R2((a_,y1),(x1,y1));R2((a_,y0+1.15),(a_,y1))
    for u,v in((a_,y0),(a_,y1)):E.append(rod([u,v,deck],[u,v,deck+2.75],.09,leg))
    st=P0[k0%4];E.append(pv(st[0]-1.2,y0-3,st[0]+1.2,y0+.6));T_=deck+4.3;b.cx=dict(paint=[('#cfc4ae',[st[0]-1,y0-5,st[0]+1,y0+.5])],grass=GR_.get(b.sy,'#a6bd78'),flat=5);b.out=[dict(p=(-T_*.75,y0-T_*1.0,3.2),t=(0,(y0+y1)/2,T_*.47),f=52,R=34,who=[WHO(st[0],y0-1.4)])];b.shel=1;b.see=[] if 1 else [(0,dict(p=(x1-.5,y0+.5,2.2),t=(a_+.6,y1-.4,.8),f=88,who=[]),rn)];return b
FQ=[('看火情的木塔','看林子的叔叔','他看过最美的不是火，是没有火的早上。','栏杆上刻着每座山的样子，照着看就知道是哪一座','林子里'),('看火情的木塔','麦子熟的时候，村里轮流来','麦子黄了以后，这里天天有人。','桌上压着一张画：哪一块田先收','麦田边'),('看火情的木塔','长滩村的退休船长','山这边看火，海那边看船，他两边都看。','望远镜的一半对着山，一半对着海','海边')]
wtower(13292,*FQ[0][:1],'看火情',*FQ[0][1:3],[FQ[0][3]],7.2,['望远镜','木长凳','守夜灯架'],glass=1)
wtower(13258,*FQ[1][:1],'看火情',*FQ[1][1:3],[FQ[1][3]],7.2,['望远镜','木长凳','收音机柜'],glass=0)
wtower(13237,*FQ[2][:1],'看火情',*FQ[2][1:3],[FQ[2][3]],7.2,['望远镜','藤椅','救生圈和船钟架'],glass=0,leg='v:#8f8068')
wtower(13298,'观鸟塔','看鸟','谁都可以上来','来看鸟的人，后来都学会了不说话。',['栏板上有一排小洞，是给矮的人看的','本子上画着看见过的鸟，有一页全是同一只'],9.0,[P('望远镜',3.0,5.4,'S'),P('木长凳',-.3,3.4,'W'),P('矮书架',-1.2,-.2,'S')],nf=3,glass=0,leg='v:#8f8068')
wtower(13459,'竹岭望火塔','看火情','守塔的女儿，接了爸爸的班','竹子响的时候，她知道是风，不响的时候，她才站起来。',['最后一段梯子有三十六级，每一级都被踩得发亮','塔上的茶壶用绳子吊上来'],14.4,['望远镜','写字桌','小铁炉','木长凳','吊钟和绳','矮书架'],nf=4,glass=1,leg='v:#a98a52') if 0 else None
def big_tower(i=13459):
    b=wtower(i,'竹岭望火塔','看火情','守塔的女儿，接了爸爸的班','竹子响的时候，她知道是风，不响的时候，她才站起来。',['最后一段梯子的扶手换成了竹子，手感比较滑','塔上的茶壶用绳子吊上来'],14.4,['望远镜','写字桌','木长凳','矮书架'],nf=4,glass=1,leg='v:#a98a52');return b
big_tower()
i=D_(13106);b=new(i,'城墙塔楼','看城外的塔','以前是守城的，现在是一对修石头的夫妻','以前看有没有人打来，现在看有没有人来玩。',['楼梯的石阶是反着转的，以前为了挡人','箭窗里住着燕子'],inw='#e6dcc6',win=(.55,1.3,1.1,'arch'),gap=2.6,shut=None,wall='s:#c4b797');body(b,roof=('flat',1.2,'s:#b3a68c','u',0));b.M[0]['roof']=dict(k='none',h=0,m='s:#b3a68c',ax='u',ov=0);b.ex+=[cyl(0,4,Hq[i][3]-.05,4.2,.5,'s:#c4b797',n=40)];R_=3.45;cv=4.0
for k,(n_,kk,it,fl_) in enumerate([('修石头和烧茶的地方','work',['工作台·iron','短灶台','架子·iron','圆凳'],'slab'),('看城外的房间','bed1',['双人床','小衣柜','望远镜','小洗手盆'],'plank')]):
    b.floor(3.2-.2*k,fl_,'flat');b.rm(n_,kk,[-R_,cv-R_,R_,cv+R_],it,round=24,nofill=1,opt=1);b.st([-R_+.5,cv-1,-R_+2.5,cv+1],'E',kind='sp',up=1-k,dn=k,H=3.2,room=None)
b.f=b.fl[0];b.d(0,.3,1.1,2.2,kind='arch');q=b.parts[i,0]
E_c=[rod([3.85*math.cos(a),4+3.85*math.sin(a),Hq[i][3]+.3],[3.85*math.cos(a),4+3.85*math.sin(a),Hq[i][3]+1.25],.36,'s:#c4b797') for a in [math.pi/7*k for k in range(14)]];b.ex+=E_c+[pv(*yd(b,3,.5))];b.du=0;look(b,[(0,'修石头和烧茶的地方',dict(p=(1.6,1.5,2.2),t=(-.6,6,.8),f=88)),(1,'看城外的房间',dict(p=(1.6,1.5,2.2),t=(-.6,6,.8),f=88))],[yd(b,5,1)])
# 木水塔：石头底座一间，上面一只大木桶
i=D_(13349);b=new(i,'木水塔','存水','箍桶的老师傅，每年来紧一次铁圈','它会漏一点点，底下的青苔很感谢它。',['塔脚一圈青苔，形状刚好是水滴落的地方','老师傅说不补，补了青苔就没了'],wall='s:#8f8d80',inw='#d8d0bc',shut=None,nl=2);r=b.parts[i,0];V=(r[1]+r[3])/2;b.mass([-2.6,V-2.6,2.6,V+2.6],3.4,['s:#8f8d80'],('none',),round_=20,band=0,plinth=0);m=b.mass([-3.3,V-3.3,3.3,V+3.3],12.2,['v:#8a6a4a'],('cone',2.1,RF('#6d6a4c'),'u',.3),z0=6.6,round_=24,band=0,plinth=0);m['nowin']=1;b.M=[dict(m,r=r)];f=b.floor(3.2,'slab','flat',ms=[0]);b.rm('放水泵的一间','work',[-2.2,V-2.2,2.2,V+2.2],['水泵','仪表柜'],round=20,nofill=1,nowin=1,opt=1);b.d(0,V-2.4,.95,2.1)
b.ex+=[cyl(0,V,3.4,2.75,.3,'w:#6f5138'),cyl(0,V,6.3,3.4,.32,'w:#6f5138')]+[rod([2.3*math.cos(a),V+2.3*math.sin(a),3.5],[2.9*math.cos(a),V+2.9*math.sin(a),6.4],.15,'v:#6f5138') for a in [math.pi/4*k+.39 for k in range(8)]]+[rod([2.35*math.cos(a),V+2.35*math.sin(a),3.7],[2.85*math.cos(a+.78),V+2.85*math.sin(a+.78),6.2],.06,'v:#6f5138') for a in [math.pi/4*k+.39 for k in range(8)]]+[dict(k='cyl',u=0,v=V,z=z,r=3.35,r2=3.35,h=.13,m='m:#5f5a50',n=40) for z in(7.2,8.3,9.5,11.0)]+[rod([0,V,3.4],[0,V,6.6],.16,'m:#7a6a58')]+[rod([3.42+0*k,V-.25,z],[3.42,V+.25,z],.022,'m:#4a5254') for k,z in enumerate([.4+.33*q_ for q_ in range(36)])]+[rod([3.42,V+e*.25,.2],[3.42,V+e*.25,12.1],.03,'m:#4a5254') for e in(-1,1)]+[dict(k='cyl',u=1.4,v=V-3.3,z=-.02,r=1.5,r2=1.5,h=.05,m='#6f8f55',n=20)];b.du=0;b.cx=dict(paint=[('#cfc4ae',[-1.4,-5,1.4,V-2])],grass='#8fa86a',flat=5);b.out=[dict(p=(11,-15,3),t=(0,V,6.6),f=52,R=30,who=[WHO(-1.6,-1)])];b.see=[(0,dict(p=(.6,V-1.5,2.2),t=(-.2,V+1.6,.8),f=86,who=[]),'放水泵的一间')]
# 沙舟车棚和茶馆
i=D_(13330);b=shelter(i,'沙舟车棚','借沙舟','修沙舟的父子','布一鼓起来，就知道今天可以走远一点。',['柱子上刻着沙尘来过的日子','布补过七块，每一块颜色都不同'],['轮胎架','工具车','骆驼鞍架','坛子','坐垫地台'],g=5.4,flr='slab');r=b.parts[i,1];z=Hq[i][3]
b.ex+=[dict(k='slope',m='c:#d9b98a',p=[(r[0],r[1],z-.25),(r[2],r[1],z-.55),(r[2],r[3],z-.2),(r[0],r[3],z+.1)])]+[cyl(u,v,0,.09,z-.2,'v:#8a6a4b') for u in(r[0]+.3,(r[0]+r[2])/2,r[2]-.3) for v in(r[1]+.3,r[3]-.3)]+[pv(*r)]+[fu('汽车',r[0]+4.4+k*4.4,(r[1]+r[3])/2,'S',k) for k in range(3)]
i=D_(13331);b=roundh_(i) if 0 else None
b=new(i,'沙舟茶馆','喝茶','泡茶的老板','先喝茶，再谈沙舟，谈沙舟以前再喝一杯。',['圆顶上的小洞，中午会有一根光柱站在正中间'],win=(.6,.9,1.3,'arch'));m=body(b)[0];rr_=m['r'];R_=(rr_[2]-rr_[0])/2;cu,cv=(rr_[0]+rr_[2])/2,(rr_[1]+rr_[3])/2;b.floor(3.2,'tile','flat');b.rm('泡茶和喝茶的圆屋','living',[cu-R_+.4,cv-R_+.4,cu+R_-.4,cv+R_-.4],['矮桌和坐垫','矮桌和坐垫','一口灶','水缸','坛子'],round=24,nofill=1,nowin=1,opt=1);b.d(cu,cv-R_+.2,1.0,2.1,kind='arch');b.du=0;b.ex+=[pv(-2,-3,2,.4)]+porchlet(b,0,2);look(b,[(0,'泡茶和喝茶的圆屋',dict(p=(cu+1.2,cv-2.4,2.2),t=(cu-.6,cv+1.6,.7),f=88))],[[-2,-5,2,0]])
term(13549,'灯河巴士总站','晚班的司机和修灯的学徒','这里的末班车，比第一班车热闹。',['每一条路线在墙上是一盏颜色不同的灯','长椅的扶手是旧船桨'],('卖鱼丸汤的小卖部','shop',['面摊吧台','一口灶','货架·jars','冷柜']),['灯笼架'],t=2,win=(1.6,1.6,.8,'lat'))
# 过铁轨的天桥：桥面高 5.6 米，两头的楼梯顺着铁轨往站房那边下来
i=D_(1963);b=new(i,'过铁轨的天桥','过铁轨','下车的人和看火车的小孩','站在中间，火车从脚下过去，像有人翻了一页书。',['中间的栏杆最亮，因为小孩都趴在那里'],wall='v:#8a7a62',shut=None,nl=2);r=b.parts[i,0];Z=5.6
m=b.mass(r,Z+2.5,['v:#8a7a62'],('gable',1.1,RF(b.rf),'v',.3),z0=Z,band=0,plinth=0);m['open']=1;b.M=[dict(m)];f=b.floor(2.5,'plank','none',z=Z);f['nb']=[0];b.rm('桥面','pass',[r[0]+.3,r[1]+.1,r[2]-.3,r[3]-.1],[],nofill=1,nowin=1,lamp=0);f['enter']=[(0,r[1]+.8),(0,r[3]-.8)];leg='v:#7a5d42';E=b.ex
E+=[bx([r[0],r[1],r[2],r[3]],Z-.35,.33,'w:#8a6f52')]+[rod([u,v,-.5],[u,v,Z+2.5],.13,leg) for u in(r[0]+.15,r[2]-.15) for v in(r[1]+.15,r[3]-.15)]+[bx([u-.05,r[1]+(1.6 if u>0 else .1),u+.05,r[3]-(1.6 if u>0 else .1)],Z,1.1,leg) for u in(r[0]+.15,r[2]-.15)]+[bx([r[0],v-.05,r[2],v+.05],Z,1.1,leg) for v in(r[1]+.1,r[3]-.1)]
ns=28;rs=Z/ns;L_=.27
for v0 in(r[1]+.1,r[3]-1.6):
    u=r[2];z=Z
    for k in range(ns-1):
        u+=L_ if k!=13 else 1.3;z-=rs;w_=L_ if k!=13 else 1.3;E.append(bx([u-w_,v0,u+.02,v0+1.5],z-.05,.05,'w:#a98a62'))
    for v in(v0,v0+1.5):
        E+=[rod([r[2],v,Z-.15],[r[2]+13*L_,v,Z-13*rs-.15],.06,leg),rod([r[2]+13*L_+1.3,v,Z-14*rs-.15],[u,v,.1],.06,leg),rod([r[2],v,Z+.95],[r[2]+13*L_,v,Z-13*rs+.95],.035,leg),rod([r[2]+13*L_+1.3,v,Z-14*rs+.95],[u,v,1.1],.035,leg),rod([r[2]+13*L_,v,0],[r[2]+13*L_,v,Z-13*rs+.95],.08,leg),rod([r[2]+13*L_+1.3,v,0],[r[2]+13*L_+1.3,v,Z-14*rs+.95],.08,leg),rod([u,v,0],[u,v,1.1],.05,leg)]
b.du=0;b.o['ref']='stair';b.cx=dict(paint=[('#b9b0a0',[r[0]-6,r[1]+2.2,r[2]+12,r[3]-2.2])],grass=GR_.get('南','#a6bd78'),flat=5);b.out=[dict(p=(14,-13,5.2),t=(3,6,3.4),f=52,R=30,who=[WHO(5.5,-1.2)])];b.see=[]
# 塌了的旧屋和旧墙：留着，长草，不修
def ruin(i,nm,ln,tr,m_,seed=1):
    R=random.Random(i+seed);b=new(D_(i),nm,'没有人用','没有人',ln,tr,t=0,wall=m_,shut=None,nl=0);r=b.parts[i,0];W,D=r[2]-r[0],r[3]-r[1];thin=min(W,D)<2;b.ex=[];m=b.mass(r,2.6,[m_],('none',),band=0,plinth=0);m['open']=1;b.M=[m];f=b.floor(2.6,'earth','none');f['nb']=[0]
    def wl(a,c,ax,at,th):
        x=a;hh=R.uniform(1.2,2.8)
        while x<c-.05:w=min(R.uniform(.5,1.1),c-x);hh=max(.25,min(3.1,hh+R.uniform(-.8,.7)));b.ex.append(bx([x,at-th/2,x+w,at+th/2] if ax=='u' else [at-th/2,x,at+th/2,x+w],-.4,hh+.4,m_));x+=w
    if thin:
        b.rm('旧墙','pass',[r[0]+.02,r[1]+.02,r[2]-.02,r[3]-.02],[],nofill=1,nowin=1,lamp=0)
        if W>D:wl(r[0],r[2],'u',(r[1]+r[3])/2,min(1.0,D*.62))
        else:wl(r[1],r[3],'v',(r[0]+r[2])/2,min(1.0,W*.62))
    else:
        b.rm('长草的地面','pass',[r[0]+.5,r[1]+.5,r[2]-.5,r[3]-.5],['木箱'] if 0 else [],nofill=1,nowin=1,lamp=0);wl(r[0],-.9,'u',r[1]+.25,.5);wl(.6,r[2],'u',r[1]+.25,.5);wl(r[1]+.5,r[3]-.5,'v',r[0]+.25,.5);wl(r[1]+.5,r[1]+D*.45,'v',r[2]-.25,.5);wl(r[0],r[2],'u',r[3]-.25,.5)
        b.ex+=[rod([r[0]+.4,r[3]-.6,2.4],[r[0]+3.4,r[1]+2.2,.15],.12,'v:#5f4d38'),rod([r[0]+1.6,r[3]-.6,2.2],[r[0]+4.4,r[1]+3.6,.12],.1,'v:#5f4d38')]
    for k in range(9 if not thin else 6):u,v=R.uniform(r[0]-.8,r[2]+.8),R.uniform(r[1]-.9,r[3]+.9);s_=R.uniform(.18,.42);b.ex.append(bx([u-s_,v-s_*.7,u+s_,v+s_*.7],-.1,s_*1.1+.1,m_))
    f['enter']=[((r[0]+r[2])/2,(r[1]+r[3])/2)];b.ex+=[dict(k='flowers',u=R.uniform(r[0]+.6,r[2]-.6),v=R.uniform(r[1]+.2,r[3]-.2),r=.5,c=['#8fa86a','#d9c77a'],n=14) for _ in range(5)];b.du=0;L=max(W,D);b.cx=dict(paint=[],grass=GR_.get(b.sy,'#a6bd78'),flat=5);b.out=[dict(p=(r[2]+L*.5+3,r[1]-L*.6-4,3.4),t=(0,(r[1]+r[3])/2,.9),f=52,R=24,who=[WHO(r[2]+1.5,r[1]-.4)])];b.see=[];return b
ruin(13283,'塌了一半的旧屋','屋顶先走了，墙还在等。',['炉子的位置长出一棵小树','门槛还在，跨过去的人还是会低一下头'],'s:#8f8d7c')
ruin(13278,'旧墙，长的一段','以前是谁家的院子，现在是蜥蜴的。',['墙上还看得见一扇窗的下半截'],'s:#b8906a')
ruin(13279,'旧墙，转角的一段','风从同一个缺口进来，已经三百年。',['缺口的边被风磨圆了'],'s:#b8906a')
ruin(13280,'旧墙，最短的一段','只剩这么一点，还是站得很直。',['有人在上面放了一只小石头鸟'],'s:#b8906a')

# 长雨棚的椅子：顺着棚子排，背后留一条走道
for k_,b_ in lao.ALL.items():
    if k_.startswith(('站台雨棚','候车棚')):
        r=b_.parts[b_.id,0];W,D=r[2]-r[0],r[3]-r[1];L_=max(W,D);n_=int((L_-3)//6.4);m_=b_.f['rooms'][0] if b_.f['rooms'] else None
        m_['items']=[(P('候车长椅',(L_-n_*6.4)/2+3.2+j*6.4,.6,'N') if W>D else P('候车长椅',.95 if b_.sy in '沙盐坡' else .6,(L_-n_*6.4)/2+3.2+j*6.4,'E')) for j in range(n_)];b_.f['enter']=[(r[0]+.6,r[1]+.45),(r[2]-.6,r[1]+.45),(r[2]-.5,r[3]-.5)]
# 旁边那一块跟屋里不通的，另外开一扇门：柴房、骆驼棚
for i,q,dr_,nm_,it in [(13758,[-1.65,5.33,3.35,7.55],(.8,7.68),'柴房',['柴堆','工具墙','木箱']),(13090,[2.73,2.45,4.95,5.95],(3.8,2.32),'放马鞍和草料的房间',['干草堆','木箱']),(13071,[-11.25,-7.85,-6.75,3.75],(-6.62,-4.4),'骆驼睡觉的棚屋',['干草堆','干草堆','骆驼鞍架','水缸','水桶和浇壶']),(13105,[2.23,.25,4.55,4.45],(3.4,.12),'柴房',['柴堆','梯凳']),(13107,[-4.95,2.75,-2.93,7.05],(-3.95,2.62),'晾草药的小间',['竹匾架','架子·herb']),(9865,[-4.25,9.43,-.55,10.95],(-2.4,11.08),'放鱼篓的小间',['篮子堆','架子·basket']),(9927,[2.93,1.35,4.85,6.25],(3.9,1.22),'放盐袋的小间',['麻袋','坛子']),(2520,[-4.45,1.85,-2.43,4.55],(-3.4,1.72),'柴房',['柴堆','木箱'])]:
    b=next(x for x in lao.ALL.values() if x.id==i);b.f=b.fl[0];b.rm(nm_,'store',q,it,opt=1,nofill=1,nowin=1);w_=1.9 if i==13071 else .95;b.d(*dr_,w_,2.3 if i==13071 else 2.05)
b=lao.ALL['眠风分拣场 2396'];m_=next(m for m in b.fl[0]['rooms'] if m['r'][0]<-20);m_['add']=[[-7.6,-7.25,-1.15,-.27]]

for i in(1938,13445):      # 前面有小坡，从另一边拍
    b=next(x for x in lao.ALL.values() if x.id==i);c=b.out[0];c['p']=(-c['p'][0],c['p'][1]*.8,c['p'][2]+4.5)
