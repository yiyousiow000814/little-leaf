"""Street elevations. Source fields from 65间分配.json, then the chosen outdoor activity."""
from math import pi, sin, cos, tau, hypot
from random import Random
from pathlib import Path
import json
from mesh import shade

# id, floor-plan family, mirror, limewash, old paint, prop. Sample fronts stay bespoke.
FRONTS = {k: row for k,*row in json.loads(Path(__file__).with_name('plans').joinpath('fronts.json').read_bytes())}
WHITE = {'暖白':'fff1d6','浅沙黄':'f6dfb8','石灰白':'fff5de','浅杏':'f7dfc3',
         '浅灰绿':'edead4','淡珊瑚':'f9dfc8','雾蓝':'eee9dc','淡贝壳粉':'f8e7d8'}
TINT = {'浅灰绿':'cfdbc5','淡珊瑚':'f6c2a8','雾蓝':'ccdadd','淡贝壳粉':'f4d2c4'}
PAINT = {'深海蓝':'476e7a','孔雀蓝':'468586','草绿':'768d60','芥末黄':'bf934b',
         '橘':'c27c4e','砖红':'b3604c','原木':'aa7650','旧紫':'856e80'}
WOOD, OAK, ROPE, LINEN, IRON = '87553a','bf8752','d9b474','fff1cd','4d433c'

def colours(k):
    _,_,wash,tone,_ = FRONTS[k]
    vivid = k in (12105,12111,12120,12126,12131,12136,12143,12147,12155,12160,12166)
    return (TINT if vivid else WHITE)[wash],PAINT[tone]

def thatch(f,ring,r,col):
    # Joined skins. A solid tilted underside closes the fine gaps at overlapping lips.
    rr=Random(round(f.x*83+f.y*41))
    def lower(p,h):
        return (*p[:2],p[2]-h)
    def mix(a,b,t):
        return tuple(x+(y-x)*t for x,y in zip(a,b))
    count=max(4,int(r*2.9))
    rings=[ring(0)]+[ring((i+rr.uniform(-.23,.23))/count) for i in range(1,count)]+[ring(1)]
    for j in range(4):
        for i,(lo,hi) in enumerate(zip(rings,rings[1:])):
            a,b,c,d=lo[j-1],lo[j],hi[j],hi[j-1]
            top=shade(col,.98+.047*i/count+rr.uniform(-.012,.012))
            f.q(a,b,lower(c,.016),lower(d,.016),top)
            f.q(lower(a,.016),lower(b,.016),b,a,shade(top,.93))
            f.q(*(lower(p,.267) for p in (a,d,c,b)),shade(col,.87))
            f.rod(lower(a,.251),lower(d,.251),.071,WOOD,n=5)
            f.rod(a,d,.077,shade(col,1.083),n=6)
        a,b=rings[0][j-1],rings[0][j]
        f.q(lower(a,.267),lower(b,.267),b,a,shade(col,.88))
        count_tips=max(12,round(hypot(a[0]-b[0],a[1]-b[1])/.116))
        for i in range(count_tips):
            # Straw bundles fan out below the edge with staggered split ends.
            start=mix(a,b,i/count_tips)
            end=mix(a,b,(i+1)/count_tips)
            out=rr.uniform(1.003,1.016)
            def tip(t,h):
                x,y,z=mix(start,end,t)
                return (x*out,y*out,z-h)
            hue=shade(col,rr.uniform(.83,1.075))
            f.q(start,end,tip(1,.226),tip(0,.226),hue)
            for v in [0,.5]:
                f.tri(tip(v,.226),tip(v+.5,.226),tip(v+.22,rr.uniform(.286,.396)),hue)
    crown=rings[-1]
    f.q(*crown,col)
    f.q(*(lower(p,.267) for p in reversed(crown)),shade(col,.87))
    f.rod(crown[0],crown[2],.127,shade(col,1.1),n=8)

def prop_side(k,left,right):
    mirror=FRONTS[k][1]
    return mirror if (right if mirror>0 else left)>1.79 else (1 if right>=left else -1)

def windows(k,sign,width,occupied):
    layout,mirror,_,_,prop=FRONTS[k]
    primary=sign==mirror
    if layout in ('fix','garden','weave'):
        primary=not primary
    if width<1.71:
        return []
    if prop in ('boards','linen','net','rug','clock','aprons','flags','kite'):
        if sign==occupied:
            return []
        primary=True
    if primary and width>=3.12 and layout in ('family','mates','baby'):
        return [(width*t,min(.98,width*.28),.94,2.45) for t in (.29,.71)]
    sill=(.84,1.03,.95)[k%3] if primary else (1.34,1.07,1.58,.98)[k%4]
    ww=min(width-.93,(2.06,1.63,1.84,2.27)[k%4] if primary else (.91,1.22,1.56)[k%3])
    shift=(width-ww-.93)*(.23 if primary else -.31)
    return [(width/2+sign*shift,ww,sill,2.52 if primary else 2.37)]

def casement(f,k,w,h,sill,head,paint,plaster):
    mid=(sill+head)*.5
    f.b(0,0,sill/2,w,.164,sill,plaster,True)
    f.b(0,0,(h+head)/2,w,.164,h-head,plaster,True)
    glass=f.sub(0,0,key='WindowGlass%d_%d'%(f.x//15,f.y//15))
    glass.q((-w/2,.026,sill),(w/2,.026,sill),(w/2,.026,head),(-w/2,.026,head),LINEN)
    f.b(0,.06,sill-.042,w+.28,.376,.103,WOOD)
    f.b(0,.053,head+.066,w+.24,.28,.098,WOOD)
    for z in [sill,head]:
        f.b(0,.089,z,w+.153,.15,.082,paint)
    n=3 if w>1.72 else 2 if w>1 else 1
    for i in range(n+1):
        x=w*(i/n-.5)
        f.b(x,.028,mid,.092 if i in (0,n) else .052,.215,head-sill,paint)
        if i<n:
            f.b(x+w/(2*n),.066,head-(head-sill)*(.28 if k%2 else .52),w/n,.069,.042,LINEN)
    for s in (-1,1):
        if k%3 and w>1.25:
            wing=f.sub(s*(w/2+.048),.15,0,s*(.16+.19*(s==1)))
            wing.b(s*.16,0,mid,.31,.056,head-sill,shade(paint,.79))
            for z in [sill+.086,mid,head-.086]:
                wing.b(s*.16,.041,z,.314,.046,.092,paint)
            for i in range(1,10):
                z=sill+i*(head-sill)/10
                wing.q((s*.02,.034,z),(s*.3,.034,z),(s*.3,.068,z-.065),(s*.02,.068,z-.065),paint)
        if k%4!=1:
            # Gathered curtain with a short, scalloped hem behind the glass.
            for i in range(8):
                def seam(j,t):
                    return (s*w*(.49-j/8*(.26-.157*sin(t*2.4))),-.104+.033*cos(j*2.4),head-t*(head-sill-.094+.021*cos(j*2.4)))
                for u,v in [(0,.62),(.62,1)]:
                    f.q(seam(i,u),seam(i+1,u),seam(i+1,v),seam(i,v),shade(LINEN,.95+.046*cos(i*2.4)))

def door(f,w,paint,k,left,right,lamp):
    prop=FRONTS[k][-1]
    sign=prop_side(k,left,right)
    # The mapped opening stays clear. Leaves park on the returns of the facade.
    for s,space in [(-1,left),(1,right)]:
        f.b(s*(w/2+.05),0,1.31,.14,.315,2.62,WOOD,True)
        f.b(s*(w/2+.05),.11,.2,.215,.22,.4,OAK)
        if space<.51 or (s==sign and k%3):
            continue
        width=min(space-.18,.36 if s==sign else .42+.11*(k%2))
        p=f.sub(s*(w/2+.099),.173,0,s*(.14+.16*(k%3)))
        for j in range(4):
            p.b(s*(j+.5)*width/4,0,1.29,width/4-.006,.064,2.46,shade(paint,1+.056*cos(j+k)))
        for z in [.25,2.32]:
            p.b(s*width/2,.052,z,width,.05,.113,shade(paint,.79))
        if k%2:
            p.rod((0,.058,.26),(s*width,.058,2.29),.038,OAK,n=4)
        else:
            p.b(s*width/2,.043,1.18,width,.056,.116,WOOD)
        p.ball(s*(width-.063),.105,1.1,.052,'d69c4e')
    f.b(0,.04,2.615,w+.34,.341,.167,WOOD)
    offset=sign*min(.36,max(0,(right if sign>0 else left)-.52))*(k%3)/2
    f.b(offset,.15,2.756,w+.52+2*abs(offset),.48,.116,paint)
    if k%2:
        for x in [-.48*w,.48*w]:
            f.rod((x,.11,2.39),(x,.36,2.72),.055,OAK,n=5)
    for i in range(3 if prop=='lights' else 1):
        x=sign*(w/2+.29+.36*i)
        f.b(x,.203,2.58,.067,.296,.087,IRON)
        lamp(f,x,.297,2.34-.076*i,.128)
    return sign

def belongings(entry,k,sign,space,w,paint,accent,pot,bench,crates):
    prop=FRONTS[k][-1]
    if space<1.36 or prop=='lights':
        return
    x=sign*(w*.5+space*.54)
    f=entry.sub(x,.46)
    def wire(a,b,r=.016,c=ROPE):
        f.rod(a,b,r,c,n=5)
    if prop in ('flowers','crop','herbs'):
        for i in ((-1,0,1) if space>=1.86 else (0,)):
            pot(f,i*.42,.056*cos(i+k),-.084,.152+.046*(i==0),accent,prop=='flowers')
    elif prop in ('bench','stool'):
        if prop=='bench' and space>=2.42:
            bench(f,1.47,paint)
        else:
            f.rod((0,0,.39),(0,0,.47),.267,OAK,n=11)
            for a in (0,2.09,4.19):
                wire((.223*cos(a),.223*sin(a),-.084),(.163*cos(a),.163*sin(a),.42),.038,WOOD)
    elif prop=='crates':
        crates(f,3 if space>2.6 else 1)
    elif prop=='jars':
        for i in (-1,0,1):
            u=i*.41
            z=.232+.063*cos(i*4+k)
            f.ball(u,0,z,.211,'925039',rz=1.36,n=9)
            f.rod((u,0,z+.151),(u,0,z+.291),.171,'b47143',.126,9)
            f.rod((u,0,z+.286),(u,0,z+.34),.156,ROPE,n=9)
    elif prop=='candles':
        f.b(0,-.221,.83,1.12,.34,.075,OAK)
        for i in range(6):
            u=i*.16-.4
            f.rod((u,-.189,.87),(u,-.189,1+.07*sin(5*i)),.051,LINEN)
    elif prop=='bike':
        def pt(x,z):return (x,.019,z)
        for cx in [-.53,.53]:
            for j in range(16):
                def spoke(t):return pt(cx+.326*cos(t*pi/8),.252+.326*sin(t*pi/8))
                wire(spoke(j),spoke(j+1),.031,IRON)
                if j%2:wire(pt(cx,.252),spoke(j),.008,ROPE)
        for a,b in [((-.53,.252),(-.22,.704)),((-.53,.252),(0,.26)),((0,.26),(-.261,.843)),
                    ((-.22,.704),(.382,.731)),((0,.26),(.382,.731)),((.53,.252),(.315,.956))]:
            wire(pt(*a),pt(*b),.027,paint)
        wire((.315,-.19,.96),(.315,.216,.96),.024,IRON)
        f.ball(-.265,.019,.831,.146,WOOD,ry=.62,rz=.36)
        f.b(.631,.018,.772,.317,.322,.237,ROPE)
    elif prop=='boots':
        for i in range(4):
            u=i*.218-.32
            h=.34+.074*(i<2)
            f.rod((u,0,.041),(u,0,h),.082,IRON,.102)
            f.ball(u,.072,.021,.104,IRON,ry=1.72,rz=.95)
            f.rod((u,0,h),(u,0,h+.044),.108,paint)
    else:
        span=min(.86,space*.29)
        z=2.11 if prop in ('chime','flags','kite','buoy') else 1.91
        for s in (-1,1):
            wire((s*span,-.39,z),(s*span,.024,z),.039,WOOD)
        wire((-span,0,z),(span,0,z),.035,WOOD)
        if prop in ('net','buoy'):
            def knot(i,j):
                t=i/10
                return ((2*t-1)*span*(1-j*.022),.022*sin(i+j),z-j*.149-.209*sin(t*pi)*j/7)
            if prop=='net':
                for j in range(7):
                    for i in range(10):
                        wire(knot(i,j),knot(i+1,j+1),.01)
                        wire(knot(i+1,j),knot(i,j+1),.01)
            for i in range(5):
                u=(i-2)*span*.42
                v=z-(.172 if prop=='net' else .52+.291*sin(i*3.7))
                wire((u,.013,z),(u,.046,v))
                r=.102 if prop=='net' else .157
                f.ball(u,.071,v,r,'d76f46' if i%2 else LINEN,rz=1.31)
                f.rod((u,.071,v-.036),(u,.071,v+.036),r*1.04,paint)
        elif prop=='chime':
            for i in range(-3,4):
                u=i*span/3.54
                v=z-.81+.235*sin(i+k)
                wire((u,0,z),(u,0,v),.009)
                for j in range(3):
                    f.ball(u,0,v+j*.213,.076,(LINEN,'e2ab84','96bdb4')[(j+i)%3],ry=.45,rz=1.26)
        elif prop=='clock':
            f.rod((0,-.051,z-.434),(0,.056,z-.434),.39,WOOD,n=20)
            f.rod((0,.052,z-.434),(0,.064,z-.434),.322,LINEN,n=20)
            wire((0,.071,z-.434),(.174,.071,z-.514),.024,IRON)
            wire((0,.071,z-.434),(-.16,.071,z-.239),.018,IRON)
            wire((0,0,z),(0,0,z-.127),.024,WOOD)
        elif prop=='kite':
            for s in (-1,1):
                f.tri((0,0,z),(s*.415,.05,z-.394),(0,0,z-1.12),paint if s<0 else LINEN)
            wire((0,0,z-1.12),(.265,0,z-1.75))
        elif prop=='boards':
            for i in range(-3,4):
                f.b(i*.162,0,z-.53,.123,.052,1.16+.25*cos(i),shade(OAK,1+.106*i))
        else:
            n={'rug':1,'flags':2}.get(prop,3)
            for i in range(n):
                u=span*((2*i+1)/n-1)
                r=span*.81/n
                length=1.39 if n==1 else .65+.133*sin(i+k)
                col=(paint,LINEN,accent)[i]
                for j in range(8):
                    def fold(t,d):
                        return (u+r*(t/4-1),.05+.045*cos(t*2.35)+d*.072,z-d*(length+.037*sin(t)))
                    f.q(fold(j,0),fold(j+1,0),fold(j+1,1),fold(j,1),shade(col,1+.075*sin(j)))
                    if n==1:
                        for d in [.18,.72,.8]:
                            f.q(*[(v[0],v[1]+.012,v[2]) for v in (fold(j,d),fold(j+1,d),fold(j+1,d+.05),fold(j,d+.05))],LINEN)
                for s in (-1,1):
                    f.b(u+s*r*.79,.037,z+.011,.036,.113,.129,OAK)
