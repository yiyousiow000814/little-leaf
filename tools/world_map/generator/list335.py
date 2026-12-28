# 小叶镇 自然版, approved by the user (2026-12-28 09:55): 89 trees of ordinary size, tall plants only at the river, the park lake, the mill and the school lawn, one old vine, three toilets, paler paving in three streets
import json,math,sys
from shapely.geometry import Point,Polygon,LineString
from shapely.strtree import STRtree
from collections import Counter
sys.path.insert(0,'/tmp/h');import newplan
_n5=Counter();_D5=json.load(open('/tmp/h/plan_小叶镇_自然版.json'));S=W['surf']
_wc={'N01':((9083.2,6970.6),-.6,(9084.3,6972.3)),'N02':((8623.6,7347.4),math.pi/2,(8625.6,7347.4)),'N03':((9021,7466),math.pi/2,(9019,7466))}
for h in _D5['新房子']: (x,y),a,d=_wc[h['编号']];h['块'][0].update(x=x,y=y,angle=a);h['门']=list(d);h['种类']='public'
for h in _D5['改房子']: h.pop('块',None);h.pop('门',None)
newplan.small({**_D5,'街上的造型':[],'改路':[],'加东西':[]},W)
for h in _D5['新房子']: W['pois'].append(dict(i='hut',n='公厕',x=h['块'][0]['x'],y=h['块'][0]['y'],d='',lv=1))
for b in BL[-3:]: b['plain']=1
def _put(i,L): BL[i].setdefault('deco',[]).extend(L)
def _box(cx,cy,w,d,a): return [[round(cx+u*w/2*math.cos(a)-v*d/2*math.sin(a),2),round(cy+u*w/2*math.sin(a)+v*d/2*math.cos(a),2)] for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]
_put(1925,[['p',_box(9296.9,7096.5,2.4,18,0),'站前雨棚',5,'#b5533f'],['p',_box(9296.9,7133.8,2.4,17,0),'站前雨棚',5,'#b5533f'],['p',_box(9298.6,7115,7.4,15.4,0),'车站的尖顶门面',14,'#e2694f']])
_q=BL[2206]['parts'][0];_put(2206,[['p',_box(_q[0],_q[1],4.4,4.4,_q[4]),'小钟塔',19,'#4f7ea6']])
_q=BL[412]['parts'][0];_u=(-math.sin(_q[4]),math.cos(_q[4]));_put(412,[['p',_box(_q[0]+_u[0]*11.3,_q[1]+_u[1]*11.3,13,3,_q[4]),'三角门头',9,'#f1eadb'],['p',_box(_q[0],_q[1],5,5,_q[4]),'小圆顶',14,'#e8e2d4']])
_q=BL[413]['parts'][0];_put(413,[['p',_box(_q[0]+_u[0]*10.2,_q[1]+_u[1]*10.2,4.4,1.2,_q[4]),'图书馆的石门框',5,'#e4d9c2']])
_put(421,[['p',_box(8709,7481.6,1.6,7.4,3.34-math.pi),'木板水车',6,'#9a7449']])
# ---- trees: true crown sizes, checked once more against everything on the live map
_K={'老树':('round',4.2),'椴树':('round',4.2),'果树':('round',4.2),'小树':('round',4.2),'柳树':('round',4.2),'银杏':('ginkgo',4),'枫树':('redmaple',4)}
_C=Point(8850,7150);_rd=STRtree([g for v in S['m'].values() for g in v if g.distance(_C)<1300]);_bt=STRtree([b['g'] for b in BL]);_dv=STRtree([a['g'] for a in AR if (a['k'][:2]=='dv' or a['k'] in('parking','bay','brook','water')) and a['g'].distance(_C)<1300]);_dr=STRtree([Point(b['door'][:2]) for b in BL if b.get('door') and math.dist(b['door'][:2],(8850,7150))<1300])
_big=('round','birch','redmaple','ginkgo','orange_t','sakura','pine','bs_town','busstop','busflag','signal','walksig','tactile','dropk','lamp');_o=STRtree([Point(p[1],p[2]) for p in PT if (p[0] in _big or p[0][:3]=='zeb' or 'gate' in p[0]) and math.dist(p[1:3],(8850,7150))<1300])
_in=lambda T,q,d:len(T.query(q,'dwithin',distance=d))>0
def _bad(q,r): return _in(_rd,q,.3) or _in(_bt,q,min(2,r*.5)) or _in(_dv,q,.3) or _in(_dr,q,1.7) or _in(_o,q,1.2)
_tk=[]
for t in _D5['加东西']:
    q=Point(t['x'],t['y']);r=t['冠半径'];z=q if not _bad(q,r) else None
    for d in range(1,29):
        if z: break
        for e in range(16):
            c=Point(q.x+math.cos(e*.393)*d*.25,q.y+math.sin(e*.393)*d*.25)
            if not _bad(c,r): z=c;_n5['tree moved']+=1;print('  tree moved',t['树种'],t['街'],(round(q.x),round(q.y)),round(q.distance(c),1));break
    if not z: _n5['TREE LEFT OUT']+=1;print('  tree left out',t['树种'],t['街'],(t['x'],t['y']));continue
    k,m=_K[t['树种']];PT.append((k,z.x,z.y,0,round(r/m,3)));_tk.append(z);t['x'],t['y']=round(z.x,2),round(z.y,2);_n5['tree '+t['树种']]+=1
# five trunks a last bit further from kerbs, tactile strips and the mouth of a lane
_F5=[((8319.59, 7094.29), (8319.75, 7094.45)), ((9090.62, 7107.18), (9090.88, 7108.2)), ((8901.41, 7338.5), (8901.25, 7338.34)), ((8710.1, 7070.05), (8708.52, 7064.06)), ((8704.51, 6500.3), (8704.6, 6500.55))]
for _a,_b in _F5:
    i=min(range(len(PT)-len(_tk),len(PT)),key=lambda i:math.dist(PT[i][1:3],_a));assert math.dist(PT[i][1:3],_a)<.1;PT[i]=(PT[i][0],*_b,*PT[i][3:]);_tk[i-len(PT)+len(_tk)]=Point(_b)
    for t in _D5['加东西']:
        if math.dist((t['x'],t['y']),_a)<.1: t['x'],t['y']=_b
# small things under a new trunk step aside
_tt=STRtree(_tk)
for i,p in enumerate(PT[:len(PT)-len(_tk)]):
    q=Point(p[1],p[2])
    if _in(_tt,q,.75) and p[0]!='treepit': 
        c=_tk[int(_tt.nearest(q))];a=math.atan2(q.y-c.y,q.x-c.x);PT[i]=(p[0],c.x+math.cos(a)*1.25,c.y+math.sin(a)*1.25,*p[3:]);_n5['stepped aside '+p[0]]+=1
# ---- the tall plants: one point each, at the middle of its outline, sized by the outline
_N={'水草':'tallreed','蕨叶':'bigfern','三叶草':'bigclover'};_wk=STRtree([a['g'] for a in AR if a['k'] in('pkwalk','walk','deck','gravelc','court','plaza') and a['g'].distance(_C)<1300])
for t in _D5['街上的造型']:
    P=Polygon(t['边']).buffer(0);c=P.centroid
    if t['名字']=='老藤':
        _put(int(t['房子']),[['p',[[round(v,2) for v in q] for q in t['边']],'老藤',t['顶'],t['颜色']],['p',_box(*t['撑柱'],.3,.3,0),'撑老藤的木柱',3.4,'#7a5638']]);_n5['vine']+=1;continue
    f=Point(t['柱脚']);x0,y0,x1,y1=P.bounds;s=max(x1-x0,y1-y0)/2
    if _in(_rd,f,.2) or _in(_bt,f,.4) or _in(_wk,f,.05): _n5['PLANT ON A WAY OR HOUSE '+t['名字']]+=1;continue
    PT.append((_N[t['名字']],c.x,c.y,t['朝向'],round(s,2)));_n5[t['名字']]+=1
_mk=lambda c,k:'#%02x%02x%02x'%tuple(max(0,min(255,round(int(c[i:i+2],16)*k))) for i in(1,3,5))
_PV5={r['名字']:['错缝石板' if r['名字']!='灯火巷' else '人字砖',.6,.3,[r['颜色'],_mk(r['颜色'],.95),_mk(r['颜色'],1.05),_mk(r['颜色'],.98)],_mk(r['颜色'],.8)] for r in _D5['改路']}
newplan.dress({'地方':'小叶镇','改路':_D5['改路']},W,_PV5,{},trim=True)
json.dump(_D5,open('/tmp/h/plan_小叶镇_自然版_放好.json','w'),ensure_ascii=False,indent=0)
print('335',dict(_n5))
