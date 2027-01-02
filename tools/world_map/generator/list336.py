# 海边小镇, the old fishing harbour, approved by the user (2026-12-28 10:34): the octopus, bow gate, cloth fish and wreck of the first design go; earth-coloured tiles, boats on the sand, nets hung to dry
import sys;sys.path.insert(0,'/tmp/h');from three336 import *
_n6=Counter();_D6=json.load(open('/tmp/h/plan_海边小镇_老渔港.json'));_B6=box(5400,10400,7600,12100)
_old={t['名字'] for t in json.load(open('/tmp/h/plan_海边小镇.json'))['街上的造型']}|{'杆','鱼市场的船帆屋顶','红白灯塔'}
for b in BL:
    if b.get('deco') and b['g'].intersects(_B6):
        k=len(b['deco']);b['deco']=[d for d in b['deco'] if d[2] not in _old];_n6['old figure taken away']+=k-len(b['deco'])
        if not b['deco']: b.pop('deco')
for i in IDS['海边小镇']:
    b=BL[i];o=[]
    for q in b['parts']:
        o.append((*q[:6],mixc(tone(i,_D6['配色']['屋顶']),'#d9b48c',.3),*q[7:]) if q[5] in('gable','hip') and (not b.get('n') or i in(3135,3136,3203,3205,5252,5356,5395,8849,61,60)) else q);_n6['tiles']+=1
    b['parts']=o
_c=BL[59]['parts'][0];_r=affinity.rotate(box(_c[0]-_c[2]/2,_c[1]-_c[3]/2,_c[0]+_c[2]/2,_c[1]+_c[3]/2),_c[4],origin=(_c[0],_c[1]),use_radians=True)
BL[59]['parts']=[(*_c[:5],'hip','#b5714a',*_c[7:])];BL[59]['plain']=1;BL[59]['deco']=[['p',r2(affinity.scale(_r,1.03,1.05).exterior.coords[:4]),'鱼市场的瓦顶',7.5,'#b5714a']]
_c=BL[63]['parts'][0];BL[63]['parts']=[(*_c[:6],'#f4efe2',*_c[7:])];BL[63]['deco']=[['p',r2([(_c[0]-4,_c[1]-4),(_c[0]+4,_c[1]-4),(_c[0]+4,_c[1]+4),(_c[0]-4,_c[1]+4)]),'小潮灯塔的绿顶',21,'#4f8a72']]
_N=Near(W,_B6);_bt=STRtree([b['g'] for b in BL]);_i=0
for t in _D6['街上的造型']:
    P=Polygon(ring(t['边']));f='小船' in t['名字'];q=_N.place(P,far=14 if '晒网' in t['名字'] else 5,step=.5 if '晒网' in t['名字'] else .25,house=.9 if not f else 2,door=1.0,line=.1,pts=3.4 if '晒网' in t['名字'] else .7,mine=.4 if '晒网' not in t['名字'] else 1.2)
    if not q: _n6['left out '+t['名字']]+=1;print('  left out',t['街'],t['名字'],[round(v) for v in P.centroid.coords[0]]);continue
    if math.hypot(*q)>0: _n6['moved']+=1
    P=affinity.translate(P,*q);b=BL[int(_bt.nearest(P.centroid))];c=['#4f8fb0','#5d9a78','#b5563c','#d9a83c'][_i%4];_i+=f;t['边']=ring(list(P.exterior.coords))
    b.setdefault('deco',[]).append(['p',t['边'],t['名字'],t['顶'],c if f else '#8a9a94']);_n6[t['名字']]+=1
json.dump(_D6,open('/tmp/h/plan_海边小镇_老渔港_放好.json','w'),ensure_ascii=False,indent=0);print('336',dict(_n6))
