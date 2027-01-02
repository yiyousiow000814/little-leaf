# 在 docs/design/world/codex/ 里跑一次：python3 共用/平天花板/改枫林城天花和灯.py
# 只改 枫林城/房子设计/房子/*.json：天花 还是深木色的换成浅木色，后面加一格 "灯"（四家纸灯里的一家）。别的一个字都不动，再跑一次不会变
# 灯照住的人挑，再避开最近的四户：挨着的房子样子不一样（只剩几对躲不开）
import glob,re,collections,json,math
T={'#7d5a42':'#b8926a','#8f6a4c':'#bf9a73','#a57f5c':'#c7a47e'};K=['圆筒','木格','六角','圆纸']
LIKE=[('木匠|屋顶|单车|上班|年轻|餐厅|杂货|酱油','木格'),('灯笼|糊纸|伞|竹器|点心|花店|柿子|小吃|豆腐','圆纸'),('下棋|抄书|医生|钟|旧书|旧宫|草药|药铺|茶馆|老人','六角')]
F=sorted(glob.glob('枫林城/房子设计/房子/*.json'));H=[]
for f in F:H+=[(h['编号'],h['位置']['门面正中'],(h.get('住的人') or {}).get('谁') or '') for h in json.load(open(f,encoding='utf-8'))]
H.sort();near=[]
G=collections.defaultdict(list)
for i,(a,(x,y),c) in enumerate(H):G[int(x//40),int(y//40)].append(i)
for i,(a,(x,y),c) in enumerate(H):
    q=sorted((math.dist((x,y),H[j][1]),j) for u in(-1,0,1) for v in(-1,0,1) for j in G[int(x//40)+u,int(y//40)+v] if j!=i);near.append([j for d,j in q[:4] if d<30])
NB=[set(n) for n in near]
for i,n in enumerate(near):
    for j in n:NB[j].add(i)
want=[next((K.index(k) for p,k in LIKE if re.search(p,c)),a*7%4) for a,_,c in H];L=want[:]
for r in range(60):
    for i in range(len(H)):
        c=[sum(L[j]==k for j in NB[i])*10+((k!=want[i])*3 if r<12 else 0)+((k-want[i]+r)%4)*.1 for k in range(4)]
        if r<12 or c[L[i]]>=10:L[i]=c.index(min(c))
lamp={H[i][0]:K[L[i]] for i in range(len(H))};n=collections.Counter();m=collections.Counter()
for f in F:
    s=open(f,encoding='utf-8',newline='').read();out=[];p=0;no=None       # 顺着文件走：每一户先遇到 编号，再遇到 天花
    for q in re.finditer(r'"编号": ?(\d+),"街"|"天花": ?\["(#\w{6})", ?"(#\w{6})"\](,"灯":"[^"]*")?',s):
        if q[1]:no=int(q[1]);continue
        n[q[2]]+=q[2] in T;k=lamp[no];m[k]+=1;c=T.get(q[2],q[2]);out+=[s[p:q.start()],f'"天花":["{c}","{c}"],"灯":"{k}"'];p=q.end()
    t=''.join(out)+s[p:]
    if t!=s:json.loads(t);open(f,'w',encoding='utf-8',newline='').write(t)
print('颜色',dict(n),'灯',dict(m),'同一家样子又挨着的',sum(L[i]==L[j] for i in range(len(H)) for j in NB[i])//2,'对，共',sum(map(len,NB))//2)
