# 街上东西的共用小工具
import math,random
rnd=random
def bind(E,G):
    for k in('Fr','ball','cyl','rope','ok','nr','H','pot','crate','face','W','SL','bush','boat','table','lamp','wm','rm','NIGHT','folk','person','across','alongst','steps','mat','DEF','shade','box','tree'):G[k]=E[k]
    G['E']=E
    def side(n,step,off=.6,alt=True,rng=(0,1),r=95,start=2):
        for i,t,x,y,tx,ty in E['alongst'](n,step,start,rng,r):
            for e in((1 if i%2 else -1,) if alt else (1,-1)):
                o=e*(E['W'][n]/2+off);px,py=x-ty*o,y+tx*o;z=E['H'](px,py);rnd.seed(i*7+e+len(n)*31);yield i,E['Fr'](px,py,math.atan2(ty,tx)+(math.pi if e>0 else 0),z),px,py,z
    def cross(n,step,h=4.6,ex=1.2,sag=.6,post='woodd',rr=.09,rng=(0,1),r=95,ropem='rope',nseg=14,start=2):
        for i,t,x,y,tx,ty in E['alongst'](n,step,start,rng,r):
            a,b=E['across'](n,t,h,ex);rnd.seed(i*5+len(n))
            if post:
                for p in(a,b):E['cyl'](post,(p[0],p[1],p[2]-h-1),(p[0],p[1],p[2]+.15),rr,7)
            yield i,E['rope'](ropem,a,b,sag,.02,nseg),(tx,ty)
    def glow(p,e=70,c='#ffc98a'):
        if E['NIGHT'] and E['ok'](p[0],p[1],60):E['lamp'](p,e,c,.2)
    def vase(p,s,m,flower=None):
        x,y,z=p;c=E['cyl'];c(m,(x,y,z),(x,y,z+.5*s),.2*s,14,.4*s);c(m,(x,y,z+.5*s),(x,y,z+.92*s),.4*s,14,.17*s);c(m,(x,y,z+.92*s),(x,y,z+1.1*s),.17*s,14,.25*s)
        if flower:E['bush'](x,y,z+s,.36*s,'leaf2',flower)
    def bowl(p,r,m,m2=None):x,y,z=p;E['cyl'](m,(x,y,z),(x,y,z+r*.62),r*.45,14,r);E['cyl'](m2 or m,(x,y,z+r*.6),(x,y,z+r*.63),r*.9,14)
    def lantern(p,s,frame,em='lit'):x,y,z=p;c=E['cyl'];c(frame,(x,y,z),(x,y,z+.06*s),.2*s,10);c(em,(x,y,z+.06*s),(x,y,z+.42*s),.16*s,10);c(frame,(x,y,z+.42*s),(x,y,z+.6*s),.24*s,10,.03)
    def disc(f,m,u,v,z,r,t=.05,n=20):f.cyl(m,(u,v,z),(u,v+t,z),r,n)
    G.update(side=side,cross=cross,glow=glow,vase=vase,bowl=bowl,lantern=lantern,disc=disc)
WALK=[(8,1.2,'pc1'),(8.8,.5,'pc5'),(13,-1.3,'pc2'),(19,.7,'pc3'),(27,-.8,'pc6'),(36,.6,'pc1'),(45,-.9,'pc2')]
def walkers(E):
    n=E['VW'].replace('夜','');v=E['C'].V[E['VW'] if E['VW'] in E['C'].V else n];s=v[0] if isinstance(v[0],str) else None
    if s:k=min(1,E['W'][s]/6);E['folk'](s,[(a,b*k,c) for a,b,c in WALK])
