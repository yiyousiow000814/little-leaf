# the motorway's end comes down to the lane; the build writes it level, so put it right first
import json as _j
_p='/tmp/h/gamedata/高速.json';_z=_j.load(open(_p));_z['每100米的路面高度'][399:403]=[32.0, 33.9, 36.9, 39.9];_z['分段'][-2:]=[q for q in _z['分段'][-2:] if q['从']<39870]+[{'从':39870,'到':40279,'样子':'地面'}];_z['终点高度']=42.3;_j.dump(_z,open(_p,'w'),ensure_ascii=False)
exec(open('/tmp/cw/bridges.py').read())
from collections import Counter,defaultdict
where=lambda x,y:next((k for k,b in FR.items() if b.contains(Point(x,y))),None)
STONE={'雪山线','旧城线','北岸线','半岛线','海边线','眠风环线','旧城货港支线'}
out=[];tun=[];note=[]
def spans(l,P,main,kind,me=None):
    r=[]
    for a,b in zip(P,P[1:]):
        s=float(b-a);U=under(l,a,b,me=me);zs=min(l.at(a)[2],l.at(b)[2]);D=min([l.at((u[0]+u[1])/2)[2]-u[2] for u in U],default=99);need={0:5.0,1:5.7};room=min([l.at((u[0]+u[1])/2)[2]-u[2]-(need[u[4]] if u[3] not in('步道','小径','窄巷','台阶') else 3.) for u in U],default=99)
        g=min(l.at(a+s*t)[2]-hz(*l.at(a+s*t)[:2]) for t in(.25,.5,.75))
        if kind=='sea': f,dp=('箱梁',2.6) if s<=40 else ('系杆拱',1.5)
        elif main=='石拱' and s<=24 and room>=1.5+s*.16 and g>1.6+s*.3: f,dp='石拱',1.5
        elif s<=30 and room>=1.+s/15 and g>1.2+s/15: f,dp='梁',round(1.+s/15,1)
        elif s<=36: f,dp='下承钢板梁',.9
        else: f,dp='下承钢桁架',1.2
        c={'长':round(s,1),'样子':f,'轨面到底面':dp}
        if U: c['下面']=[u[3] for u in U];c['净高']=round(D-dp,1)
        r.append(c)
    return r
def foot(l,P,sea=False):
    o=[]
    for t in P[1:-1]:
        x,y,z,a=l.at(t);h=hz(x,y);w=wz(x,y);o.append([round(x,2),round(y,2),round(math.degrees(a),1),round(z,2),round(h,2)]+([round(w,2)] if w is not None and w>h else []))
    return o
# ---- railways
runs=[]
for q,l in RR:
    if q['图层']!=1: continue
    if runs and runs[-1][0]['线']==q['线'] and runs[-1][0]['止']==q['起'] and math.dist(runs[-1][1][-1][:2],q['线形'][0][:2])<2: runs[-1][1]+=q['线形'];runs[-1][0]={**runs[-1][0],'止':q['止']};runs[-1][2].append(q)
    else: runs.append([dict(q),list(q['线形']),[q]])
c=0;keep=[];seen=[]                                         # lines that share a track share the bridge: the longest run keeps it, the others only what is left
for r in sorted(runs,key=lambda r:-(r[0]['止']-r[0]['起'])):
    l=L3(cat(r[1]));ts=np.arange(0,l.n+.1,2.);on=[]
    for t in ts:
        x,y,z,a=l.at(t);on.append(any(m.l.distance(Point(x,y))<.9 and abs((m.at(m.l.project(Point(x,y)))[3]-a+math.pi/2)%math.pi-math.pi/2)<.12 for m in seen if m.l.distance(Point(x,y))<.9))
    i=0
    while i<len(ts):
        j=i
        while j+1<len(ts) and on[j+1]==on[i]: j+=1
        u,v=ts[i],(l.n if j==len(ts)-1 else ts[j]);
        if not on[i] and v-u>4: ss=[u]+[float(w) for w in l.s if u<w<v]+[v];keep.append([{**r[0],'起':round(r[0]['起']+u),'止':round(r[0]['起']+v)},[list(l.at(w)[:3]) for w in ss],r[2]])
        i=j+1
    seen.append(l)
runs=sorted(keep,key=lambda r:(r[0]['线'],r[0]['起']))
for q,P,qs in runs:
    l=L3(cat(P));c+=1;sea=max((z['止']-z['起'] for z in qs if z['类型']=='跨海桥'),default=0)>0
    H=[l.at(t)[2]-hz(*l.at(t)[:2]) for t in np.arange(2,l.n,4)];h=max(H,default=0)
    # sea bridges: from shore to shore 34 m, land parts 17 m
    X=[]
    if sea:
        wet=[wz(*l.at(t)[:2]) is not None or hz(*l.at(t)[:2])<0 for t in np.arange(0,l.n+1,2)]
        L0=34;p=piers(l,34,(0,),3.9,20,102)
        nav=[(l.l.project(Point(v['x'],v['y'])),v) for v in LV['船从桥下过'] if l.l.distance(Point(v['x'],v['y']))<12]
        for s,v in nav:            # one wide span with an arch over the channel
            W=68 if v['船高']>20 else 51
            a=s-W/2;b=s+W/2
            if any(abs(x[0]-a)<30 for x in X): continue
            X.append((a,b))
        if X:
            X.sort();ps=[0]
            for a,b in X+[(l.n,None)]:
                n=max(1,round((a-ps[-1])/34));base=ps[-1];ps+=[base+(a-base)*i/n for i in range(1,n+1)]
                if b: ps.append(b)
            p=ps
    else: p=piers(l,17,(0,),1.7,8,72,soft=l.n<60) if l.n>24 else [0,l.n]
    if p is None: note.append(('no piers',q['线'],q['起'],q['止'],round(l.n)));continue
    if sea:
        S=spans(l,p,'',"sea")
    else: S=spans(l,p,'石拱' if q['线'] in STONE and h>=6 else '梁','land')
    mx=l.at(l.n/2);pl=sorted({w for t in np.linspace(0,l.n,9) for w in [where(*l.at(t)[:2])] if w});ins=np.mean([where(*l.at(t)[:2]) is not None for t in np.linspace(0,l.n,21)])
    big=[v['桥'] for v in J('跨海铁路救援.json')['跨海桥'] if v['线']==q['线'] and l.l.distance(Point(v['x'],v['y']))<8]
    out.append({'编号':f'铁{c}','线':q['线'],**({'名字':big[0]} if big else {}),'从':q['起'],'到':q['止'],'长':round(l.n),'最高':round(h,1),'主要样子':Counter(z['样子'] for z in S).most_common(1)[0][0],**({'跨过的地区':pl} if pl else {}),'整座在地区里':bool(ins>.99),'起点':[round(v,2) for v in l.at(0)[:3]],'终点':[round(v,2) for v in l.at(l.n)[:3]],'墩':foot(l,p),'跨':S})
rail=out;out=[]
_ts=[]
for i,(q,l) in enumerate([(q,l) for q,l in RR if q['图层']==-1]):
    e=[]
    if any(m.l.distance(l.l.interpolate(l.n/2))<.9 for m in _ts): continue
    _ts.append(l)
    for t,s in((0,-1),(l.n,1)):
        x,y,z,a=l.at(t);nb=[m for _,m in RR if m is not l and min(math.dist(m.P[0,:2],(x,y)),math.dist(m.P[-1,:2],(x,y)))<3];deep=any(w['图层']==-1 for w,m in RR if m in nb)
        a=a if s>0 else a+math.pi;ix,iy,iz,_=l.at(min(l.n,8) if t==0 else max(0,l.n-8));e.append({'x':round(x,2),'y':round(y,2),'轨面高':round(z,2),'朝外的方向':round(math.degrees(a)%360,1),'里面8米处山坡高':round(hz(ix,iy),2),'在':where(x,y) or '城外'})
    m=[round(hz(*l.at(t)[:2])-l.at(t)[2],1) for t in np.linspace(0,l.n,30)]
    tun.append({'编号':f'隧{i+1}','线':q['线'],'从':q['起'],'到':q['止'],'长':round(l.n),'种类':q['类型'],'最深处离地面':max(m),'洞口':e})
# ---- motorway
Z=J('高速.json');cl=Z['中线'];h100=Z['每100米的路面高度'];l0=LineString(cl);pts=[];S_=np.arange(0,l0.length,10)
for s in list(S_)+[l0.length]: p=l0.interpolate(s);pts.append([p.x,p.y,float(np.interp(s,np.arange(len(h100))*100,h100))])
M=L3(pts);hwb=[];hwt=[]
def sub(l,a,b): ss=[a]+[float(v) for v in l.s if a<v<b]+[b];return L3([list(l.at(t)[:3]) for t in ss])
BG=Z['大桥'];seg=[]
for q in Z['分段']:
    if q['样子'] in('高架',): 
        a,b=q['从'],min(q['到'],M.n)
        cut=[(a,b)]
        for g in BG:
            cut=[w for u,v in cut for w in((u,min(v,g['a'])),(max(u,g['b']),v)) if w[1]-w[0]>4]
        seg+=cut
mg=[]
for a,b in sorted(seg):
    if mg and a-mg[-1][1]<1: mg[-1][1]=b
    else: mg.append([a,b])
bad=0
for i,(a,b) in enumerate(mg):
    l=sub(M,a,b);best=None
    for nm,of in(('两根柱',(-6,6)),('门形架',(-15,15))):
        p=piers(l,32,of,1.6,16,64) if l.n>40 else [0,l.n]
        if p and (best is None or max(np.diff(p))<max(np.diff(best[1]))-6): best=(nm,p)
    if not best: note.append(('hw no piers',a,b));continue
    nm,p=best;sp=[]
    for u,v in zip(p,p[1:]):
        U=under(l,u,v);dp=round(max(1.,(v-u)/32),1) if U else (1.8 if v-u<=36 else 2.4);c={'长':round(float(v-u),1),'路面到底面':dp}
        if U: c['下面']=[x[3] for x in U];c['净高']=round(min(l.at((x[0]+x[1])/2)[2]-x[2] for x in U)-dp,1)
        sp.append(c)
    hwb.append({'编号':f'高{i+1}','从':a,'到':round(b),'长':round(b-a),'墩的样子':nm,'柱子离中线':of[1] if nm=='x' else (6 if nm=='两根柱' else 15),'墩':foot(l,p),'跨':sp})
D=[]
for g in BG:
    a,b=g['a'],g['b'];n=b-a;pt=lambda s:[round(v,2) for v in M.at(s)[:3]]+[round(math.degrees(M.at(s)[3]),1),round(hz(*M.at(s)[:2]),1)]
    t={'钢桁架桥':[a+n*i/4 for i in range(1,4)],'拱桥':[],'悬索桥':[a+n*.24,b-n*.24],'单塔斜拉桥':[(a+b)/2],'连续梁桥':[a+n*i/round(n/46) for i in range(1,round(n/46))]}[g['式']]
    D.append({**g,'两头':[pt(a),pt(b)],'塔或墩':[pt(s) for s in t]})
for q in Z['分段']:
    if q['样子']=='隧道':
        e=[]
        for s,k in((q['从'],1),(q['到'],0)): x,y,z,a=M.at(s);e.append({'x':round(x,2),'y':round(y,2),'路面高':round(z,2),'朝外的方向':round((math.degrees(a)+180*k)%360,1),'在':where(x,y) or '城外'})
        hwt.append({'从':q['从'],'到':q['到'],'长':q['到']-q['从'],'洞口':e})
# ---- road bridges outside the places
rb=[];rt=[];n=0
for q,l in RD:
    for g in q['分段']:
        if g['位置']=='地面': continue
        a,b=g['起'],min(g['止'],l.n)
        if b-a<2: continue
        m=l.at((a+b)/2)
        if where(*m[:2]): continue
        k=q['种类'];w=q['宽'];nm=q['名字'] or CN.get(k,k)
        if g['位置']!='桥上':
            rt.append({'路':nm,'种类':CN.get(k,k),'宽':w,'人行道宽':q['人行道宽'],'位置':g['位置'],'长':round(b-a),'洞口':[{'x':round(l.at(s)[0],2),'y':round(l.at(s)[1],2),'路面高':round(l.at(s)[2],2),'朝外的方向':round((math.degrees(l.at(s)[3])+d)%360,1)} for s,d in((a,180),(b,0))]});continue
        s=sub(l,a,b);foot_=k in('path','trail','alley','steps','ped');n+=1;tot=w+2*q['人行道宽'];p=piers(s,14 if foot_ else 18,(-tot/2+1,tot/2-1) if tot>5 else (0,),.8,8,64,soft=True,me=q,road=True) if s.n>(16 if foot_ else 22) else [0,s.n]
        if p is None: p=[0,s.n];note.append(('road',nm,round(s.n),round(m[0]),round(m[1])))
        U=under(s,0,s.n,me=q);h=max(s.at(t)[2]-hz(*s.at(t)[:2]) for t in np.linspace(.1*s.n,.9*s.n,7));mxs=max(np.diff(p))
        ty=('木桥' if mxs<=14 else '吊桥' if h>8 and mxs>22 else '木桁架桥') if foot_ or k=='track' else ('石拱桥' if mxs<=20 and h>2.2+mxs*.25 and not U else '梁桥' if mxs<=30 else '钢桁架桥')
        rb.append({'编号':f'路{n}','路':nm,'种类':CN.get(k,k),'宽':w,'人行道宽':q['人行道宽'],'长':round(s.n,1),'样子':ty,'最高':round(h,1),**({'下面':[u[3] for u in U],'最小高差':round(min(s.at((u[0]+u[1])/2)[2]-u[2] for u in U),1)} if U else {}),'两头':[[round(v,2) for v in s.at(t)[:3]] for t in(0,s.n)],'墩':foot(s,p)})
json.dump(dict(rail=rail,tun=tun,hwb=hwb,big=D,hwt=hwt,rb=rb,rt=rt),open('/tmp/cw/br.json','w'),ensure_ascii=False)
print('rail bridges',len(rail),sum(q['长'] for q in rail),'piers',sum(len(q['墩']) for q in rail),Counter(s['样子'] for q in rail for s in q['跨']),'max',Counter(int(s['长']//10*10) for q in rail for s in q['跨']))
low=[(q['编号'],q['线'],s) for q in rail for s in q['跨'] if s.get('净高',9)<4.5];print('low',len(low),low[:12])
print('tun',len(tun),sum(q['长'] for q in tun),[(q['长'],q['最深处离地面']) for q in tun])
print('hw',len(hwb),sum(q['长'] for q in hwb),Counter(q['墩的样子'] for q in hwb),Counter(int(s['长']//10*10) for q in hwb for s in q['跨']),[s for q in hwb for s in q['跨'] if s.get('净高',9)<4.5][:10],len(hwt))
print('road',len(rb),Counter(q['样子'] for q in rb),max(q['长'] for q in rb),'rt',[(q['路'],q['位置'],q['长']) for q in rt]);print('NOTE',len(note),note[:20])
