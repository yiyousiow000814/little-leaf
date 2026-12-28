# 旧城区, every generation adds a storey, approved by the user (2026-12-28 11:09): old stone setts, brown and grey tiles, arches that prop the houses across the lanes, low walls beside the 108 steps, herb beds in the monastery garden
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_m1=Counter();_D=json.load(open('/tmp/h/plan_旧城区.json'));_S1=['小方石',.3,.26,['#aaa294','#9b9385','#b5ad9f'],'#827a6c']
streets(W,_D,{r['名字']:_S1 for r in _D['改路']},n=_m1)
roofs(BL,IDS4['旧城区'],[mixc(c,'#e2c4a6',.17) for c in('#8f6a52','#9e6a55','#8a6b58','#86807a','#7d6456','#a06c56','#94705a','#8d8983')],skip={82,83,84,87,88,91,2400},n=_m1)
_bt=STRtree([b['g'] for b in BL]);_rl=[q for q in RD if not q.get('gone') and q['c'] in('lane','street') and q.get('n') in('学者街','酒桶街','钟匠街','铜壶街','石砖街')];_ar=[]
def _arch(m,an,w):                                      # both ends must meet the wall of a house: look along the arch from the middle of the street
    o=[]
    for s in(1,-1):
        ray=LineString([m,(m[0]+math.cos(an)*s*11,m[1]+math.sin(an)*s*11)]);h=[BL[i]['g'].intersection(ray) for i in _bt.query(ray,'intersects') if BL[i]['k']!='shed']
        if not h: return None
        o.append(min(g.distance(Point(m)) for g in h))
    if sum(o)>17 or min(o)<1.5: return None
    c=math.cos(an);s=math.sin(an);u=[(m[0]+c*a-s*b,m[1]+s*a+c*b) for a,b in((o[0]+.25,-w/2),(o[0]+.25,w/2),(-o[1]-.25,w/2),(-o[1]-.25,-w/2))];return Polygon(u)
for t in _D['街上的造型']:
    P=Polygon(ring(t['边']))
    if '石拱' in t['名字']:
        w=min(math.dist(t['边'][0],t['边'][1]),math.dist(t['边'][1],t['边'][2]));r=min((q for q in _rl if q['n']==t['街']),key=lambda q:q['l'].distance(P));s0=r['l'].project(P.centroid);G=None
        for d in [0]+[z*k for k in [x*1.0 for x in range(1,36)] for z in(1,-1)]:
            if not 4<s0+d<r['l'].length-4: continue
            a,b=(r['l'].interpolate(s0+d+e).coords[0] for e in(-.5,.5));m=((a[0]+b[0])/2,(a[1]+b[1])/2);G=_arch(m,math.atan2(b[1]-a[1],b[0]-a[0])+math.pi/2,w)
            if G and not any(G.distance(q)<14 for q in _ar) and not any(p[0] in('zeb4','zeb5','zeb6','zeb7','zeb8','zeb9') and G.distance(Point(p[1],p[2]))<4 for p in PT): break
            G=None
        if not G: _m1['arch left out']+=1;t['拿掉']=1;print('  arch left out',t['街'],[round(v) for v in P.centroid.coords[0]]);continue
        _ar.append(G);_m1['arch'+(' moved' if abs(d)>0 else '')]+=1;t['边']=ring(list(G.exterior.coords));put(BL,G,t,'#a89d8a' if w<2 else '#8f6a52',_bt);continue
    if '矮墙' in t['名字']:
        if any(P.intersects(g) for v in W['surf']['m'].values() for g in v if g.distance(P)<1) or any(BL[i]['g'].distance(P)<.3 for i in _bt.query(P.buffer(1))): _m1['wall left out']+=1;t['拿掉']=1;continue
        k=len(PT);PT[:]=[p for p in PT if not(p[0] in LOOSE|{'round','tree','rock'} and P.distance(Point(p[1],p[2]))<.8)];_m1['cleared for the walls']+=k-len(PT)
    if t['名字']=='药草畦':
        if any(BL[i]['g'].distance(P)<.5 for i in _bt.query(P.buffer(1))) or any(p[0] not in LOOSE and P.distance(Point(p[1],p[2]))<1.2 for p in PT if abs(p[1]-10181)<40 and abs(p[2]-10410)<30 and p[0]!='well') or any(a['k'] in('jgarden','water','pkwalk') and a['g'].intersects(P) for a in AR if a['g'].distance(P)<1): _m1['bed left out']+=1;t['拿掉']=1;continue
    if t['名字']=='老井': PT[:]=[p for p in PT if not(p[0]=='well' and math.dist(p[1:3],(10181,10416))<1)]
    _m1[t['名字']]+=1;put(BL,P,t,t.get('颜色') or '#a89d8a',_bt)
_D['街上的造型']=[t for t in _D['街上的造型'] if not t.get('拿掉')];json.dump(_D,open('/tmp/h/plan_旧城区_放好.json','w'),ensure_ascii=False,indent=0);print('339',dict(_m1))
