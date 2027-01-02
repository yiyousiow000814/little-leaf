# the seven homes of the south lane of 小叶镇: python3 leaf7.py g4.pkl g5.pkl
import pickle,sys,math
from shapely.geometry import *;from shapely.affinity import translate;from shapely.ops import unary_union
def leaf7(W):
    B,LN,PT,AR=W['blds'],W['lines'],W['pts'],W['areas'];FK=('fence','hedge','lowwall','mudwall','whitewall');MV={1050:3.0,1051:2.6};D=(.0964,.9953);RT=(.9953,-.0964)
    Z={i:B[i]['g'] for i in range(1046,1053)};old=unary_union(list(Z.values()));zone=old.buffer(9)
    for i,s in MV.items():
        b=B[i];dx,dy=D[0]*s,D[1]*s;b['g']=translate(b['g'],dx,dy);b['parts']=[(p[0]+dx,p[1]+dy,*p[2:]) for p in b['parts']];b['door']=(b['door'][0]+dx,b['door'][1]+dy)
    b=B[1048];q=b['parts'][1];s=3.6;b['parts'][1]=(q[0]-D[0]*s/2,q[1]-D[1]*s/2,q[2],q[3]-s,*q[4:]);b['door']=(b['door'][0]-D[0]*s,b['door'][1]-D[1]*s)
    f=(8919.82,7230.62);P=lambda u,v:(f[0]+RT[0]*u-D[0]*v,f[1]+RT[1]*u-D[1]*v);yard=Polygon([P(-2.6,-.5),P(2.42,-.5),P(2.42,s),P(-2.6,s)]);b['g']=max(getattr(b['g'].difference(yard),'geoms',[b['g'].difference(yard)]),key=lambda g:g.area)
    new=unary_union([B[i]['g'] for i in Z])
    def cutl(z,k_=FK):
        for l in list(LN):
            if l['k'] in k_ and l['l'].intersects(z):
                g=l['l'].difference(z);LN.remove(l);LN.extend(dict(l,l=x) for x in getattr(g,'geoms',[g]) if x.length>.3)
    line=lambda k,*c:LN.append(dict(next(l for l in LN if l['k']==k),l=LineString(c)))
    cutl(new.buffer(.25))
    gone=lambda t:PT.__setitem__(slice(None),[p for p in PT if not t(p)])
    # small gates of these homes on the lane and at the back, and the old big ones
    G={1046:((8962.5,7225.65),(8966.1,7224.8)),1047:((8942.62,7228.25),(8945.92,7227.9)),1049:((8897.94,7232.62),(8901.38,7232.28)),1050:((8958.85,7236.02),(8962.35,7235.6)),1051:((8935.02,7238.95),(8938.35,7238.6)),1052:((8910.29,7241.28),(8913.83,7240.93))}
    for i,(a,c) in G.items():
        m=((a[0]+c[0])/2,(a[1]+c[1])/2);w=math.dist(a,c)
        o=[p for p in PT if p[0][:6]=='cgate_' and math.dist(p[1:3],m)<4];gone(lambda p:p in o)
        for p in o:
            if math.dist(p[1:3],m)>w/2+1.2:line('hedge',(p[1]-1.75,p[2]+.17),(p[1]+1.75,p[2]-.17))
        cutl(LineString([a,c]).buffer(.45,cap_style='flat'));PT.append(('cgate_w1',*m,math.atan2(c[1]-a[1],c[0]-a[0]),round(w/3.5,3)));print(i,'old',[(p[0],round(math.dist(p[1:3],m),2)) for p in o])
    bg=[p for p in PT if p[0]=='bgate' and old.buffer(6).contains(Point(p[1:3]))];print('bgates',[(p[0],round(p[1],1),round(p[2],1),min(Z,key=lambda i:Z[i].distance(Point(p[1:3])))) for p in bg])
    k0=[p for p in PT if new.buffer(.1).contains(Point(p[1:3])) and not old.contains(Point(p[1:3]))];print('things in the way',[(p[0],round(p[1],1),round(p[2],1)) for p in k0]);gone(lambda p:p in k0)
    gone(lambda p:p[0]=='bgate' and math.dist(p[1:3],(8940.94,7253.32))<.5)
    o=[p for p in bg if abs(p[2]-7240)<3 and 8905<p[1]<8932]   # 1052: the small opening in the hedge closes
    gone(lambda p:p in o)
    for p in o:line('hedge',(p[1]-.75,p[2]+.07),(p[1]+.75,p[2]-.07))
    PT.append(('bgate',*P(-.53,0),math.atan2(RT[1],RT[0]),1));line('fence',P(-2.35,0),P(-1.18,0));line('fence',P(.12,0),P(2.35,0))
    line('hedge',(8947.4,7237.45),(8958.8,7236.2))
    # ground: old footprints become garden, new ones are cut out
    for a in AR:
        if a['g'].intersects(new) and a['g'].area<3000:
            g=a['g'].difference(new);a['g']=max(getattr(g,'geoms',[g]),key=lambda x:x.area)
    AR.append(dict(k='court',g=max(getattr(yard.intersection(Z[1048]),'geoms',[yard.intersection(Z[1048])]),key=lambda g:g.area)))
    for i in(1050,1051):
        g=Z[i].difference(B[i]['g']);AR.append(dict(k='garden',g=max(getattr(g,'geoms',[g]),key=lambda x:x.area)))
        a,c=B[i]['door'];AR.append(dict(k='walk',g=LineString([(a,c),(a-D[0]*(MV[i]),c-D[1]*(MV[i]))]).buffer(.65,cap_style='flat')))
    gone(lambda p:p[0]=='gdoor' and Z[1048].distance(Point(p[1:3]))<.6)
    # nothing of these homes stands on the pavement
    pv=[g for g in W['surf']['w'] if g.distance(old)<6];K='cafeset planter pottedtree basket tableset board crate table barrel sacks jars trestles pot bush bstep flowerbox bike'.split()
    x=[p for p in PT if p[0] in K and zone.contains(Point(p[1:3])) and any(g.contains(Point(p[1:3])) for g in pv)];print('off the pavement',[(p[0],round(p[1],1),round(p[2],1)) for p in x]);gone(lambda p:p in x)
    return Z
if __name__=='__main__':
    d=pickle.load(open(sys.argv[1],'rb'));Z=leaf7(d['W']);d['leaf']=list(Z);pickle.dump(d,open(sys.argv[2],'wb'))
    from show import look
    look(sys.argv[2],[1050,1051,1052,1048,1047,1046],'a1.png',r=17,N=640)
