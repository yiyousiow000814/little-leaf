import solve as S, all as A, sys
from solve import *
ZQ=STF=[r['l'] for r in RD if r['n']=='站前街']
print('站前街',len(STF),[ (round(l.length),l.bounds) for l in STF][:6])
OK=lambda p:min((l.distance(Point(p)) for l in STF if l.bounds[0]<9300 and l.bounds[1]>7000 and l.bounds[3]<7200),default=99)<14
def zeb(p,m):
    if m.get('kind')!='人行道' or m['kerb']>1.2: return False
    l=RD[m['road']]['l'];P=Point(p);v=l.project(P)
    for i in ZT.query(P,predicate='dwithin',distance=RD[m['road']]['w']/2+2):
        if l.distance(ZB[i])<RD[m['road']]['w']*.3+.5 and abs(l.project(ZB[i])-v)<1.5+.25: return True
    return False
K=[(p,m) for p,m in res.items() if m['kind']=='人行道' and LM[p]['style']]
zq=sorted(p for p,m in res.items() if LM[p]['style'] and '小叶镇' in LM[p]['towns'] and OK(p))
# two towns can hold the same lamp 1 cm apart
tw={};g_=STRtree([Point(p) for p in KEYS])
for p in KEYS:
    q=min(KEYS[i] for i in g_.query(Point(p),predicate='dwithin',distance=.1))
    if q!=p: tw[p]=q
nar={p for p,m in K if m['free']<m['need']-.05}
mid={p for p,m in K if m['kerb']>.75 and m['back']>.75 and m['width']<=6 and m['kerb']<=2.6 and surf(Point(p))>.6}
tac={p for p,m in K if m['tac'] is not None and m['tac']<.28}
zb={p for p,m in K if zeb(p,m)}
sf={p for p,m in K if surf(Point(p))<.15}
print('on the road surface',len(sf),[(p,LM[p]['towns'][0],round(surf(Point(p)),2)) for p in sorted(sf)][:30])
allp=nar|mid|tac|zb|sf
print('nar',len(nar),'mid',len(mid),'tac',len(tac),'zeb',len(zb),'only zeb',len(zb-nar-mid-tac),'all',len(allp),'站前街 lamps',len(zq),'in prob',len(allp&set(zq)),'twins',len(tw))
allp={p for p in allp-set(zq) if p not in tw}
# twins must not block each other
BADK={}
def solve_back(p,maxs=12):
    """against the back of the pavement, or the other side of the street"""
    P=Point(p);m=res[p];j=m['road'];l=RD[j]['l'];h=RD[j]['w']/2;v0=l.project(P);c,n,e=frame(P,j)
    for how in('后面','对面'):
        for dv in sorted([k*.5 for k in range(-maxs*2,maxs*2+1)],key=abs):
            v=v0+dv
            if not .3<=v<=l.length-.3:continue
            cc=l.interpolate(v);a=l.interpolate(max(0,v-.5));b=l.interpolate(min(l.length,v+.5));t=math.atan2(b.y-a.y,b.x-a.x);nn=(-math.sin(t),math.cos(t))
            if ((P.x-cc.x)*nn[0]+(P.y-cc.y)*nn[1]<0)!=(how=='对面'):nn=(-nn[0],-nn[1])
            q=measure(Point(cc.x+nn[0]*(h+.8),cc.y+nn[1]*(h+.8)),p,lamp=False)
            if not q or q.get('kind')!='人行道':continue
            k0=h+.8-q['kerb'];w=q['width']
            for o in ((w-.3,w-.35,w-.45,w-.6) if how=='后面' else (.45,.4,.5,.55,.6,.35)):
                Q=Point(cc.x+nn[0]*(k0+o),cc.y+nn[1]*(k0+o));g=measure(Q,p)
                if not g or g.get('kind')!='人行道' or g['free']<g['need']-.005 or g['kerb']<.3:continue
                if g['tac'] is not None and g['tac']<.3:continue
                mv=Q.distance(P)
                if bad(Q,P,j,mv if how=='后面' else 9):continue
                if zeb((Q.x,Q.y),g):continue
                if len([1 for i in LT.query(Q,predicate='dwithin',distance=9) if KEYS[i]!=p and tw.get(KEYS[i])!=p]):continue
                return (abs(dv),Q.x,Q.y,o,g,how)
    return None
if __name__=='__main__':
    # drop twins from the tree
    keep=[k for k in KEYS if k not in tw]
    S.KEYS[:]=keep;A.KEYS[:]=keep;t=STRtree([Point(p) for p in keep]);S.LT=A.LT=t;globals()['LT']=t
    from multiprocessing import Pool
    gr=collections.defaultdict(list)
    for p in sorted(allp):gr[int(p[0]//700)].append(p)
    def one(ps):
        cur=list(keep);ix={p:i for i,p in enumerate(keep)};o={};lf=[]
        def sync(c):
            S.KEYS[:]=c;A.KEYS[:]=c;globals()['LT']=S.LT=A.LT=STRtree([Point(q) for q in c])
        # straight moves first, they never need room from others
        later=[]
        for p in ps:
            b=solve(p,(),maxs=0)
            if b and not zeb((b[1],b[2]),b[4]):
                o[p]=(round(b[1],2),round(b[2],2),0,b[3],'路边');cur[ix[p]]=o[p][:2]
            else:later.append(p)
        sync(cur)
        for p in later:
            b=None
            for f in(lambda:solve(p,(),maxs=12),lambda:solve_back(p),lambda:solve(p,(),maxs=24),lambda:solve_back(p,24)):
                b=f()
                if b and not zeb((b[1],b[2]),b[4]):break
                b=None
            if b:
                o[p]=(round(b[1],2),round(b[2],2),b[0],b[3],b[5] if len(b)>5 else '沿街');cur[ix[p]]=o[p][:2];sync(cur)
            else:lf.append(p)
        return o,lf
    globals()['one']=one
    out={};left=[]
    import multiprocessing as mp
    jobs=sorted(gr.values(),key=len,reverse=True)
    def w(n,q):
        r=[one(j) for j in jobs[n::N]];q.put(r)
    N=mp.cpu_count();q=mp.get_context('fork').Queue();P_=[mp.get_context('fork').Process(target=w,args=(n,q)) for n in range(N)]
    [x.start() for x in P_]
    for _ in P_:
        for o,lf in q.get():out.update(o);left+=lf
    [x.join() for x in P_]
    pickle.dump((nar,mid,tac,zb,out,left,zq,tw,sf),open('sol2.pkl','wb'))
    print(len(out),'left',len(left),collections.Counter(b[4] for b in out.values()))
    # recheck
    new=[out[p][:2] if p in out else p for p in keep]
    S.KEYS[:]=new;A.KEYS[:]=new;t=STRtree([Point(p) for p in new]);S.LT=A.LT=t
    G={};B2=[]
    for p,b in out.items():
        m=A.measure(Point(b[0],b[1]),b[:2]);G[p]=m;near=sum(math.dist(b[:2],q)<8.9 for q in new)>1 and b[2]
        if m.get('kind')!='人行道' or m['free']<m['need']-.03 or (m['tac'] is not None and m['tac']<.27) or (m['kerb']>.72 and b[4]!='后面') or zeb(b[:2],m) or near:B2.append((p,b,near,{k:v for k,v in m.items() if k in('kind','free','need','kerb','tac','obs')}))
    # lamps that stayed must not get worse
    W2=[]
    for p in keep:
        if p in out or not LM[p]['style'] or p in left or p in zq:continue
        m=A.measure(Point(p),p)
        if m and m.get('kind')=='人行道' and m['free']<m['need']-.05:W2.append((p,m['free']))
    pickle.dump(G,open('g2.pkl','wb'))
    print('bad after',len(B2));[print(x) for x in B2[:12]];print('stayed worse',len(W2),W2[:5])
    d=[math.dist(p,b[:2]) for p,b in out.items()];print('avg',sum(d)/len(d),'max',max(d),'>5',sum(x>5 for x in d))
    for p in left:m=res[p];print(p,LM[p]['towns'],LM[p]['style'],RD[m['road']]['n'],RD[m['road']]['c'],'mid'*(p in mid),'nar'*(p in nar),'tac'*(p in tac),'zeb'*(p in zb),{k:round(m[k],2) for k in('kerb','back','width','free')},m['obs'][:3])
    fin=[(q,p) for p,q in zip(keep,new) if LM[p]['style'] and p not in zq];T=STRtree([Point(q) for q,_ in fin])
    pr=sorted({tuple(sorted((fin[a][1],fin[i][1]))) for a in range(len(fin)) for i in T.query(Point(fin[a][0]),predicate='dwithin',distance=5) if i!=a})
    print('pairs <5 m',len(pr),collections.Counter(LM[a]['towns'][0] for a,b in pr).most_common(8));pickle.dump(pr,open('pairs.pkl','wb'))
    for a,b in pr[:12]:print(a,b,round(math.dist(a,b),2),LM[a]['style'],LM[b]['style'],LM[a]['k'],LM[b]['k'])
