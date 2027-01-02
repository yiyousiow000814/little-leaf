from all import *
from shapely.prepared import prep
res=pickle.load(open('res.pkl','rb'))
ZB=[];DOOR=[];OB=[];seen=set()
TREE={'round','ginkgo','redmaple','maple','sakura','palm','pine','jpine','cloudtree','birch','acacia','orange_t','olive','raintree','tree','bamboo','bamboo_t','treepit'}
def rad(k):
    if k.startswith('zeb') or k in('refuge','stopline'):return -2
    if k.startswith('cgate') or k in('dropk','dropw','gates','boom','torii'):return 2.6
    if k in('bgate','gdoor','fgate','fgate_o','bstep','gatepost','noentry','subway','lift','escal','ticketm','stairs'):return 1.8
    if k.startswith('bs_'):return 3.4
    if k=='busbox':return 0
    if k in('walksig','signal'):return 2.0
    if k in TREE:return 2.4
    if k in('pottedtree','hedge'):return 1.2
    if k.startswith('st_') or k in('stall','table','tableset','cafeset','rtable','billboard','seat_b','seat_c','seat_d','bikerack','bikeshed','hydrant','bench'):return 1.5
    if k=='grate':return .6
    return 0
CARS=[]
for t,f in feats('小物件'):
    p=f['properties'];k=p['kind'];x,y=f['geometry']['coordinates'][:2]
    if (k,x,y) in seen or (p.get('style') and k not in('signal','walksig')):continue
    seen.add((k,x,y));r=rad(k)
    if r==-2:ZB.append(Point(x,y))
    elif r>0:OB.append((Point(x,y),r,k))
    if k in('kbay','lbay','bay','baya','bayb','bayg','bayh','cbay'):
        CARS.append(affinity.translate(affinity.rotate(box(-3.1,-1.4,3.1,1.4),p.get('angle') or 0,origin=(0,0),use_radians=True),x,y))
for t,f in feats('房子'):
    d=f['properties'].get('door')
    if d:OB.append((Point(d[0],d[1]),1.8,'门'))
OT=STRtree([o[0] for o in OB]);ZT=STRtree(ZB);CT=STRtree(CARS)
SF=[shape(f['geometry']).buffer(0) for t,f in feats('路面') if f['properties']['material'] not in('人行道石板','步道红砖')];SFT=STRtree(SF)
def surf(Q):return min([SF[k].distance(Q) for k in SFT.query(Q,predicate='dwithin',distance=1)],default=9)
def bad(Q,P,j,moved):
    """why a spot cannot be used"""
    if surf(Q)<.28:return '路面'
    for i in OT.query(Q,predicate='dwithin',distance=5):
        g,r,k=OB[i];d=g.distance(Q)
        if d<r and (moved>.9 or d<g.distance(P)-.02 and d<r*.75):return k
    l=RD[j]['l'];v=l.project(Q)
    for i in ZT.query(Q,predicate='dwithin',distance=RD[j]['w']/2+6):
        if abs(l.project(ZB[i])-v)<3.2 and moved>.9:return '斑马线'
    if len(CT.query(Q,predicate='dwithin',distance=.3)):return '停车格'
    if len(BT.query(Q,predicate='dwithin',distance=.35)):return '房子'
    if len(LNT.query(Q,predicate='dwithin',distance=.3)):return '墙'
    for i in RT.query(Q,predicate='dwithin',distance=14):
        r=RD[i]
        if i!=j and r['c']!='ghost' and r['l'].distance(Q)<r['w']/2+(.4 if r['c'] not in('path','trail','track') else .1) and r['l'].distance(Q)<r['l'].distance(P)-.02:return '别的路'
    return None
def solve(p,skip,keepd=0.,maxs=12,wide=False):
    P=Point(p);m=res[p];j=m['road'];c,n,e=frame(P,j);l=RD[j]['l'];v0=l.project(P);sg=None;h=RD[j]['w']/2;best=None
    for dv in sorted([k*.5 for k in range(-maxs*2,maxs*2+1)],key=abs):
        v=v0+dv
        if not .3<=v<=l.length-.3 and dv:continue
        if best and abs(dv)>=best[0]:break
        if dv==0:cc,nn=c,n
        else:
            cc=l.interpolate(v);a=l.interpolate(max(0,v-.5));b=l.interpolate(min(l.length,v+.5));t=math.atan2(b.y-a.y,b.x-a.x);nn=(-math.sin(t),math.cos(t))
            if sg is None or 1:
                s=(P.x-cc.x)*nn[0]+(P.y-cc.y)*nn[1]
                if s<0:nn=(-nn[0],-nn[1])
        # true kerb here
        probe=Point(cc.x+nn[0]*(h+.8),cc.y+nn[1]*(h+.8));q=measure(probe,p,lamp=False)
        if not q or q.get('kind')!='人行道':continue
        kb=h+.8-q['kerb']
        for o in(.45,.4,.5,.55,.6,.35):
            Q=Point(cc.x+nn[0]*(kb+o),cc.y+nn[1]*(kb+o))
            g=measure(Q,p,skip=skip)
            if not g or g.get('kind')!='人行道' or g['road']!=j and RD[g['road']]['c'] not in('path','trail') and dv==0 and 0:continue
            if g['free']<g['need']-.005 or g['kerb']<.3:continue
            if g['tac'] is not None and g['tac']<.3:continue
            if bad(Q,P,j,Q.distance(P)):continue
            if dv and len([1 for i in LT.query(Q,predicate='dwithin',distance=9) if KEYS[i]!=p]):continue
            best=(abs(dv),Q.x,Q.y,o,g);break
    return best
if __name__=='__main__':
    import sys
    K=[(p,m) for p,m in res.items() if m['kind']=='人行道' and LM[p]['style']]
    nar={p for p,m in K if m['free']<m['need']-.05}
    mid={p for p,m in K if m['kerb']>.75 and m['back']>.75 and m['width']<=6 and m['kerb']<=2.6}
    tac={p for p,m in K if m['tac'] is not None and m['tac']<.3-.02}
    print('nar',len(nar),'mid',len(mid),'tac',len(tac),'union',len(nar|mid|tac))
    out={};left=[]
    for p in sorted(nar|mid|tac):
        b=solve(p,())
        if b:out[p]=b
        else:left.append(p)
    pickle.dump((nar,mid,tac,out,left),open('sol.pkl','wb'))
    d=[math.dist(p,b[1:3]) for p,b in out.items()]
    print('fixed',len(out),'left',len(left),'mean move',sum(d)/len(d),'>1m',sum(x>1 for x in d),'max',max(d))
    for nm,s in(('nar',nar),('mid',mid),('tac',tac)):print(nm,'left',sum(p in s for p in left))
