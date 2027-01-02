# railways, trams, ferries, cable cars and buses as one network (exec'd at the end of final.py; also runs alone on world.pkl)
import math,json,pickle,sys
if 'roads' not in globals():
    sys.path.insert(0,'/tmp/h');W=pickle.load(open(sys.argv[1] if len(sys.argv)>1 else '/tmp/h/world.pkl','rb'));roads,rails,blds,areas,pts,lines,pois,labels=[W[k] for k in('roads','rails','blds','areas','pts','lines','pois','labels')]
    pts[:]=[p for p in pts if not p[0].startswith('bs_')];lines[:]=[l for l in lines if l['k']!='tram'];STAND=1
else: STAND=0
if STAND:
    from wl import LAND
from roadnet import *
from shapely.geometry import box as _bx,Polygon as _Pg
NODE={};LINES=[];_RN=RoadNet(roads)
_PO={};[_PO.setdefault(p['n'],(p['x'],p['y'])) for p in pois];_LB={l['t']:(l['x'],l['y']) for l in labels if l['c'] in('town','ham','place')}
_CAFE=_PO['Little Leaf Café']
def _find(n): return _PO.get(n) or _LB.get(n)
def _reg(x,y): return min(_LB,key=lambda n:math.dist(_LB[n],(x,y))*(.35 if n=='小叶镇' else .8 if n in _BIGP else 1))
if 'PL' in globals():
    for _n9,_p9 in PL.items(): _LB.setdefault(_n9,(_p9.x,_p9.y))
if STAND: [_LB.setdefault(a,b) for a,b in W.get('places',{}).items()]
_LB.setdefault('小叶镇',(8755,7080))
_BIGP={l['t'] for l in labels if l['c']=='place'}
if 'JPN' in globals(): _BIGP|=set(JPN)
def node(n,x,y,m,**k):
    if n not in NODE: NODE[n]=dict(n=n,x=round(x,1),y=round(y,1),m=set(),r=_reg(x,y),**k)
    NODE[n]['m'].add(m);return n
# ---------------------------------------------------------------- tracks
_TG=nx.Graph();_tl=[r['l'] for r in rails if not r.get('sd')]
for l in _tl:
    l=LineString([l.interpolate(i/max(1,int(l.length/10)),normalized=True).coords[0] for i in range(max(1,int(l.length/10))+1)]);c=[(round(a,1),round(b,1)) for a,b in l.coords]
    for a,b in zip(c,c[1:]):
        if a!=b: _TG.add_edge(a,b,w=math.dist(a,b))
_nd=list(_TG.nodes);_nt=STRtree([Point(p) for p in _nd])
for l in _tl:
    for e in(l.coords[0],l.coords[-1]):
        e=(round(e[0],1),round(e[1],1))
        for j in _nt.query(Point(e).buffer(45)):
            if _nd[j]!=e: _TG.add_edge(e,_nd[j],w=math.dist(e,_nd[j])*1.5+1)
def _onrail(p): return _nd[_nt.nearest(Point(p))]
def _raily(a,b,avoid=None):
    G=_TG
    if avoid: G=_TG.copy();G.remove_nodes_from([n for n in _TG.nodes if any(math.dist(n,_onrail(_PO[q]))<30 for q in avoid)])
    return nx.dijkstra_path(G,_onrail(_PO[a]),_onrail(_PO[b]),weight='w')
def _hm(m): m=int(round(m))%1440;return f'{m//60:02d}:{m%60:02d}'
def _mi9(t): return int(t[:2])*60+int(t[3:])
def deps9(f,l,iv,ive,night=0):               # every departure in minutes after midnight; same rule in gamedata.py and transit.js
    a,b=_mi9(f),_mi9(l);b+=1440*(b<a);o=[];t=a
    while t<=b: o.append(t);h=t%1440;t+=ive if (h>=1200 or h<300) and not night else iv
    if b-o[-1]>.5*(ive if not night else iv): o.append(b)
    return o
def addline(no,n,mode,c,stops,paths,secs,first,last,iv,d='',loop=0,grp='',night=0,ive=None):
    last=_hm(deps9(first,last,iv,ive or iv,night)[-1])
    km=[0];t=[0];P=[]
    for p,s in zip(paths,secs): km.append(km[-1]+LineString(p).length/1000);t.append(t[-1]+s);P.append(p)
    LINES.append(dict(no=no,n=n,m=mode,c=c,s=stops,km=[round(v,2) for v in km],t=[round(v) for v in t],p=P,f=first,l=last,iv=iv,ive=ive or iv,d=d,loop=loop,g=grp,night=night))
def rail(no,n,c,st,v,dw,first,last,iv,d,loop=0,avoid=None,grp='火车',**k):
    for s in st: node(s,*_PO[s],'rail')
    seq=st+[st[0]] if loop else st;ps=[];ss=[]
    for a,b in zip(seq,seq[1:]):
        p=_raily(a,b,[q for q in st if q not in(a,b)] if loop else (avoid or {}).get((a,b)));ps.append(p);L=LineString(p).length;ss.append(L/v*3.6/60+(dw[len(ss)%len(dw)] if isinstance(dw,list) else dw))
    addline(no,n,'rail',c,seq,ps,ss,first,last,iv,d,loop,grp,**k)
rail('S','山海线','#2f7fb8',['铜栗车站','小叶车站','海边车站'],70,1.6,'05:40','22:40',20,'从雪山一直坐到海边。上车的人穿着羽绒服，下车的人拿着泳圈。')
rail('O','旧城线','#a4573a',['小叶车站','旧城车站'],64,1.4,'05:30','23:06',12,'最短的一条线，坐稳以后刚好听完一首歌。')
rail('H','横贯线','#d2453c',['森林车站','半山驿站','落羽站','小叶车站','东岔口站','风沙站','绿洲车站','风草站','海门站','长桥站'],72,1.3,'05:50','22:20',30,'一天之内看完森林、麦田、沙漠和海。过海的那一段，整节车厢的人都会安静下来。')
rail('HX','横贯快车','#7a2f5a',['森林车站','小叶车站','绿洲车站','长桥站'],96,2,'06:20','20:20',60,'只停四站。餐车的咖喱饭每天只煮四十份。')
rail('N','北岸线','#4f8f86',['小叶车站','桥头站','湖尾站','北角站'],66,1.4,'05:15','21:15',40,'贴着镜湖走，再钻过一座山，出来就是北海。每天第一班的前两节车厢装的是鱼。')
rail('R','南环线','#c98a1e',['森林车站','西湾站','海边车站','盐田站','旧城车站','渡口站','绿洲车站'],68,1.6,'05:55','21:55',30,'不经过小叶镇。左边是海，右边是山坡，在海边车站会掉一次头。')
rail('M','半岛线','#8a9a3c',['旧城车站','渡口站','青榄站','鹭湾站','南灯站'],64,1.4,'06:10','21:10',40,'沿着半岛一直往南，铁轨到灯塔前面为止。最后一班车会等灯塔亮了才开。')
_loop9=['长桥站','雪笠站','雾泉站','枫林中央站','鹿鸣原站','星川中央站','白鹤城站','灯河港站','千层湾站','樱花车站','茶山站']
rail('C','眠风环线','#d8709c',_loop9,62,1.1,'05:20','23:20',20,'眠风唯一的一条铁路，一圈经过每一个地方，全程没有隧道。上班、上学、买菜都坐这一班。',loop=1)
rail('V','眠风观光餐车','#b8862f',_loop9,34,[12,8,10,6,3,8,10,12,8,4,3],'08:30','17:30',90,'和普通车走同一条铁轨，开得慢，窗户一直开到车顶。车上有厨房，每到一站换一道当地的菜，一圈吃完刚好是一顿饭。要先订位子。',loop=1)
# ---------------------------------------------------------------- trams run in the street
_ST9=1
def _stopname(x,y,r=120):
    c=[(math.dist((x,y),(p['x'],p['y']))*(1 if p.get('lv',1)>=2 or p['i'] in('school','cross','run','book','church') else 1.5),p['n']) for p in pois if p['i'] not in('train','cable','ferry','fuel','bin') and math.dist((x,y),(p['x'],p['y']))<r];c=[q for q in c if q[1] not in('烂菜箱','门牌')]
    return min(c)[1] if c else None
_USED={}
def _street(q):
    i,s=q;u,v,d=_RN.ed[i];n=d['n'];g=d['g'];e=u if s<g.length/2 else v;o=[dd['n'] for _,_,dd in _RN.G.edges(e,data=True) if dd['n'] and dd['n']!=n];return n,(o[0] if o else None)
def mkstop(q,name,mode):
    """a stop at a point of the road graph; stops within 90 m with the same purpose are one stop"""
    p=_RN.ed[q[0]][2]['g'].interpolate(q[1]);x,y=p.x,p.y
    for n,v in NODE.items():
        if mode in v['m'] and (n==name or math.dist((v['x'],v['y']),(x,y))<(130 if not name else 60)): return n
    if not name:
        name=_stopname(x,y);a,b=_street(q)
        if not name or name in NODE: name=(a+'·'+b if a and b else a) or None
        if not name or name in NODE: name=None
        if not name: return None
    if name in NODE and mode not in NODE[name]['m'] and math.dist((NODE[name]['x'],NODE[name]['y']),(x,y))>25: name=name+('站前' if name.endswith('站') else '口')
    if name in NODE and mode in NODE[name]['m']: return name
    node(name,x,y,mode);NODE[name].setdefault('q',{})[mode]=q;return name
_V=dict(hw=54,rural=38,main=26,street=21,lane=14)
def roadline(no,n,mode,c,anc,first,last,iv,d='',loop=0,gap=430,grp='',v=1,dw=.45,cls=None,**k):
    Q=[]
    for a in anc:
        nm=None
        if isinstance(a,tuple): nm,xy=a[0],a[1:3]
        else:
            nm=a;xy=_find(a)
            if xy is None: print('NO PLACE',no,a);continue
        q=_RN.snap(*xy,comp=_c0 if _c0 else None)
        if q is None: print('NO ROAD',no,a);continue
        Q.append((q,nm))
    if loop: Q.append(Q[0])
    st=[];ps=[];ss=[];cur=None;acc=[]
    for (q0,n0),(q1,n1) in zip(Q,Q[1:]):
        w=_RN.way(q0,q1)
        if w is None: print('NO WAY',no,n0,n1);return
        if len(w[0])<2: print('SAME STOP',no,n0,n1);continue
        l=LineString(w[0]);mid=[]
        if gap:                                          # further stops where people live
            k_=int(l.length/gap);xs=[]
            for i in range(1,k_+1):
                s=l.length*i/(k_+1);p=l.interpolate(s)
                if min(s,l.length-s)<gap*.55: continue
                if _HT.query(p.buffer(70)).size<9: continue
                if xs and s-xs[-1]<gap*.8: continue
                xs.append(s)
            for s in xs:
                p=l.interpolate(s);qq=_RN.snap(p.x,p.y,40)
                if qq: nn=mkstop(qq,None,mode); mid.append((s,nn)) if nn and nn not in st and nn not in(n0,n1) else 0
        a=mkstop(q0,n0,mode)
        if not st: st.append(a)
        pr=0
        for s,nn in mid+[(l.length,mkstop(q1,n1,mode))]:
            if nn==st[-1]: continue
            g=substring(l,pr,s)
            if g.length<60: continue
            tt=0;c_=list(g.coords)
            m=g.length;cl=[_RN.ed[z[0]][2]['c'] if (z:=_RN.snap(*g.interpolate(f,normalized=True).coords[0],30)) else 'street' for f in(.08,.25,.5,.75,.92)];sp=1/np.mean([1/_V[z] for z in cl]);st.append(nn);ps.append(c_);ss.append(m/(sp*v)*3.6/60+dw);pr=s
    addline(no,n,mode,c,st,ps,ss,first,last,iv,d,loop,grp,**k)
_HT=STRtree([Point(b['parts'][0][:2]) for b in blds if b['k'] not in('shed','barn','canopy','silo')]);_c0=None
def line_(*a,**k): roadline(*a,**k)
line_('T1','灯河港电车','tram','#3f8f8c',['灯河港站','船坞超市','旧海关钟楼','坡上小学','见港台'],'05:50','23:00',10,'从车站一路开到看得见港口的坡上。车厢是绿色的，铃是铜的。',grp='电车',gap=330,v=.95,dw=.5)
_s=_PO['星川中央站'];_x=_PO['星川十字路口']
line_('T2','星川电车 十字线','tram','#e0a52e',[('星川中央站',_s[0]-48,_s[1]),'星川十字路口','星川码头'],'05:30','00:40',5,'从车站一路开到内海边上，晚上车顶的灯比月亮早亮。',grp='电车',gap=300,v=.9)
line_('T3','星川电车 银河线','tram','#7a62b5',[('西一番',_x[0],_x[1]-540),'星川十字路口',('河端',_x[0],_x[1]+330),'星川综合医院','星川学园'],'05:40','00:20',6,'白天坐满学生，半夜坐满下班的护士。',grp='电车',gap=300,v=.9)
# ---------------------------------------------------------------- ferries and cable cars
def _near(p,L): return min(L,key=lambda n:math.dist(p,_PO[n]))
FN={'海龟湾线':('F10','贝壳岛码头','海龟湾码头','#3f9f86','08:00','18:00',60,'船底有一块玻璃，孩子们一路趴着。'),'旧城区 — 热带岛屿':('F1','旧城港','椰风码头','#2c6f9b','07:00','19:00',120,'船上有一间小厨房，只做咖喱。'),'椰影岛线':('F2','椰风码头','椰影岛码头','#3a90a8','06:30','20:30',40,''),'贝壳岛线':('F3','椰风码头','贝壳岛码头','#54a5a0','07:00','19:00',60,''),
'长滩村 — 潮见村':('F4','长滩码头','潮见码头','#4b7fc0','07:30','18:30',60,'不赶时间的人才坐这条船。两边的渔夫在船上换渔获。'),'旧城区 — 樱花小镇':('F5','旧城港','樱花码头','#8a6fb0','07:00','20:00',60,'火车停开的那几天，全靠它。'),'守望岛线':('F6','海边小镇码头','守望岛','#7f8a94','09:00','17:00',240,'一天三班。风大就不开，岛上的人早就习惯了。'),
'鹭湾村 — 风渡村':('F7','鹭湾码头','风渡码头','#5b8f8a','08:00','18:00',120,'穿过两地之间的小岛，船员会指给你看哪一座住着海豹。'),'海边小镇 — 热带岛屿':('F9','海边小镇码头','椰风码头','#c07a4a','08:30','17:30',90,'甲板上有一架没人会弹的钢琴。')}
_INN=[l for l in lines if l['k']=='ferry' and str(l.get('n')).startswith('内海线')]
_o9=['风渡村 —','星川 —','灯河港 —','海心 —'];_INN.sort(key=lambda l:next((i for i,q in enumerate(_o9) if q in l['n']),9))
if len(_INN)==4:                             # four legs, one round trip on the inner sea
    _c9=[list(l['l'].coords) for l in _INN]
    for _i9 in range(4):                     # two legs share the last stretch before a pier: each leg is followed right up to the pier
        q,g=_c9[_i9][-1],_c9[(_i9+1)%4]
        if math.dist(q,g[0])<15: continue
        _g=LineString(g);_s=_g.project(Point(q))
        _c9[_i9]+=(list(substring(_g,0,_s).coords)[::-1] if _g.distance(Point(q))<25 else [])[1:]+[g[0]]
    _nm9=['风渡码头','星川码头','灯河港码头','海心码头'];[node(a,*l['l'].coords[0],'ferry') for a,l in zip(_nm9,_INN)]
    addline('F8','内海环线','ferry','#7a7fa8',_nm9+_nm9[:1],_c9,[l['l'].length/20*3.6/60+4 for l in _INN],'06:40','21:40',30,'四个码头绕一圈，海心在正中间。傍晚那几班，三座城的灯会一盏一盏亮起来。',1,'渡轮')
else: print('inner sea ferry?',len(_INN))
for l in [l for l in lines if l['k']=='ferry']:
    f=FN.get(l.get('n'))
    if not f:
        if not str(l.get('n')).startswith('内海线'): print('ferry?',l.get('n'))
        continue
    no,a,b,c,fi,la,iv,d=f;co=list(l['l'].coords)
    for nm,e in((a,co[0]),(b,co[-1])): node(nm,*e,'ferry')
    addline(no,l['n'],'ferry',c,[a,b],[co],[l['l'].length/(26 if l['l'].length>4000 else 18)*3.6/60+4],fi,la,iv,d,0,'渡轮')
for no,n,st,d,fi,la in(('G1','云海缆车',['铜栗缆车站','观星台','云端缆车站'],'起雾的时候，会有一分钟什么都看不见。','07:30','22:00'),('G2','滑雪场缆车',['谷口缆车站','滑雪坡'],'冬天从早开到晚，夏天只在周末开。','08:30','21:00'),('G3','白绒山缆车',['雾泉缆车站','半山站','白绒山顶站'],'两段缆车，第二段的窗户会结霜。','08:00','18:00')):
    if any(s not in _PO for s in st): print('cable?',st);continue
    for s in st: node(s,*_PO[s],'cable')
    ps=[[_PO[a],_PO[b]] for a,b in zip(st,st[1:])];addline(no,n,'cable','#6b5b95',st,ps,[math.dist(*p)/18*3.6/60+1.5 for p in ps],fi,la,8,d,0,'缆车')
# ---------------------------------------------------------------- buses
exec(open('/tmp/h/buslines.py').read())
# ---------------------------------------------------------------- walking between stops that are close
WK=[];_nn=list(NODE)
for i,a in enumerate(_nn):
    for b in _nn[i+1:]:
        A,B=NODE[a],NODE[b];d=math.dist((A['x'],A['y']),(B['x'],B['y']))
        if d<(330 if (A['m']|B['m'])&{'rail','ferry','cable'} else 190):
            q0,q1=_RN.snap(A['x'],A['y'],160),_RN.snap(B['x'],B['y'],160);w=_RN.way(q0,q1) if q0 and q1 else None;D=max(d,min(d*2.4,LineString(w[0]).length if w and len(w[0])>1 else d*1.3)) if w or d<90 or 'ferry' in A['m']|B['m'] else None
            if D and D<650: WK.append((a,b,round(D),max(1,round(D/72))))

# ---------------------------------------------------------------- the rail diagram: positions on a grid, drawn with straight and slanted lines
SCH={'云端缆车站':(14.4,.8,'t'),'观星台':(12,.8,'t'),'铜栗缆车站':(9.8,.8,'t'),'铜栗车站':(9,2.1,'l'),'谷口缆车站':(6.6,.8,'t'),'滑雪坡':(4.2,.8,'t'),'森林车站':(1.6,5.5,'t'),'半山驿站':(3.7,5.5,'b'),'落羽站':(5.8,5.5,'t'),'小叶车站':(9,5.5,'br'),'东岔口站':(11.5,5.5,'t'),'风沙站':(13.4,5.5,'b'),'绿洲车站':(15.6,5.5,'t'),'风草站':(17.7,5.5,'b'),'海门站':(19.6,5.5,'t'),'长桥站':(23,5.5,'l'),
'西湾站':(3,9.1,'l'),'海边车站':(5.4,10.5,'b'),'盐田站':(8.5,10.5,'b'),'旧城车站':(11.6,10.5,'b'),'渡口站':(13.6,9.2,'t'),'海边小镇码头':(5.4,12.4,'r'),'守望岛':(1.6,12.4,'b'),'旧城港':(13.2,12.4,'t'),'椰风码头':(8.4,16.6,'r'),'椰影岛码头':(5.6,18.2,'b'),'贝壳岛码头':(4.2,16.6,'t'),'海龟湾码头':(1.6,16.6,'b'),'长滩码头':(17.4,12.6,'t'),'潮见码头':(21.2,13.6,'t'),'樱花码头':(21.6,16.4,'b'),'鹭湾码头':(20.4,9.2,'b'),'风渡码头':(24.8,7.4,'r'),'灯河港码头':(27,14.3,'l'),
'雾泉站':(26.4,4,'b'),'雪笠站':(24.7,4,'t'),'海心码头':(24.8,9.6,'l'),'桥头站':(7.3,3.8,'r'),'湖尾站':(5.2,3.2,'b'),'北角站':(1.6,3.2,'b'),'青榄站':(15.4,9.2,'t'),'鹭湾站':(17.6,9.2,'t'),'南灯站':(18.6,11.2,'r'),'枫林中央站':(28.4,4,'b'),'鹿鸣原站':(31,7,'r'),'星川中央站':(31,10,'r'),'白鹤城站':(31,13,'r'),'灯河港站':(28.4,16,'br'),'樱花车站':(24.6,16,'t'),'茶山站':(23,11.8,'l'),'千层湾站':(26.5,17.2,'b'),'雾泉缆车站':(26.4,2.7,'l'),'半山站':(27.35,1.75,'r'),'白绒山顶站':(28.3,.8,'r')}
SCL={'S':[(9,2.1),(9,5.5),(9,6.9),(5.4,10.5)],'O':[(9,5.5),(9,7.9),(11.6,10.5)],'H':[(1.6,5.5),(9,5.5),(15.6,5.5),(23,5.5)],'HX':[(1.6,5.5),(9,5.5),(15.6,5.5),(23,5.5)],'R':[(1.6,5.5),(1.6,7.7),(4.4,10.5),(5.4,10.5),(8.5,10.5),(12.3,10.5),(15.6,7.2),(15.6,5.5)],
'C':[(23,5.5),(24.5,4),(26.4,4),(28.4,4),(31,6.6),(31,7),(31,10),(31,13.4),(28.4,16),(27.2,17.2),(25.8,17.2),(24.6,16),(23,14.4),(23,11.8),(23,5.5)],'V':[(23,5.5),(24.5,4),(26.4,4),(28.4,4),(31,6.6),(31,7),(31,10),(31,13.4),(28.4,16),(27.2,17.2),(25.8,17.2),(24.6,16),(23,14.4),(23,11.8),(23,5.5)],'N':[(9,5.5),(7.3,3.8),(6.7,3.2),(1.6,3.2)],'M':[(11.6,10.5),(12.3,10.5),(13.6,9.2),(17.6,9.2),(18.6,10.2),(18.6,11.2)],'F10':[(4.2,16.6),(1.6,16.6)],
'F1':[(13.2,12.4),(9,16.6),(8.4,16.6)],'F2':[(8.4,16.6),(7.2,16.6),(5.6,18.2)],'F3':[(8.4,16.6),(4.2,16.6)],'F4':[(17.4,12.6),(20.2,12.6),(21.2,13.6)],'F5':[(13.2,12.4),(17.2,16.4),(21.6,16.4)],'F6':[(5.4,12.4),(1.6,12.4)],'F7':[(20.4,9.2),(22.2,7.4),(24.8,7.4)],'F9':[(5.4,12.4),(5.4,13.6),(8.4,16.6)],
'G1':[(9.8,.8),(12,.8),(14.4,.8)],'G2':[(6.6,.8),(4.2,.8)],'G3':[(26.4,2.7),(28.3,.8)]}
for no in('T1','T2','T3'):
    L=next(l for l in LINES if l['no']==no);S=list(L['s'])
    if no=='T1':
        for i,s in enumerate(S[1:],1): SCH.setdefault(s,(28.4+i*1.15,16+.0*i,'t' if i%2 else 'b'))
        SCL[no]=[(28.4,16),(28.4+(len(S)-1)*1.15,16)]
    if no=='T2':
        st_=4.6/(len(S)-1)
        for i,s in enumerate(S): SCH.setdefault(s,(30.6-i*st_,10,'n' if i==0 else 't' if i%2 else 'b'))
        SCL[no]=[(30.6,10),(30.6-(len(S)-1)*st_,10)]
    if no=='T3':
        x_=S.index('星川十字路口');X0=SCH['星川十字路口'][0]
        for i,s in enumerate(S): SCH.setdefault(s,(X0,10+(i-x_)*.72,'r' if i>x_ else 'l'))
        SCL[no]=[(X0,10-x_*.72),(X0,10+(len(S)-1-x_)*.72)]
_y7=SCH['星川码头'];SCL['F8']=[(24.8,7.4),(_y7[0],8.2),(_y7[0],10),(_y7[0],12.4),(27,14.3),(24.8,12.1),(24.8,9.6),(24.8,7.4)]
SCH={k:v for k,v in SCH.items() if k in NODE}
for l in LINES:
    if l['m']!='bus':
        for s in l['s']:
            if s not in SCH: print('not on the diagram',l['no'],s)
# ---------------------------------------------------------------- shelters, poles and tram tracks on the ground
STYLE={'小叶镇':'town','雪山村庄':'snow','松林牧场':'snow','雪口驿':'snow','极光湾':'snow','北角渔港':'snow','雪笠村':'snow','欧洲旧城区':'old','沙漠绿洲':'des','红岩村':'des','东望港':'des','盐湾':'des','风沙驿':'des','热带岛屿':'trop','海边小镇':'sea','西湾村':'sea','石滩':'sea','南角':'sea','盐田村':'sea','潮见村':'sea','千层湾':'sea','樱花小镇':'sak','染井村':'sak','海门村':'sea','风草村':'wood','青榄村':'des','长滩村':'sea','鹭湾村':'sea','南灯村':'sea','风渡村':'sea','长桥镇':'gas','枫脚村':'kyo','麦笛村':'wood','杉下村':'wood','竹里村':'wood','东角村':'sea','枫林城':'kyo','鹿鸣原':'kyo','白鹤城':'kyo','雾泉乡':'kyo','星川':'neo','灯河港':'gas'}
if not STAND:
    _bT9=STRtree([b['g'] for b in blds]);_rT9=STRtree([r['l'].buffer(r['w']/2+.1) for r in roads if r['c'] not in('ghost','trail')]);nsh=npo=0;_shz=[]
    for n,v in NODE.items():
        for m,q in v.get('q',{}).items():
            e=_RN.ed[q[0]][2];g=e['g'];w=e['wd'] or 5;st=STYLE.get(v['r'],'wood')
            for sd in(1,-1):
                done=0
                for ds in(9,14,19,4,24,-3):
                    s=q[1]+(ds if sd>0 else -ds)
                    if not 1<s<g.length-1: continue
                    p,a,b=g.interpolate(s),g.interpolate(max(0,s-2)),g.interpolate(min(g.length,s+2));t=math.atan2(b.y-a.y,b.x-a.x);c=off(p.x,p.y,t,0,sd*(w/2+1.75));R=rect(*c,5.4,2.1,t)
                    if any(blds[i]['g'].intersects(R) for i in _bT9.query(R)) or len(_rT9.query(R,predicate='intersects')) or WP.intersects(R): continue
                    pt('bs_'+(st if m=='bus' else 'tram'),*c,t+(math.pi if sd>0 else 0),1);_shz.append(R.buffer(1.4));nsh+=1;done=1;break
                if not done:
                    s=min(max(q[1]+sd*6,.5),g.length-.5);p,a,b=g.interpolate(s),g.interpolate(max(0,s-2)),g.interpolate(min(g.length,s+2));t=math.atan2(b.y-a.y,b.x-a.x);c=off(p.x,p.y,t,0,sd*(w/2+.45));pt('bs_pole',*c,t+(math.pi if sd>0 else 0),1);npo+=1
    _sz=STRtree(_shz);_sk=[g for g in _shz];n0=len(pts)
    pts[:]=[p for p in pts if p[0].startswith('bs_') or p[0] in('zebra','bay','baya','arrow') or not any(_sk[i].contains(Point(p[1],p[2])) for i in _sz.query(Point(p[1],p[2])))]
    print('shelters',nsh,'poles',npo,'things moved away',n0-len(pts))
    _done9=[]
    for l in LINES:
        if l['m']!='tram': continue
        for p in l['p']:
            g=LineString(p).simplify(.2);lines.append(dict(k='tram',l=g,n=l['n']))
_enc=lambda p:[round(v) for c in LineString(p).simplify(1.2).coords for v in c]
_ix={n:i for i,n in enumerate(NODE)}
NET=dict(nodes=[[v['n'],round(v['x']),round(v['y']),''.join({'rail':'r','tram':'t','bus':'b','ferry':'f','cable':'c'}[m] for m in sorted(v['m'])),v['r']] for v in NODE.values()],
 lines=[dict(no=l['no'],n=l['n'],m=l['m'],c=l['c'],s=[_ix[s] for s in l['s']],km=l['km'],t=l['t'],p=[_enc(p) for p in l['p']],f=l['f'],l=l['l'],iv=l['iv'],ive=l['ive'],d=l['d'],loop=l['loop'],g=l['g'],night=l['night']) for l in LINES],
 walk=[[_ix[a],_ix[b],d,m] for a,b,d,m in WK],sch=dict(n={str(_ix[k]):list(v) for k,v in SCH.items()},l=SCL),coast=[[round(v) for c in g.simplify(45).exterior.coords for v in c] for g in getattr(LAND_,'geoms',[LAND_]) if g.area>2e5] if (LAND_:=globals().get('LAND')) is not None else [])
print('network',len(NODE),'stops',len(LINES),'lines',{m:sum(l['m']==m for l in LINES) for m in('rail','tram','bus','ferry','cable')},'walks',len(WK))
if NET['coast']: json.dump(NET,open('/tmp/h/site/net.json','w'),ensure_ascii=False,separators=(',',':'))
if STAND:
    for l in LINES: print(l['no'],l['n'],l['m'],round(l['km'][-1],1),'km',l['t'][-1],'min',l['f'],l['l'],l['iv'],' > '.join(f"{s}" for s in l['s']))
