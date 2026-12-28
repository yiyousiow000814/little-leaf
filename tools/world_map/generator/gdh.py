# heights for the game: every surface, track, road, river and house in metres above the sea
_T=pickle.load(open('terr.pkl','rb'));_hf=np.load('hf.npy');_wl=np.load('wlev.npy');
# the drawn coastline has the last word: sea cells under the sea, dry land above it, seen from the line the game reads (海岸线.geojson)
from coastfix import coastfix as _cfx
from shapely.geometry import shape as _shp9
_L9=[_shp9(q['geometry']).buffer(0) for q in json.load(open(O+'海岸线.geojson'))['features']]
_wl=np.where(_wl>-900,_wl,np.nan);_hf,_sea,_wet=_cfx(_hf,np.load('land.npz')['sd'],_L9,_wl,np.ones(_hf.shape,bool),rim=1e9,small=0);_wl=np.where(_sea,0,np.where(np.isfinite(_wl)&(_wl==0)&~_wet,np.nan,_wl));np.save('hf_coast.npy',_hf)
import coast3d;_hf,_wl=coast3d.lay(_hf,_wl)
_sb=np.load('/tmp/h/shell_base.npy').astype(float)/50-200;_w9=_hf[2612:2722,905:1035];print('贝壳岛 keeps the ground of the 3D world: posts put back',int((np.abs(_w9-_sb)>.02).sum()));_hf[2612:2722,905:1035]=_sb
_L=json.load(open('levels.json'));_P=json.load(open('problems.json'))
from PIL import Image
Image.fromarray(np.clip(np.round((_hf+200)*50),0,65535).astype(np.uint16)).save(O+'高度图_16位.png')
_w=np.where(np.isfinite(_wl)&(_wl>-900),_wl,-200);Image.fromarray(np.clip(np.round((_w+200)*50),0,65535).astype(np.uint16)).save(O+'水面高度图_16位.png')
_zl=lambda l,s,z:[[round(float((p:=l.interpolate(float(q))).x),1),round(float(p.y),1),round(float(v),1)] for q,v in zip(s,z)]
_KB={0:'地面',1:'桥上',2:'隧道里'};_o=[]
def _seg(s,b):
    o=[];a=0
    for j in range(1,len(b)+1):
        if j==len(b) or b[j]!=b[a]: o.append({'起':round(float(s[a])),'止':round(float(s[min(j,len(b)-1)])),'位置':_KB[int(b[a])]});a=j
    return o
_st={}
for i,a,b in _T['steep']: _st.setdefault(i,[]).append([round(a),round(b)])
for _i,(r,t) in enumerate(zip(W['roads'],_T['road'])):
    if t is None: continue
    s,z,b=t;_o.append({'名字':r['n'],'种类':r['c'],'宽':round(float(r['w']),1),'人行道宽':round(float(r.get('sw',0)),1),'巴士':bool(r.get('bus')),'垃圾车':bool(r.get('trk')),'最陡百分比':round(float((np.abs(np.diff(z))/np.maximum(np.diff(s),1)).max()*100)) if len(s)>1 else 0,'分段':_seg(s,b),'台阶':_st.get(_i,[]),'线形':_zl(r['l'],s,z)})
import sync765;sync765.bridge(_o)
json.dump({'说明':'线形的每个点是 x、y、水面高度，从源头排到河口，水面只会越来越低。','河':[{'线形':_zl(LineString(c),s,z)} for s,z,c in _T['river']],'湖':[{'x':round(x),'y':round(y),'水面':z} for z,(x,y) in _T['lakes']]},open(O+'河湖水面高度.json','w'),ensure_ascii=False,separators=(',',':'))
_RF=dict(gable=.35,hip=.35,thatch=.5,gassho=.942,dome=.5,cone=.9,glass=.25,round=.3);_b=[]
for i,b in enumerate(W['blds']):
    h=b.get('h') or 1;m=max(b['parts'],key=lambda p:p[2]*p[3]);wall=b['eave'] if b.get('eave') else 3.2 if m[5]=='gassho' else 3.2+3*(h-1);top=.6 if m[5]=='flat' else min(12 if m[5]=='gassho' else 9,min(m[2],m[3])*_RF.get(m[5],.3));z=float(_T['bz'][i]);top=b['top']-wall if b.get('shell') else b['tall']-wall if b.get('eave') else max(.6,b['tall']-wall) if b.get('tall') else top;_b.append([i,round(z,1),h,round(wall,1),round(wall+top,1),round(z+wall+top,1)])
from oneroof import oneroof;import sync765;print('floors from the 3D world',sync765.floors(_b));import walk357;walk357.files(_o,_b)
for _q in _o:
    _l=np.array(_q['线形'],float)
    if len(_l)>1: _q['最陡百分比']=round(float((np.abs(np.diff(_l[:,2]))/np.maximum(np.hypot(*np.diff(_l[:,:2],axis=0).T),1)).max()*100))
json.dump({'说明':'线形的每个点是 x、y、路面高度。单位都是米，海面是 0。分段的起止是从路的起点量起的米数。','道路':_o},open(O+'道路高度.json','w'),ensure_ascii=False,separators=(',',':'))
oneroof(_b)
json.dump({'说明':'id 和「房子.geojson」的 id 一样。单位是米。','列':['id','一楼地面海拔','层数','墙高','连屋顶高','屋顶最高处海拔'],'房子':_b},open(O+'房子高度.json','w'),ensure_ascii=False,separators=(',',':'))
for f_,n_ in(('plates','车牌'),('motor','汽车牌子'),('sites','正在盖的东西'),('waterworks','饮水和污水'),('power','电力'),('lost','失传的魔法'),('dispatch','铁路调度'),('crossings','过马路设施'),('hubs','巴士总站和休息站')):
    shutil.copy(f_+'.json',O+n_+'.json')
_SF=json.load(open('stform.json'))
for q in _L['车站']:
    f=_SF.get(q['站'])
    if f:
        if f.get('形式'): q['形式']=f['形式']
        q.update({k:v for k,v in f.items() if k!='形式' and v is not None})
import rails362;rails362.table(W,_L)
json.dump(_L,open(O+'立体分层.json','w'),ensure_ascii=False,separators=(',',':'));shutil.copy('cargo2.json' if os.path.exists('cargo2.json') else 'cargo.json',O+'货运航线.json');shutil.copy('searescue.json',O+'跨海铁路救援.json')
json.dump({'已经修好':_P['fix'],'还要留意':[{'种类':p['k'],'x':p['x'],'y':p['y'],'说明':p['t'],'要紧':bool(p['lv'])} for p in _P['list']]},open(O+'高度检查结果.json','w'),ensure_ascii=False,indent=0)
_nr=len(_o);_mx=max(o['最陡百分比'] for o in _o if o['种类'] in('hw','main'))
open(O+'高度和分层说明.md','w').write(f"""# 高度和分层说明

给以后搭真实场景的人看。所有图层用同一套坐标：x 向右、y 向下，单位是米，左上角是 (0, 0)。高度单位也是米，海面永远是 0。

## 高度图怎么读

- `高度图_16位.png`：{_hf.shape[1]} × {_hf.shape[0]} 格，一格 6 米。格子 (列, 行) 的中心在 x = 列 × 6 + 3，y = 行 × 6 + 3。
- 高度（米）= 像素值 ÷ 50 − 200。精度 0.02 米。海里全部是负数，就是海底，从岸边往外慢慢变深；陆地除了河口和湖底都高过 0。沙滩和港口缓缓下到水边，悬崖保持陡直。现在最低 {_hf.min():.0f} 米，最高 {_hf.max():.0f} 米。
- `水面高度图_16位.png`：换算一样。像素值 0 表示这里没有水面。水深 = 水面高度 − 高度图。
- 红岩峡谷的山体、支沟和溪流在 2026-12-27 按 3D 工程的 RedRock-Sync 同步包改过，6,226 个点里有 6,223 个和同步包一样；(15255, 6795)、(15237, 6801)、(15243, 6801) 三点在一间房子的平台上，用地图的 199.2 米。地图和 3D 工程谁改了地形、坐标、高度或布局，都要告诉另一边。
- 全图海岸在 2026-12-27 按 3D 工程的 Coast-Sync 同步包改过：高度图 167,096 个点、水面图 1 个点，和同步包全部一样，不要再改第二次。
- 两格之间按直线内插。路、铁路、房子不要从高度图读，用下面各自的文件，它们更准。

## 换成游戏里的单位

游戏文件里写着「实际米数还没定」，所以这里是建议，不是规定。

- 地面：1 格 = 1 米。现在的门正好宽 1 格，和真实的门接近。
- 高度：现在门高 97 像素、墙高 128 像素。门当作 2.1 米，那么 1 米约等于 46 像素，墙约 2.8 米。
- 全地图 28 × 17.6 公里，不可能一格一格搬进去。搭一个区时，先从高度图剪那一块，再把那一区的最低点当作 0，山可以整座按比例压低，但路、水和桥的上下关系不能变。

## 房子

- 一楼 3.2 米，楼上每层 3 米，屋顶另算。每间房子的地面海拔、墙高、总高在 `房子高度.json`。
- 坡上的房子每间有自己的平台，左右前后落差 3.2 米以内做土坡或矮墙，3.2 到 5 米做挡土墙，低的一边可以多做半层。超过 5 米就不盖，移走。

## 尺寸表（全部对照角色）

人物的身高看人物外貌设定（docs/design/world/looks）：大人多数 1.45 到 1.96 米，矮人 1.17 到 1.42 米，兽耳和角另外算。下面的尺寸还是照游戏现在的模型定的（最高 2.3 米，身体最宽 0.95 米），还没有照新的身高重算。

| 东西 | 尺寸 | 为什么 |
|---|---|---|
| 单扇门 | 宽 1.2 米，高 2.5 米（建议，还没有定） | 现在游戏里的门宽 1 米，高约 2.1 米，最高的模型会碰到门框 |
| 店门、双扇门 | 宽 2.4 米，高 2.5 米 | 两个人可以同时进出 |
| 楼层 | 一楼 3.2 米，楼上 3 米，天花板下净高 2.7 米以上 | 最高的模型头上还有 0.4 米 |
| 屋里走道 | 1.2 米；店里两排架子中间 2 米 | 两个最宽的模型要能错身 |
| 楼梯 | 家里宽 1.2 米，车站宽 3 米以上；每级高 0.16、深 0.3 米 | |
| 电梯 | 里面 2.2 × 2.2 米，高 2.7 米 | 坐四个人 |
| 床 | 2.2 × 1.1 米，双人 2.2 × 2.1 米 | |
| 桌和椅 | 桌高 0.75 米，椅面高 0.45、宽 0.95 米，四人桌占 2.6 × 2.4 米 | |
| 最小的住家 | 6 × 8 米 | 一房、一厅、厨房、浴室刚好够 |
| 小汽车 | 长 5 到 5.4 米，宽 2.4 米，连后视镜最宽 2.8 米，高 2.3 到 2.6 米 | 照游戏里已经做好的车 |
| 两人小车 | 3 × 1.5 米 | 一前一后坐，进得了窄巷 |
| 停车位 | 4.4 × 6.3 米，车道 6.4 米，斜排的单行车道 5 米 | 照游戏里 café 的停车场 |\n| 自家车位 | 3.4 × 6 米（建议） | 小汽车宽 2.4 米，一边留 0.8 米开门 |\n| 自家车道、过人行道的斜坡 | 宽 3.4 米，路缘降到 2 厘米（建议） | 一辆车直直开出来，转弯时后轮轴转弯半径 3.7 米以上 |\n| 屋里的车库 | 单车 3.4 × 6 米，双车 6.4 × 6 米，门宽 2.8、高 2.7 米（建议） | 在一楼，前面是街，门往上卷 |\n| 路边车位 | 6.8 × 2.6 米（建议） | 离路口至少 13 米，不在斑马线和巴士站旁边 |\n| 大巴、货车车位 | 13 × 3.2 米（建议） | 巴士长 10 米，前后留出转弯 |\n| 地下停车场（建议） | 车道口宽 6.4 米，露天 18 米、雨棚后再 4 米；大厅 34 × 34 米，一层 40 位；大厅地板在路面下 3.4 米，每多一层再低 3.2 米 | 坡度约 15%，净高 2.4 米以上；地面只看到车道口、雨棚和楼梯间 |\n| 停车塔（建议） | 占地 9 × 15 米，塔身 8 × 8.4 米，高约 24 米，36 位；门前有直径 5 米的转盘 | 照机械式停车塔，一层放两台 |\n| 停车楼 | 每层 3 米，净高 2.7 米；大的 46 × 40 米，每层 27 位，小的 26 × 46 米，每层 16 位（建议） | 最高五层，屋顶也停车，车道 6.4 米 |\n| 停车楼的坡道 | 单行宽 4.8 到 6 米，长 21 米以上，坡度不超过 14%（建议） | 一层升 3 米 |\n| 停车场出入口 | 宽 7 米（建议） | 一进一出 |\n| 停车棚 | 每格宽 4.4、深 5 米，棚下净高 3 米以上 | 柱子站在车位线上，不挡开门 |
| 巴士 | 长 10 米，宽 2.9 米，高 3.5 米，里面高 2.5 米 | 一边一个座位，中间走道 0.8 米 |
| 货车、垃圾车、消防车 | 长 7 到 9 米，宽 2.5 米，高 3.4 米 | |
| 火车车厢 | 长 19.6 米，宽 2.9 米，高 4 米，里面高 2.6 米 | 一边一个座位，走道 0.9 米，一节 30 个座位 |
| 车厢门 | 宽 1.4 米，高 2.4 米 | |
| 站台 | 离轨面 1.1 米，单边宽 4 米以上，中间站台 8 米以上 | 黄线退后 1 米，人还站得下 |
| 路面电车 | 长 14 米，宽 2.5 米，高 3.5 米 | |
| 人行道 | 大街和街道 3 米，住宅小路 2 米 | 三个人并排，或两个人交错 |
| 桥栏杆、阳台栏杆 | 高 1.2 米 | 到大人的胸口 |
| 单车 | 长 1.9 米，单车位 2 × 0.7 米 | |
| 长椅 | 长 2 米 | 坐两个人 |
| 路灯 | 高 4.5 米；大街上 7 米 | |
| 巴士站候车亭 | 长 5、宽 2、高 2.8 米 | |
| 垃圾桶 | 高 1.1 米 | |
| 街边的树 | 高 6 到 9 米，树冠底离地 2.6 米以上 | 耳朵不会碰到树枝 |
| 林子里的树 | 高 10 到 22 米 | |
| 古树 | 高 180 米左右，树干直径 60 米以上 | 故事里的巨树，是唯一故意不合比例的东西 |
| 羊、鹿、牛、马 | 肩高 0.8、1.1、1.4、1.6 米 | 都比角色矮 |
| 海上风车 | 塔高 80 米，叶片 40 米 | 船从旁边过，看起来才像真的 |

地图上的小物件已经按这张表画。做场景时如果改了门高，一楼跟着改就好，路和地块不用动。

## 车站怎么上下

`立体分层.json` 的「车站」写了 32 个站的形式、走法、入口、电梯、停车位和理由。大多数是地面站；枫林中央站在地下 9 米，星川中央站在三楼，火车从大楼中间穿过去；小叶车站的铁轨比街道低，站房盖在上面。铁路总调度中心在小叶车站东边，眠风分中心在星川中央大楼里，说明在 `铁路调度.json`。

## 雨水、饮水和污水

- 有人行道的街道：路边每 18 米一个雨水口，0.6 × 0.4 米，盖子和路面一样平。雨水走路底下的雨水管，直接排到河里或海里。
- 乡道没有人行道，两边是草沟，宽 0.9 米，深 0.5 米。过门口和路口的地方埋一段管。
- 污水另外走一条管，去小叶镇下游和眠风的污水处理中心。小村子用芦苇塘。两种水不混在一起。
- 每个地区的净水厂、水池、水从哪里来，在 `饮水和污水.json`。

## 电

`电力.json` 写了每个地区的电从哪里来、高压线的铁塔位置、哪几条铁路用电、哪几条烧油，还有不用电的地方晚上靠什么照明。高压线离地至少 9 米，跨过铁路的地方至少 12 米。

## 失传的魔法

`失传的魔法.json` 只有一个地方：忘归谷。地图画到风雪的边上为止，不标入口和路，也不给高度以外的资料。

## 路、铁路和水谁在上面

`立体分层.json` 写了每一段铁路的类型、每个车站、每个和道路的交叉口、每座过水的桥、每处船从桥下过的地方。

| 图层 | 放什么 |
|---|---|
| -1 | 地铁一样在地下的路段、隧道、水下隧道 |
| 0 | 地面、路堤、路堑、平交道、河面、海面 |
| 1 | 高架、跨河桥、跨海桥、跨过铁路的路桥 |

- 同一个位置最多三层，每层分开做碰撞和遮挡。
- 铁路跨路：桥底离路面至少 5 米。路跨铁路：桥底离轨面至少 5.7 米，人行桥至少 6 米；火车高 4 米。
- 普通渡轮高 5.5 米，货轮高 24 米。只有三处桥洞够货轮过。
- 平交道的路面和轨面一样高，两边有栏杆。
- 铁路坡度不超过 7%，车站是平的。公路不超过 12%，大街不超过 14%，街道和乡道不超过 18%，雪山和云端城市可以再放宽四分之一。小路陡过 20% 就做成台阶，位置在 `道路高度.json` 的「台阶」里。

## 路有多宽

宽度是车走的部分，人行道另外算。每一条路的实际宽度在 `道路高度.json` 的「宽」和「人行道宽」。

| 路 | 宽 | 怎么用 |
|---|---|---|
| 公路 | 12 米 | 两条车道各 4 米，两边路肩各 2 米 |
| 大街 | 9 米以上 | 双向两车道，和游戏里 café 前的马路一样宽，两边人行道各 3 米 |
| 街道 | 8 米，有巴士 8.6 米 | 双向两车道，两边人行道各 3 米 |
| 乡道 | 6.4 米，有巴士或垃圾车 7.2 米 | 6.4 米的路隔 230 米左右有一个会车处 |
| 小路 | 4.2 米，两边放得下就 5.6 米 | 4.2 米是一条车道，5.6 米两辆小车可以慢慢错开 |
| 窄巷、小径、步道、台阶 | 3 米（3 格） | 只给人走，铺砖或泥土 |
| 步行街 | 5 到 6 米 | 只给人走 |

- 老房子贴着路的地方加不宽，就保留原来的宽度。人行道窄过 1.5 米就不做。房子退不了、又没有巴士的街道改成单行道，把位置让给人。
- 路口转角的半径：公路 8 米，有巴士的 6.5 米，街道 4.5 米，小路 3 米。

## 车速和高速

`车速.json` 是唯一改车速的地方。每一档有两个数字：实际移动的速度，和画面上给人看的速度。最快实际 30，画面显示 70。弯道照显示的速度来设计。

- `限速牌.json`：每块牌的位置和数字。靠左行驶，牌子立在行车方向的左边，路边 1.2 米。
- `高速.json`：高速走在旧路上面，自己一层，宽 26 米，两边各两条车道。15 个出口写着接哪条路、去哪里；匝道都从左边顺着并进老路，没有丁字路口，去对面方向走回环匝道或圆环。最陡 5.5%。
- `圆环.json`：32 个圆环，顺时针绕，进环让环里的车先走。
- `码头.json`：每个码头按用途单独设计，写着材料、面积和停什么船。

## 跨海铁路怎么救

`跨海铁路救援.json` 写了九座海桥、救援据点、求救电话、下水梯和每座桥最慢几分钟有人到。

## 从高度检查出来的问题

结果在 `高度检查结果.json`，地图的「高度」模式里也看得到。已经修好的和还要留意的分开列。符合上面这些规则的坡地房子、台阶路，还有路边没有房子的天然山崖，都算正常，不列进去。
""")
import coast3d_site;coast3d_site.run()
# the map and the files must say the same
_a=np.asarray(Image.open('site/height.png')).astype(int);_ph=(_a[...,0]*256+_a[...,1])/20-_a[...,2]/2;_g=np.asarray(Image.open(O+'高度图_16位.png')).astype(float)/50-200;_d=np.abs(_ph[:_g.shape[0]//2,:_g.shape[1]//2]-_g[::2,::2][:_ph.shape[0],:_ph.shape[1]]) ;print('map against file: median',np.median(_d),'p99',np.percentile(_d,99),'max',_d.max(),'roads',_nr,'steepest highway or main',_mx)
