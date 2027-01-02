"""Regional building pass shared by the settlement baker and shop dressing.

Coordinates are metres, +Y looks out of the entrance and +Z is up.
The survey continues to own plot, orientation, door and sill elevation.
"""
from pathlib import Path
import json
import shapely as sh
from shapely.geometry import Point
import architecture as site

shutters=[]
changes={}
galleries={}
chimes=[]
benches=[]
chimneys=[]
platforms={}
fog_nets=[]
PALETTES={
 '千层湾':('3f7fae','d1583f','e8ab3e','3f9a8c','e9e2d0'),
 '枫林城':('6b4636','724a36','654236'),
 '白鹤城':('39405a',),
 '旧城区':('4f6352','7c4238','566a7a'),
 '森林小镇':('7c3f30','56704a','b98a3e','40605c'),
 '云端城市':('a8473a','d09a3c','3f6f8f','5b7f58','7a5a8c','3f7f80'),
 '雪山村庄':('527158','d3a845','547a98','e7ddc3','7c5a3a')}
STOCK=set('楼下店铺，楼上住家 咖啡馆 药铺 奶酪铺 裁缝铺 面包店 书店 餐厅 钟表店 花店 帽子店 店铺 杂货店 房屋行 药房 修理铺 钟表工坊 旅馆 茶馆 洗衣店 乐器铺 木匠铺 玩具店 蘑菇铺 手工作坊 热汤店 羊毛铺 茶亭 风筝铺 饮品铺 便当铺 咖啡座 超市'.split())
MAPLE_TRADE=set('店铺 楼下店铺，楼上住家 茶馆 花店 旧书店 药铺 酱油铺 木匠铺 布店 餐厅 杂货店 陶器铺 点心铺 小吃铺 腌菜坊 修理铺 手工作坊 酱坊 房屋行 染坊'.split())
CRANE_TRADE=set('点心铺 杂货店 餐厅 伞铺 梳子铺 茶馆 旧书店 楼下店铺，楼上住家 布店 花店 面馆 纸伞工坊 手工作坊 糕点铺 酿酒坊'.split())
OPEN_AIR={2278,2339}

district=''
surfaces=None
TROPIC='热带岛屿'
_TRADE={117,118,119,2075,3633,9753,9788}


PALETTES.update({'鹿鸣原':('886446','a56e42','946643'),'长桥镇':('307463','417568','734437'),'樱花小镇':('a87a58',),'灯河港':('784431',)})

def configure(D,topo,houses,objects):
    global district,surfaces
    d=Path(D)
    if d.name!='地图':d=d/'地图'
    district=d.parent.name
    shutters.clear()
    changes.clear()
    galleries.clear()
    chimes.clear()
    benches.clear()
    chimneys.clear()
    platforms.clear()
    fog_nets.clear()
    if district=='云端城市':
        things=json.loads((d/'街上的造型.json').read_text('utf-8-sig'))['东西']
        fog_nets.extend(t for t in things if t.get('名字')=='雾网')
    if topo is not None and district in ('千层湾','鹿鸣原','长桥镇','旧城区','森林小镇','雪山村庄','青榄村','海门村','鹭湾村','风草村','白鹤城','樱花小镇','灯河港'):
        import reg_track
        for p,g in houses:
            if p['kind']=='canopy':
                pt=g.centroid
                if (district=='白鹤城' and p['id'] in (223,224)) or any(r.covers(pt)for r in reg_track.decks(d.parent)):
                    platforms[p['id']]=reg_track.deck_z(d.parent,topo,pt.x,pt.y)
    site.configure(houses,objects)
    surfaces=None
    road=d/'路面.geojson'
    if road.exists():
        source=json.loads(road.read_text('utf-8-sig'))
        surfaces=sh.STRtree([sh.geometry.shape(t['geometry'])for t in source['features']])
    if district in ('樱花小镇','灯河港'):
        import _reg_traders
        _reg_traders.configure(d.parent,topo,houses,objects)
        __import__('_reg_cherry' if district=='樱花小镇' else '_reg_fog').configure(d,topo,houses,objects)
    if district=='白鹤城':
        import _reg_crane
        _reg_crane.configure(d,topo,houses,objects)
    if district=='枫林城':
        import _reg_maple
        _reg_maple.configure(d,houses,surfaces)


def is_shop(p):
    if district=='千层湾':return p['id'] in (7989,16624)
    if district=='鹿鸣原':
        return p['id'] in (4540,4541,4542,2362,12865,12883) or p.get('street')=='饼屋弄' and p['id']%3==1
    if district=='长桥镇':
        return p['id'] in (2371,4596) or p.get('street')=='接站大街' or (p.get('street')=='行李街' and p['id']%4!=0)
    if district in ('樱花小镇','灯河港'):
        import _reg_traders
        return _reg_traders.is_shop(p)
    if district=='枫林城':return p.get('use') in MAPLE_TRADE or p['id'] in (2348,16582,19730)
    if district=='白鹤城':return p.get('use') in CRANE_TRADE or p['id']==2359
    if district==TROPIC:return p['id'] in _TRADE
    if district=='红岩村':return p['id'] in (2013,11763,11766,11779,11793,11813)
    k=p['id']
    if k in OPEN_AIR:return False
    if k in (2011,2028,2172,2181,2309,2186,2027,12660,11143,12671,11506,11338):return True
    return (p.get('use')in STOCK or p['kind']=='shop' or
        k in {2335,45,46,47,2302,2316,2858,2951,5227,8640,14,2279,4666,4703,4723,4825,8179,8398,
              2,12,2301,2523,2524,2556,4644,8127,8142,12600} or
        any(v in p.get('name','')for v in ('铺','饭馆','超市')))


def frontage(p,g,levels):
    i=site.frontage(p,g,levels)
    if district==TROPIC:
        w=1.56 if is_shop(p) else 1.326
        wall=i['edge']
        x=wall.project(Point(i['f'].x,i['f'].y))
        i.update(shop=is_shop(p),open=True,left=-x,right=wall.length-x,width=w,color='7a5b3c')
        i['bays']=[(a,b)for a,b in ((-x+.228,-w/2-.103),(w/2+.103,wall.length-x-.228))if b-a>.464]
    elif district=='红岩村':
        update_front(i,p,g,2.27 if is_shop(p) else 1.156,'4f7376',is_shop(p))
    else:
        k=p['id']
        palette=PALETTES.get(district,('587574','835338','bc7832'))
        w=1.38 if is_shop(p) else 2.32 if p['kind'] in ('hospital','station','school','chapel') else 3.04 if p['kind']=='ware' else 1.093
        if district in ('枫林城','白鹤城','樱花小镇','灯河港','长桥镇'):w=p.get('design',{}).get('门宽',w)
        if district=='千层湾':w=p.get('design',{}).get('门宽',w)
        if district=='鹿鸣原' and p['kind']=='machiya':w=p.get('design',{}).get('门宽',1.71)
        update_front(i,p,g,w,palette[(k*37+k//7)%len(palette)],False)
        if district not in PALETTES:
            import _reg_villages
            _reg_villages.front(i,p,g,district,update_front)
        if district=='云端城市':
            import _reg_cloud
            _reg_cloud.orient(i,p)
    return i


def update_front(i,p,g,width,col,opened):
    wall=i['edge']
    x=wall.project(Point(i['f'].x,i['f'].y))
    w=min(width,max(.693,2*min(x,wall.length-x)-.298))
    i.update(left=-x,right=wall.length-x,shop=is_shop(p),width=w,color=col,open=opened)
    i.pop('reserved',None)
    i['reserved']=site.fixture_runs(p,site.edges(g),i)
    for l,r,aux in i['reserved'][wall]:
        if not aux:continue
        if r<x:i['left']=max(i['left'],r-x+.06)
        elif l>x:i['right']=min(i['right'],l-x-.06)
        elif aux[1]>x:i['right']=w*.5+.132
        else:i['left']=-w*.5-.132
    i['bays']=[]
    for a,b in ((i['left']+.213,-w/2-.14),(w/2+.14,i['right']-.213)):
        if b-a<.547:continue
        n=1+int((b-a)/3.94)
        for j in range(n):
            i['bays'].append((a+(b-a)*j/n+.032,a+(b-a)*(j+1)/n-.032))


def build(p,g,levels,z):
    if district==TROPIC:
        import _reg_tropic
        return _reg_tropic.build(p,g,levels,z,frontage(p,g,levels),shutters,surfaces)
    if district=='红岩村':
        import _reg_clay
        return _reg_clay.build(p,g,levels,z,frontage(p,g,levels))
    k=p['id']
    if p['kind']=='footbridge' or p['kind']=='wheel':return
    if k in platforms:
        levels={k:[platforms[k],*levels[k][1:]]}
    base,n,h,total,_=levels[k]
    if n==1 and ((district=='森林小镇' and p['kind']=='cabin' and k%5!=0 or district=='半山驿' and p['kind']=='cabin' and k%5!=0) or
             (district=='云端城市' and p['kind']=='cloud' and k%5 in (1,3))):
        a=p['parts'][0]
        changes[k]=dict(x=a['x'],y=a['y'],survey_floors=1,floors=2,
                        survey_height=total,height=round(total+2.7,3))
        levels={k:[base,2,h+2.7,total+2.7,base+total+2.7]}
    info=frontage(p,g,levels)
    if district=='千层湾':return __import__('_reg_sheaves').build(p,g,levels,z,info)
    if district=='鹿鸣原':return __import__('_reg_antler').build(p,g,levels,z,info)
    if district=='长桥镇':
        import _reg_viaduct
        return _reg_viaduct.build(p,g,levels,z,info)
    if district in ('樱花小镇','灯河港'):
        return __import__('_reg_cherry' if district=='樱花小镇' else '_reg_fog').build(p,g,levels,z,info)
    if district=='枫林城':
        import _reg_maple
        return _reg_maple.build(p,g,levels,z,info)
    if district=='白鹤城':
        import _reg_crane
        return _reg_crane.build(p,g,levels,z,info)
    if district=='云端城市':
        import _reg_cloud
        if k==2261:_reg_cloud.fog_collector(fog_nets,z)
        return _reg_cloud.build(p,g,levels,z,info,chimes)
    import _reg_streets
    return _reg_streets.build(p,g,levels,z,info,district,benches,chimneys,surfaces)
