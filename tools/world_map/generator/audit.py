# Last look at the whole island: what each building is, corners, dead ends.
USE={'晚风坪的凉亭':'凉亭','听浪亭':'亭子','酿酒的石屋':'酒窖','磨坊主的家':'住家','染布坊':'染坊','渔市小栈':'店铺和住宿','眠风小堂':'神社','制茶小屋':'制茶','茶山站':'车站','千树樱站':'车站','照相馆':'店铺','货运站台':'货运站台','Little Leaf Café':'咖啡馆','旧楼':'公寓','炉边旅馆':'旅馆','热可可铺':'饮品铺','铃铛小教堂':'教堂','铜栗缆车站':'缆车站','羊栏':'羊圈','柴火场':'柴火场','栗子面包炉':'面包店','风铃塔':'塔','云上茶亭':'茶馆','云端缆车站':'缆车站','星象学院':'学院','落花寺':'寺院','水力锯木厂':'锯木厂','木家具展馆':'展馆','林务所':'林务所','防波堤灯':'航标灯','鱼市场':'市场','海鲜食堂':'食堂','潮汐表小屋':'潮汐观测站','小潮灯塔':'灯塔','大钟楼':'钟楼','旧城大教堂':'教堂','修道院':'修道院','渡轮码头':'渡轮候船楼','薄荷茶馆':'茶馆','驼队客栈':'客栈','蓝顶集会堂':'集会堂','海风食堂':'食堂','学校':'学校','钟楼':'钟楼','镇公所':'镇公所','图书馆':'图书馆','旧城图书馆':'图书馆','医院':'医院','温室':'温室','水车磨坊':'磨坊','水塔':'水塔','邮局':'邮局','电台':'电台','点灯人小屋':'点灯人的工作间','石磨坊':'磨坊','驿站':'客栈','老渡口':'渡口候船屋','岔口茶棚':'茶馆','风信站':'气象站','谷仓会堂':'村民会堂','盐仓':'仓库','船坞':'修船的船坞','渔获市场':'市场','瞭望哨':'瞭望塔','极光小屋':'观景小屋','制茶所':'制茶工坊','桥头茶亭':'茶馆','陶窑':'陶器工坊','灯油仓':'仓库','湾口小庙':'寺院','牛奶棚':'收奶站','船屋':'放船的屋子','除雪站':'除雪站','椰干场':'椰干工坊','贝壳小教堂':'教堂','鱼干架':'晒鱼干的工坊','羽毛工坊':'工坊','林务小站':'林务站','观星台':'天文台','避难小屋':'登山避难屋','滑雪小屋':'滑雪场服务屋','发电站':'水力发电站','旧矿山':'停工的矿场','砖窑':'砖厂','温泉旅馆':'旅馆','果园谷合作社':'果园合作社','茶山小屋':'茶农的工作屋','铜壶咖啡馆':'咖啡馆','观星台缆车站':'缆车站','和果子铺':'点心店','便当铺':'便当店','甜点房':'甜点店','钟匠作坊':'钟表工坊','藤编工坊':'藤编工坊','榉木木匠行':'木匠铺'}
for n in('灯草屋','织叶屋','听雨屋','种子阁','蘑菇屋','星苔屋'): USE[n]='精灵的树屋'
USE.update({'鹤寿寺':'寺院','晚钟寺':'寺院','猫石寺':'寺院','雨音寺':'寺院','春杉小祠':'小祠堂','雪笠小祠':'小祠堂','白川小祠':'小祠堂','眠风小堂':'小祠堂','鹿鸣大殿':'大殿','鹿影塔':'木塔','五层塔':'木塔','观鸟小屋':'观鸟屋','星空塔':'观景塔','末班电影院':'电影院','望枫台':'观景台','旧海关':'办事的老楼','渡口茶房':'茶馆','望桥茶亭':'茶馆','星川百货':'百货公司','星川水族馆':'水族馆','竹编坊':'手工作坊','箍桶坊':'手工作坊','麦笛作坊':'手工作坊','榨油坊':'榨油坊','补网公会':'补网的公用屋','晒盐梅的院子':'晒场','白鹤楼':'城楼','药草堂':'药铺','枫林旧宫':'旧宫殿','剪毛棚':'剪羊毛的棚子','半山站':'缆车站','白绒山顶站':'缆车站','星川中央站':'车站','枫林中央站':'车站','半山驿站':'车站'})
for n in('鹿鸣原','东岔口','落羽','盐田','风沙','风草','雾泉','白鹤城','千层湾','西湾','海门','灯河港','长桥','渡口'): USE[n+'站']='车站'
PUB=dict(station='车站',lighthouse='灯塔',canopy='站台雨棚',footbridge='过铁轨的天桥',freight='货运站台',greenhouse='苗圃温室',school='学校',hospital='医院',shop='楼下店铺，楼上住家',ware='仓库')
def use_of(b):
    n=b['n']
    if n in USE: return USE[n]
    if n and n.endswith('车站'): return '车站'
    if n and n.endswith('灯塔'): return '灯塔'
    if n and n[-1] in '铺店摊行': return '店铺'
    return None if n else PUB.get(b['k'])
named=[b for b in blds if b['n']];nt_=STRtree([b['g'] for b in named])
for b in blds:                                   # wings and annexes belong to the building they touch
    if b['n']: continue
    if b['a'] and b['a'][0]=='船坞路': b['use']='码头仓库';b['k']='ware' if b['g'].area>150 else b['k'];continue
    c=b['parts'][0][:2]
    if b['k']=='chapel': b['n']='修道院' if math.dist(c,(10181,10410))<60 else min((q for q in named if q['k']=='chapel'),key=lambda q:q['g'].distance(b['g']))['n']
    elif b['k']=='adobe' and math.dist(c,(14088,7860))<40: b['n']='驼队客栈'
    elif b['k']=='tower': b['use']='瞭望塔' if min(q['g'].distance(b['g']) for q in named)>400 else '城墙塔楼'
HOME={'house','stone','machiya','cabin','adobe','cloud','hut','chalet'}
miss=set()
for b in blds:
    u=b.get('use') or use_of(b);b['use']=u
    if b['n'] and not u: miss.add(b['n'])
    if b['n'] and b['k'] in HOME: b['public']=1
print('no use for',miss)
# ---- roads stop at the wall of the building they lead to
for r in roads:
    if r['c'] in('rural','trail'):
        for b in named:
            if r['l'].distance(b['g'])<.1 and b['k'] not in('footbridge','canopy'):
                d=r['l'].difference(b['g'].buffer(.6));d=max(getattr(d,'geoms',[d]),key=lambda g:g.length)
                if d.length>15: r['l']=LineString(d.coords)
# ---- footpaths from blind ends to the next street
from heapq import heappush,heappop
def footpath(p,own,R=48,dig=1.0):
    n=2*R+1;ox,oy=p.x-R,p.y-R;bx=box(ox,oy,ox+n,oy+n);im=Image.new('L',(n*2,n*2),0);d=ImageDraw.Draw(im)
    def poly(g,v):
        for u in getattr(g,'geoms',[g]):
            if u.geom_type=='Polygon' and not u.is_empty: d.polygon([((x-ox)*2,(y-oy)*2) for x,y in u.exterior.coords],fill=v)
    for i in rt3.query(bx):
        r=rr3[i]
        if r is not own and r['l'].distance(own['l'])>.4: poly(r['l'].buffer(max(.8,r['w']/2-.6)),2)
    for i in bt3.query(bx): poly(blds[i]['g'].buffer(dig),1)
    for r in rails:
        if r['l'].intersects(bx): poly(r['l'].buffer(3.4),1)
    if WP.intersects(bx): poly(WATER.intersection(bx),1)
    poly(p.buffer(1.8),0)
    m=np.asarray(im)[::2,::2];s=(R,R);D={s:0};prev={};h=[(0,s)]
    while h:
        c,q=heappop(h)
        if c>62: return None
        if c>D[q]: continue
        if m[q[1],q[0]]==2:
            o=[q]
            while o[-1] in prev: o.append(prev[o[-1]])
            o=[(x+ox,y+oy) for x,y in o[::-1]];o[0]=(p.x,p.y);return LineString(o).simplify(1.1) if len(o)>2 else LineString(o)
        for dx,dy in((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            t=(q[0]+dx,q[1]+dy)
            if not(0<=t[0]<n and 0<=t[1]<n) or m[t[1],t[0]]==1: continue
            v=c+(1.414 if dx and dy else 1)
            if v<D.get(t,1e9): D[t]=v;prev[t]=q;heappush(h,(v,t))
from PIL import ImageDraw
rr3=[r for r in roads if r['c'] not in('trail','ghost')];rt3=STRtree([r['l'] for r in rr3]);bt3=STRtree([b['g'] for b in blds]);new=[];blind=[]
for r in rr3:
    if r['c'] not in('lane','street','alley','steps','path') or r.get('fp'): continue
    for e in(0,-1):
        p=Point(r['l'].coords[e])
        if any(rr3[i] is not r and rr3[i]['l'].distance(p)<rr3[i]['w']/2+.3 for i in rt3.query(p.buffer(12))) or any(q.distance(p)<2 for q in blind): continue
        l=footpath(p,r) or footpath(p,r,dig=.45)
        if l is None: blind.append(p);continue
        w=min(r['w'],2.4);blind.append(p);new.append(dict(c='path' if r.get('town') or r['c']=='path' else 'alley' if r['c']=='alley' else 'path',n=None,l=l,w=w,br=[],tn=[],**({'town':1} if r.get('town') else {})))
roads+=new;print('footpaths',len(new),'still blind',len(blind)-len(new))
