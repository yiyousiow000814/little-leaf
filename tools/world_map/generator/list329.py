# 海边小镇 as the user approved it (2026-12-28 02:19): own paving for 7 streets, the octopus, the bow gate, the cloth fish, the wreck; 一个洞补网铺 and the fish shop change places
import json,math,shapely
from shapely.geometry import Point,Polygon,LineString
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely import affinity as _a9
from collections import Counter
_n9=Counter();_D9=json.load(open('/tmp/h/plan_海边小镇.json'));S=W['surf']
# ---- two shops change places, the market and the lighthouse get their new look
_n,_f=BL[3146],BL[3205];assert _n['n']=='一个洞补网铺';_nd,_fd=_n['door'],_f['door'];_n['n'],_f['n']=None,'一个洞补网铺';_n['use'],_f['use']=_f['use'],_n['use']
for q in W['pois']:
    if q['n']=='一个洞补网铺': c=_f['parts'][0];q['x'],q['y']=c[0],c[1];_n9['name moved']+=1
for i,p in enumerate(PT):
    if p[0]=='sr_net' and math.dist(p[1:3],_nd[:2])<1: PT[i]=('sr_net',_fd[0],_fd[1],_f['dr'][0]+math.pi/2 if abs(math.sin(p[3]-_n['dr'][0]))>.7 else _f['dr'][0],*p[4:]);_n9['shop front moved']+=1
    if p[0]=='awl_0' and math.dist(p[1:3],_fd[:2])<1: PT[i]=('awl_0',_nd[0],_nd[1],_n['dr'][0]+(p[3]-_f['dr'][0]),*p[4:]);_n9['shop front moved']+=1
_c=BL[59]['parts'][0];_r=_a9.rotate(shapely.geometry.box(_c[0]-_c[2]/2,_c[1]-_c[3]/2,_c[0]+_c[2]/2,_c[1]+_c[3]/2),_c[4],origin=(_c[0],_c[1]),use_radians=True)
BL[59]['deco']=[['p',[[round(u,2),round(v,2)] for u,v in _r.exterior.coords[:4]],'鱼市场的船帆屋顶',7.5,'#f2e8d2']]
_c=BL[63]['parts'][0];BL[63]['deco']=[['p',[[_c[0]-4,_c[1]-4],[_c[0]+4,_c[1]-4],[_c[0]+4,_c[1]+4],[_c[0]-4,_c[1]+4]],'红白灯塔',21,'#d6473a']]
# ---- the paving of single streets lies on the same roads
_PV9={'贝壳街':['小方石',.4,.3,['#f3ead6','#ece2cb','#f8f1e0','#f0e6d0','#f5eedd','#cfe0e2'],'#d3c7ab'],'渔网巷':['卵石',.34,.3,['#cbc6b8','#bdb8aa','#d8d2c4'],'#9b9586'],'帆布巷':['卵石',.34,.3,['#d6cbb4','#c8bca3','#e2d8c3'],'#a59a82'],'鱼市坡':['卵石',.4,.34,['#c4c6c0','#b4b8b3','#d3d4cd'],'#92958e'],'盐罐巷':['错缝石板',.8,.4,['#f7f5ef','#efede5','#fcfbf7'],'#d2cdc0'],'潮汐巷':['错缝石板',.9,.45,['#dfe2dd','#d2d6d1','#e9ebe6'],'#b3b7b0'],'船木巷':['木板',2.1,.24,['#b8946a','#a9855c','#c6a47c'],'#7f6242']}
S['own']=S.get('own',[]);_dn=Polygon()
for r in _D9['改路']:
    L=[q for q in RD if q.get('n')==r['名字'] and not q.get('gone')];assert L,r
    for q in L: q['pave']=r['路面'];_n9['street with its own paving']+=1
    if r['名字'] not in _PV9: continue
    ks=(1,) if L[0]['c'] in('lane','alley') else (2,);z=unary_union([q['l'].buffer(q['w']/2+6,cap_style=2) for q in L]);core=unary_union([q['l'].buffer(q['w']/2+.35) for q in L])      # the lane's own class of ground ends where the street's begins, so both meet at the band of stone
    oth=unary_union([q['l'].buffer(q['w']/2+.3) for q in RD if not q.get('gone') and q.get('n')!=r['名字'] and q['c'] in('lane','alley','street','main','rural') and q['l'].distance(z)<1 and not(ks==(2,) and q['c'] in('lane','alley'))]+[Polygon()])
    g=unary_union([h.buffer(.02) for k in ks for h in S['m'][k] if h.intersects(z)]).intersection(z.difference(oth).union(core)).difference(_dn)
    P=[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>1.5];_dn=_dn.union(unary_union(P).buffer(.01));S['own'].append((r['名字'],_PV9[r['名字']],P));_n9['own paving m2']+=round(sum(u.area for u in P))
# ---- the big things: the octopus stands a little further in, so no foot is on 贝壳街
_T=_D9['街上的造型'];_road=unary_union([g for v in S['m'].values() for g in v if g.distance(Point(6304,11172))<60]);_ho=unary_union([b['g'] for b in BL if b['g'].distance(Point(6304,11172))<40]);_nt=[Point(p[1],p[2]) for p in PT if (p[0]=='tactile' or p[0][:3]=='zeb') and math.dist(p[1:3],(6304,11172))<40]
_oc=[t for t in _T if '章鱼' in t['名字']];_l=min((q for q in RD if q.get('n')=='渔网巷' and not q.get('gone')),key=lambda q:q['l'].distance(Point(6300,11185)))['l'];_s=_l.project(Point(6303,11172));_u=[(_l.interpolate(_s+e).x-_l.interpolate(_s).x,_l.interpolate(_s+e).y-_l.interpolate(_s).y) for e in(1,-1)];_u=max(_u,key=lambda v:v[1]);_ft=[Polygon(t['边']) for t in _oc if t['种类']=='站']
for _k in range(0,100):
    dx,dy=_u[0]*_k*.25,_u[1]*_k*.25;G=[_a9.translate(f,dx,dy) for f in _ft];U=unary_union(G);A=unary_union([_a9.translate(Polygon(t['边']),dx,dy) for t in _oc])
    if U.intersection(_road).area<.03 and U.intersection(_ho).area<.03 and all(U.distance(p)>.5 for p in _nt): break
else: raise SystemExit('no place for the octopus')
print('octopus further in by',_k*.25,'m: dx',round(dx,2),'dy',round(dy,2))
for t in _oc: t['边']=[[round(x+dx,2),round(y+dy,2)] for x,y in t['边']];t['位置']=[round(t['位置'][0]+dx,2),round(t['位置'][1]+dy,2)]
_CO={'章鱼':'#d9694a','船身':'#8a5a3a','帆':'#f3e9d6','柱':'#7a5638','大鱼':'#5f93ab','滑梯':'#e9b44c','绳网':'#b99a6a','破帆':'#efe4cc'};_FC=['#4f8fb0','#e08a5a','#7fae9a','#e9b44c'];_bt=STRtree([b['g'] for b in BL]);_st=[];_i=0
for t in _T:
    if t['种类']=='过街':
        L=[e['点'] for e in t['两头']];b=BL[int(_bt.nearest(LineString(L)))];b.setdefault('deco',[]).append(['l',L,t['名字'],t['最低']])
        for e in L: b['deco'].append(['o',[list(e)],'杆',t['高']]);_st.append(Point(e).buffer(.3))
    else:
        g=Polygon(t['边']);b=BL[int(_bt.nearest(g.centroid))];c=next(v for k,v in reversed(list(_CO.items())) if k in t['名字'])
        if '大鱼' in t['名字']: c=_FC[_i%4];_i+=1
        b.setdefault('deco',[]).append(['p',t['边'],t['名字'],t['顶'],c])
        if t['种类']=='站': _st.append(g.buffer(.4))
    _n9['street pieces']+=1
_stu=STRtree(_st)
for i,p in enumerate(PT):                                  # small things step aside
    h=_stu.query(Point(p[1],p[2]),'dwithin',distance=4.6) if p[0]=='sandpit' else _stu.query(Point(p[1],p[2]),'within')
    if not len(h) or p[0] in('dropk','tactile'): continue
    a=_st[int(h[0])];c=a.centroid;f=math.atan2(p[2]-c.y,p[1]-c.x);w=4.6 if p[0]=='sandpit' else 0;f=-.9 if w else f;d=next((d*.4 for d in range(1,40) if not any(x.distance(Point(p[1]+math.cos(f)*d*.4,p[2]+math.sin(f)*d*.4))<=w for x in _st)),2);PT[i]=(p[0],p[1]+math.cos(f)*(d+.8),p[2]+math.sin(f)*(d+.8),*p[3:]);_n9['stepped aside '+p[0]]+=1
json.dump(_D9,open('/tmp/h/plan_海边小镇_放好.json','w'),ensure_ascii=False,indent=0);print('329',dict(_n9))
