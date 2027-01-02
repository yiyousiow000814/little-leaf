# 小叶镇的公用建筑和大房子：每栋每层的房间、门、楼梯、窗、家具。产物和住家同一种格式
import colorsys,re,sys,math,json,random,os
HERE=os.path.dirname(os.path.abspath(__file__));os.environ.setdefault('HP',HERE);sys.path[:0]=[HERE,os.path.dirname(HERE)+'/leaf',os.path.dirname(HERE)];sys.path.remove(HERE);sys.path.insert(0,HERE)
import pl,furn
from furn import furnish,K
from bigkm import KB,MB
from core import r2,R4,ov
K.update(KB)
TI,PT,CW=.4,.12,1.5
OUT={};HT=[]
WHITE='#f3ecda'
PALETTE=dict(school=('#f2ead6','#dfe8d6','#f4dfc0'),med=('#eef1ea','#dfeae6','#f2e6d2'),town=('#efe3cc','#e2e6d6','#eed9c0'),work=('#e9e0cd','#dcdccb','#e8d5bd'),kid=('#f7ecd2','#f6dccb','#dceadb'))
FLR=dict(cob='不规则石板 #cbbd9d',earth='夯实的泥土 #bd9f74',tile='浅灰石板 #c9c2ae',check='黑白旧花砖 #efe6d2 和 #b9cdbd',red='红褐方砖 #d89a78',wood='宽木板 #d0a670',pale='宽木板 #dec79c',conc='红褐方砖 #cfc4ac',white='黑白旧花砖 #f2eee2 和 #cfdcd8')
from PIL import Image as Im_;import numpy as np_
HM_=np_.array(Im_.open(pl.D+'高度图_16位.png')).astype(float)/50-200
OX,OY=7050,8286
from gr import gz as gnd
def gnd_old(x,y):
    i=min(max((x-OX)/6-.5,0),HM_.shape[1]-1.1);j=min(max((y-OY)/6-.5,0),HM_.shape[0]-1.1);a,c=int(i),int(j);u,v=i-a,j-c;return (HM_[c,a]*(1-u)+HM_[c,a+1]*u)*(1-v)+(HM_[c+1,a]*(1-u)+HM_[c+1,a+1]*u)*v
P_=dict((q['id'],q) for _,q in pl.F)
D2W={}
def cname(c):
    r,g_,b=[int(c[k:k+2],16) for k in(1,3,5)];h,l,s=colorsys.rgb_to_hls(r/255,g_/255,b/255);h*=360
    return '浅灰瓦' if l>.8 else '灰瓦' if s<.13 else '红瓦' if h<18 or h>340 else '褐瓦' if h<34 and s<.45 else '橙瓦' if h<34 else '金黄瓦' if h<60 else '绿瓦' if h<170 else '蓝灰瓦' if s<.3 else '蓝瓦' if h<260 else '紫灰瓦'
from shapely.geometry import shape,Point
from shapely import STRtree
RD=[shape(f['geometry']) for f in json.load(open(pl.D+'道路.geojson'))['features']];RT=STRtree(RD)
def side(q,W,D,door):      # 门面朝哪边：门在哪边就哪边，没有门的朝最近的路
    best=None
    for n in range(4):
        w,d=(q['w'],q['d']) if n%2==0 else (q['d'],q['w'])
        if abs(w-W)>.5 or abs(d-D)>.5:continue
        a=q['angle']+n*math.pi/2;x,y=q['x']-math.sin(a)*d/2,q['y']+math.cos(a)*d/2;pt=Point(x,y);e=RD[RT.nearest(pt)].distance(pt)
        if door:
            v=d/2-(-(door[0]-q['x'])*math.sin(a)+(door[1]-q['y'])*math.cos(a))
            if abs(v)<1.2:e-=100
        if best is None or e<best[0]:best=(e,n)
    assert best,('尺寸不对',q,W,D);return best[1]
import look
MAIS=set(MB)|{n for n in K if look.SUF(n)=='@麦'};ONE_={n+'@' for n in look.ONE if n in MAIS}
ROUND={'石磨','主轴','粮斗','圆粮堆','圆坐台','吊袋口','草捆卷','铁砧','圆饭桌'}
class B:
    """一栋：W 宽 D 深，u 从门面正中往右，v 从门面往里"""
    def __init__(s,i,name,use,W,D,H,roof,who,line,trace,pal='town',door=0,dw=1.8,dh=2.4,n=None,part=0,rect=None,z=None,win=(1.3,1.7,.95),shut='#5f8a72',dc='#5f8a72',doors=(),wall='#f3e8cf',rise=2.6,extra=None):
        s.i=i*100+part if part else i;s.z=z if z is not None else pl.LV[i]
        if rect:      # 接在主楼旁边的一块：rect=(主楼编号,[u0,v0,u1,v1],门面朝哪边：1 朝左 2 朝后 3 朝右 0 朝前)
            m,q,rn=rect;m=OUT[m];cu,cv=(q[0]+q[2])/2,(q[1]+q[3])/2;s.x,s.y=pl.WLD(dict(x=m.x,y=m.y,a=m.a,D=m.D),cu,cv);s.a=m.a+rn*math.pi/2;a_,b_=q[2]-q[0],q[3]-q[1];W,D=(a_,b_) if rn%2==0 else (b_,a_);s.real=(W,D);s.z=m.z if z is None else z
        else:
            q=P_[i]['parts'][0]
            if n is None:n=side(q,W,D,P_[i].get('door'))
            s.x,s.y,s.a=q['x'],q['y'],q['angle']+n*math.pi/2;s.real=(q['w'],q['d']) if n%2==0 else (q['d'],q['w'])
        s.W,s.D=W,D;s.H=list(H);s.fl=[];s.nm=name;s.use=use;s.roof=roof;s.who=who;s.line=line;s.trace=trace;s.pal=PALETTE[pal];s.door,s.dw,s.dh=door,dw,dh;s.win=win;s.shut,s.dc=shut,dc;s.doors=list(doors);s.wallc=wall;s.rise=rise;s.st=None;s.ex=extra or {};s.wins=[]
        s.U0,s.U1,s.V0,s.V1=-W/2+TI,W/2-TI,TI,D-TI;OUT[s.i]=s
    def floor(s,flr,wainscot=None):
        s.f=dict(rooms=[],walls=[],ds=[],flr=FLR[flr],wp=wainscot);s.fl.append(s.f);return s.f
    def room(s,nm,k,r,items=(),**o):
        m=dict(名=nm,r=R4(r),k=k,items=list(items),**o);s.f['rooms'].append(m);return m
    def wall(s,*q):s.f['walls'].append(R4(q))
    def dr(s,ax,at,c,w=1.0,h=2.15,t='门'):s.f['ds'].append(dict(向=ax,在=r2(at),中=r2(c),宽=w,高=h,种=t))
    # 一排房间：从 u0 到 u1，靠 v0..v1；door 在 dv 那面。每间 (名,类,宽或None,家具,选项)
    def row(s,u0,u1,v0,v1,side,L):
        fx=sum(x[2] or 0 for x in L);fr=[x for x in L if not x[2]];w=(u1-u0-PT*(len(L)-1)-fx)/max(1,len(fr));u=u0;y=v1 if side=='S' else v0      # side S：这排在过道前面（街那边），门开在 v1
        y0=y if side=='S' else y-PT
        for j,x in enumerate(L):
            o=x[4] if len(x)>4 else {};b=u+(x[2] or w);b=u1 if j==len(L)-1 else b
            if o.get('stair'):
                sl=min(v1-v0,o.get('sl',3.9));n_=[r2(u),r2(v0),r2(b),r2(v0+sl)];s.st and max(abs(p-q) for p,q in zip(s.st,n_))>.05 and print('楼梯上下没对齐',s.i,s.st,n_);s.st=n_
                if v1-v0-sl>.9:s.wall(u,v0+sl,b,v0+sl+PT);s.room('楼梯后面的空间','void',[u,v0+sl+PT,b,v1])
            elif o.get('open'):s.room(x[0],x[1],[u,v0-(0 if side=='S' else 0),b,v1],x[3],**{k:v for k,v in o.items() if k not in('open',)});s.dr('u',y0+PT/2,(u+b)/2,min(b-u-.4,4.0),2.5,'通口');s.wall(u,y0,b,y0+PT)
            else:
                s.room(x[0],x[1],[u,v0,b,v1],x[3],**{k:v for k,v in o.items() if k not in('two','dw','at')});s.wall(u,y0,b,y0+PT);W_=o.get('dw',1.0);
                if o.get('two') and b-u>5:s.dr('u',y0+PT/2,u+1.0,W_);s.dr('u',y0+PT/2,b-1.0,W_)
                else:s.dr('u',y0+PT/2,(u+b)/2 if b-u<2.6 or o.get('at')=='c' else (u+1.0 if (j%2==0)^(o.get('at')=='r') else b-1.0),W_)
            if j<len(L)-1:s.wall(b,v0,b+PT,v1)
            u=b+PT
    # 中间一条过道，前后两排
    def corr(s,fd,front,back,cw=1.8,flr='wood',items=(),nm='过道',wp=None):
        s.floor(flr,wp);y=s.V0+(fd+PT if front else 0);s.room(nm,'hall',[s.U0,y,s.U1,y+cw],items)
        if front:s.row(s.U0,s.U1,s.V0,s.V0+fd,'S',front)
        if back:s.row(s.U0,s.U1,y+cw+PT,s.V1,'N',back)
        if back and s.st and not any(x[1]=='void' for x in back):pass
        return s.f
    # 一个大厅，里面隔出几间：sub=[(名,类,[u0,v0,u1,v1],家具,(门在哪面,门中,门宽))]
    def hall(s,nm,items,sub=(),flr='wood',wp=None,box=None):
        s.floor(flr,wp);s.room(nm,'hall',box or [s.U0,s.V0,s.U1,s.V1],items);m=s.f['rooms'][0]
        m['cut']=[]
        for n,k,q,it,(F,c,w) in sub:
            s.room(n,k,q,it);a,b,x,y=q;e=lambda v,t:abs(v-t)<.02
            if not e(a,s.U0):s.wall(a-PT,b-(0 if e(b,s.V0) else PT),a,y+(0 if e(y,s.V1) else PT))
            if not e(x,s.U1):s.wall(x,b-(0 if e(b,s.V0) else PT),x+PT,y+(0 if e(y,s.V1) else PT))
            if not e(b,s.V0):s.wall(a,b-PT,x,b)
            if not e(y,s.V1):s.wall(a,y,x,y+PT)
            at={'S':b-PT/2,'N':y+PT/2,'W':a-PT/2,'E':x+PT/2}[F];s.dr('u' if F in'SN' else 'v',at,c,w);m['cut'].append([a-PT,b-PT,x+PT,y+PT])
        return s.f
# ———— 家具：('名',) 自动靠墙；('排','名',列,行,列距,行距,背靠,[u0,v0,u1,v1] 或 None)；('放','名',u,v,背靠)  u v 是房间左前角起
def place(b,m,f,ds,wl):
    r=m['r'];pre=[];auto=[];SW={'S':0,'N':0,'W':1,'E':1}
    def put(n,cx,cy,F):
        w,d,h,_=K[n];w,d=(d,w) if SW[F] else (w,d);pre.append((n,[cx-w/2,cy-d/2,cx+w/2,cy+d/2],F,h))
    for it in m['items']:
        if isinstance(it,str):auto.append(it)
        elif it[0]=='排':
            _,n,nx,ny,gx,gy,F=it[:7];q=it[7] if len(it)>7 and it[7] else [0,0,r[2]-r[0],r[3]-r[1]];cx,cy=r[0]+(q[0]+q[2])/2,r[1]+(q[1]+q[3])/2
            for i in range(nx):
                for j in range(ny):put(n,cx+(i-(nx-1)/2)*gx,cy+(j-(ny-1)/2)*gy,F)
        else:
            _,n,u,v,F=it;w,d,h,_=K[n];w,d=(d,w) if SW[F] else (w,d);W_,D_=r[2]-r[0],r[3]-r[1];u=u if u>=0 else W_+u;v=v if v>=0 else D_+v
            u=min(max(u,w/2),W_-w/2);v=min(max(v,d/2),D_-d/2);put(n,r[0]+u,r[1]+v,F)
    keep=[];zone=[]
    for d in ds:
        c,a,w=d['中'],d['在'],d['宽']/2;zone.append([c-w,a-.95,c+w,a+.95] if d['向']=='u' else [a-.95,c-w,a+.95,c+w])
    for z in m.get('cut',[]):zone.append(z)
    if b.st and len(b.fl)>1:x=b.st;zone.append([x[0],x[1]-1.0,x[2],x[3]])
    for n,q,F,h in pre:
        if q[0]<r[0]-.01 or q[1]<r[1]-.01 or q[2]>r[2]+.01 or q[3]>r[3]+.01:b.err.append((m['名'],n,'出界',R4(q),r));continue
        if n!='圆书架' and any(ov(q,z) for z in zone):b.err.append((m['名'],n,'挡门'));continue
        if n!='圆书架' and any(k[0]!='圆书架' and ov(q,k[1]) for k in keep):b.err.append((m['名'],n,'相叠'));continue
        keep.append((n,q,F,h))
    if b.ex.get('圆'):
        R_=b.ex['圆']['内径'][f];cy=b.D/2
        for n,q,F,h in keep:
            if n in('圆书架',):continue
            e=max(math.hypot(x,y-cy) for x in(q[0],q[2]) for y in(q[1],q[3]))
            if e>R_+(.12*max(q[2]-q[0],q[3]-q[1]) if n in ROUND else .04):b.err.append((m['名'],n,'出圆墙',r2(e),R_))
        m['st']=None;return [dict(东西=n,r=R4(q),背=F,高=h) for n,q,F,h in keep],[]
    n_=m['名'];A=(r[2]-r[0])*(r[3]-r[1])
    st=m.get('fill','auto')
    if st=='auto':
        has=lambda *w:any(x in n_ for x in w)
        st=None if m['k'] in('wc','bath','land','void') or min(r[2]-r[0],r[3]-r[1])<2.7 or b.use!='幼儿园' and has('班') or has('体育馆','水阀','钟','温室','铁轨','消防车','磨面','门厅和信箱','考笔试','练手脚','窑') else 'kitchen' if has('厨房','做饭','做菜','烧水','吃饭','食堂') else 'store' if has('仓库','放菜','分货','理货') else 'shop' if has('卖场') else 'sit' if has('候车','摆新车','轮椅') else 'kids' if b.use=='幼儿园' or has('小孩') else 'work' if has('修','工','车','木','泵','电','做砖','器材','工具','化验','缝') else 'med' if b.use in('医院','卫生站') and not has('晒太阳','看书','值班','院长','开会') else 'office' if has('登记','收','档案','管','老师','校长','院长','售票','写合同','考官','地图','病历','照片','接线','编','队长') else 'sit'
        if st and A<14 and st not in('kitchen',):st=None
    m['st']=st;m['nr']=int(abs(r[0])*3+abs(r[1])+f)
    m['pre']=[dict(东西=n,r=R4(q),背=F,高=h) for n,q,F,h in keep];m['ls']=auto;m['zone0']=m.get('cut',[])
    out,miss=furnish('big',m,ds,wl,[],random.Random(b.i*7+f),[b.st[0],b.st[1]-1.0,b.st[2],b.st[1]] if b.st and r[1]<b.st[1]<=r[3]+.3 else None)
    return out,miss
def finish(b):
    b.err=[];R=random.Random(b.i);W,D=b.W,b.D;z=[0]
    for h in b.H:z.append(r2(z[-1]+h))
    doors=[dict(层=b.ex.pop('正门层',1),面='S',中=r2(b.door),宽=b.dw,高=b.dh,种='大门')]+[dict(层=1,面=F,中=c,宽=w,高=h,种=t) for F,c,w,h,t in b.doors]
    wins=[];ww,wh,sill=b.win
    for f,x in enumerate(b.fl):
        for m in x['rooms']:
            r=m['r'];
            if m['k']=='void' or b.ex.get('圆'):continue
            for F,e,a,c in(('S',abs(r[1]-b.V0),r[0],r[2]),('N',abs(r[3]-b.V1),r[0],r[2]),('W',abs(r[0]-b.U0),r[1],r[3]),('E',abs(r[2]-b.U1),r[1],r[3])):
                if e>.05 or f==0 and F in b.ex.get('无窗面一楼','') or F in b.ex.get('无窗面','') or m.get('nowin'):continue
                small=m['k'] in('wc','bath','store');l=c-a;w,h,s0=(.7,.75,1.45) if small else m.get('win') or (ww,min(wh,b.H[f]-sill-.45),sill)
                n=max(1,int(l/(w*(m.get('gap') or 1.6)+1.0))) if l>w+.4 else 0
                if small:n=min(n,2)
                for k in range(n):
                    u=a+l*(k+.5)/n
                    if any(d['层']==f+1 and d['面']==F and abs(d['中']-u)<(d['宽']+w)/2+.2 for d in doors):continue
                    if any(z_[0]-.05<u+w/2 and z_[2]+.05>u-w/2 and (z_[1]<r[1]+.1 if F=='S' else z_[3]>r[3]-.1) for z_ in m.get('cut',[])) and F in'SN':continue
                    if any(z_[1]-.05<u+w/2 and z_[3]+.05>u-w/2 and (z_[0]<r[0]+.1 if F=='W' else z_[2]>r[2]-.1) for z_ in m.get('cut',[])) and F in'WE':continue
                    wins.append(dict(层=f+1,面=F,中=r2(u),底=s0,宽=w,高=r2(h),式=m.get('式') or b.ex.get('窗式') or '白框十字窗',间=m['名']))
    for f,L_ in enumerate((b.ex.get('圆') or {}).get('窗',[])):
        for t,w,s0,h in L_:wins.append(dict(层=f+1,面='圆',角度=t,底=s0,宽=w,高=h,式=b.ex.get('窗式') or '白框十字窗',间=b.fl[f]['rooms'][0]['名']))
    if b.ex.get('拱窗'):
        wins=[w for w in wins if not(w['层']==1 and w['面']=='S')]
        for u in b.ex['拱窗']:wins.append(dict(层=1,面='S',中=u,底=.8,宽=1.25,高=3.5,式='高拱窗，上面半圆，石头窗框',间=next(m['名'] for m in b.fl[0]['rooms'] if m['r'][1]<b.V0+.1 and m['r'][0]<u<m['r'][2])))
    if b.ex.get('钟塔'):
        wins=[w for w in wins if w['层']<3]
        for F in 'SNWE':
            for c in(-1.5,1.5):wins.append(dict(层=4,面=F,中=r2(c+(0 if F in 'SN' else D/2)),底=.9,宽=1.7,高=2.6,式='半圆拱洞，没有玻璃',间='挂钟的顶层'))
            wins.append(dict(层=3,面=F,中=0 if F in 'SN' else D/2,底=1.1,宽=2.6,高=2.6,式='钟面',间='钟面后面的机芯'))
    if b.ex.get('窗板'):
        for w in wins:
            if w['宽']<1.6 and w['底']<1.3:w['窗板']=b.ex['窗板']
    o_=b.i if b.i in P_ else b.i//100;pc=P_[o_]['parts'][0]['color'] if o_ in P_ else None
    if pc and b.i!=2076 and not re.search('玻璃|铁箱',b.roof[1]):b.roof=(b.roof[0],cname(pc)+' '+pc)
    if o_ in D2W:b.wallc=D2W[o_]
    F_=[]
    for f,x in enumerate(b.fl):
        rm=[]
        for m in x['rooms']:
            r=m['r'];ds=[dict(向='u',在=.3,中=b.door,宽=b.dw)]*(f==0) if b.ex.get('圆') else [d for d in x['ds'] if (r[0]-.2<d['中']<r[2]+.2 and r[1]-.3<d['在']<r[3]+.3 if d['向']=='u' else r[1]-.2<d['中']<r[3]+.2 and r[0]-.3<d['在']<r[2]+.3)]
            if 1:
                for d in [d for d in doors if d['层']==f+1]:
                    at={'S':0.3,'N':D-.3,'W':-W/2+.3,'E':W/2-.3}[d['面']];e={'S':r[1],'N':r[3],'W':r[0],'E':r[2]}[d['面']]
                    if abs(at-e)<.4 and (r[0]<d['中']<r[2] if d['面'] in'SN' else r[1]<d['中']<r[3]):ds.append(dict(向='u' if d['面'] in'SN' else 'v',在=at,中=d['中'],宽=d['宽']))
            wl=[] if b.ex.get('圆') else [(w['面'],w['中']-w['宽']/2,w['中']+w['宽']/2) for w in wins if w['层']==f+1 and w['间']==m['名'] and w['底']<1.6 and (r[0]<w['中']<r[2] if w['面'] in'SN' else r[1]<w['中']<r[3])]
            out,miss=([],[]) if m['k']=='void' else place(b,m,f,ds,wl)
            if miss:b.err.append((m['名'],miss,'放不下',[round(r[2]-r[0],1),round(r[3]-r[1],1)]))
            q=dict(名=m['名'],类={'hall':'pass' if (r[3]-r[1])<2.6 else 'big'}.get(m['k'],m['k']),范围=r,家具=[{'东西':i['东西'],'范围':i['r'],'背靠':{'S':'前','N':'后','W':'左','E':'右'}[i['背']],'高':i['高'],'型号':i['东西']+'_'+('A' if i['东西']+'@' in ONE_ else 'ABC'[(b.i+f+int(abs(i['r'][0])*3)+int(abs(i['r'][1])*2))%3] if i['东西']!='圆书架' else 'ABC'[f])+('@麦' if i['东西'] in MAIS else '@叶')} for i in out])
            if m.get('rug'):q['地毯']=dict(范围=m['rug'],颜色=['#c8694f','#8fb09a','#e0b252','#9ab6c9'][int(abs(r[0]))%4])
            if m.get('rug2'):q['地毯']=dict(范围=R4([r[0]+m['rug2'][0],r[1]+m['rug2'][1],r[0]+m['rug2'][2],r[1]+m['rug2'][3]]),颜色=m['rug2'][4])
            if x['wp'] and m['k'] not in('wc','bath','store','void'):q['护墙板']=dict(高=1.0,颜色=x['wp'])
            if m.get('cur'):q['窗帘']=dict(种='两边拉开的布帘，到窗台下 0.15 米',颜色=m['cur'])
            rm.append(q)
        F_.append(dict(层=f+1,净高=r2(b.H[f]-.22),地面=x['flr'],墙色=b.pal[(f+b.i)%3],房间=rm,隔墙=x['walls'],内门=x['ds']))
    fx,fy=-math.sin(b.a),math.cos(b.a)
    S=dict(编号=b.i,街='',门牌=None,名字=b.nm,用途=b.use,住的人=dict(谁=b.who,一句=b.line,床位=0),位置=dict(门面正中=[r2(b.x+fx*D/2),r2(b.y+fy*D/2)],往右=[round(math.cos(b.a),4),round(math.sin(b.a),4)],往屋里=[round(-fx,4),round(-fy,4)],一楼地板海拔=b.z,门前台阶=0),宽=W,深=D,层数=len(b.fl),总高=r2(z[-1]+b.rise),左边贴着同一栋=False,右边贴着同一栋=False)
    S['外观']=dict(墙=b.wallc,层=[dict(底=z[f],高=b.H[f],前墙伸出=0) for f in range(len(b.fl))],屋顶=dict(形=b.roof[0],瓦=b.roof[1],檐高=z[-1],脊高=r2(z[-1]+b.rise)),窗=wins,门=doors,门颜色=b.dc,窗板颜色=b.shut,**b.ex)
    P=S['位置']
    for d in doors:
        if re.search('通|连接|进',d['种']) and '救护车' not in d['种']:continue
        u,v={'S':(d['中'],-1.5),'N':(d['中'],D+1.5),'W':(-W/2-1.5,d['中']),'E':(W/2+1.5,d['中'])}[d['面']];x=P['门面正中'][0]+P['往右'][0]*u+P['往屋里'][0]*v;y=P['门面正中'][1]+P['往右'][1]*u+P['往屋里'][1]*v;e=b.z+z[d['层']-1]-gnd(x,y);n=max(0,math.ceil((e-.06)/.17)) if d['宽']<2.9 else 0
        if d['种']=='大门' and '三级台阶' in b.ex.get('说明',''):n=max(n,3)
        d['台阶']=n
        if b.i==13308:d['台阶']=0;continue
        if .25<e<=.7 and d['宽']>=2.9:d['斜坡']=dict(升=r2(e),长=r2(e/.1),说明='混凝土小斜坡，跟门一样宽')
        if e>.7 and d['宽']>=2.9:d['装货平台']=dict(高=r2(e),往外=2.4,说明='石头砌的装货平台，跟车厢差不多高，两边各宽出门 0.8 米',旁边的台阶=math.ceil(e/.17))
        if e<-.3:d['门口']='门口两米内的地挖平到一楼地板的高度，两边用矮石墙挡土'
    S['外观'].pop('无窗面一楼',0);P['门前台阶']=doors[0]['台阶'] if '台阶' in doors[0] else 0
    S['旁边的块']=[]
    if b.ex.get('圆'):S['圆']=b.ex['圆'];S['外观'].pop('圆')
    if b.ex.get('内墙'):S['内墙']=b.ex['内墙'];S['外观'].pop('内墙')
    if b.ex.get('敞顶'):S['敞顶']=b.ex['敞顶'];S['外观'].pop('敞顶')
    if b.st and len(b.fl)>1:S['楼梯']=dict(种=b.ex.get('梯','回转'),范围=b.st,每层=[dict(从=i+1,升=b.H[i],级数=(n:=math.ceil(b.H[i]/.18)),每级高=round(b.H[i]/n,3),踏面=.28) for i in range(len(b.fl)-1)],说明='前半段靠过道、后半段靠墙，中间转角平台；上下都从过道进出',扶手='两段靠中间那边各一条，高 0.95，竖杆每级一根；最上层开口旁边加一道 1 米高的栏杆')
    S['里面']=F_;S['料']='home';S['行']='public';S['痕迹']=b.trace;S['风格']='麦丘村';S['大房子']=1;S['天花']=['#c9a877','#c9a877'];return S
if __name__=='__main__':
    import bigsm,multiprocessing as mp;S={}
    no={(x if isinstance(x,str) else x[1]) for b in OUT.values() for f in b.fl for m in f['rooms'] for x in m['items']}-set(K)
    if no:print('没有这种家具',no);sys.exit()
    def job(i):b=OUT[i];return i,finish(b),b.err
    with mp.get_context('fork').Pool(4) as P:RR=P.map(job,list(OUT),chunksize=2)
    for i,sp,er in RR:
        b=OUT[i];b.err=er;S[i]=sp;HT.append([i,b.z,len(b.fl)])
        d0=[m for m in b.fl[0]['rooms'] if m['r'][1]<b.V0+.1 and m['r'][0]+.3<b.door<m['r'][2]-.3]
        if not d0 and not b.ex.get('圆') and i!=1999:print('大门没有对着房间',i,b.nm)
        if b.err:print(i,b.nm,b.err)
    os.makedirs(HERE+'big',exist_ok=True);json.dump(S,open(HERE+'big/spec.json','w'),ensure_ascii=False);json.dump({'房子':HT},open(HERE+'big/高度.json','w'));print(len(S),'栋',sum(len(b.fl) for b in OUT.values()),'层',sum(len(m['家具']) for s in S.values() for f in s['里面'] for m in f['房间']),'件')
