# broken, worn and abandoned things (user, 2026-12-28 11:49: 世界并不是完美的), only those one can see from above; the whole list is docs/design/world/codex/共用/坏掉的东西.json
import sys,random;sys.path.insert(0,'/tmp/h');from four339 import *
_m6=Counter();_L=json.load(open('/tmp/h/wear344.json'));_by={(t['地方'],t['东西']):t for t in _L}
for p,n,k in(('小叶镇','半沉在岸边的小木船','boat_sunk'),('湖尾村','沉在浅水里的木船','boat_sunk'),('桥头村','漏水的小船','boat_flower'),('西湾村','没有做完的船','boat_rib')):
    t=_by[p,n];j=[i for i,q in enumerate(PT) if q[0] in('boat','rowboat') and math.dist(q[1:3],(t['x'],t['y']))<.3]
    for i in j[:1]: PT[i]=(k,*PT[i][1:]);_m6[k]+=1
for p,n,k,r in(('旧城区','翻过来的渔船','boat_flip',2.2),('海边小镇','等着修的渔船','boat_dry',2.4),('热带岛屿','一半埋在沙里的木船','boat_sand',2.4),('石滩','船底有洞的小船','boat_flip',2.2)):
    t=_by[p,n];x,y=t['x'],t['y'];q=Near(W,box(x-90,y-90,x+90,y+90)).place(Point(x,y),far=16,r=r,house=2.6,door=4,pts=.8)
    if not q: print('no room',p,n);continue
    x,y=round(x+q[0],2),round(y+q[1],2);t['x'],t['y']=x,y;t.pop('位置',None);t['地图上的种类']=k;PT.append((k,x,y,round((x*7+y)%6.28,2),1));_m6[k]+=1
G5=['#6f9a4e','#83ab58','#5f8a48']
for t in _L:
    if '房子id' not in t or t['状态']=='修过的': continue
    i=t['房子id'];b=BL[i]
    if math.dist(b['g'].centroid.coords[0],(t['x'],t['y']))>12: print('other house',i,t['东西']);continue
    R=random.Random(i);x,y,w,d,a=b['parts'][0][:5];A=lambda u,v:(x+u*w/2*math.cos(a)-v*d/2*math.sin(a),y+u*w/2*math.sin(a)+v*d/2*math.cos(a));D=b.setdefault('deco',[]);big=w*d>120
    if t['状态']=='废弃了':
        cu,cv,ru,rv=R.choice((-.42,.42)),R.choice((-.4,.4)),(.2 if big else .36),(.2 if big else .4);D.append(['p',r2([A(cu+math.cos(e*.785)*ru*R.uniform(.7,1.15),cv+math.sin(e*.785)*rv*R.uniform(.7,1.15)) for e in range(8)]),'塌掉的屋顶',.1,'#3d3540'])
        if t['地方'] not in('沙漠绿洲','雪山村庄'):
            for e in range(3 if big else 2):
                u,v,s=R.uniform(-.7,.7),R.uniform(-.7,.7),R.uniform(.35,.7)*(1.8 if big else 1);c=A(u,v);D.append(['p',r2([(c[0]+math.cos(f*1.047)*s*R.uniform(.7,1.2),c[1]+math.sin(f*1.047)*s*R.uniform(.7,1.2)) for f in range(6)]),'屋顶上的草',.1,G5[(i+e)%3]])
        if t['地方']=='沙漠绿洲': D.append(['p',r2([A(u,v) for u,v in((-1.02,-.2),(-1.02,1.02),(.7,1.02),(.2,.7),(-.35,.62),(-.6,.2))]),'堆上来的沙',.1,'#ead0a0'])
        _m6['roofs fallen in']+=1
    else: D.append(['p',r2([A(u,v) for u,v in((-.9,-.12),(.9,-.02),(.9,.06),(-.9,-.04))]),'压着屋顶的木板',.1,'#c9a87c']);_m6['sheds held']+=1
json.dump(_L,open('/tmp/h/wear344_放好.json','w'),ensure_ascii=False,indent=0);print('344',dict(_m6))
