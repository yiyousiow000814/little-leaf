# 红岩村, houses built the way kilns are, approved by the user (2026-12-28 10:34): red earth streets, brick vaults, two long kilns, walls of old saggars, racks for wet bowls
import sys;sys.path.insert(0,'/tmp/h');from three336 import *
_n8=Counter();_D8=json.load(open('/tmp/h/plan_红岩村.json'));_B8=box(14900,6650,15360,7120);S=W['surf']
_RED=['细沙',0,0,['#cf9b76','#c58e68','#d8a985'],'#b07a56']
for nm,p in(('金线巷',(15040,6925)),('晒碗巷',(15065,6995)),('画盘巷',(15059,7038))):
    q=min((q for q in RD if q['c']=='lane' and not q.get('gone')),key=lambda q:q['l'].distance(Point(p)));assert q['l'].distance(Point(p))<14,(nm,q['l'].distance(Point(p)))
    if q.get('n'): print('  lane has a name already',nm,q['n'])
    else: q['n']=nm;_n8['lane named']+=1
for nm in('金线巷','晒碗巷','画盘巷','崖边巷'):
    L=[q for q in RD if q.get('n')==nm and not q.get('gone') and q['l'].distance(Point(15130,6900))<300]
    if L: a,g=own(W,nm,L,_RED);_n8['red earth m2']+=a
    for q in L: q['pave']='红土'
_h=min((q for q in RD if q.get('n')=='东望公路' and not q.get('gone')),key=lambda q:q['l'].distance(Point(15130,6930)));_a,_b=sorted((_h['l'].project(Point(15026,6864)),_h['l'].project(Point(15246,6992))))
from shapely.ops import substring as _ss
_m=_ss(_h['l'],_a,_b);a,_g=own(W,'红岩村主街',[_h],_RED,cut=_m.buffer(12,cap_style=2));_n8['main street m2']=a
_o=[]                                                  # no painted line down the middle of red earth
for m in S['mk']:
    if m[0] in('m','h','e') and m[1].intersects(_g):
        for u in getattr(m[1].difference(_g),'geoms',[m[1].difference(_g)]):
            if u.geom_type=='LineString' and u.length>2: _o.append((m[0],u,*m[2:]))
        _n8['lines wiped']+=1
    else: _o.append(m)
S['mk'][:]=_o
# ---- two long kilns, each one body in five parts
for ids,nm in(((2133,2134,2135,2136,2137),'西边的长窑'),((16565,16566,16567,16568,16569),'东边的长窑')):
    t=next(t for t in _D8['街上的造型'] if t['名字']==nm);E=ring(t['边']);(x0,y0),(x1,y1),(x2,y2),(x3,y3)=E;w=math.dist(E[0],E[1]);d=math.dist(E[1],E[2]);an=math.atan2(y1-y0,x1-x0);cx,cy=(x0+x2)/2,(y0+y2)/2
    for j,i in enumerate(ids):
        u=(j-2)*w/5;x,y=cx+math.cos(an)*u,cy+math.sin(an)*u;BL[i]['parts']=[(x,y,w/5,d,an,'flat','#a0533a')];BL[i]['g']=affinity.rotate(box(x-w/10,y-d/2,x+w/10,y+d/2),an,origin=(x,y),use_radians=True);BL[i]['plain']=1;BL[i].pop('door',None) if BL[i].get('door') and False else None
    BL[ids[-1]].setdefault('deco',[]).append(['p',E,'长窑',2.4,'#a0533a']);_n8['long kiln']+=1;W_=Polygon(E).buffer(.8);k=len(PT);PT[:]=[p for p in PT if not W_.contains(Point(p[1],p[2]))];_n8['cleared for the kilns']+=k-len(PT)
PT[:]=[p for p in PT if not(p[0]=='chimney' and math.dist(p[1:3],(15051.8,6775.4))<1)]      # the long kiln has its own chimney at the upper end
# ---- brick vaults: one, two or three side by side, about four metres each
_kl={2133,2134,2135,2136,2137,16565,16566,16567,16568,16569,2138,2253,16723,17350};_vg=[]
for i in IDS['红岩村']:
    b=BL[i]
    if i in _kl or b['k'] in('kiln','bridge'): continue
    o=[]
    for q in b['parts']:
        if q[5]!='flat' or min(q[2],q[3])<2.2: o.append(q);continue
        c=tone(i,_D8['配色']['屋顶']);o.append((*q[:6],c,*q[7:]));x,y,w,d,a=q[:5];g=affinity.rotate(box(x-w/2,y-d/2,x+w/2,y+d/2),a,origin=(x,y),use_radians=True);E=r2(g.exterior.coords[:4])
        L=[math.dist(E[0],E[1]),math.dist(E[1],E[2])];E=E if L[0]<=L[1] else E[1:]+E[:1];n=max(1,min(4,round(min(L)/4)));b.setdefault('deco',[]).append(['p',E,'砖拱屋顶%d'%n,3.6,c]);_vg.append(g);_n8['vaults']+=n
    b['parts']=o;b['plain']=1
_vt=STRtree(_vg);k=len(PT);PT[:]=[p for p in PT if p[0] not in('roofsun','roofgear','watertank') or not len(_vt.query(Point(p[1],p[2]),'within'))];_n8['taken off the vaults']=k-len(PT)
_c=BL[2013]['parts'][1];BL[2013]['deco'].append(['p',r2([(_c[0]-.6,_c[1]-1.6),(_c[0]+.6,_c[1]-1.6),(_c[0]+.6,_c[1]-.4),(_c[0]-.6,_c[1]-.4)]),'陶窑的砖烟囱',7,'#9a4f38'])
for l in LN:
    if l['k']=='mudwall' and l['l'].intersects(_B8): l['n']='匣钵墙';_n8['saggar wall']+=1
_N=Near(W,_B8);_bt=STRtree([b['g'] for b in BL])
for t in _D8['加东西']:
    q=_N.place(Point(t['x'],t['y']),far=4,r=.2,house=1.6,mine=3)
    if not q: _n8['tree left out']+=1;t['拿掉']=1;continue
    if math.hypot(*q)>0: _n8['tree moved']+=1
    t['x'],t['y']=round(t['x']+q[0],2),round(t['y']+q[1],2);PT.append(('acacia',t['x'],t['y'],0,round(t['大小']*.62,2)));_n8['tree']+=1
_D8['加东西']=[t for t in _D8['加东西'] if not t.get('拿掉')]
for t in _D8['街上的造型']:
    if '木架' not in t['名字']: continue
    P=Polygon(ring(t['边']));q=_N.place(P,far=3,house=.6,door=1.0,line=.05,pts=.6,mine=.4)
    if not q: _n8['rack left out']+=1;t['拿掉']=1;continue
    if math.hypot(*q)>0: _n8['rack moved']+=1
    P=affinity.translate(P,*q);t['边']=ring(list(P.exterior.coords));BL[int(_bt.nearest(P.centroid))].setdefault('deco',[]).append(['p',t['边'],'晾碗的木架',1.6,'#8b6748']);_n8['rack']+=1
_D8['街上的造型']=[t for t in _D8['街上的造型'] if not t.get('拿掉')]
json.dump(_D8,open('/tmp/h/plan_红岩村_放好.json','w'),ensure_ascii=False,indent=0);print('338',dict(_n8))
