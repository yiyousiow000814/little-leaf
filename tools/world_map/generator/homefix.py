# homes whose own place was taken out get a place in the nearest car park. python3 homefix.py
import json,math
H=json.load(open('/tmp/h/homepark.json'));src='/tmp/bt/homepark_base.json'
import os
if not os.path.exists(src): json.dump(H,open(src,'w'),ensure_ascii=False)
H=json.load(open(src));hs=H['每户'];P=H['停车场和停车楼'];print(P[0],hs[0]);print(H['说明'])
E_=[('gonepads',('自己的车位','屋里的车库','小巷边的公用车位')),('gonelone',('自己的车位','小巷边的公用车位')),('gonebays',('路边车位','小巷边的公用车位')),('gone167',('自己的车位','小巷边的公用车位')),('gone173',('自己的车位','小巷边的公用车位'))]
free=[p['车位']-sum(v for v in p['给谁'].values()) if isinstance(p['给谁'],dict) else 0 for p in P];used=set();src_={};todo=[];why=0
for f,k in E_:
    G_=json.load(open(f'/tmp/bt/{f}.json'));kp=json.load(open('/tmp/bt/keeplone.json')) if f=='gonelone' and os.path.exists('/tmp/bt/keeplone.json') else []
    for g in G_:
        if g in kp: continue
        c=min(((abs(h['走']*.8-math.hypot(h['x']-g[0],h['y']-g[1]))*.3+math.hypot(h['x']-g[0],h['y']-g[1]),i) for i,h in enumerate(hs) if i not in used and h['停在'].startswith(k) and abs(h['x']-g[0])<260 and abs(h['y']-g[1])<260),default=None)
        if c is None or c[0]>200: why+=1;continue
        used.add(c[1]);todo.append(c[1]);src_[c[1]]=g
far=0;no=0
for i in todo:
    h=hs[i];c=sorted((math.hypot(p['x']-h['x'],p['y']-h['y']),j) for j,p in enumerate(P));j=next((j for d,j in c if free[j]>0 and d<330),None)
    if j is None: j=next((j for d,j in c if isinstance(P[j]['给谁'],dict) and d<200 and max((v for k,v in P[j]['给谁'].items() if k!='住家'),default=0)>8),None)
    if j is None: j=next((j for d,j in c if free[j]>0 and d<1500),None)
    if j is None: no+=1;h['停在']='没有画出来的车位';h['走']=0;continue
    if free[j]>0: free[j]-=1
    else: k=max((k for k in P[j]['给谁'] if k!='住家'),key=lambda k:P[j]['给谁'][k]);P[j]['给谁'][k]-=1
    P[j]['给谁']['住家']=P[j]['给谁'].get('住家',0)+1;h['停在']=P[j]['名'];h['走']=round(math.hypot(P[j]['x']-h['x'],P[j]['y']-h['y'])*1.25);far+=h['走']>250
mk={(m[0],m[1]):m for m in json.load(open('/tmp/bt/made181.json'))}
for h in hs:
    m=mk.get((h['x'],h['y']))
    if not m and h['走']>520: h['停在']='屋子离车路远，走小路进去，门口没有车';h['走']=0
    if m: h['停在']='自己的车位';h['走']=max(4,round(math.hypot(m[2]-h['x'],m[3]-h['y'])))
json.dump(H,open('/tmp/h/homepark.json','w'),ensure_ascii=False)
print('moved',len(todo),'no home found',why,'walk over 250 m now',sum(h['走']>250 for h in hs),'without',sum('没有' in h['停在'] for h in hs),'farthest',max(h['走'] for h in hs))

if not os.path.exists('/tmp/bt/keeplone.json'):
    K=[src_[i] for i in todo if '没有' in hs[i]['停在'] and len(src_[i])>2 and src_[i][2]=='alone'];D=sorted(round(math.hypot(src_[i][0]-hs[i]['x'],src_[i][1]-hs[i]['y'])) for i in todo if src_[i] in K);print('kept',len(K),D[::12]);json.dump(K,open('/tmp/bt/keeplone.json','w'))
