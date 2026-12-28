# world.pkl -> plain GeoJSON layers in metres, for use in the game later
from wl import *
import os,shutil
from shapely.geometry import mapping
W=pickle.load(open('world.pkl','rb'));O='gamedata/';shutil.rmtree(O,ignore_errors=True);os.makedirs(O)
import shapely
R=lambda c:[round(float(c[0]),2),round(float(c[1]),2)] if not hasattr(c[0],'__len__') else [R(q) for q in c]
def clean(g):                                    # on a grid of 1 cm, valid, no hair-thin leftovers
    if g.geom_type not in('Polygon','MultiPolygon'): return g
    q=shapely.set_precision(g if g.is_valid else g.buffer(0),.01);v=[u for u in getattr(q,'geoms',[q]) if u.geom_type=='Polygon' and u.area>.02];return g if not v else v[0] if len(v)==1 else shapely.MultiPolygon(v)
def put(n,F):
    F=[(g,p) for f in F if f for g,p in [(clean(f[0]),f[1])] if not g.is_empty];json.dump(dict(type='FeatureCollection',features=[dict(type='Feature',properties={k:v for k,v in p.items() if v not in(None,'',[])},geometry=dict(type=(m:=mapping(g))['type'],coordinates=R(m['coordinates']))) for g,p in F]),open(O+n+'.geojson','w'),ensure_ascii=False,separators=(',',':'));print(n,len(F),os.path.getsize(O+n+'.geojson')//1024,'KB')
PLC=[(l['t'],l['x'],l['y'],900 if l['c']=='town' else (l.get('r2') or 450) if l['c']=='place' else 210) for l in W['labels'] if l['c'] in('town','place','ham')]
def near(x,y):
    b=min(((math.hypot(x-a,y-c)/r,n) for n,a,c,r in PLC));return b[1] if b[0]<1.15 else None
poly=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon']
_C9=pickle.load(open('coast9.pkl','rb'));LAND=_C9['LAND']
put('海岸线',[(g,{}) for g in poly(LAND)])
put('水面',[(g,dict(kind='lake')) for g in poly(LAKES)]+[(u,dict(kind='river')) for g in RIVS for u in poly(g)])
put('道路',[(r['l'],dict(kind=r['c'],name=r['n'],width=r['w'],**({'oneway':'forward' if r['ow']>0 else 'backward'} if r.get('ow') else {}))) for r in W['roads']])
_MN={1:'巷子',2:'石砖',3:'柏油',4:'柏油（大街）',5:'柏油（公路）'};put('路面',[(g,dict(material=_MN[m])) for m,v in W['surf']['m'].items() for g in v]+[(g.buffer(.21,cap_style=2),dict(material='平石收边')) for g in W['surf'].get('fl',[])]+[(g,dict(material=n+'自己的铺地',pattern=c[0],stone=[c[1],c[2]],colors=c[3],joint=c[4])) for n,c,v in W['surf'].get('own',[]) for g in v]+[(g,dict(material='人行道石板')) for g in W['surf']['w']]+[(g,dict(material='步道红砖')) for g in W['surf']['f']])
put('桥和隧道',[(u,dict(kind=k,on=t)) for t,L in(('road',W['roads']),('rail',W['rails'])) for r in L for k,q in(('bridge','br'),('tunnel','tn')) for u in(r.get(q) or [])])
put('铁路',[(r['l'],dict(name=r.get('n'))) for r in W['rails']])
_TP={'#e9ecee':'白色面板屋顶','#b9c2c9':'铝板屋顶','#7f8a94':'石板屋顶露台，有木平台和灯带','#bfe0ea':'玻璃屋顶','#8fb07a':'屋顶花园'}
put('房子',[(b['g'],dict(id=i,kind=b['k'],name=b.get('n'),floors=b.get('h'),use=b.get('use'),**(dict(design=b['design']) if b.get('design') else {}),**(dict(court='屋子中间有露天小院子，宽约 %.1f 米、深约 2.4 米'%(min(max(b['parts'],key=lambda q:q[2]*q[3])[2:4])-1.4)) if b.get('court') else {}),**(dict(rooftop=_TP[max(b['parts'],key=lambda q:q[2]*q[3])[6]]) if b['k'] in('tower_b','shop_b') and max(b['parts'],key=lambda q:q[2]*q[3])[6] in _TP else {}),street=b['a'][0] if b.get('a') else None,number=b['a'][1] if b.get('a') else None,residents=b.get('who'),door=R(b['door']) if b.get('door') else None,place=near(b['parts'][0][0],b['parts'][0][1]),parts=[dict(x=round(float(p[0]),1),y=round(float(p[1]),1),w=round(float(p[2]),1),d=round(float(p[3]),1),angle=round(float(p[4]),3),roof=p[5],color=p[6]) for p in b['parts']])) for i,b in enumerate(W['blds'])])
put('地块',[(a['g'],dict(kind=a['k'],name=a.get('n'))) for a in W['areas']])
_WTH={'fence':(.08,1.1),'hedge':(.6,1.2),'lowwall':(.27,1.),'whitewall':(.4,1.8),'mudwall':(.36,1.6),'oysterwall':(.4,1.4)}      # thickness and height in metres
put('线状物',[(l['l'],dict(kind=l['k'],name=l.get('n'),**(dict(thick=_WTH[l['k']][0],height=_WTH[l['k']][1]) if l['k'] in _WTH else {}))) for l in W['lines']])
put('小物件',[(Point(p[1],p[2]),dict(kind=p[0],angle=round(float(p[3]),3),scale=round(float(p[4]),2))) for p in W['pts']])
put('地标和店铺',[(Point(p['x'],p['y']),dict(name=p['n'],icon=p['i'],note=p.get('d'),level=p.get('lv'),place=near(p['x'],p['y']))) for p in W['pois']])
put('地名',[(Point(l['x'],l['y']),dict(name=l['t'],kind=l['c'])) for l in W['labels']])
NT=json.load(open('site/net.json'));NN=[n[0] for n in NT['nodes']];MD=dict(r='火车',t='电车',b='巴士',f='渡轮',c='缆车');MK=dict(rail='火车',tram='电车',bus='巴士',ferry='渡轮',cable='缆车')
def _mi(t): return int(t[:2])*60+int(t[3:])
def _deps(l):
    a,b=_mi(l['f']),_mi(l['l']);b+=1440*(b<a);o=[];t=a
    while t<=b: o.append(t);h=t%1440;t+=l['ive'] if (h>=1200 or h<300) and not l['night'] else l['iv']
    if b-o[-1]>.5*(l['iv'] if l['night'] else l['ive']): o.append(b)
    return [f'{int(t)%1440//60:02d}:{int(t)%60:02d}' for t in o]
_pl=lambda p:[[p[i],p[i+1]] for i in range(0,len(p),2)]
json.dump({'说明':'时间是 24 小时制。到每一站的时间 = 发车时刻 + 该站的分钟数。两个方向同时从两头发车，环形巴士和夜班车只开一个方向。坐标单位是米，和其他图层一致。',
 '站':[{'名字':n[0],'x':n[1],'y':n[2],'地区':n[4],'种类':[MD[c] for c in n[3]],'经过的线路':[l['no'] for l in NT['lines'] if i in l['s']]} for i,n in enumerate(NT['nodes'])],
 '线路':[{'编号':l['no'],'名字':l['n'],'种类':MK[l['m']],'颜色':l['c'],'环线':bool(l['loop']),'站':[NN[i] for i in l['s']],'累计公里':l['km'],'累计分钟':l['t'],'首班':l['f'],'末班':l['l'],'白天间隔分钟':l['iv'],'晚上间隔分钟':l['ive'],'发车时刻':_deps(l),'说明':l['d'],**({'始发':dict(zip(('总站','月台'),l['tm']))} if l.get('tm') else {}),**({'终到':dict(zip(('总站','月台'),l['te']))} if l.get('te') else {}),**({'中途休息':dict(地方=l['rs'][0],在第几站之后=l['rs'][1]+1,分钟=l['rs'][2])} if l.get('rs') else {}),'路线坐标':[_pl(p) for p in l['p']]} for l in NT['lines']],
 '步行换乘':[{'从':NN[a],'到':NN[b],'米':d,'分钟':m} for a,b,d,m in NT['walk']]},open(O+'交通网.json','w'),ensure_ascii=False)
shutil.copy('rounds.json',O+'垃圾清运.json') if os.path.exists('rounds.json') else None
for f in('height.png','veg.png','land.jpg','sea.jpg'): shutil.copy('site/'+f,O+f)
from PIL import Image;a=np.asarray(Image.open(O+'height.png')).astype(int);h=(a[...,0]*256+a[...,1])/20;print(a.shape,h.min(),h.max(),Image.open(O+'veg.png').size)
exec(open('gdh.py').read())
if os.path.exists('/tmp/h/parks.json'):
    _pk=json.load(open('/tmp/h/parks.json'));_pk+=json.load(open('/tmp/h/parks51.json'));_hp=json.load(open('/tmp/h/homepark.json'));json.dump(_hp,open(O+'每户停车.json','w'),ensure_ascii=False);json.dump(dict(说明='每个停车场的排法都不一样。车位 4.4 × 6.3 米，和游戏里 café 的停车场一样大',停车场=_pk,总车位=sum(p['车位'] for p in _pk)),open(O+'停车场.json','w'),ensure_ascii=False,indent=1)
    if os.path.exists(O+'电力.json'):
        _e=json.load(open(O+'电力.json'));_e['停车棚太阳能']=dict(千瓦=sum(p['千瓦'] for p in _pk),说明='白天先供停车场的灯、充电桩和旁边的车站，多出来的送回镇上的电网。老城的瓦棚不装板',每处=[dict(名=p['名'],千瓦=p['千瓦']) for p in _pk if p['千瓦']]);json.dump(_e,open(O+'电力.json','w'),ensure_ascii=False,indent=1)
if os.path.exists('/tmp/h/hubs.json'): shutil.copy('/tmp/h/hubs.json',O+'巴士总站和休息站.json')
# signs, speeds, motorway, roundabouts and piers: written by joints.py and limits.py
for a,b in dict(limits='限速牌',speeds='车速',highway='高速',roundabouts='圆环',harbour='码头').items():
    if os.path.exists(f'/tmp/h/{a}.json'): json.dump(json.load(open(f'/tmp/h/{a}.json')),open(O+b+'.json','w'),ensure_ascii=False,indent=1)

import shutil as _sh
for _a,_b in(('oneway.json','单行道.json'),('curb.md','路边停车标准.md'),('homes.md','住家院子标准.md'),('bigall.json','大型建筑.json'),('towers321.json','星川高楼.json'),('street321.json','星川街上的造型.json')): _sh.copy('/tmp/h/'+_a,'/tmp/h/gamedata/'+_b)
