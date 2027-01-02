"""Cherry-town open hatches and Lantern River shipping counters."""
import json
from collections import Counter
from math import atan2,cos,pi,sin,tau
from pathlib import Path

import shapely as sh
from mesh import Frame,shade
from architecture import edges,along
from trades_stock import rod,rim,disk,bread,box,leaf
from _reg_shops import curtain,sample,folded
from _reg_banquet import stand
from _reg_windows import hat
from spices import kettle

KINDS={'sr_paper','sr_blow','st_cloth','st_sweet','awning','awning_b','awning_g'}
KINDS.update(f'aw{a}_{n}' for a in 'ls' for n in range(8))
USES=set('木屐铺 餐厅 面馆 杂货店 文具店 点心铺 布店 茶馆 小吃铺 楼下店铺，楼上住家 花店 店铺 手工作坊 便当店 制茶 修理铺 药房 樱饼铺 面包店 旧书店 咖啡馆 船具店 帽子店 玻璃铺 八音盒店 房屋行 旅馆'.split())
PAPER=('f6c6d0','fbe6ea','f0a9b9','fdf3f0')
LIGHT='d8ae82'
WOOD='a87a58'
DARK='724538'
TEA='82974c'
CREAM='fff6e2'
GLASS=('3fa39a','e8b84a','d9705f','7fb0e0','a78bd0','8fce8a')
SAILS=('89a89f','d68f8b','b96765','88bcae','d29672','73949b','98b5a1','dda39a')
_frames={}
_heights={}
_tint={}
_guard=None
_traffic=None
_cherry=False


def is_shop(p):
    return p.get('use') in USES or p['id'] in (2273,2275,2355,16612)


def configure(D,topo,houses,objects):
    global _cherry,_guard,_traffic
    D=Path(D)
    _cherry=D.name=='樱花小镇'
    _frames.clear()
    _tint.clear()
    _heights.clear()
    if not _cherry:
        colours=json.loads((D/'灯窗颜色.json').read_bytes())
        _tint.update({int(k):colours['颜色'][v].lstrip('#') for k,v in colours['房子'].items()})
    _heights.update({k:h for k,h,*_ in json.loads((D/'地图/房子高度.json').read_bytes())['房子']})
    tree=sh.STRtree([g for p,g in houses])
    _traffic=sh.STRtree([sh.geometry.shape(v['geometry']).buffer(.035) for v in json.loads((D/'地图/路面.geojson').read_bytes())['features']
                        if v['properties']['material'] not in ('人行道石板','平石收边','步道红砖')])
    radii={'crates':1.18,'gdoor':1.61,'barrel':.382,'bench':.99,'lantern':.264,
            'crate':.529,'pottedtree':.592,'bike':.83,'lamp':.254,'treepit':.561,'flowerbed':.786,'bstep':.702}
    _guard=sh.STRtree([g for p,g in houses]+[g.buffer(radii[p['kind']])for p,g in objects if p['kind'] in radii])
    for p,g in objects:
        kind=p['kind']
        if kind not in KINDS:continue
        if not kind.startswith('aw'):
            _frames[g.x,g.y]=p,None,None,None
            continue
        owner,geom=houses[tree.nearest(g)]
        def score(edge):
            a,b=edge.coords
            return edge.distance(g)+1.427*abs(sin(atan2(b[1]-a[1],b[0]-a[0])-p['angle']))
        e=min((edge for edge in edges(geom) if edge.length>1.21),key=score)
        width=min(e.length-.182,(3.5 if kind.startswith('aws') else 5.)*p.get('scale',1))
        center=max(width/2+.073,min(e.length-width/2-.073,e.project(g)))
        _frames[g.x,g.y]=p,along(e,0,'Props').sub(center,0),width,owner['id']


def _petal(t,x,y,z,k,c):
    q=t.sub(x,y,z,.624*k)
    for s in (-1,1):
        q.q((0,0,0),(.014,.015*s,.003),(.049,.009*s,.008),(.038,0,.006),c)


def _sheets(t,k,wide=False):
    c=PAPER[k%4]
    if wide:
        t.b(0,0,.021,.451,.556,.042,LIGHT)
    for i in range(4):
        u=t.sub(0,0,.042*wide+.024*i,.067*sin(k*7+i))
        u.b(0,0,.012,.315,.41,.023,shade(c,.87+.041*i))
    u.b(.019,.017,.027,.289,.363,.005,'fff7f4')
    for i in range(6):
        _petal(u,.093*sin(i*3.419),.113*cos(i*1.1),.031,k+i,PAPER[(k+i)%3])


def _letterpress(t,k):
    # Slatted drying screen, deckle and a stack of free single sheets.
    for s in (-1,1):
        t.b(.663*s,0,.606,.054,.061,1.212,LIGHT)
        t.b(.663*s,0,.042,.072,.432,.084,WOOD)
    for y in (.223,.647,1.112):t.b(0,-.011,y,1.396,.051,.058,WOOD)
    for i in range(17):t.b(.073*(i-8),.025,.67,.014,.015,.821,LIGHT)
    for j in range(3):
        q=t.sub((j-1)*.389,.056)
        q.b(0,0,.846,.326,.012,.479,PAPER[(k+j)%4])
        for s in (-1,1):q.b(.119*s,.011,1.089,.029,.048,.086,WOOD)
        for i in range(5):q.ball(.087*sin(i*2.43+j),.014,.86+.143*cos(i*1.21),.019,PAPER[2],.237,1.42,5)


def _clogs(t,k):
    for s in (-1,1):
        q=t.sub(.093*s,.006*s,0,.082*s)
        for i in (-1,1):q.b(0,i*.082,.029,.132,.034,.058,WOOD)
        q.b(0,0,.079,.144,.276,.045,LIGHT)
        c=('bf6560','51847c','ab7893','8b7843')[k%4]
        for i in (-1,1):rod(q,(i*.061,.039,.101),(0,-.076,.176),.014,c,6)
        rod(q,(0,-.09,.102),(0,-.076,.176),.012,c)


def _stationery(t,k):
    _sheets(t.sub(-.081,0),k)
    disk(t,.173,-.083,0,.067,.157,WOOD,10)
    for i in range(5):
        rod(t,(.168,-.08,.126),(.17+.069*cos(i*2.37),-.089+.061*sin(i*2.37),.282+.026*sin(i)),.009,SAILS[(i+k)%8],5)


def _confection(t,k):
    t.b(0,0,.023,.549,.329,.046,WOOD)
    t.b(0,0,.048,.526,.309,.008,CREAM)
    for i in range(3):
        for s in (-1,1):
            q=t.sub(.161*(i-1),s*.074,.051,.312*sin(i+k))
            if k%2:leaf(q,(-.067,-.028,.006),(.079,.05,.021),.77,'758744')
            q.ball(0,0,.044,.062,(PAPER[0],CREAM,'adc28c')[(i+k)%3],.88,.737,7)
            for j in range(3):_petal(q,0,0,.088,3*j,'ef9eb7' if i!=2 else PAPER[1])


def _bento(t,k):
    t.b(0,0,.027,.441,.311,.054,DARK)
    for s in (-1,1):
        t.b(s*.213,0,.075,.021,.321,.052,'963e34')
        t.b(0,.146*s,.075,.426,.019,.052,'963e34')
    t.b(-.084,0,.071,.216,.249,.042,CREAM)
    t.ball(-.087,0,.097,.027,'cb5949',1,.678,6)
    for j in range(4):
        t.b(.084,.059*(j-1.5),.087,.09,.047,.052,'f3be54',rot=.116)
        t.ball(.161,.053*(j-1.5),.079,.033,'809451',1,.963,5)


def _tea(t,k):
    if k%3==0:return kettle(t,'7f9d91')
    disk(t,0,0,0,.169,.031,WOOD,12)
    t.rod((0,0,.026),(0,0,.176),.083,CREAM,.139,12)
    disk(t,0,0,.178,.124,.008,TEA,12)
    rim(t,0,0,.182,.108,'afc373',.007,12)
    u=t.sub(.196,-.069)
    disk(u,0,0,0,.043,.172,LIGHT,8)
    for j in range(9):
        a=j*tau/9
        rod(u,(.031*cos(a),.031*sin(a),.171),(.064*cos(a),.064*sin(a),.281),.006,LIGHT,4)


def _panel(t,k):
    t.b(0,0,.484,.462,.039,.927,'c09c79')
    t.b(0,.023,.484,.379,.016,.737,CREAM)
    for z in (.028,.951):rod(t,(-.274,0,z),(.274,0,z),.026,WOOD,7)
    # A blossom branch painted only into the bottom corner of the mount.
    rod(t,(-.172,.034,.184),(.042,.034,.419),.011,DARK,5)
    for j in range(6):t.ball(-.052+.084*sin(k+2.28*j),.043,.386+.084*cos(2.28*j),.036,PAPER[j%3],.169,.87,6)


def _spring(t,use,k):
    if use=='木屐铺':_clogs(t,k)
    elif use=='文具店':_stationery(t,k)
    elif use in ('点心铺','樱饼铺'):_confection(t,k)
    elif use=='茶馆':_tea(t,k)
    elif use=='便当店':_bento(t,k)
    elif use=='手工作坊':_panel(t,k)
    elif use=='豆腐':
        t.b(0,0,.047,.458,.347,.094,LIGHT)
        for s in (-1,1):
            for j in (-1,1):t.b(.102*s,.073*j,.132,.181,.13,.087,'fdf3d5')
    elif use=='小吃铺':
        t.b(0,0,.046,.382,.249,.092,DARK)
        for i in range(3):
            for s in (-1,1):t.ball(.117*(i-1),s*.056,.109,.053,'c88145',1,.893,6)
    elif use=='鲜鱼':box(t,'fish',k)
    else:sample(t,use,k)


def _paper_shop(f,z):
    for j in range(4):
        x=-2.9+j*.42
        q=f.sub(x,1.35,z(*f.at(x,1.35)[:2])-f.h)
        for s in (-1,1):
            rod(q,(.14*s,-.174,-.121),(.14*s,.152,.624),.025,WOOD)
            rod(q,(.14*s,.174,-.121),(.14*s,-.152,.624),.025,WOOD)
        q.b(0,0,.634,.361,.512,.039,WOOD)
        _sheets(q.sub(0,0,.654),j)


SPRING_USES={41:'伞铺',42:'便当店',2541:'茶馆',4870:'文具店',4946:'豆腐',5013:'面馆',5070:'手工作坊',
             8452:'旧书店',8492:'单车',8541:'药铺',17355:'茶馆',17356:'茶馆',17357:'点心铺',17358:'点心铺',2275:'小吃铺'}


def _shopfront(p,info,z):
    k=p['id']
    f=info['f'].sub(0,0,key='Props')
    w=min(info['width']+.033,2*info['right']-.088,-2*info['left']-.088)
    c=PAPER[k%4] if k==4870 or k%5<=1 else SAILS[(k*7+k//3)%8]
    curtain(f.sub(0,.201,2.436),max(.481,w),k,c,3+k%2,.358+.05*cos(k))
    if k==4870:_paper_shop(f,z)
    use=SPRING_USES.get(k,p.get('use'))
    if use=='楼下店铺，楼上住家':use=('文具店','木屐铺','布店','点心铺')[k%4]
    for j,(a,b) in enumerate(info['bays']):
        t=f.sub((a+b)/2,-.092,.601)
        w=b-a-.221
        if k==4870 and j==0:
            _letterpress(t,k)
            _sheets(t.sub(.921,0),k,True)
            continue
        if k==2273:use=('便当店','鲜鱼','花店')[j%3]
        if k==8452:use='文具店' if j%2 else '旧书店'
        if w<.657:
            if w>.379:_clogs(t,k)
            continue
        n=max(1,min(3,int(w/.807)))
        for i in range(n):
            u=t.sub(w*((i+.5)/n-.5),.076*sin(i+j+k))
            _spring(u,use,19*k+3*j+i)


def _canvas(t,width,k):
    c=SAILS[k%8] if _cherry else ('577e89','c2b795','9b6854','7c9693')[k%4]
    d=.927+.093*sin(k*7)
    n=max(4,round(width/.586))
    def v(i,r):
        return width*(i/n-.5),r*d,2.624-.263*r-.106*sin(r*pi)-.021*r*sin(pi*i/n)
    for j in range(n):
        colour=shade(c,1-.047*sin(j*3.4))
        for l,r in ((0,.438),(.438,.749),(.749,1)):
            t.q(v(j,l),v(j+1,l),v(j+1,r),v(j,r),colour)
        a,b=v(j,1),v(j+1,1)
        t.q(a,b,(b[0],d+.018,b[2]-.119),(a[0],d+.018,a[2]-.119),shade(colour,.91))
    rod(t,(-width/2,d,2.318),(width/2,d,2.318),.028,WOOD)
    for s in (-1,1):
        x=s*(width/2-.063)
        rod(t,(x,0,2.591),(x,d,2.318),.032,DARK)
        rod(t,(x,0,2.093),(x,d,2.318),.028,WOOD)


def street(D,topo):
    count=Counter()
    for (x,y),(p,t,w,k) in _frames.items():
        kind=p['kind']
        if kind.startswith('aw'):
            _canvas(t.sub(0,0,_heights[k]),w,k)
        elif kind.startswith('st_'):
            f=Frame(x,y,topo.z(x,y),p.get('angle',0),'Props')
            stand(f,1.232,.608,.812,LIGHT,ground=topo.z)
            for s in (-1,1):
                u=f.sub(.298*s,0,.812)
                if kind=='st_sweet':_confection(u,round(x)+s)
                else:folded(u,round(y)+s)
        # The sr_paper and sr_blow stock is part of the matching frontage.
        count[kind]+=1
    return dict(count)


def build(p,g,levels,z,homes):
    k=p['id']
    _heights[k]=levels[k][0]
    if not _cherry and 185<=k<=198 and k!=191:
        return _warehouse(p,z)
    if not is_shop(p):return False
    info=homes.frontage(p,g,levels)
    _heights[k]=info['f'].h
    if _cherry:_shopfront(p,info,z)
    else:_quayside(p,info,z)
    return True


def _ball(t,r,c):
    # Shop stock has enamel highlights, without the glow of a beacon.
    u=t.sub(0,0,key='Paint')
    u.ball(0,0,r,r,c,1,1,9)
    u.ball(-.36*r,.79*r,1.46*r,.142*r,'fffbe6',.721,1.237,6)
    u.ball(.187*r,.951*r,.762*r,.109*r,shade(c,1.327),.748,.978,5)
    disk(t,0,0,1.94*r,r*.194,.021,WOOD,7)


def _shade(t,c,k):
    u=t.sub(0,0,key='Paint')
    h=.187+.041*sin(k)
    disk(t,0,0,0,.139,.037,DARK)
    disk(t,0,0,.03,.021,h,'a7764a',8)
    u.rod((0,0,h),(0,0,h+.118),.206,c,.158,12)
    u.rod((0,0,h+.118),(0,0,h+.206),.158,c,.053,12)
    rim(t,0,0,h,.204,WOOD,.012,12)
    disk(t,0,0,h+.197,.064,.048,'b58054')
    # One bubble caught in every blown shade.
    rim(u,.066,.162,h+.074,.023,shade(c,1.43),.005,9,True)
    u.ball(.052,.171,h+.087,.009,CREAM,1,1,5)


def _music_box(t,k):
    # Brass pinned drum and a comb on a hinged walnut case.
    t.b(0,0,.086,.423,.284,.171,'764a36')
    t.b(0,.001,.176,.398,.261,.024,'442e35')
    t.b(0,-.133,.336,.416,.04,.298,'845941')
    t.b(0,-.107,.337,.36,.014,.242,'acc7bf')
    t.b(0,.148,.117,.062,.017,.057,'d3aa72')
    rod(t,(-.178,-.042,.241),(.178,-.042,.241),.057,'bb8653',10)
    for i in range(11):
        x=.03*(i-5)
        t.b(x,.077,.202,.023,.107+.025*sin(i+k),.017,'d9ad65')
        t.b(x,-.042+.029*sin(k+i*2),.295,.011,.013,.015,'f7d68a')
    rod(t,(.2,0,.091),(.254,0,.091),.01,WOOD,5)
    t.b(.247,0,.091,.016,.086,.025,'d9ad65')
    t.tri((-.084,-.096,.325),(.018,-.096,.425),(.018,-.096,.325),CREAM)
    t.tri((.042,-.096,.325),(.042,-.096,.398),(.096,-.096,.325),'eea977')
    t.b(.011,-.093,.301,.214,.019,.044,'945443')


def _chandler(t,k):
    if k%2:
        for i in range(4):rim(t,0,0,.023+.039*i,.157,OAK_ROPE,.021,12)
        rod(t,(.104,.115,.169),(.235,.152,.041),.017,OAK_ROPE)
        return
    t.b(0,0,.037,.423,.204,.074,WOOD)
    t.b(0,-.07,.279,.064,.038,.486,DARK)
    c='495164'
    rod(t,(0,0,.115),(0,0,.513),.029,c)
    rim(t,0,0,.553,.052,c,.013,10,True)
    rod(t,(-.128,0,.398),(.128,0,.398),.024,c)
    for s in (-1,1):
        rod(t,(0,0,.117),(.171*s,0,.187),.03,c)
        t.tri((.209*s,0,.164),(.215*s,0,.299),(.118*s,0,.212),c)


OAK_ROPE='cfa66a'


def _luggage(t,k):
    c=('a96747','3b5f73','986443','576756')[k%4]
    t.b(0,0,.167,.481,.233,.338,c)
    for s in (-1,1):
        t.b(s*.162,0,.169,.043,.246,.348,WOOD)
        t.b(s*.073,0,.365,.024,.041,.065,DARK)
    t.b(0,0,.397,.168,.041,.024,DARK)


def _counter(t,use,k,glaze):
    if use=='玻璃铺':
        if k%3==0:_ball(t,.154,glaze)
        else:_shade(t,glaze,k)
    elif use=='八音盒店':_music_box(t,k)
    elif use=='船具店':_chandler(t,k)
    elif use=='帽子店':hat(t,k)
    elif use=='面包店':
        t.b(0,0,.023,.476,.376,.046,WOOD)
        for i in (-1,1):bread(t.sub(.022*i,.089*i,.046),'d8944e',k)
    elif use=='咖啡馆':sample(t,'茶馆',k)
    elif use=='旅馆':_luggage(t,k)
    elif use=='鲜鱼':box(t,'fish',k)
    else:sample(t,use,k)


def _goods(t,typ,k,glass=False,ground=None):
    h=.342
    t.b(0,0,.089,.727,.523,.118,DARK)
    for s in (-1,1):
        for v in (-1,1):
            x,y=.333*s,.239*v
            foot=ground(*t.at(x,y)[:2])-t.h-.078 if ground else 0
            t.b(x,y,(.375+foot)/2,.049,.051,.375-foot,WOOD)
        for j in range(3):
            z=.092+j*.108
            t.b(0,.254*s,z,.726,.034,.097,shade(WOOD,.95+.04*j))
            t.b(.351*s,0,z,.034,.498,.097,shade(WOOD,.91+.042*j))
    if glass:
        t.b(0,0,.202,.684,.483,.084,'c89957')
        for i in range(3):
            for s in (-1,1):
                q=t.sub((i-1)*.218,.107*s,.237)
                _ball(q,.104,GLASS[(i+3*(s>0)+k)%6])
    else:
        t.b(0,0,h-.022,.699,.497,.043,LIGHT)
        _counter(t.sub(0,0,h),typ,k,_tint.get(k,GLASS[k%6]))


def _clear(q,w,d):
    area=sh.Polygon([q.at(x*w/2,y*d/2)[:2]for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))])
    return not len(_guard.query(area,predicate='intersects')) and not len(_traffic.query(area,predicate='intersects'))


def _outside(f,info,z,typ,k,glass):
    # Choose the flatter side of an entrance, keeping the full width of the steps.
    spots=[]
    for side in (-1,1):
        span=info['right'] if side>0 else -info['left']
        start=info['width']*.5+.961
        for j in range(4):
            x=start+.585*j
            if x>span-.528:break
            q=f.sub(x*side,.562,.0,.077*cos(j+k))
            if not _clear(q,.813,.604):continue
            floors=[z(*q.at(u*.358,v*.255)[:2])for u in (-1,1) for v in (-1,1)]
            slope=max(floors)-min(floors)
            if slope<.218:
                spots.append((slope+.022*j+(side<0)*.005,q.sub(0,0,sum(floors)*.25-q.h)))
    if spots:
        t=min(spots,key=lambda x:x[0])[1]
        _goods(t,typ,k,glass,z)
        return True
    return False


def _blowing(f,z):
    # The six coloured floats sit to the right of the offset door.
    t=f.sub(2.927,.604)
    t=t.sub(0,0,z(t.x,t.y)-t.h)
    stand(t,.766,.979,.422,WOOD,ground=z)
    for s in (-1,1):
        t.b(.365*s,0,.475,.038,.974,.117,WOOD)
        t.b(0,.478*s,.475,.74,.033,.117,WOOD)
    for i in range(6):
        q=t.sub((i%2-.5)*.34,(i//2-1)*.305,.437)
        disk(q,0,0,-.015,.096,.033,'ce9e66',9)
        _ball(q,.147,GLASS[i])


def _quayside(p,info,z):
    k=p['id'];use=p.get('use','')
    f=info['f'].sub(0,0,key='Props')
    glass=p.get('street')=='玻璃街' or use=='玻璃铺'
    if use=='楼下店铺，楼上住家':use=('面包店','船具店','花店','杂货店','八音盒店')[k%5]
    if k==16612:use='旅馆'
    missing=False
    if k==7556:
        use='玻璃铺'
        _blowing(f,z)
    else:
        missing=not _outside(f,info,z,use,k,glass)
    if missing and not info['bays']:
        # Garage at one jamb and too little wall at the other. Put a
        # working sample on the lintel instead of blocking either entrance.
        q=f.sub(0,.224,2.472)
        q.b(0,0,-.031,.742,.433,.062,DARK)
        for s in (-1,1):rod(q,(.313*s,-.2,.278),(.313*s,.162,0),.017,WOOD)
        if glass:
            for i in (-1,0,1):_ball(q.sub(i*.199,0),.092,GLASS[(k+i)%6])
        else:_music_box(q,k)
    for j,(a,b) in enumerate(info['bays']):
        w=b-a-.249
        t=f.sub((a+b)/2,-.386,.522)
        if w<.663:
            if w>.302:_ball(t,.117,_tint.get(k,GLASS[k%6]))
            continue
        n=min(3,max(1,int(w/.844)))
        if missing and glass and w>.852:
            _goods(t,'玻璃铺',k,True)
            missing=False
            continue
        if k==2355:use=('鲜鱼','面包店','船具店','杂货店')[j%4]
        for i in range(n):
            u=t.sub(w*((i+.5)/n-.5),.014*sin(k+i))
            c=GLASS[(k+i+j)%6] if k==7556 else _tint.get(k,GLASS[k%6])
            _counter(u,use,k*13+j*3+i,c)
        if k==7556:
            t.b(0,0,.778,w,.397,.049,WOOD)
            for s in (-1,1):t.b(s*(w*.5-.058),-.111,.38,.056,.089,.761,DARK)
            for i in range(5):
                _shade(t.sub((i-2)*.497,0,.803),GLASS[(i+1)%6],k+i)


def _warehouse(p,z):
    k=p['id'];a=p['parts'][0]
    typ={'玻璃工坊':'玻璃铺','旧船具店':'船具店','海产仓库':'鲜鱼','八音盒的展厅':'八音盒店'}.get(p.get('use'))
    if not typ:return False
    frame=Frame(a['x'],a['y'],0,a['angle'],'Props')
    made=0
    for s in (-1,1):
        t=frame.sub(s*.3*a['w'],a['d']*.5+.647)
        if not _clear(t,.821,.613):continue
        _goods(t.sub(0,0,z(t.x,t.y)),typ,k,typ=='玻璃铺',z)
        made+=1
    return made>0
