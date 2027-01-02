"""Old city perimeter, the three city gates and the eight surveyed house arches."""
from math import atan2, ceil, cos, dist, pi, sin, tau
from pathlib import Path
import json

from mesh import Frame, shade

STONE='a89d8a'
BASE='8f8878'
CAP='beaf96'
LIGHT='d2c2a6'
DARK='67594d'
SIDES=(-1,1)


def _features(D,stem):
    for f in json.loads((D/'地图'/(stem+'.geojson')).read_bytes())['features']:
        yield f['properties'],f['geometry']['coordinates']


def _mean(a,b):
    return tuple((x+y)*.5 for x,y in zip(a,b))


def _maximum(f,z,r,d):
    nx,ny=ceil(r*5),ceil(d*5)
    return max(z(*f.at(x*r/nx,y*d/ny)[:2]) for x in range(-nx,nx+1) for y in range(-ny,ny+1))


def _vault(f,r,d,rise,top,ring,count):
    """A segmental stone arch. The springing line is the bottom of the mesh."""
    def underside(x):
        return rise*(1-(x/r)**2)
    for i in range(count):
        a,b=r*(2*i/count-1),r*(2*(i+1)/count-1)
        u,v=underside(a),underside(b)
        f.q((a,-d,u),(a,d,u),(b,d,v),(b,-d,v),shade(BASE,.868+.038*(i%3)),True)
        for s in SIDES:
            y=s*d
            f.q((a,y,u),(b,y,v),(b,y,top),(a,y,top),STONE)
            # Deliberately separate the projecting voussoirs from their mortar.
            x,w=a+.012,b-.012
            z,t=underside(x),underside(w)
            keystone=i==count//2
            h=ring*(1.395 if keystone else 1.)
            out=y+s*(.119 if keystone else .069)
            c=LIGHT if keystone else shade(CAP,.928+.037*((7*i)%5))
            f.q((x,out,z),(w,out,t),(w,out,t+h),(x,out,z+h),c)
            f.q((x,out,z),(w,out,t),(w,y,t),(x,y,z),BASE)
            f.q((x,out,z+h),(w,out,t+h),(w,y,t+h),(x,y,z+h),CAP)
            for xx,zz in ((x,z),(w,t)):
                f.q((xx,out,zz),(xx,y,zz),(xx,y,zz+h),(xx,out,zz+h),BASE)
    for s in SIDES:
        f.q((s*r,-d,0),(s*r,d,0),(s*r,d,top),(s*r,-d,top),BASE,True)
    f.b(0,0,top-.066,2*r,2*d+.154,.156,CAP)


def _room(f,r,d,index):
    tone=('d6cab4','cdbfa6','bf9277','d6c3a4')[index%4]
    tile=('8f6a52','9a7058','86807a')[index%3]
    f.b(0,0,1.473,2*r,2*d,2.968,tone)
    for s in SIDES:
        y=s*(d+.092)
        f.b(0,y,.137,2*r,.185,.213,DARK)
        f.b(0,y,2.86,2*r,.241,.145,DARK)
        f.q((-r,0,3.88),(r,0,3.88),(r,y*1.113,2.93),(-r,y*1.113,2.93),tile)
        f.b(0,y*1.113,2.897,2*r,.105,.111,tile)
        n=max(2,round((2*r-2.11)/2.825))
        for j in range(n):
            x=(2*j+1-n)*(r-.843)/n
            q=f.sub(x,y,1.511)
            q.b(0,0,0,1.133,.199,1.466,LIGHT)
            q.b(0,.101*s,0,.927,.111,1.244,'483e36')
            glass=q.sub(0,0,0,key='Windows')
            for a in SIDES:
                for b in SIDES:
                    glass.b(.213*a,.159*s,b*.289,.362,.027,.506,'668092')
                c=('4f6352','7c4238','566a7a')[(index+j)%3]
                q.b(a*.774,.039*s,0,.422,.088,1.321,c)
                for h in (-.415,.42):
                    q.b(a*.774,.084*s,h,.415,.033,.095,shade(c,.72))
            q.b(0,.083*s,-.741,1.306,.346,.148,CAP)
        for i in range(int(2*r)):
            f.b(-r+.433+i,y,.013,.114,.263,.285,DARK)
    f.b(0,0,3.881,2*r,.197,.087,shade(tile,.81))


def _arch(item,z,index):
    a,b,c,d=item['边']
    p,q=_mean(a,b),_mean(c,d)
    f=Frame(*_mean(p,q),0,atan2(q[1]-p[1],q[0]-p[0]),'Stone')
    r,depth=dist(p,q)/2,dist(a,b)/2
    # Especially on 石砖街, the uphill end is much higher than the centre.
    h=_maximum(f,z,r,depth+.144)
    g=f.sub(0,0,h+item['底']+.049)
    _vault(g,r,depth,1.298,1.845,.321,2*int(r/.56)+1)
    if item['顶']>6:
        _room(g.sub(0,0,1.858,key='Props'),r,depth,index)
    return [item['街'],f.x,f.y,g.h,item['顶']>6]


def _wall_strip(f,left,right,length,width,c,solid=False):
    # Ends overlap only at wall bends, under tower footprints or in the coping.
    x,u=0.,length
    y=width/2
    A,B=left
    C,D=right
    for s in SIDES:
        f.q((x,y*s,A),(u,y*s,C),(u,y*s,D),(x,y*s,B),c,solid)
    f.q((x,-y,B),(u,-y,D),(u,y,D),(x,y,B),shade(c,1.068),solid)
    for i,j,k in ((x,A,B),(u,C,D)):
        f.q((i,-y,j),(i,y,j),(i,y,k),(i,-y,k),shade(c,.89),solid)


def _curtain(points,z,towers):
    points=list(points)
    # Tower centres sit around 5.8 metres from the wall endpoints. Continue
    # the ends a little way into masonry to close the joints on oblique runs.
    for i in (0,-1):
        x,y=points[i]
        u,v=min(towers,key=lambda p:dist(p,(x,y)))
        if dist((u,v),(x,y))<6.1:
            points[i]=x+.31*(u-x),y+.31*(v-y)
    for a,b in zip(points,points[1:]):
        f=Frame(*a,0,atan2(b[1]-a[1],b[0]-a[0]),'Stone')
        length=dist(a,b)
        if a!=points[0]:
            f=f.sub(-.109,0)
            length+=.109
        if b!=points[-1]:
            length+=.109
        h,k=z(*a)+7.22,z(*b)+7.22
        def crest(x):
            return h+(k-h)*x/length
        # Sample the two edges too. On the harbour slope the toe is much
        # lower than the centreline, even over the width of a single stone.
        floor=min(z(*f.at(i*length/ceil(length),j)[:2]) for i in range(ceil(length)+1) for j in (-1.12,0,1.12))-.277
        _wall_strip(f,(floor,h),(floor,k),length,2.06,STONE,True)
        _wall_strip(f,(floor,h-6.21),(floor,k-6.21),length,2.28,BASE)
        _wall_strip(f,(h-.361,h-.164),(k-.361,k-.164),length,2.23,'827664')
        _wall_strip(f,(h-.169,h+.111),(k-.169,k+.111),length,2.41,CAP)
        n=max(1,round(length/1.874))
        for j in range(n):
            x=(j+.5)*length/n
            f.b(x,0,crest(x)+.389,1.019,1.994,.684,shade(STONE,1.+.039*(j%3)))
            f.b(x,0,crest(x)+.763,1.084,2.081,.134,CAP)


def _tower(f,shape,z):
    # Round in the north, square in the east, octagonal in the west.
    n={'旧城北门':16,'旧城东门':4,'旧城西门':8}[shape]
    def block(h,top,r,c,solid=False):
        if n==4:
            f.b(0,0,(h+top)/2,2*r,2*r,top-h,c,solid)
        else:
            f.rod((0,0,h),(0,0,top),r,c,n=n,solid=solid)
    low=min(z(*f.at(3.15*cos(i*pi/8),3.15*sin(i*pi/8))[:2]) for i in range(16))-f.h-.52
    block(low,1.3,3.236,BASE,True)
    block(1.28,11.556,3.019,STONE,True)
    for h,r,t,c in ((1.24,3.311,.216,CAP),(7.467,3.117,.239,CAP),(10.324,3.199,.241,BASE),
                    (10.551,3.436,.254,CAP),(10.788,3.302,1.473,STONE),(12.254,3.481,.201,CAP)):
        block(h,h+t,r,c)
    for j in range(n if n<=8 else 8):
        a=j*pi/4+pi/8 if n!=4 else j*pi/2
        for h in (4.433,9.011):
            r=3.013 if n==4 else 2.783 if n==8 else 2.989
            q=f.sub(r*cos(a),r*sin(a),h,a)
            q.b(0,0,0,.172,.49,1.375,BASE)
            q.b(.091,0,.049,.061,.215,1.125,'383535')
            q.b(.083,0,-.641,.249,.585,.139,CAP)
    if n==4:
        for i in range(5):
            for s in SIDES:
                f.b(s*2.88,(i-2)*1.427,12.791,.871,.784,.869,STONE)
                if i not in (0,4):
                    f.b((i-2)*1.427,s*2.88,12.791,.784,.871,.869,STONE)
    else:
        f.rod((0,0,12.447),(0,0,12.691),3.675,DARK,n=n)
        f.rod((0,0,12.648),(0,0,16.729),3.699,'8f6450' if n==16 else '786558',.192,n=n)
        f.rod((0,0,16.714),(0,0,17.566),.134,'645944',.018,n=8)


def _gate(name,xy,z):
    # Road tangent, measured over four metres across the marker. The walls
    # terminate 2.6 m behind it. Keep both 3 m sidewalks under the span.
    a={'旧城北门':2.697925,'旧城东门':-1.60076,'旧城西门':1.606204}[name]
    f=Frame(*xy,0,a,'Stone').sub(0,2.6)
    h=_maximum(f,z,8.3,2.22)
    q=f.sub(0,0,h)
    for s in SIDES:
        _tower(q.sub(s*11.549,0),name,z)
    g=q.sub(0,0,4.596)
    _vault(g,9.827,2.13,3.473,4.785,.693,31)
    g.b(0,0,4.864,19.066,4.486,.228,CAP)
    for s in SIDES:
        g.b(0,s*1.948,5.263,18.21,.604,.594,STONE)
        for i in range(-4,5):
            g.b(i*1.991,s*1.948,5.824,1.183,.642,.644,STONE)
            g.b(i*1.991,s*1.948,6.158,1.256,.738,.136,CAP)
    return [name,*xy,h,a]


def build(D,topo):
    D=Path(D)
    if D.name!='旧城区':
        return {}
    props=json.loads((D/'地图'/'街上的造型.json').read_bytes())['东西']
    towers=[(p['parts'][0]['x'],p['parts'][0]['y']) for p,_ in _features(D,'房子') if p['kind']=='tower']
    walls=[line for p,line in _features(D,'线状物') if p['kind']=='wall']
    for line in walls:
        _curtain(line,topo.z,towers)
    gates=[_gate(p['name'],pt,topo.z) for p,pt in _features(D,'地标和店铺')
           if p['name'] in ('旧城北门','旧城东门','旧城西门')]
    arches=[_arch(item,topo.z,i) for i,item in enumerate(props) if item['名字']=='过街的石拱']
    return dict(walls=len(walls),gates=gates,arches=arches)
