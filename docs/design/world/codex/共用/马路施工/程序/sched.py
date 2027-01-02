# 施工排程：给一个存档的种子，每天早上算一次。只用这里写的规则。
import json,random,collections,sys,math
def run(spots,seed,days,max_world=4,rest_spot=180,rest_road=45,rest_town=6,rest_village=70):
    R=random.Random(seed);act=[];last={};lr={};lt={};log=[]
    P=collections.defaultdict(list)
    for q in spots:P[q['地方']].append(q)
    for d in range(1,days+1):
        for a in act[:]:
            if d>a[1]:act.remove(a);lt[a[0]['地方']]=d
        if len(act)<max_world and R.random()<.45:     # 不是一空出来就马上开新的
            C=[]
            for t,L in P.items():
                v=L[0]['大小']=='村子'
                if any(a[0]['地方']==t for a in act) or d-lt.get(t,-999)<(rest_village if v else rest_town):continue
                if v and any(a[0]['大小']=='村子' for a in act):continue
                G=[q for q in L if d-last.get(q['编号'],-999)>=rest_spot and d-lr.get(q['路编号'],-999)>=rest_road]
                if G:C.append((G,{'城镇':6,'中等':2.5,'村子':.12}[L[0]['大小']]))
            if C:
                G=R.choices([c[0] for c in C],[c[1] for c in C])[0];q=R.choice(G);e=d+sum(q['天数'].values())-1
                act.append((q,e));last[q['编号']]=e;lr[q['路编号']]=e;log.append((d,e,q))
    return log
if __name__=='__main__':
    S=json.load(open(__file__.rsplit('/',2)[0]+'/施工地点.json'))['地点'];T=collections.Counter();mx=0;occ=0;N=20;V=0;gapv=[];leaf=[]
    for s in range(N):
        L=run(S,s,365);T.update(q['地方'] for _,_,q in L)
        D=[sum(a<=d<=b for a,b,_ in L) for d in range(1,366)];mx=max(mx,max(D));occ+=sum(D)/365
        for d in range(1,366):
            t=[q['地方'] for a,b,q in L if a<=d<=b];assert len(t)==len(set(t))
        leaf.append([a for a,b,q in L if q['地方']=='小叶镇']);assert max(collections.Counter(q['编号'] for *_,q in L).values())<=2
    print('一年平均开工',sum(T.values())/N,'同时平均',occ/N,'最多',mx);print({k:round(v/N,1) for k,v in T.most_common()});print('小叶镇一年开工的日子',leaf[0])
