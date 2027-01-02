"""Mountainside houses. Terraces and rain gutters follow the actual perimeter."""
from math import atan2,ceil,cos,pi,sin,tau
from random import Random
import shapely as sh
from shapely.geometry import Point,Polygon
from mesh import Frame,shade
from architecture import layer,landing,free
from _reg_streets import lamp

COPPER='7fa596'
TILE=('7f93a8','8c8fa6','7c9a9b')
WASH=('f1ebe1','ecd9cf','d9e0e6','e3d9e6','efe4d0')


def orient(i,p):
    i['bays']=[]
    if p['parts'][0]['roof']not in ('dome','cone','round'):return
    a=p['parts'][0]
    ang=a['angle']
    if p.get('door'):
        x,y=p['door']
        ang=atan2(y-a['y'],x-a['x'])-pi/2
    f=Frame(a['x'],a['y'],i['base'],ang,'Timber').sub(0,a['w']/2)
    i.update(f=f,width=1.344 if i['shop'] else 1.117,left=-2.136,right=2.136)


def lancet(f,w,h,tone,door=False):
    """An arched head in stone. A solid return closes the curved wall reveal."""
    s=w/2
    top=h-s
    rim=.118 if door else .088
    q=layer(f,'Stone')
    t=layer(f,'Paint' if door else 'Windows')
    for j in range(-1,10):
        if j==-1:
            t.q((-s,.065,0),(-s,.065,top),(s,.065,top),(s,.065,0),tone,door)
            for sign in (-1,1):
                q.b(sign*(s+.5*rim),-.026,top*.5,rim,.311,top,'c7c3b7')
            continue
        def at(u,r,y):return r*cos(u*pi/10),y,top+r*sin(u*pi/10)
        t.tri((0,.065,top),at(j,s,.065),at(j+1,s,.065),tone,door)
        q.q(at(j,s,.122),at(j+1,s,.122),at(j+1,s+rim,.122),at(j,s+rim,.122),'b5b2ac')
        q.q(at(j,s+rim,.122),at(j+1,s+rim,.122),at(j+1,s+rim,-.166),at(j,s+rim,-.166),'a7a39b')
        q.q(at(j,s,.122),at(j+1,s,.122),at(j+1,s,.058),at(j,s,.058),'948f88')
    if door:
        t.b(0,.081,(top+.116)/2,.018,.013,top+.116,shade(tone,.732))
        for i in (-1,1):
            t.b(.256*w*i,.082,.877,.025,.013,1.747,shade(tone,.745))
        layer(f,'Iron').rod((s*.517,.086,1.004),(s*.517,.169,1.004),.062,'c39347',n=6)
    else:
        q.b(0,.088,h*.5,.039,.042,h,'e2ddca')
        q.b(0,.095,top,w,.038,.038,'e2ddca')
        q.b(0,.006,-.042,w+.327,.334,.092,'b5b3af')


def bell(f,k,points,record=True):
    q=layer(f,'Iron')
    tone=('ae7550','ca9f57','608f89','986943')[k%4]
    q.rod((0,-.291,.127),(0,0,.127),.024,'816648',n=4)
    q.rod((0,0,.127),(0,0,.013),.011,'725537',n=4)
    q.rod((0,0,0),(0,0,.054),.119,tone,.042,n=7)
    for j in range(4):
        t=q.sub(0,0,0,j*pi/2)
        t.rod((0,.072,0),(0,.072,-.183-.046*sin(j+k)),.022,tone,n=5)
    q.rod((0,0,0),(0,0,-.285),.007,'695035',n=4)
    q.b(0,0,-.299,.049,.021,.09,'d4ab64')
    if record:points.append([k,*q.at(0,0),-q.s,q.c])


def cistern(f,h,side):
    q=f.sub(side*1.294,.478,key='Stone')
    q.rod((0,0,0),(0,0,.692),.304,'aaa9a0',.363,n=12,solid=True)
    q.rod((0,0,.673),(0,0,.752),.397,'c9c8bb',n=12)
    layer(q,'Timber').rod((0,0,.752),(0,0,.795),.367,'906943',n=12)
    q.b(0,0,.837,.234,.071,.081,'694833')
    t=layer(q,'Iron')
    t.rod((0,-.189,.766),(0,-.289,.927),.05,COPPER,n=7)
    t.rod((0,-.289,.927),(0,-.289,h-.183),.05,COPPER,n=7)
    t.rod((0,-.289,h-.183),(0,-.484,h),.05,COPPER,n=7)
    for b in (1.178,2.329):t.rod((0,-.524,b),(0,-.242,b),.038,'927655',n=4)


def cap(poly,f,h,H,round_top,c,k,chimes):
    """A shallow bell-shaped slate profile terminating at a patinated channel."""
    outline=sh.orient_polygons(poly.buffer(.355,quad_segs=2).simplify(.059),exterior_cw=True)
    xy=list(outline.exterior.coords)[:-1]
    cx,cy=outline.centroid.coords[0]
    def ring(s,b):
        return [(cx+s*(x-cx),cy+s*(y-cy),b)for x,y in xy]
    copper=layer(f,'Iron')
    bottom=ring(1,h-.053)
    old=ring(1,h+.079)
    for j in range(len(xy)):
        copper.q(old[j-1],bottom[j-1],bottom[j],old[j],COPPER)
        copper.tri(bottom[j-1],bottom[j],(cx,cy,h-.044),'717a7a')
        if k==13 and j%2==0:
            x,y=xy[j]
            bell(Frame(x,y,f.h+h-.171,atan2(y-cy,x-cx)-pi/2),k+j,chimes,False)
    n=8 if round_top else 6
    for m in range(1,n+1):
        t=m/n
        row=ring(cos(t*pi/2)if round_top else 1-t,
                 h+.076+(H-h-.076)*(sin(t*pi/2) if round_top else t**1.183))
        col=shade(c,1+.044*sin(3.76*m))
        for j in range(len(xy)):
            if m==n:f.tri(old[j-1],row[j],old[j],col)
            else:f.q(old[j-1],row[j-1],row[j],old[j],col)
        old=row
    copper.rod((cx,cy,H-.171),(cx,cy,H+.087),.137,COPPER,.033,n=7)


def plot(f,p):
    q=f.sub(0,.23,key='Stone')
    q.b(0,0,.177,1.327,.447,.349,'a69e89')
    layer(q,'Timber').b(0,0,.347,1.234,.395,.041,'614a33')
    leaf=layer(q,'Shrubs')
    for i in range(5):
        for s in (-1,1):
            x=(i-2)*.221
            leaf.tri((x-.098,0,.336),(x+.101,0,.352),(x,.168*s,.589+.096*cos(p+i)),
                     '859e4f' if s>0 else '687c40')


def build(p,g,levels,z,info,chimes):
    k=p['id']
    base,n,h,total,_=levels[k]
    rng=Random(97*k)
    tone=rng.choice(TILE)
    first=info['f']
    up=n==2 and p['kind']=='cloud' and k!=15
    tall=p['kind']=='tower'
    col=rng.choice(WASH)
    for a,part in enumerate(sh.get_parts(g)):
        round_top=p['parts'][min(a,len(p['parts'])-1)]['roof'] in ('dome','round')
        r=part.minimum_clearance
        poly=sh.orient_polygons(part.buffer(-.643).buffer(.643,quad_segs=3).simplify(.065),exterior_cw=True)
        if poly.geom_type!='Polygon':poly=part
        f=Frame(h=base,key='Walls')
        for story in range(n):
            b=story*3
            end=h if story==n-1 else b+3.
            if story and up:
                f.flat(poly,b,'c9c6b3')
                poly=sh.orient_polygons(poly.buffer(-.696).simplify(.05),exterior_cw=True)
            ring=list(poly.exterior.coords)
            curb=b if story else .486
            for l,u in zip(ring,ring[1:]):
                if not story:
                    low=min(-.626,z(*l)-base-.278,z(*u)-base-.278)
                    layer(f,'Stone').q((*l,low),(*l,curb),(*u,curb),(*u,low),'a7a39b',True)
                f.q((*l,curb),(*l,end),(*u,end),(*u,curb),col,True)
                if tall and story%2==0:
                    layer(f,'Stone').q((*l,b+.328),(*l,b+.462),(*u,b+.462),(*u,b+.328),'b9b3a8')
            count=max(3,round(poly.length/(3.772 if not tall else 5.316)))
            for j in range(count):
                s=poly.length*(j+.41)/count
                v=poly.exterior.interpolate(s)
                l,u=(poly.exterior.interpolate((s+off)%poly.length)for off in (-.34,.34))
                q=Frame(v.x,v.y,base+b,atan2(u.y-l.y,u.x-l.x),'Stone')
                if not story and v.distance(Point(first.x,first.y))<2.341:continue
                if not free(q,0,.51,k):continue
                lancet(q.sub(0,0,1.031),.69 if not tall else .601,1.104,'7c8d89')
                if up and story and (j+k)%3==0:plot(q,k)
        cap(poly,layer(f,'Roofs'),h,total,round_top,tone,k,chimes)
    if p['kind']=='silo':return
    lancet(first,info['width'],2.31,info['color'],True)
    landing(first,info['width'],z)
    bell(first.sub(-.968,.262,2.15),k,chimes)
    lamp(first.sub(.924,.041,2.047),'ffdc94')
    cistern(first,3 if up else h,1)
    for edge,rows in info['reserved'].items():
        for _,_,aux in rows:
            if aux:
                u,v=edge.coords
                q=Frame(*u,base,atan2(v[1]-u[1],v[0]-u[0])).sub(aux[1],0)
                lancet(q,aux[2],2.13,info['color'],True)
                landing(q,aux[2],z,back=True)

def fog_collector(nets,z):
    for net in nets:
        a,b,c,d=net['边']
        x,y=Polygon(net['边']).centroid.coords[0]
        f=Frame(x,y,z(x,y)+net['底'],atan2(b[1]-a[1],b[0]-a[0]),'Timber')
        L=Point(a).distance(Point(b))
        D=Point(b).distance(Point(c))
        H=net['顶']-net['底']
        w=L/2-.068
        t=layer(f,'Stone')
        for s in (-1,1):
            f.rod((s*w,0,-.494),(s*w,0,H),.077,'80634a',.054,7,True)
            t.b(0,s*(D/2-.046),.177,L-.23,.088,.391,'a8a498',True)
            t.b(s*(w-.109),0,.179,.098,D,.387,'a8a498')
        layer(f,'Paint').b(0,0,.261,L-.387,D-.116,.036,'81b0b3')
        for h in (.564,H-.098):
            f.rod((-w,0,h),(w,0,h),.027,'9e825f',n=5)
        strands=layer(f,'Paint')
        for j in range(1,39):
            x=w*(2*j/39-1)
            strands.q((x-.007,0,.566),(x-.007,0,H-.113),(x+.007,0,H-.113),(x+.007,0,.566),net['颜色'])
            if j%4==0:
                u=.51+.043*sin(j*3.8)
                strands.rod((x,0,.556),(x,0,u),.014,'a1cbd2',.019,5)
        for j in range(1,25):
            y=.571+(H-.681)*j/25
            strands.q((-w,0,y),(w,0,y),(w,0,y+.012),(-w,0,y+.012),net['颜色'])
