"""One terrace garage grown out of a house above the street, and a street after snow clearing (heated / swept / left alone)."""
import numpy as np, shapely as sh
from math import hypot,sin,pi
from mesh import Frame,shade
import streets as st
RED='7b2b33';DARK='3d2b26';STONE='a7a29b';CREAM='e2d6b6';DECK='8a6148';SNOW='f1f5f9'
class L:                                   # n = along the street (uphill), v = into the slope
    def __init__(s,g):s.o=np.array(g['原点']);s.N=np.array(g['沿街']);s.V=np.array(g['往里'])
    def q(s,n,v):return tuple(s.o+s.N*n+s.V*v)
    def poly(s,*p):return sh.Polygon([s.q(*k) for k in p])
def rect(l,n0,n1,v0,v1):return l.poly((n0,v0),(n1,v0),(n1,v1),(n0,v1))
def box(fr,l,n0,n1,v0,v1,lo,hi,col,solid=True,under=True):
    A=[(*l.q(n,v),lo) for n,v in ((n0,v0),(n1,v0),(n1,v1),(n0,v1))];B=[(x,y,hi) for x,y,_ in A]
    fr.q(*B,col,solid)
    if under:fr.q(*A[::-1],col)
    for j in range(4):fr.q(A[j-1],A[j],B[j],B[j-1],col,solid)
def ground(t,g):
    """bank beside the garage: from the pavement at most 1:1.4"""
    l=L(g);R=rect(l,-3.7,10.5,-.5,13);x0,y0=t.bounds[:2];a,b,c,d=R.union(rect(l,-19.5,-8,-.5,11)).bounds
    Y,X=np.mgrid[int(b-y0):int(d-y0)+2,int(a-x0):int(c-x0)+2];P=sh.points(X+x0,Y+y0)
    pv=sh.union_all([q.buffer(0) for p,q in t.paves if q.distance(R)<16]);ho=sh.union_all([q for p,q in t._rows('房子') if q.distance(R)<16]);R_=R
    m=sh.contains(R,P)&(sh.distance(pv,P)>0)&(sh.distance(ho,P)>.0)
    e=sh.get_coordinates(sh.get_point(sh.shortest_line(P.ravel(),pv),1));h=t.road(*e.T).reshape(X.shape)+.12+np.maximum(sh.distance(pv,P)-.3,0)/1.4
    ways=sh.union_all([sh.LineString([k[:2] for k in r['线形']]).buffer(r['宽']/2+.9) for r in __import__('json').loads((t._dir/'道路高度.json').read_bytes())['道路'] if r['种类'] in ('path','steps') and len(r['线形'])>1])
    R2=rect(l,-19.5,-8,-.5,11);m|=sh.contains(R2,P)&(sh.distance(pv,P)>0)&(sh.distance(ways,P)>0)
    B=t._bed[Y,X];S=t._surface[Y,X];n=np.where(m,np.minimum(B,h),B);t._bed[Y,X]=n;t._surface[Y,X]=np.where(S==B,n,S)
def windows(l,n,v,z,w,h,side):
    """framed four-pane window; side -1 faces the street, 's' faces downhill (n smaller)"""
    k=Frame(key='Timber');g=Frame(key='Windows')
    def b(f,a,c,lo,hi,out,col):
        if side=='s':box(f,l,v-out,v,n+a,n+c,lo,hi,col,False)
        else:box(f,l,n+a,n+c,v-out,v,lo,hi,col,False)
    b(k,-w/2-.12,w/2+.12,z-h/2-.12,z+h/2+.12,.05,CREAM);b(g,-w/2,w/2,z-h/2,z+h/2,.065,'a9c9cc')
    b(k,-.03,.03,z-h/2,z+h/2,.085,CREAM);b(k,-w/2,w/2,z-.03,z+.03,.085,CREAM);b(k,-w/2-.2,w/2+.2,z-h/2-.2,z-h/2-.1,.14,CREAM);b(Frame(key='Kerb'),-w/2-.18,w/2+.18,z-h/2-.1,z-h/2-.05,.13,SNOW)
def garage(t,P,g):
    l=L(g);z,top=g['地面'],g['露台'];n0,n1=g['宽从到'];v0,v1=g['深从到'];T=.3;s=Frame(key='Stone');w=Frame(key='Timber');c=Frame(key='Kerb')
    mid=z+2.95;a,b=g['门从到'];lin=z+2.45;lo=z-1.6
    # stone storey
    box(s,l,n0,n0+T,v0,v1,lo,mid,STONE);box(s,l,n1-T,n1,v0,v1,lo,mid,STONE);box(s,l,n0+T,n1-T,v1-.25,v1,lo,mid,STONE)
    box(s,l,n0,a,v0,v0+T,lo,mid,STONE);box(s,l,b,n1,v0,v0+T,lo,mid,STONE);box(s,l,a,b,v0,v0+T,lin+.32,mid,STONE)
    box(w,l,a-.35,b+.35,v0-.06,v0+T,lin,lin+.32,DARK)                                            # one long beam, no post in the opening
    for p,q in ((a-.12,a),(b,b+.12)):box(w,l,p,q,v0-.05,v0+.1,z-.05,lin,DARK)
    # the sectional door is pushed up: lowest panel shows under the beam, the rest lies below the ceiling
    for i in range(5):box(w,l,a+.02,b-.02,v0+.34+i*.56,v0+.34+i*.56+.53,lin-.02,lin+.05,shade(DECK,.9+.06*(i%2)))
    box(w,l,a+.02,b-.02,v0+.2,v0+.27,lin-.34,lin+.02,DECK);box(Frame(key='Iron'),l,(a+b)/2-.12,(a+b)/2+.12,v0+.15,v0+.2,lin-.26,lin-.21,'2d3136')
    box(w,l,n0,n1,v0,v1,mid-.12,mid,'5a4336')                                                    # ceiling
    lamp=Frame(key='PorchLight')
    for n in (n0+1.7,n1-1.7):box(lamp,l,n-.3,n+.3,v0+3.6,v0+3.8,mid-.2,mid-.13,'ffe2ae',False)
    # timber storey: the same red boards, dark corner posts and floor beam as the house
    fl=top-.26
    box(w,l,n0+.05,n1-.05,v0+.05,v1,mid,fl,RED)
    for n in np.arange(n0+.05,n1-.04,.2):box(w,l,n-.012,n+.012,v0+.022,v0+.06,mid+.1,fl,shade(RED,.8),False)
    for v in np.arange(v0+.05,v1,.2):
        box(w,l,n0+.022,n0+.06,v-.012,v+.012,mid+.1,fl,shade(RED,.8),False);box(w,l,n1-.06,n1-.022,v-.012,v+.012,mid+.1,fl,shade(RED,.8),False)
    for n in (n0,n1-.2):box(w,l,n,n+.2,v0,v0+.2,mid,fl,DARK)
    box(w,l,n0-.04,n1+.04,v0-.04,v1,mid-.02,mid+.16,DARK)
    m=(mid+fl)/2+.12
    for k in np.linspace(n0+1.3,n1-1.3,3):windows(l,k,v0+.05,m,1.0,1.0,-1)
    windows(l,(v0+v1)/2,n0+.05,m,1.0,1.0,'s')
    # terrace: boards, dark edge, snow left along the rim
    o=.22;box(w,l,n0-o,n1+.02,v0-o,v1,fl,top-.05,DARK)
    e=g.get('接门廊');gl=g.get('走廊')
    parts=[(n0-o,n1+.02,v0-o,v1)]+([tuple(gl)] if gl else [])+([tuple(e)] if e else [])
    for i,(p,q,r_,u) in enumerate(parts):
        if i:
            box(w,l,p,q,r_,u,top-.26,top-.05,DARK)
        k=p;j=0
        while k<q-.01:
            h=min(k+.19,q);box(w,l,k,h-.012,r_,u,top-.05,top,shade(DECK,(.96,1.05,1.,.92,1.07)[j%5]),True,False);k=h;j+=1
    for k in np.arange(n0+.2,n1,.78):box(w,l,k-.06,k+.06,v0-o-.2,v0-o+.02,fl+.02,fl+.16,DARK)
    if gl:
        p,q,r_,u=gl
        for n in (p+.12,(p+q)/2):
            x,y=l.q(n,r_+.12);zz=float(t.ground(x,y));box(w,l,n-.09,n+.09,r_+.03,r_+.21,zz-.4,top-.26,DARK)
            w.rod((x,y,top-1.2),(*l.q(n+.75,r_+.12),top-.24),.06,DARK)
    rng=np.random.default_rng(5)
    def drift(p0,p1,d,h0):                                                                      # snow pushed to the rim, uneven
        p0,p1=np.array(p0,float),np.array(p1,float);LL=hypot(*(p1-p0));m_=max(4,int(LL/.3));f=np.linspace(0,1,m_+1);dn=np.array(d,float)
        wd=(.32+.14*np.sin(f*LL*1.7+1)+.1*rng.random(m_+1))*np.minimum(1,np.minimum(f,1-f)*8+.15);h=h0*(.75+.35*np.sin(f*LL*1.1)+.2*rng.random(m_+1))*np.minimum(1,np.minimum(f,1-f)*8+.1)
        R=[[(*l.q(*(p0+(p1-p0)*f_+dn*k*w_)),top+hh*r) for k,r in ((0,.75),(.4,1.),(.8,.5),(1.,.0))] for f_,w_,hh in zip(f,wd,h)]
        for A,B in zip(R,R[1:]):
            for i in range(3):
                q_=[A[i],A[i+1],B[i+1],B[i]]
                nrm=np.cross(np.subtract(q_[1],q_[0]),np.subtract(q_[2],q_[0]));c.q(*(q_ if nrm[2]>0 else q_[::-1]),SNOW)
    drift((n0-o,v0-o),(n1,v0-o),(0,1),.2);drift((n0-o,v0-o),(n0-o,gl[2] if gl else v1),(1,0),.2)
    if gl:drift((gl[0],gl[2]),(gl[0],gl[3]),(1,0),.12)
    box(c,l,n0-o-.03,n1+.02,v0-o-.05,v0-o+.1,fl+.17,top+.05,SNOW,False)
    # rails, level all round
    i=.1;line=[(n1-.06,g['露台到']),(n1-.06,v0-i),(n0-i,v0-i)]
    if gl:line+=[(n0-i,gl[2]+.08),(gl[0]+.08,gl[2]+.08),(gl[0]+.08,gl[3]-.05)]
    else:line+=[(n0-i,v1)]
    P.rails.append((np.array([l.q(*k) for k in line]),np.full(len(line),top)))
    # floor and packed snow in front
    fl_=Frame(key='Stone');box(fl_,l,n0+T,n1-T,v0+.02,v1-.25,z-.25,z+.015,'8d8c8a')
    # terrain next to the walls
    B=rect(l,n0,n1,v0,v1);ho=sh.union_all([q for p,q in t._rows('房子') if q.distance(B)<4]);pv=sh.union_all([q.buffer(0) for p,q in t.paves if q.distance(B)<4])
    ring=sh.union_all([rect(l,n0-2.2,n0,v0-1.2,v1+.5),rect(l,n1,n1+2.2,v0-1.2,v1+3)]).difference(ho).difference(pv)
    if P.stairs is not None:ring=ring.difference(P.stairs)
    for h,_,q in P.items:ring=ring.difference(h.union(q))
    ring=ring.buffer(-.12).buffer(.12)
    raw=lambda x,y:np.maximum(P.t._sample(P.raw,x,y),t.ground(x,y))+.05
    tri=st._triangles(ring,.4)
    if len(tri):st._geometry('SandRoad',st._xyz(tri,raw),'eef2f7',True)
    # grit box beside the stairs, broom
    gx,gy=l.q(n1+2.55,.35);gz=float(t.z(gx,gy));f=Frame(gx,gy,gz,np.arctan2(l.N[1],l.N[0]),'Paint')
    return B

def cleared(t,P,D,walk,site,openings):
    """heated street: wet dark setts, ragged edge; swept pavement: slabs with trodden snow left over; snow heaped at the back edge"""
    R=sh.box(*site['范围']);rng=np.random.default_rng(11)
    street=sh.union_all([g.buffer(0) for p,g in t.paves if p['material']=='炉火街自己的铺地']).intersection(R);side=sh.union_all([g.buffer(0) for p,g in t.paves if p['material']=='人行道石板']).intersection(R).difference(street)
    from scipy.ndimage import map_coordinates as mc
    G3=np.random.default_rng(3).normal(size=(256,256));noise=lambda x,y:.62*mc(G3,[np.asarray(y)/2.6%250,np.asarray(x)/2.6%250],order=3,mode='wrap')+.24*mc(G3,[np.asarray(y)/.9%250,np.asarray(x)/.9%250],order=1,mode='wrap')
    def ragged(g,base,amp,broad=0):
        out=[]
        for k in sh.get_parts(sh.segmentize(sh.orient_polygons(g.buffer(-.02)),.35)):
            if k.geom_type!='Polygon' or k.area<.5:continue
            def ring(c):
                c=np.array(c.coords)[:-1];d=np.roll(c,-1,0)-np.roll(c,1,0);d/=np.maximum(np.hypot(*d.T),1e-6)[:,None];m=np.column_stack([-d[:,1],d[:,0]])
                return c+m*np.clip(base+amp*noise(*c.T)+broad*noise(c[:,0]*.3+70,c[:,1]*.3+15),-.02,1.15)[:,None]
            out.append(sh.Polygon(ring(k.exterior),[ring(q) for q in k.interiors if len(q.coords)>8]).buffer(0))
        return sh.union_all(out)
    wet=ragged(street,.1,.12,.32);tri=st._triangles(wet,1.2)
    st._geometry('WetSetts',st._xyz(tri,lambda x,y:t.road(x,y)+.03),'59616b',True)
    slush=wet.buffer(.22).intersection(street).difference(wet);tri=st._triangles(slush,.5);st._geometry('SandRoad',st._xyz(tri,lambda x,y:t.road(x,y)+.035),'c9d3dc')
    swept=ragged(side,.16,.22,.75);holes=[]
    for (x,y),r in zip(rng.uniform(R.bounds[:2],R.bounds[2:],(420,2)),rng.uniform(.25,.75,420)):      # trodden snow left in uneven, long patches
        a=np.linspace(0,2*pi,18)[:-1];w=r*(.6+.28*np.sin(a*2+x)+.22*np.sin(a*3+y)+.18*rng.random(17));u,v_=np.cos(a)*w*.55,np.sin(a)*w*1.9;holes.append(sh.Polygon(np.column_stack([x+u*.974-v_*-.2266,y+u*-.2266+v_*.974])).buffer(0))
    swept=swept.difference(sh.union_all(holes));tact=sh.union_all([g.buffer(.05) for p,g in t._rows('地块') if p['kind']=='tact' and g.intersects(R)]);swept=swept.difference(tact)
    tri=st._triangles(swept,.7);st._geometry('Sidewalk',st._xyz(tri,lambda x,y:walk(x,y)+.022),'9ea4aa',True)
    # heaps behind the pavement
    ho=sh.union_all([g.buffer(.9) for p,g in t._rows('房子') if g.intersects(R)]);dv=sh.union_all([g.buffer(.5) for p,g in t.plots if g.intersects(R) and (p['kind'].startswith('dv') or p['kind'] in ('pkwalk','parking','step'))])
    dr=sh.union_all([g.buffer(2.) for p,g in t._rows('小物件') if p['kind'] in ('dropk','dropw','cgate_w2','cgate_w1','gate','pgate','bstep','gdoor') and g.intersects(R)])
    pth=sh.union_all([sh.LineString([q[:2] for q in r['线形']]).buffer(r['宽']/2+2.2) for r in P.roads if r['种类'] in ('path','steps') and len(r['线形'])>1])
    free=R.buffer(-1).difference(sh.union_all([ho,dv,dr,pth,openings]))
    edge=sh.union_all([street,side]).buffer(.05).buffer(-.05).boundary.intersection(free);allp=sh.union_all([g.buffer(0) for p,g in t.paves if g.intersects(R)]);sh.prepare(allp);n=0
    for k in sh.get_parts(sh.line_merge(edge) if edge.geom_type!='LineString' else edge):
        if k.length<2.5:continue
        m=max(6,int(k.length/.45));s=np.linspace(0,k.length,m+1);c=sh.get_coordinates(sh.line_interpolate_point(k,s));d=np.gradient(c,axis=0);d/=np.maximum(np.hypot(*d.T),1e-6)[:,None];o=np.column_stack([-d[:,1],d[:,0]])
        if sh.contains(allp,sh.points(c+o*.6)).mean()>.5:o=-o
        if sh.contains(allp,sh.points(c+o*.6)).mean()>.3:continue
        taper=np.clip(np.minimum(s,k.length-s)/1.3,.06,1);h=(.72+.24*np.sin(s*.8+c[:,1])+.12*np.sin(s*2.1)+.1*rng.random(m+1))*taper;wd=(1.05+.25*np.sin(s*.6+2)+.15*rng.random(m+1))*(.5+.5*taper)
        lump=noise(c[:,0]*.55+40,c[:,1]*.55);h=np.maximum(h*(.95+.85*lump)+.35*np.maximum(noise(c[:,0]*1.6,c[:,1]*1.6+20),0),.05)*np.minimum(1,taper*1.2);wd=wd*(1+.45*noise(c[:,0]*.7,c[:,1]*.7+60)).clip(.55,1.7);base=walk(*(c-o*.05).T);rows=[]
        for f,r in ((-.12,0),(.12,.62),(.38,.98),(.62,.9),(.85,.5),(1.05,0)):
            q=c+o*(f*wd)[:,None];g_=base if f<.2 else np.maximum(t.ground(*q.T),0)
            rows.append(np.column_stack([q,(base*(1-max(f,0))+g_*max(f,0) if f<1 else g_)+h*r*(1+.12*np.sin(s*5.3+f*9))-(.04 if r==0 else 0)]))
        f=Frame(key='SandRoad');n+=1
        for A,B in zip(rows,rows[1:]):
            for i in range(m):
                q=[A[i],A[i+1],B[i+1],B[i]];x=np.cross(q[1]-q[0],q[2]-q[0]);f.q(*(q if x[2]>0 else q[::-1]),('eef2f7','f4f7fa','e6ecf2')[(i//2)%3])
        p=Frame(key='Paint')                                                                  # poles that show the road edge in deep snow
        for a in np.arange(4,k.length-1,17):
            x,y=sh.get_coordinates(k.interpolate(a))[0]+o[int(a/k.length*m)]*.12;z=float(walk(np.array([x]),np.array([y]))[0])
            for i in range(6):p.rod((x,y,z-.2+i*.36),(x,y,z-.2+i*.36+.36),.035,'c43c33' if i%2 else 'f2efe8',n=6)
    P.swept=swept;return dict(heaps=n)

def tracks(t,P,g,z):
    """two pairs of wheel marks and trodden snow between the street and the garage"""
    l=L(g);a,b=g['门从到'];c1,c2=g['车'];f=[]
    for c in (c1,c2):
        for w in (-.82,.82):
            q=[]
            for i,v in enumerate(np.arange(-2.7,g['深从到'][0]+.02,.3)):q.append((c+w+.05*sin(v*2+c),v))
            f.append(sh.LineString([l.q(*k) for k in q]).buffer(.1,cap_style=2))
    f=sh.union_all(f).difference(P.swept.buffer(.03));tri=st._triangles(f,.35);st._geometry('SandRoad',st._xyz(tri,lambda x,y:z(x,y)+.03),'cdd6df')

def prints(t,P,walk,z,site):
    """footprints in the snow left on the pavement, wheel marks from every drive to the street"""
    R=sh.box(*site['范围']);rng=np.random.default_rng(8);side=sh.union_all([g.buffer(0) for p,g in t.paves if p['material']=='人行道石板']).intersection(R);street=sh.union_all([g.buffer(0) for p,g in t.paves if p['material']=='炉火街自己的铺地']).intersection(R)
    side=side.difference(street);sh.prepare(side);feet=[]
    ln=street.buffer(2.72).boundary.intersection(side.buffer(-.1))
    for k in sh.get_parts(sh.line_merge(ln) if ln.geom_type!='LineString' else ln):
        if k.length<4:continue
        for w in range(2):
            a=rng.uniform(0,3)
            while a<k.length-1:
                p=np.array(k.interpolate(a).coords[0]);q=np.array(k.interpolate(min(a+.3,k.length)).coords[0]);d=(q-p)/max(hypot(*(q-p)),1e-6);m=np.array([-d[1],d[0]]);i=len(feet)%2
                feet.append((p+m*((.12 if i else -.12)+.18*sin(a*.31+w*2)+(.28*w-.14)),d));a+=.62+.05*rng.random()
                if rng.random()<.01:a+=rng.uniform(4,14)
    out=[]
    for p,d in feet:
        m=np.array([-d[1],d[0]]);a=np.linspace(0,2*pi,9)[:-1];out.append(sh.Polygon(p+np.outer(np.cos(a)*.17,d)+np.outer(np.sin(a)*.07*(1+.25*np.cos(a)),m)))
    f=sh.union_all(out).difference(P.swept.buffer(-.03));tri=st._triangles(f,.4)
    if len(tri):st._geometry('SandRoad',st._xyz(tri,lambda x,y:walk(x,y)+.026),'8fa5bd')
    cars=[(np.array(g.coords[0]),p) for p,g in t._rows('小物件') if p['kind'].startswith('car') and g.within(R)];S=[]
    for c,p in cars:
        a=np.array(sh.get_coordinates(sh.shortest_line(sh.Point(c),street))[1]);L_=hypot(*(a-c))
        if not 4<L_<13:continue
        d=(a-c)/L_;m=np.array([-d[1],d[0]])
        for w in (-.82,.82):
            for o in (0,.24*rng.choice([-1,1])):
                q=[c+d*v+m*(w+o*min(1,v/5)+.06*sin(v*1.3+o*9)) for v in np.arange(2.2,L_+.5,.3)]
                if len(q)>2:S.append(sh.LineString(q).buffer(.09,cap_style=2))
    for c,p in cars:                                                                          # people walk from the car door to the pavement
        a=np.array(sh.get_coordinates(sh.shortest_line(sh.Point(c),street))[1]);L_=hypot(*(a-c))
        if not 4<L_<13:continue
        d=(a-c)/L_;m=np.array([-d[1],d[0]]);sg=rng.choice([-1,1])
        for j,v in enumerate(np.arange(.2,L_-1.,.58)):
            q=c+d*(v+.05*rng.random())+m*(sg*(1.32+.12*sin(v*.9))+(.12 if j%2 else -.12));an=np.linspace(0,2*pi,9)[:-1]
            S.append(sh.Polygon(q+np.outer(np.cos(an)*.17,d)+np.outer(np.sin(an)*.075,m)))
    if S:
        g=sh.union_all(S).difference(P.swept.buffer(.02)).difference(sh.union_all([h for p,h in t._rows('房子') if h.distance(R)<1]))
        pv=sh.union_all([side,street]);sh.prepare(pv);tri=st._triangles(g,.35);st._geometry('SandRoad',st._xyz(tri,lambda x,y:np.where(sh.contains(pv,sh.points(x,y)),walk(x,y),z(x,y))+.028),'a9bacb')
    return len(feet)

def shelter(t,P,g):
    """open timber shelter for a few homes: every bay level at its own piece of street, roof over two bays, snow slides to the back"""
    l=L(g);W=g['一格宽'];z=g['地面'];v0,v1=0.,5.9;w=Frame(key='Timber');s=Frame(key='Stone');c=Frame(key='Kerb');k=len(z);n0=-k*W/2
    for i in range(k):
        a,b=n0+i*W,n0+(i+1)*W;hi=z[i]
        back=max(float(np.max(t._sample(P.raw,*np.array([l.q(n,v1+.9) for n in np.linspace(a,b,7)]).T))),hi+.45);back=min(back,hi+1.5)
        box(s,l,a,b,v1,v1+.35,hi-.8,back+.12,STONE);box(c,l,a-.02,b+.02,v1-.05,v1+.4,back+.12,back+.24,SNOW)
        if i:box(s,l,a-.09,a+.09,v0+.3,v1,min(z[i-1],hi)-.4,max(z[i-1],hi)+.12,'b3aea6')
        box(w,l,a+.45,b-.45,v1-.75,v1-.55,hi,hi+.16,DARK)                                        # wheel stop
    fl=Frame(key='Stone')
    for i in range(k):box(fl,l,n0+i*W+.05,n0+(i+1)*W-.05,v0+.45,v1,z[i]-.3,z[i]+.03,'8f9091')
    for e,zz in ((n0,z[0]),(n0+k*W,z[-1])):
        box(s,l,e-.15,e+.15,v0+.5,v1+.35,zz-1.2,zz+.5,STONE);box(c,l,e-.18,e+.18,v0+.5,v1+.35,zz+.5,zz+.6,SNOW)
    for i in range(0,k,2):
        a,b=n0+i*W,n0+(i+2)*W;h=max(z[i:i+2]);lo=min(z[i:i+2]);fr,bk=h+3.05,h+2.6                   # front eave high, roof falls to the back
        for n in (a+.1,b-.1):
            zz=z[i] if n<(a+b)/2 else z[i+1]
            for v in (v0+.45,v1+.1):box(w,l,n-.1,n+.1,v-.1,v+.1,zz-.1,fr-.1 if v<2 else bk+.05,DARK)
            for d in (-1,1):
                nn=n+d*.75
                if a<nn<b:w.rod((*l.q(n,v0+.45),fr-1.),(*l.q(nn,v0+.45),fr-.16),.06,DARK)
        box(w,l,a-.15,b+.15,v0+.35,v0+.55,fr-.2,fr,DARK);box(w,l,a-.15,b+.15,v1,v1+.2,bk-.12,bk+.06,DARK)
        Z=lambda v:fr+(bk-fr)*(v-v0-.45)/(v1-.35)
        def slab(fm,n1,n2,va,vb,lo_,hi_,col,solid=False):
            A=[(*l.q(n,v),Z(v)+lo_) for n,v in ((n1,va),(n2,va),(n2,vb),(n1,vb))];B=[(x,y,q-lo_+hi_) for x,y,q in A];fm.q(*B,col,solid);fm.q(*A[::-1],col)
            for j in range(4):fm.q(A[j-1],A[j],B[j],B[j-1],col)
        for n in np.arange(a+.2,b,.75):slab(w,n-.05,n+.05,v0-.35,v1+.75,0,.14,DARK)
        slab(w,a-.3,b+.3,v0-.45,v1+.85,.14,.2,'6b4736',True);slab(c,a-.27,b+.27,v0-.38,v1+.8,.2,.46,SNOW,True)
        lamp=Frame(key='PorchLight');box(lamp,l,(a+b)/2-.12,(a+b)/2+.12,v0+.6,v0+.8,fr-.4,fr-.2,'ffdf9f',False)
    f=[rect(l,n0-.1,n0+k*W+.1,v0,v1+.2)];return f[0]
