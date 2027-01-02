# who lives where: gives every person outside 小叶镇 a real house near the place of work or play (exec'd in build2.py after rounds.py, or alone on world.pkl)
import json,math,re
from shapely.geometry import Point
from shapely import STRtree
_PP=json.load(open('/tmp/people/people.json'));_alias={'旧城区':'欧洲旧城区','红岩峡谷':'红岩村'}
NEAR={'瓦楞':'枫林旧宫','绯绯':'染坊','守默':'书院','程远':'枫林中央站','闻笛':'枫林旧宫','墩子':'百味超市','巧穗':'织','灰豆':'单车','叔平':'枫林医院','薄荷叶':'晚钟寺','坛坛':'酱','伞盖儿':'晚钟寺','高木':'星川中央站','何婆':'星川十字路口','霓霓':'星川十字路口','暗河':'末班电影院','十点':'便利','金圈':'唱片','丫丫':'星空塔','准准':'星川中央站','球球':'球场','玻儿':'水族馆','盆盆':'百货','锚伯':'见港台','玻璃花':'玻璃','票根':'电车','溶溶':'八音盒','顺水':'灯河港码头','谢安':'海雾诊所','暖暖':'旧海关','囤囤':'船坞超市','鹤老':'白鹤楼','翎':'练功馆','云片':'糕','白榜':'邮局','傅砚':'酒','纪棠':'百货','素素':'白鹤楼','望角':'老宅','汤伯':'澡堂','棉花':'旅馆','滴答':'温泉','水姜':'蛋','杉生':'雾泉缆车站','梁晚':'旅馆','拖拖':'木屐','罗罗':'分校','雪球':'分校','鹿伯年':'鹿鸣大殿','青角':'鹿鸣诊所','栗团':'鹿饼','慢菇':'茶','顾潮':'小学','海葵':'舟屋','花婆':'花见庭','团点':'花见超市','白练':'裱','跳跳':'樱花小学','绢绢':'信纸','铁灰':'长桥站','分秒':'换车食堂','青苔婆':'浴','守年轮':'年轮','松脂':'森林车站','杏仁':'邮','磨磨':'锯木','浪花婆':'灯塔','咸仔':'渔市','网姨':'补网','帆布':'沙滩','冬藏':'冰','炉炉':'炉','镐头':'矿','滑滑':'谷口缆车站','铆钉':'钟楼','半回':'茶馆','阿湛':'旧城港','纸鸢':'戏','钩针':'旅','赭赭':'窑','砾伯':'吊桥','风蚀':'驿','启明':'灯','米星':'观星台','余晖':'云端缆车站','高云':'浮桥','绒羽':'羽','折折':'纸飞机','月井':'水','糖罂':'饼','沙沙':'集市','瓮叔':'集市','椰壳':'椰风码头','阿蕉':'水果','珊珊':'潜','千叶':'学堂','雀舌':'茶','朽木':'旅'}
NEAR.update({'绯绯': '第二缸染坊', '守默': '抄书老书院', '灰豆': '下坡单车铺', '坛坛': '坛坛酱缸坊', '巧穗': '慢梭织布坊', '十点': '十点便利铺', '金圈': '金圈唱片行', '霓霓': '霓霓招牌修理', '何婆': '何婆伞铺', '玻璃花': '小气泡玻璃坊', '鹤老': '鹤寿寺', '素素': '鹤影园', '望角': '雨音寺', '翎': '站稳练功馆', '云片': '一百二十片糕铺', '白榜': '城下邮局', '傅砚': '傅砚酿坊', '汤伯': '汤伯澡堂', '棉花': '棉花旅馆', '梁晚': '棉花旅馆', '滴答': '泉田', '水姜': '水姜温泉蛋', '拖拖': '拖拖木拖鞋铺', '栗团': '栗团鹿饼铺', '慢菇': '慢菇茶摊', '春分': '春分糊灯坊', '白练': '不补空白裱画铺', '绢绢': '花瓣信纸坊', '打盹': '打盹稻草人坊', '青苔婆': '青苔澡堂', '杏仁': '树上邮局', '胖胖伞': '胖胖伞杂烩', '咸仔': '鱼市场', '网姨': '一个洞补网铺', '帆布': '救生员小屋', '冬藏': '老冰窖', '炉炉': '炉炉砌炉坊', '镐头': '矿灯屋', '半回': '倒数第二段茶馆', '纸鸢': '纸鸢戏服铺', '钩针': '七号房旅社', '糖罂': '糖罂烤饼铺', '驼铃': '驼铃商队屋', '阿蕉': '阿蕉水果铺', '绒羽': '绒羽被子铺', '折折': '纸飞机邮局', '萤火': '萤火修灯铺', '麻花': '麻花豆腐坊', '赭赭': '金线陶窑', '釉釉': '金线陶窑', '陶铃': '一墙铃铺', '裂冰': '裂冰修补铺', '榄榄': '榄榄榨油坊', '板板': '断板修理铺'})
def _homes():
    lb={l['t']:(l['x'],l['y']) for l in labels if l['c'] in('town','ham','place')}
    if 'PL' in globals(): lb.update({n:(p.x,p.y) for n,p in PL.items()})
    lb.update({k:v for k,v in (W.get('places',{}) if isinstance(globals().get('W'),dict) else {}).items()})
    hs=[b for b in blds if b['k'] not in('shed','barn','canopy','silo','greenhouse','ruin') and not b['n'] and 38<b['g'].area<900 and not b.get('public') and (not b.get('use') or any(w in str(b['use']) for w in('住','旅馆','公寓','树屋','草顶','人家','一家','小屋','屋里','草屋','舟屋','水上')))];T=STRtree([b['g'].centroid for b in hs]);used=set();H={};bad=[];STM=[r for r in roads if r['n'] and r['c'] not in('rail','ghost','trail')];TS=STRtree([r['l'] for r in STM])
    _mv={p['n'] for p in _PP if p['id']<=100 and p['town'] in('桥头村','南麦村','森林小镇') and p['n']!='木客'}
    for b in blds:
        if isinstance(b.get('who'),list): b['who']=[w for w in b['who'] if w.split()[0] not in _mv and w.split()[0] not in{p['n'] for p in _PP[100:]}] or None
    _hv={w.split()[0] for b in blds if isinstance(b.get('who'),list) for w in b['who']}
    for p in _PP[:100]:
        m=re.match(r'(\S+) (\d+) 号',p['addr'])
        if m and p['n'] not in _hv:
            for b in blds:
                if b.get('a') and str(b['a'][0])==m[1] and str(b['a'][1])==m[2]: b['who']=(b.get('who') or [])+[p['n']];_hv.add(p['n']);break
    for p in _PP:
        if p['n'] in _hv: continue
        t=_alias.get(p['town'],p['town'])
        if t in('小叶镇','四处走') : continue
        if t not in lb: bad.append((p['n'],t));continue
        x,y=lb[t];kw=NEAR.get(p['n']);why=''
        if kw:
            c=[(math.dist((x,y),(q['x'],q['y'])),q) for q in pois if kw in q['n'] and math.dist((x,y),(q['x'],q['y']))<1900]
            if c: q=min(c,key=lambda c:c[0])[1];x,y=q['x'],q['y'];why=q['n']
            else: print('no hint',p['n'],t,kw)
        s=sum(ord(c) for c in p['n']);C=[]
        for i in T.query(Point(x,y).buffer(650)):
            if i in used: continue
            g=hs[i]['g'].centroid;C.append((math.dist((x,y),(g.x,g.y)),i))
        C.sort()
        if not C: bad.append((p['n'],t,why));continue
        i=C[min(len(C)-1,s%(6 if why else 24))][1];used.add(i);b=hs[i];b['who']=(b.get('who') or [])+[p['n']] if not isinstance(b.get('who'),str) else [b['who'],p['n']]
        g=b['g'].centroid;a=b.get('a');near=''
        if a: ad=f"{a[0]} {a[1]} 号"
        else:
            j=[(STM[k]['l'].distance(g),k) for k in TS.query(g.buffer(90))]
            ad=STM[min(j)[1]]['n']+'旁' if j else ''
        H[p['n']]=dict(x=round(g.x),y=round(g.y),town=p['town'],addr=ad,near=why)
    json.dump(H,open('/tmp/people/homes.json','w'),ensure_ascii=False,indent=0);print('homes',len(H),'none',bad)
_homes()
