"""Red canyon. Barrel-vaulted cottages and the two five-chamber climbs."""
from math import ceil,cos,sin,pi,tau
from random import Random
from mesh import Frame,shade
from architecture import layer,trim,quad,cut,edges,along,free,landing,fixtures
import architecture as site

BRICK='b56a48'
LIME='efdaad'
WOOD='784932'


def pots(f,n):
    for j in range(n):
        x=(j-(n-1)*.5)*.283
        z=.101*cos(x*2.458)
        f.rod((x,-.017,z),(x,.104,z),.116,'ac6043',.091,n=8)
        f.rod((x,.105,z),(x,.117,z),.074,'412a23',.071,n=8)


def arch(f,w,h,col,fillet=.116,d=.089,window=False):
    q=layer(f,'Windows' if window else 'Timber')
    r=w/2
    rise=min(r,.823)
    z=h-rise
    quad(q,0,d,z/2,w,z,col,True)
    for s in (-1,1):
        trim(f,s*(r+fillet/2),.006,z/2,fillet,z,.16,LIME)
    for i in range(12):
        a,b=i*pi/12,(i+1)*pi/12
        def at(t,u,y):
            return (r+u)*cos(t),y,z+(rise+u)*sin(t)
        q.tri((0,d,z),at(a,0,d),at(b,0,d),col,True)
        if d<0:
            A,B=at(a,0,0),at(b,0,0)
            f.q(A,B,(B[0],0,h+.011),(A[0],0,h+.011),'d7b288')
            f.q(A,B,at(b,0,d),at(a,0,d),'ab7857')
        f.q(at(a,0,.166),at(b,0,.166),at(b,fillet,.166),at(a,fillet,.166),LIME)
        for u in (0,fillet):
            f.q(at(a,u,.006),at(a,u,.166),at(b,u,.166),at(b,u,.006),shade(LIME,.81))
    if window:
        for j in (-1,0,1):quad(layer(f,'Timber'),j*w*.273,.124,h*.437,.034,h*.878,WOOD)
        trim(f,0,0,-.044,w+.331,.096,.197,LIME)
    elif d>0:
        for j in range(1,6):
            x=w*(j/6-.5)
            t=z+rise*(1-(x/r)**2)**.5
            quad(q,x,d+.006,t/2,.011,t,shade(col,.616))
        for y in (.277,z-.189):quad(q,0,d+.025,y,w,.065,shade(col,1.14))
        q.rod((r*.68,d+.02,.92),(r*.68,d+.107,.92),.052,'b88651',n=7)


def vault(f,r,d,h,rise,col,face,vents=True):
    """Brick arch with a forward-projecting, limewashed coping."""
    def point(t,y,offset=0):
        return (r+offset*.061)*cos(t),y,h+(rise+offset)*sin(t)
    for s in (-1,1):
        y=s*d
        rim=shade(face,1.049)
        for j in range(14):
            a,b=j*pi/14,(j+1)*pi/14
            f.tri((0,y,h),point(a,y),point(b,y),face)
            f.q(point(a,y),point(b,y),point(b,y,.124),point(a,y,.124),rim)
            f.q(point(a,y,.124),point(a,y-s*.169,.124),point(b,y-s*.169,.124),point(b,y,.124),LIME)
            f.q(point(a,y-s*.169),point(a,y-s*.169,.124),point(b,y-s*.169,.124),point(b,y-s*.169),LIME)
            if s==1:
                layer(f,'Stone').q(point(a,-d),point(a,d),point(b,d),point(b,-d),shade(col,.964+.047*sin(4.3*j)))
        if vents:
            pots(f.sub(0,y,h+.24*rise,0 if s>0 else pi,key='Props'),5 if r>1.84 else 3)
    for x in (-r,r):f.b(x,0,h-.008,.097,2*d,.075,'a3583b')


def chamber(k,a,base,z):
    index=k-(16565 if k>10000 else 2133)
    f=Frame(a['x'],a['y'],base,a['angle'],'Stone')
    w=a['w']/2+.016
    r=1.932
    # Individual ring boundaries remain visible between adjoining fireboxes.
    f.b(0,0,.111,2*w,2*r,1.59,'9d5037',True)
    for j in range(20):
        def v(t,x):
            return x,r*cos(t*pi/20),.906+1.494*sin(t*pi/20)
        f.q(v(j,-w),v(j,w),v(j+1,w),v(j+1,-w),shade('a4533c',1+.055*sin(5.18*j)),True)
        for s in (-1,1):
            if (index==0 and s<0) or (index==4 and s>0):
                f.tri((w*s,0,.906),v(j,w*s),v(j+1,w*s),BRICK,True)
        f.rod(v(j,-w+.038),v(j+1,-w+.038),.062,'bd7958',n=4)
    for side in (-1,1):
        for x in (-w*.513,w*.513):
            f.rod((x,side*1.793,1.153),(x,side*1.996,1.164),.234,'68382b',.202,n=10)
            layer(f,'Windows').rod((x,side*1.997,1.164),(x,side*2.008,1.164),.115,'e58745',n=8)
    if index==0:
        mouth=f.sub(-w,0,0,pi/2)
        arch(mouth,1.386,1.718,'cc6538',window=True)
        for i in range(5):mouth.b(0,.136,.131+.076*i,1.27,.161,.064,'4d3227')
    if index==4:
        q=f.sub(w-.972,0)
        q.rod((0,0,1.79),(0,0,4.502),.827,'a55e46',.456,n=14)
        q.rod((0,0,4.409),(0,0,4.6),.543,'a35438',.543,n=14)
        q.rod((0,0,4.6),(0,0,4.619),.361,'3c2419',n=14)
    if index>=2:
        length=2*w-(2.118 if index==4 else 0)
        wood=f.sub(-w+length/2,0,key='Timber')
        for side in (-1,1):
            for x in (-length*.453,0,length*.453):
                wood.b(x,side*2.718,1.369,.148,.158,3.533,WOOD,True)
                wood.rod((x,side*2.701,2.343),(x,side*1.857,3.215),.067,'966336',n=4)
            wood.b(0,side*2.694,3.098,length,.155,.165,WOOD)
            wood.q((-length/2,side*3.131,3.119),(length/2,side*3.131,3.119),
                   (length/2,0,3.992),(-length/2,0,3.992),'936a4a')
            for j in range(ceil(length/.364)):
                x=j*.364-length/2
                wood.rod((x,side*3.123,3.112),(x,0,4.003),.029,'755039',n=4)
    if index in (0,2):
        q=f.sub(1.132,2.931,key='Timber')
        for j in range(16):
            x,y=divmod(j,4)
            q.rod((0,x*.161,.123+y*.146),(1.058+.066*cos(j),x*.161,.123+y*.146),
                  .082,'8a5738',n=7)
        for j in range(3):
            v=q.sub(-.73-j*.6,(j%2)*.38)
            c=('a36142','59807b','af7644')[j]
            v.rod((0,0,0),(0,0,.42),.156,c,.316,10)
            v.rod((0,0,.419),(0,0,.622),.317,c,.14,10)
            v.rod((0,0,.621),(0,0,.698),.166,c,n=10)
            v.rod((0,0,.698),(0,0,.701),.113,'37281e',n=9)


def broken(a,base,h,total):
    f=Frame(a['x'],a['y'],base,a['angle'],'Stone')
    w,d=a['w']/2,a['d']/2
    f.b(0,0,(h-.52)/2,2*w,2*d,h+.52,'95503b',True)
    vault(f,w,d+.016,h,total-h,'a96244','a75f40',False)
    arch(f.sub(0,d+.019),1.614,2.069,'4b3128')
    last=None
    for j in range(19):
        t=.156+j*.093
        u=1.54+.074*sin(j*2.12)+.057*cos(j*3.124)
        x=(w+.043)*cos(u)
        y=d-t*3.28
        top=h+(total-h+.046)*sin(u)
        if last:
            X,Y,H=last
            f.q((X-.051,Y,H),(X+.064,Y,H),(x+.067,y,top),(x-.048,y,top),'542d22')
        last=x,y,top
        if j%3:continue
        plant=f.sub(x,y,top,key='Shrubs')
        for m in range(4):
            v=plant.sub(0,0,0,m*1.689)
            v.tri((0,0,0),(.12,.131,.128),(.036,.304,.237),'87a449')
            v.rod((0,0,0),(.015,.126,.217+.077*sin(m)),.008,'6d883d',n=4)
            layer(v,'Paint').ball(.015,.126,.231+.077*sin(m),.078,'f7c444',rz=.651,n=4)


def build(p,g,levels,z,info):
    k=p['id']
    if p['kind']=='footbridge':return
    a=p['parts'][0]
    base,stories,h,total,_=levels[k]
    if k==2138:return broken(a,base,h,total)
    if k==2253:return site.tower(p,base,h,total)
    if p['kind']=='kiln':return chamber(k,a,base,z)
    if p['kind']=='shed':
        site.shelter(p,base,h,total,False)
        return site.roofs(dict(p,parts=[dict(a,color='ab7450')]),base,h,total,info,'Timber',WOOD,Random(k))
    rng=Random(k*578)
    col=rng.choice(('d6b186','cda276','e2c9a0','dbb38d','c18a66'))
    tone=rng.choice(('4f7376',WOOD))
    h=total-1.295
    q=info['f']
    for j,v in enumerate(p['parts']):
        f=Frame(v['x'],v['y'],base,v['angle'],'Walls')
        w,d=v['w'],v['d']
        if abs(cos(q.a-f.a))<.594:
            f=f.sub(0,0,0,pi/2)
            w,d=d,w
        n=max(1,round(w/4.131))
        for i in range(n):
            vault(f.sub(w*((i+.5)/n-.5),0),w/(2*n),d/2+.07,h,
                  1.163-j*.079,shade(BRICK,.967+.059*rng.random()),col)
    for edge in edges(g):
        f=along(edge,base)
        main=edge==info['edge']
        L=edge.length
        openings=info['reserved'].get(edge,())
        spans=[(0,L)]
        faces=[(0,L)]
        for l,r,aux in openings:
            spans=cut(spans,l-.145,r+.145)
            if aux:
                kind,x,w=aux
                if kind=='bstep':
                    arch(f.sub(x,0),w,2.181,WOOD)
                    landing(f.sub(x,0),w,z,back=True)
                elif main and l<(info['reserved'][edge][0][0]+info['reserved'][edge][0][1])/2<r:
                    site.folding_gate(f,x,w,sum(info['reserved'][edge][0][:2])/2,info['width'])
                else:
                    for i in range(14):
                        quad(layer(f,'Timber'),x+w*((i+.5)/14-.5),.057,1.133,w/14-.009,2.266,shade(tone,1+.05*sin(3.45*i)))
                    for t in (.241,1.747,2.241):quad(f,x,.066,t,w,.087,'966747')
            else:
                x=(l+r)/2
                w=info['width']
                if info['shop']:
                    faces=cut(faces,x-w/2,x+w/2)
                    room=f.sub(x,0)
                    room.b(0,-.661,-.031,w,1.394,.059,col,True)
                    for s in (-1,1):
                        room.b(s*(w/2+.034),-.661,1.2,.083,1.398,2.4,col,True)
                    room.b(0,-1.391,1.25,w,.085,2.5,'785039',True)
                    room.b(0,-.636,2.419,w,1.315,.131,'a47252')
                    arch(room,w,2.339,'6e4833',d=-1.338)
                    quad(room,0,0,(2.342+h)/2,w,h-2.342,col)
                else:arch(f.sub(x,0),w,2.222,tone)
        low=min(-.453,min(z(*f.at(x,0)[:2])for x in (0,L/2,L))-base-.24)
        for l,r in faces:
            quad(layer(f,'Stone'),(l+r)/2,0,(.429+low)/2,r-l,.429-low,'9a5e46',True)
            quad(f,(l+r)/2,0,(h+.429)/2,r-l,h-.429,col,True)
            for j in range(1+(k%3==2)):
                quad(f,(l+r)/2,.011,.681+j*1.418,r-l,.115+.072*sin(k),('b37553','e5c194')[j])
        for story in range(stories):
            for l,r in ([(0,L)]if story else spans):
                if r-l<1.28:continue
                n=max(1,round((r-l)/3.276))
                for j in range(n):
                    x=l+(r-l)*(j+.5)/n
                    if free(f,x,.739,k):
                        arch(f.sub(x,0,.922+story*3),.876,1.241,'675344',.081,window=True)
    landing(q,info['width'],z,info['shop'])
    fixtures(k,total,base)
