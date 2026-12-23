"""Speed signs. Numbers come from speeds.json (the shown speed). Drivers keep left, so a sign stands on the left of the direction it speaks to, 1.2 m off the edge.
Runs on world.pkl after slices.py. One pair where the class of road changes, repeated on long roads; 25 before every school."""
import pickle,sys,math,json,collections
from shapely.geometry import *
from shapely.strtree import STRtree
F=sys.argv[1] if len(sys.argv)>1 else '/tmp/h/world.pkl';W=pickle.load(open(F,'rb'));V=json.load(open('/tmp/h/speeds.json'))['车速'];v=[V[k]['显示'] for k in V]
NUM=dict(m=v[0],x=v[1],hw=v[2],main=v[3],street=v[3],lane=v[4],rural=v[2],school=v[4])
W['pts']=[p for p in W['pts'] if not(isinstance(p[0],str) and p[0].startswith('sp_'))]
R=[r for r in W['roads'] if r['c'] in('hw','main','street','lane','rural')];T=STRtree([r['l'] for r in R]);B=STRtree([b['g'] for b in W['blds']]);WA=STRtree([a['g'] for a in W['areas'] if a['k'] in('water','paddyw')]);S=[];C=collections.Counter();skip=collections.Counter()
def put(l,s,w,sg,n,who,own=None):
    # sg +1: speaks to traffic in the direction of the line
    a,b=l.interpolate(max(0,s-2)),l.interpolate(min(l.length,s+2));d=math.hypot(b.x-a.x,b.y-a.y) or 1;t=((b.x-a.x)/d*sg,(b.y-a.y)/d*sg);p=l.interpolate(s)
    q=Point(p.x+t[1]*(w/2+1.2),p.y-t[0]*(w/2+1.2))       # y grows downwards: left of (tx,ty) is (ty,-tx)
    if any(math.dist((q.x,q.y),z)<14 for z in S): skip['another sign near']+=1;return
    if any(math.dist((q.x,q.y),(z['x'],z['y']))<z['半径']+7 for z in W['rbt']): skip['in a roundabout']+=1;return
    if len(B.query(q,predicate='dwithin',distance=.5)): skip['house']+=1;return
    if len(WA.query(q,predicate='intersects')): skip['water']+=1;return
    if any(R[i] is not own and R[i]['l'].distance(q)<R[i]['w']/2+.6 for i in T.query(q.buffer(20))): skip['on another road']+=1;return
    S.append((q.x,q.y));W['pts'].append((f'sp_{n}',q.x,q.y,0,1));C[f'{who} {n}']+=1
H=W['hwy'];hl=H['l'];parts=getattr(hl,'geoms',[hl]);SLOW=next((e['s'] for e in H['ex'] if e['名'].startswith('枫林')),1e9)+300;lim=lambda s:NUM['x'] if s>SLOW else NUM['m'] # behind 枫林城 it is the expressway of 眠风
for l in parts:
    for r in H['ramps']:                                  # after a ramp has joined
        if r.get('inn'):
            s=l.project(Point(r['l'].coords[-1]));
            if l.distance(Point(r['l'].coords[-1]))<30:
                for sg in(1,-1):
                    e=Point(r['l'].coords[-1]);u=l.interpolate(s);k=l.interpolate(min(l.length,s+3));side=(k.x-u.x)*(e.y-u.y)-(k.y-u.y)*(e.x-u.x)
                    if (side<0)==(sg>0) and 0<s+sg*90<l.length: put(l,s+sg*90,22,sg,lim(s+sg*90),'高速')
    s=600
    while s<l.length-300:
        for sg in(1,-1): put(l,s,22,sg,lim(s),'高速或快速路')
        s+=1800
rank=dict(hw=3,rural=2.5,main=2,street=2,lane=1)
for r in R:
    l,c=r['l'],r['c'];L=l.length
    if L<60 or c=='lane' and L<90: continue
    for s0,sg in((0,1),(L,-1)):                          # at each end: does it leave a road of another class?
        e=l.interpolate(s0);o=[R[i] for i in T.query(e.buffer(14)) if R[i] is not r and R[i]['l'].distance(e)<R[i]['w']/2+3]
        if any(NUM[q['c']]>NUM[c] for q in o): put(l,s0+sg*26,r['w']+(3 if r.get('sw') else 0),sg,NUM[c],'进镇或进巷',r)
        elif c in('hw','rural') and any(NUM[q['c']]<NUM[c] for q in o): put(l,s0+sg*26,r['w'],sg,NUM[c],'出镇',r)
    if c in('hw','rural'):
        s=450
        while s<L-200:
            for sg in(1,-1): put(l,s,r['w'],sg,NUM[c],'旧路',r)
            s+=900
for p in W['pois']:
    if p['i']!='school': continue
    q=Point(p['x'],p['y']);c=sorted((R[i]['l'].distance(q),i) for i in T.query(q.buffer(90)))
    if not c: continue
    r=R[c[0][1]];s=r['l'].project(q)
    for sg in(1,-1):
        z=s-sg*45
        if 4<z<r['l'].length-4: put(r['l'],z,r['w']+(3 if r.get('sw') else 0),sg,NUM['school'],'学校前',r)
pickle.dump(W,open(F,'wb'));json.dump(dict(说明='限速牌：位置和牌上的数字（画面上显示的速度）',牌=[dict(x=round(p[1],1),y=round(p[2],1),限速=int(p[0][3:])) for p in W['pts'] if str(p[0]).startswith('sp_')]),open('/tmp/h/limits.json','w'),ensure_ascii=False)
print('speed signs',dict(C),'left out',dict(skip))
