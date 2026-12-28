# 精灵森林, approved by the user (2026-12-28 15:03: ok can): thin aerial roots, ordinary trees below the old one, the shining pool in seven levels behind roots, trodden paths with river stones
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
import numpy as np
from PIL import Image
_m8=Counter();_P8=json.load(open('/tmp/h/plan_精灵森林.json'));_RT=json.load(open('/tmp/h/elf_气根.json'))['气根'];_PL=json.load(open('/tmp/h/elf_萤光池.json'))
# ---- 150 roots: the place stays, thin; fourth number = 1 where it reaches the ground (气根林), else it ends in the air
_bt=W['bt'];assert len(_RT)==len(_bt['pill'])
for q,p in zip(_RT,_bt['pill']): assert math.dist((q['x'],q['y']),p[:2])<.2
_bt['pill']=[(p[0],p[1],q['新的半径'],1 if q['落地'] else 0) for q,p in zip(_RT,_bt['pill'])];_m8['roots on the ground']=sum(p[3] for p in _bt['pill'])
# ---- the pool
_pa=next(a for a in AR if a['k']=='glowpool' and a.get('n')=='萤光池');_pg=_pa['g'];_pc=r2(_pg.exterior.coords) if not _pg.interiors else _pg
_lv=[]
for q in _PL['层']:
    for e in q['边']:
        g=Polygon(e).buffer(0)
        if g.area>1: _lv.append((q['水面海拔'],g))
_bt['lv']=[(z,[list(h.exterior.coords) for h in getattr(g,'geoms',[g])]) for z,g in _lv]
_bt['dam']=[[(x,y) for x,y,_ in q['中线']] for q in _PL['拦水的树根']];_pa['lv']=_lv
_dm=unary_union([LineString(d).buffer(.95) for d in _bt['dam']]);_in=_pg.buffer(.3);_o=[]
for l in LN:
    if l['k']=='rootlet' and l['l'].intersects(_pg): _m8['old rootlets out']+=1;continue
    if l['k']=='rill' and l['l'].intersects(_pg):
        d=l['l'].difference(_in);G_=[u for u in getattr(d,'geoms',[d]) if u.length>4];_m8['rill cut m']+=round(l['l'].length-sum(u.length for u in G_))
        for u in G_: _o.append({**l,'l':u})
        continue
    _o.append(l)
LN[:]=_o
_n=len(AR);AR[:]=[a for a in AR if not(a['k']=='water' and a.get('n')=='蓄水塘' and a['g'].intersection(_pg).area>.9*a['g'].area)];_m8['tank in the pool out']=_n-len(AR)
_n=len(PT);PT[:]=[p for p in PT if not(p[0] in('reeds','lily','duck','firefly','glow') and _dm.distance(Point(p[1],p[2]))<(1.6 if p[0] in('reeds','lily') else 1.))];_m8['plants on the new roots out']=_n-len(PT)
# ---- paths
_N8=[r['名字'] for r in _P8['改路']]
for r in RD:
    if r.get('n') in _N8 and not r.get('gone'): r['pave']='泥路和河石';_m8['paths']+=1
# ---- ordinary trees
def _wild(b):
    V=np.asarray(Image.open('/tmp/h/site/veg.png'))[:,:,0];M=0xffffffff
    def h(i,j,k): x=(i*374761393+j*668265263+k*1274126177)&M;x=((x^(x>>13))*1274126177)&M;return (x^(x>>16))/4294967296
    return [((i+.15+.7*h(i,j,2))*6,(j+.15+.7*h(i,j,3))*6) for j in range(int(b[1]//6),int(b[3]//6)+1) for i in range(int(b[0]//6),int(b[2]//6)+1) if V[j,i] and h(i,j,1)<[.85,.10,.26,.5][V[j,i]&3]]
_wt=STRtree([Point(p) for p in _wild((2500,3400,3450,4340))]);_nr=Near(W,box(2450,3350,3500,4400));_gl=[a['g'] for a in AR if a['k']=='glade' and a.get('n')=='古树空地'][0]
_wy=STRtree([r['l'].buffer(r['w']/2) for r in RD if not r.get('gone') and r['c'] in('path','trail','ped','steps')]);_rp=STRtree([l['l'] for l in LN if l['k']=='rope'] or [Point(0,0)]);_wa=STRtree([a['g'] for a in AR if a['k'] in('glowpool','pond','lake','water','spring','deck','plaza','court','stage')]);_o=[]
for t in _P8['加东西']:
    p=Point(t['x'],t['y']);s=t['大小'];R=min(2.,s*1.2);why=None
    if len(_wt.query(p,'dwithin',distance=4.2)): why='wild tree there'
    elif _gl.distance(p)<R: why='on the glade'
    elif len(_wy.query(p,'dwithin',distance=R+.3)): why='on a path'
    elif len(_rp.query(p,'dwithin',distance=1.6)): why='under a vine bridge'
    elif len(_wa.query(p,'dwithin',distance=R)): why='in water or on a deck'
    elif math.dist((t['x'],t['y']),(_bt['x'],_bt['y']))<62: why='in the great trunk'
    elif _nr.bad(p,r=.6,house=2.2,door=2.4,mine=3,pts=.6,line=.4): why='house or thing there'
    if why: _m8['left out: '+why]+=1;continue
    _nr.new.append(p);PT.append(('round',t['x'],t['y'],(t['x']*7+t['y'])%6.28,s));_o.append(t)
_m8['trees']=len(_o);_P8['加东西']=_o
json.dump(_P8,open('/tmp/h/plan_精灵森林_放好.json','w'),ensure_ascii=False,indent=0)
print('348',dict(_m8))
