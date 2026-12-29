# homes whose own place was taken out get a place in the nearest car park. python3 homefix.py
import json,math
H=json.load(open('/tmp/h/homepark.json'));src='/tmp/bt/homepark_base.json'
import os
if not os.path.exists(src): json.dump(H,open(src,'w'),ensure_ascii=False)
H=json.load(open(src));hs=H['每户'];P=H['停车场和停车楼'];
# the car tower at (25228, 10114) made room for 塔影公园 and stands at (25692.7, 9678.8) since list317: the cars of the old place go elsewhere
_ot=[p for p in P if abs(p['x']-25228)<1 and abs(p['y']-10114.3)<1][0];_tw=[p for p in P if p['名']==_ot['名']];_dt=lambda p,h:math.hypot(p['x']-h['x'],p['y']-h['y'])
_hl=[h for h in hs if h['停在']==_ot['名'] and min(_tw,key=lambda p:abs(_dt(p,h)*1.25-h['走'])+_dt(p,h)*.01) is _ot];_ot.update(x=25692.7,y=9678.8)
for h in _hl: h['停在']='没有画出来的车位';h['走']=0
print('old tower: homes to place again',len(_hl))
P.append(json.load(open('/tmp/bt/newpark304.json')));print(P[0],hs[0]);print(H['说明'])
E_=[('gonepads',('自己的车位','屋里的车库','小巷边的公用车位')),('gonelone',('自己的车位','小巷边的公用车位')),('gonebays',('路边车位','小巷边的公用车位')),('gone167',('自己的车位','小巷边的公用车位')),('gone173',('自己的车位','小巷边的公用车位')),('gone300',('自己的车位','屋里的车库','小巷边的公用车位','路边车位')),('gone304',('自己的车位','屋里的车库','小巷边的公用车位'))]
free=[p['车位']-sum(v for v in p['给谁'].values()) if isinstance(p['给谁'],dict) else 0 for p in P];used=set();src_={};todo=[];why=0
for f,k in E_:
    G_=json.load(open(f'/tmp/bt/{f}.json'));kp=json.load(open('/tmp/bt/keeplone.json')) if f=='gonelone' and os.path.exists('/tmp/bt/keeplone.json') else []
    for g in G_:
        if g in kp: continue
        c=min(((abs(h['走']*.8-math.hypot(h['x']-g[0],h['y']-g[1]))*.3+math.hypot(h['x']-g[0],h['y']-g[1]),i) for i,h in enumerate(hs) if i not in used and h['停在'].startswith(k) and abs(h['x']-g[0])<260 and abs(h['y']-g[1])<260),default=None)
        if c is None or c[0]>200: why+=1;continue
        used.add(c[1]);todo.append(c[1]);src_[c[1]]=g
far=0;no=0
def place(i):
    global far,no
    h=hs[i];c=sorted((math.hypot(p['x']-h['x'],p['y']-h['y']),j) for j,p in enumerate(P));j=next((j for d,j in c if free[j]>0 and d<330),None)
    if j is None: j=next((j for d,j in c if isinstance(P[j]['给谁'],dict) and d<200 and max((v for k,v in P[j]['给谁'].items() if k!='住家'),default=0)>8),None)
    if j is None: j=next((j for d,j in c if free[j]>0 and d<1500),None)
    if j is None: no+=1;h['停在']='没有画出来的车位';h['走']=0;return
    if free[j]>0: free[j]-=1
    else: k=max((k for k in P[j]['给谁'] if k!='住家'),key=lambda k:P[j]['给谁'][k]);P[j]['给谁'][k]-=1
    P[j]['给谁']['住家']=P[j]['给谁'].get('住家',0)+1;h['停在']=P[j]['名'];h['走']=round(math.hypot(P[j]['x']-h['x'],P[j]['y']-h['y'])*1.25);far+=h['走']>250
for i in todo: place(i)
mk={(m[0],m[1]):m for m in json.load(open('/tmp/bt/made181.json'))+json.load(open('/tmp/bt/made304.json'))+json.load(open('/tmp/bt/made307.json'))+(json.load(open('/tmp/bt/made313.json')) if os.path.exists('/tmp/bt/made313.json') else [])}
for h in hs:
    m=mk.get((h['x'],h['y']))
    if not m and h['走']>520: h['停在']='屋子离车路远，走小路进去，门口没有车';h['走']=0
    if m: h['停在']='自己的车位';h['走']=max(4,round(math.hypot(m[2]-h['x'],m[3]-h['y'])))
_m365=json.load(open('/tmp/bt/move365.json')) if os.path.exists('/tmp/bt/move365.json') else dict(空车道不做平台=[],搬车=[])
_nh=lambda x,y:min(range(len(hs)),key=lambda i:math.hypot(hs[i]['x']-x,hs[i]['y']-y))
for g in _m365['空车道不做平台']:      # the drive was taken off the map in list365
    i=_nh(g[1],g[2])
    if hs[i]['停在']=='自己的车位' and math.hypot(hs[i]['x']-g[1],hs[i]['y']-g[2])<25: place(i)
if os.path.exists('/tmp/bt/own300.json'):      # own place in the list, nothing drawn at the door
    o=json.load(open('/tmp/bt/own300.json'));g_={tuple(q) for q in o['garage']};n_={tuple(q) for q in o['none']};nw_={(m[0],m[1]) for f in('made304','made307','made313') if os.path.exists('/tmp/bt/%s.json'%f) for m in json.load(open('/tmp/bt/%s.json'%f))}
    for i,h in enumerate(hs):
        if h['停在']!='自己的车位': continue
        if (h['x'],h['y']) in g_: h['停在']='屋里的车库';h['走']=0
        elif (h['x'],h['y']) in n_ and (h['x'],h['y']) not in nw_:
            place(i);todo.append(i)
            if h['走']>400 or h['停在']=='没有画出来的车位': h['停在']='家里没有车，附近没有空的车位';h['走']=0
# people live there by night and shop by day: a car park may be full of residents, never more than its bays; what is too much moves on
from collections import defaultdict
D_=lambda p,h:math.hypot(p['x']-h['x'],p['y']-h['y'])
for p in P:      # one floor more since list301
    if p['名'] in('枫林中央站停车楼','枫林旧宫地下停车场','枫林中学地下停车场','年轮小学地下停车场'): p['车位']+=p['车位']//p['层'];p['层']+=1
n_=defaultdict(list)
for h in hs:      # three houses of 贝壳岛 moved (list302)
    for x,y,d in((5824.42,15816.97,-2.24),(5782.68,15838.59,.63),(5773.02,15844.25,-.63)):
        if math.hypot(h['x']-x,h['y']-y)<2: h['x']=round(h['x']+d,1);break
_mv=json.load(open('/tmp/bt/moved313.json')) if os.path.exists('/tmp/bt/moved313.json') else []      # homes set back from the pavement (list313)
_mg=defaultdict(list)
for x,y,dx,dy in _mv: _mg[int(x//20),int(y//20)].append((x,y,dx,dy))
_nm=0
for h in hs:
    c=[(math.hypot(h['x']-q[0],h['y']-q[1]),q) for a_ in(-1,0,1) for b_ in(-1,0,1) for q in _mg[int(h['x']//20)+a_,int(h['y']//20)+b_]]
    if c and min(c)[0]<3: q=min(c)[1];h['x']=round(h['x']+q[2],1);h['y']=round(h['y']+q[3],1);_nm+=1
print('homes set back',_nm,'of',len(_mv))
for j,p in enumerate(P): n_[p['名']].append(j)
at_=defaultdict(list);NO_=[]
for i,h in enumerate(hs):
    if h['停在'] in n_:
        j=min(n_[h['停在']],key=lambda j:abs(D_(P[j],h)*1.25-h['走'])+D_(P[j],h)*.01);at_[j].append(i)
    elif h['停在'] in('家里没有车，附近没有空的车位','没有画出来的车位','车停在村口路边，没有画线的车位'): NO_.append(i)
_g308=json.load(open('/tmp/bt/garage308.json')) if os.path.exists('/tmp/bt/garage308.json') else []      # shops whose design has no garage door
for i,h in enumerate(hs):
    if h['停在']=='屋里的车库' and any(math.hypot(h['x']-x,h['y']-y)<4.5 for x,y in _g308): NO_.append(i);print('garage gone',h)
cap_=lambda j:P[j]['车位'] if P[j]['形式'] not in('旅游大巴停车场',) else 0
for j,l in list(at_.items()):
    l.sort(key=lambda i:D_(P[j],hs[i]));NO_+=l[cap_(j):];at_[j]=l[:cap_(j)]
NO_.sort(key=lambda i:min(D_(p,hs[i]) for p in P));mv_=0;up_={};lf_=[]
for i in NO_:
    h=hs[i];c=sorted((D_(p,h),j) for j,p in enumerate(P));j=next((j for d,j in c if d<520 and cap_(j)*.92>len(at_[j])),None)
    if j is None: lf_.append(i);continue
    at_[j].append(i);h['停在']=P[j]['名'];h['走']=round(D_(P[j],h)*1.25);mv_+=1
for i in lf_: hs[i]['停在']='还没有车位';hs[i]['走']=0
for x,y,n,px,py in json.load(open('/tmp/bt/rest304.json')):      # keepers of rest stations and of a petrol station use the bays there
    h=min(hs,key=lambda h:math.hypot(h['x']-x,h['y']-y));h['停在']=n;h['走']=round(math.hypot(h['x']-px,h['y']-py)*1.25)
    if hs.index(h) in lf_: lf_.remove(hs.index(h))
for j,p in enumerate(P):
    if isinstance(p['给谁'],dict):
        p['给谁'].pop('住家',None)
        if at_[j]: p['给谁']={'住家':len(at_[j]),**p['给谁']}
print('moved on',mv_,'left',len(lf_),[(round(hs[i]['x']),round(hs[i]['y'])) for i in lf_])
_q0=json.load(open('/tmp/bt/home350.json'))
for t in _q0['towers']:
    p=min((p for p in P if p['形式']=='停车塔'),key=lambda p:math.hypot(p['x']-t[0],p['y']-t[1]));assert math.hypot(p['x']-t[0],p['y']-t[1])<1,t
    p['车位']=54;p['层']=1;p['高']=36
# 47 houses and a car tower east of the main crossing of 星川 (list349)
_p9=json.load(open('/tmp/bt/home349.json'));P.append(_p9['tower']);_c9=json.loads(json.dumps(_p9['homes']))
# 272 houses more, nine towers 12 m higher with 18 cars more (list350)
_fr=lambda p:p['车位']-(p['给谁'].get('住家',0) if isinstance(p['给谁'],dict) else 0);_r0=[]
for h in sorted(_c9+_q0['homes'],key=lambda h:min(D_(p,h) for p in P)):
    if h['停在']=='没有车': hs.append(h);continue
    c=sorted((D_(p,h)+(0 if p['名']==h['停在'] else 400),j) for j,p in enumerate(P) if _fr(p)>0 and p['形式'] not in('旅游大巴停车场',) and D_(p,h)<520)
    if not c: h['停在']='还没有车位';_r0.append(h);hs.append(h);continue
    p=P[c[0][1]];p['给谁']['住家']=p['给谁'].get('住家',0)+1;h['停在']=p['名'];h['走']=round(D_(p,h)*1.25);hs.append(h)
print('new houses: without a bay',len(_r0),'farthest',max(h['走'] for h in hs[-319:]),'over 400',sum(h['走']>400 for h in hs[-319:]))
# long walks in 星川: where a place nearer by is free, take it
_nl=0
for h in sorted((h for h in hs if h['走']>400 and 24700<h['x']<25800 and 9600<h['y']<10850),key=lambda h:-h['走']):
    o=min((p for p in P if p['名']==h['停在']),key=lambda p:abs(D_(p,h)*1.25-h['走']),default=None);c=min((p for p in P if p['形式']!='旅游大巴停车场' and _fr(p)>0),key=lambda p:D_(p,h))
    if o is None or D_(c,h)*1.25>h['走']-60: continue
    o['给谁']['住家']-=1;c['给谁']['住家']=c['给谁'].get('住家',0)+1;h['停在']=c['名'];h['走']=round(D_(c,h)*1.25);_nl+=1
print('long walks made shorter',_nl,'still over 400',sum(h['走']>400 and 24700<h['x']<25800 and 9600<h['y']<10850 for h in hs))
for q in _m365['搬车']:      # the car stands beside the street now (list365)
    h=hs[_nh(*q['原来'])]
    if math.hypot(h['x']-q['原来'][0],h['y']-q['原来'][1])<25 and h['停在'] not in('屋里的车库',): 
        for p in P:
            if p['名']==h['停在'] and isinstance(p['给谁'],dict) and p['给谁'].get('住家') and D_(p,h)*1.25-h['走']<2 and D_(p,h)*1.25-h['走']>-2: p['给谁']['住家']-=1
        h['停在']='路边车位';h['走']=round(math.hypot(h['x']-q['新位'][0],h['y']-q['新位'][1])*1.25)
for q in json.load(open('/tmp/bt/move366.json')):      # five homes of 云端城市, the way on foot measured (list366)
    h=min((h for h in hs if math.dist((h['x'],h['y']),q['家'])<25 and h['停在']!='屋里的车库' and (h['走']>600 or h['停在']=='路边车位')),key=lambda h:math.dist((h['x'],h['y']),q['家']))
    for p in P:
        if p['名']==h['停在'] and isinstance(p['给谁'],dict) and p['给谁'].get('住家') and abs(D_(p,h)*1.25-h['走'])<2: p['给谁']['住家']-=1
    h['停在']='路边车位';h['走']=q['走'];print('beside the street',h)
for q in json.load(open('/tmp/bt/move367.json')):      # places that lay against a cliff (list367)
    h=min(hs,key=lambda h:math.dist((h['x'],h['y']),q['家']));assert math.dist((h['x'],h['y']),q['家'])<3,q
    for p in P:
        if p['名']==h['停在'] and isinstance(p['给谁'],dict) and p['给谁'].get('住家') and abs(D_(p,h)*1.25-h['走'])<2: p['给谁']['住家']-=1
    h['停在']=q['停在'];h['走']=q['走'];print('off the cliff',h)
json.dump(H,open('/tmp/h/homepark.json','w'),ensure_ascii=False);json.dump(H,open('/tmp/h/gamedata/每户停车.json','w'),ensure_ascii=False)
print('moved',len(todo),'no home found',why,'walk over 250 m now',sum(h['走']>250 for h in hs),'without',sum('没有' in h['停在'] for h in hs),'farthest',max(h['走'] for h in hs))

if not os.path.exists('/tmp/bt/keeplone.json'):
    K=[src_[i] for i in todo if '没有' in hs[i]['停在'] and len(src_[i])>2 and src_[i][2]=='alone'];D=sorted(round(math.hypot(src_[i][0]-hs[i]['x'],src_[i][1]-hs[i]['y'])) for i in todo if src_[i] in K);print('kept',len(K),D[::12]);json.dump(K,open('/tmp/bt/keeplone.json','w'))
