"""Luming Plain. Local +Y faces the street. Everything above grade follows the house anchor."""
from math import pi,tau,sin,cos,atan2,hypot,ceil
from random import Random

import numpy as np
import shapely as sh

import architecture as site
from architecture import layer,quad
from mesh import Frame,shade
from gardens import Model
from reg_misc import _deer

WOOD='b58558'
DARK='775034'
PALE='e6c28e'
MOSS='90b552'
STRAW='dfb66a'
PAPER='fff0ce'
SIDES=(-1,1)
PATCH=10930
BRACE=4519
HERD={4518,4520,4530,4508,10929,10949,4486,4497,4512,4524}
metrics={}


def stem(f,a,b,r,c=WOOD,t=None):
    f.rod(a,b,r,c,t,n=6)


def tuft(f,rng,x,y,z,scale,bloom=False):
    for j in range(5):
        a=j*2.399+rng.random()
        u,v=cos(a)*scale,sin(a)*scale
        h=rng.uniform(.56,1.33)*scale
        f.tri((x-.13*v,y+.13*u,z),(x+.13*v,y-.13*u,z),
              (x+u*.55,y+v*.55,z+h),rng.choice(('789942','a1c351','bcce70','84ae58')))
    if bloom:
        c=rng.choice(('fff8c7','ffc751','ffad9d','fffcee'))
        for j in range(5):
            u,v=.29*scale*cos(tau*j/5),.29*scale*sin(tau*j/5)
            h=z+.9*scale
            f.q((x,y,h),(x+.64*u-.4*v,y+.64*v+.4*u,h+.034),
                (x+u,y+v,h+.023),(x+.64*u+.4*v,y+.64*v-.4*u,h+.034),c)
        f.tri((x-.026,y-.018,h+.014),(x+.026,y-.018,h+.014),(x,y+.024,h+.014),STRAW)


def lantern(f,r=.14):
    f.rod((0,0,0),(0,0,-.21),.017,DARK,n=5)
    layer(f,'PorchLight').ball(0,0,-.21-r,r,'ffc878',1,1.25,n=8)
    for h in (-.21,-.21-2*r):
        f.rod((0,0,h-.025),(0,0,h+.025),.72*r,DARK,n=8)
    stem(f,(0,0,-.21-2*r),(0,0,-.35-2*r),.025,'bf5639')


def stall(f,k,x,w,rng):
    # High serving shelf beside a shallow deer-height tray.
    for i in SIDES:
        base=f.sub(x+i*w*.235,.321,.512 if i<0 else .983)
        length=w*.44
        base.b(0,0,0,length,.546,.07,'a87243')
        for j in SIDES:
            base.b(j*length*.383,0,-.265 if i<0 else -.505,.075,.411,.546 if i<0 else 1.018,DARK)
        base.b(0,.26,.05,length,.051,.071,PALE)
        for j in range(max(1,int(length/.321))):
            u=(j-(max(1,int(length/.321))-1)*.5)*.307
            if k==4542 and i>0:
                base.rod((u,0,.04),(u,0,.182),.068,'78a499',.106,n=12)
                base.rod((u,0,.18),(u,0,.184),.094,'765537',n=12)
            else:
                for m in range(rng.randint(1,4)):
                    t=m*.048
                    base.rod((u,0,t+.044),(u,0,t+.091),.118,'d48f45',.105,n=11)


def facade(f,w,crown,k,trade,rng,door,garages=()):
    glass=layer(f,'RicePaper')
    timber=layer(f,'Timber')
    radius=1. if k==4541 else .856
    for a,b in ((-w/2+.14,door-radius-.082),(door+radius+.082,w/2-.14)):
        if b-a<.26:continue
        n=ceil((b-a)/.488)
        for j in range(n):
            l=a+(b-a)*j/n
            r=l+(b-a)/n
            floor=.82 if trade else .643
            quad(timber,(l+r)/2,.077,floor/2,r-l,floor,DARK)
            for t in range(4):
                quad(timber,(l+r)/2,.089,t*floor*.25+.116,r-l-.021,floor*.25-.017,shade(WOOD,1-.04*(t%2)))
            glass.q((l,.054,floor),(l,.054,crown(l)-.32),(r,.054,crown(r)-.32),(r,.054,floor),PAPER)
            h=crown(l)-.292
            timber.b(l,.089,h/2,.044,.095,h,WOOD)
            if k==PATCH and j==1 and b<door:
                quad(timber,(l+r)*.5,.098,1.51,r-l-.019,.419,'efbe91')
                quad(timber,l+.118,.099,1.585,.12,.086,'fed5ab')
        for v in (floor,1.31,1.74,2.29):
            timber.b((a+b)/2,.103,v,b-a,.093,.051,DARK)
        for t in (2.78,3.29,3.8,4.31,4.82):
            for j in range(n):
                x=a+(b-a)*(j+.5)/n
                if t<crown(x)-.36:timber.b(x,.098,t,(b-a)/n,.069,.031,WOOD)
        if any(a<u and b>l for l,u in garages):continue
        if trade and b-a>1.16:
            stall(f,k,(a+b)*.5,b-a,rng)
            if k==4540:
                for j in range(4):lantern(f.sub(a+.31+j*(b-a-.62)/3,.37,2.061+.15*sin(j)),.156)
        elif b-a>1.35 and k!=BRACE and rng.random()<.47:
            # Windowsill herb boxes stay clear of the walkway and the garage.
            x=(a+b)*.5
            size=min(b-a-.13,1.49)
            timber.b(x,.235,.626,size,.302,.263,'ac6844')
            timber.b(x,.235,.752,size+.048,.34,.061,PALE)
            for j in range(13):
                u=x+rng.uniform(-.45,.45)*size
                tuft(layer(f,'Sedge'),rng,u,.247,.766,rng.uniform(.174,.329),j%3==0)
    front=f.sub(door,.037)
    for side in SIDES:
        u=side*radius*.5
        quad(front,u,.038,1.044,radius,2.112,DARK,True)
        quad(layer(front,'RicePaper'),u,.056,1.396,radius-.1,1.17,'ffde94')
        for i in range(3):
            front.b(u+(i-1)*.183,.084,1.396,.021,.062,1.172,WOOD)
        for v in (1.162,1.685):front.b(u,.086,v,.811,.062,.026,WOOD)
        for j in range(6):quad(front,u+(j-2.5)*.131,.075,.409,.119,.734,WOOD)
        front.b((radius+.054)*side,.094,1.33,.133,.21,2.78,DARK)
        front.b(side*.106,.122,1.081,.044,.094,.24,STRAW)
    front.b(0,.184,2.166,2.052,.418,.152,DARK)
    for j in range(-4,5):
        l,r=(j-.5)*radius/4.5,(j+.5)*radius/4.5
        h,t=crown(door+l)-.302,crown(door+r)-.302
        layer(front,'RicePaper').q((l,.038,2.22),(l,.038,h),(r,.038,t),(r,.038,2.22),PAPER)
        front.b(l,.071,(h+2.21)/2,.031,.058,h-2.21,WOOD)
    for j in range(6):
        h=2.65+j*.48
        if h<min(crown(door+radius),crown(door-radius))-.32:front.b(0,.075,h,2*radius,.09,.046,DARK)

    if trade:lantern(front.sub(1.133,.344,2.533),.158)


def turf_house(p,level,z,info):
    import topo
    k=p['id']
    base=level[0]
    rng=Random(k*1163)
    a=p['parts'][0]
    w,d=a['w'],a['d']
    front=info['f']
    q=Frame(a['x'],a['y'],base,a['angle'],'Timber')
    if cos(q.a-front.a)<0:q=q.sub(0,0,0,pi)
    f=q.sub(0,d/2)
    door=(front.x-f.x)*f.c+(front.y-f.y)*f.s
    trade=info['shop']
    H=min(5.65,max(4.28,level[3]*.835))
    phase=rng.random()*tau
    def crown(x):
        return H-.91*(x*2/w)**2+.144*sin(x*1.1+phase)
    def roof(x,y):
        edge=topo.ground(*f.at(x,-d)[:2])-base
        t=max(0,min(1.,1+y/d))
        rise=t*t*(2.36-1.36*t)
        sag=.53*max(0.,1.-hypot(x+w/2,y)/2.4) if k==BRACE else 0.
        return edge-.052+(crown(x)-edge+.052)*rise-sag
    def pt(x,y,dz=0):return x,y,roof(x,y)+dz
    turf=layer(f,'LivingRoof')
    grass=layer(f,'Sedge')
    stone=layer(f,'Stone')
    colour=rng.choice((MOSS,'9bb457','92b155','a3c272'))
    n=max(12,ceil(w/.56))
    ysteps=[-d*i/15 for i in range(15,-1,-1)]+[.623]
    gap=0.
    for j in range(n):
        x=w*(j/n-.5)
        u=x+w/n
        for s,t in zip(ysteps,ysteps[1:]):
            turf.q(pt(x,s),pt(u,s),pt(u,t),pt(x,t),shade(colour,1+.026*sin(j*1.31)),True)
        gap=max(gap,abs(roof(x,-d)+base-topo.ground(*f.at(x,-d)[:2])))
        f.q(pt(x,.623),pt(u,.623),pt(u,.623,-.284),pt(x,.623,-.284),'79603b')
        f.q(pt(x,.623,-.28),pt(u,.623,-.28),pt(u,-.042,-.28),pt(x,-.042,-.28),DARK)
        f.q(pt(x,.626),pt(u,.626),pt(u,.626,-.11),pt(x,.626,-.14),colour)
        f.q((x,0,-.73),(u,0,-.73),pt(u,0,-.244),pt(x,0,-.244),'e1c797',True)
        f.b(x,.218,roof(x,0)-.355,.098,.73,.115,'966139')
        for m in range(4):
            r=x+rng.random()*w/n
            tuft(grass,rng,r,.553,roof(r,0)-.024,rng.uniform(.136,.326),rng.random()<.4)
            h=rng.uniform(.137,.373)
            grass.tri(pt(r,.65,-.044),pt(r+.094,.65,-.035),pt(r+.043,.707,-h),colour)
    for _ in range(int(w*d*1.42)):
        x=rng.uniform(-w/2+.06,w/2-.06)
        y=rng.uniform(-d+.12,.432)
        tuft(grass,rng,x,y,roof(x,y)-.037,rng.uniform(.152,.348),rng.random()<.15)
    for s in SIDES:
        x=s*w/2
        for u,v in zip(ysteps,ysteps[1:]):
            def foot(y):return x,y,z(*f.at(x,y)[:2])-base-.61
            if v<=0:stone.q(foot(u),foot(v),pt(x,v,-.207),pt(x,u,-.207),'dfd0b1',True)
            f.q(pt(x,u,-.248),pt(x,v,-.248),pt(x,v),pt(x,u),'866541')
        f.b(x-s*.084,.064,1.49,.17,.167,3.135,DARK)
    garages=[]
    for l,r,aux in info['reserved'].get(info['edge'],()):
        if aux and aux[0]=='gdoor':
            # The mapped garage sits in its own opening in the street frontage.
            offset=aux[1]-info['edge'].project(sh.Point(front.x,front.y))+door
            garages.append((offset-(r-l)/2,offset+(r-l)/2))
            shutter=f.sub(offset,.207)
            shutter.b(0,0,1.336,r-l,.102,2.724,DARK)
            width=r-l-.103
            for j in range(12):
                u=width*((j+.5)/12-.5)
                shutter.b(u,.084,1.32,width/12-.009,.065,2.64,shade(WOOD,.91+.082*sin(k+j*1.45)))
                quad(layer(shutter,'RicePaper'),u,.126,2.246,width/12-.035,.41,PAPER)
            for h in (.214,1.97,2.506):shutter.b(0,.124,h,width,.073,.091,DARK)
            for sign in SIDES:
                shutter.b(sign*.105,.152,1.156,.057,.066,.33,'4d4638')
                shutter.b(sign*.039,.142,1.325,.07,.06,2.652,DARK)
    facade(f,w,lambda x:roof(x,0),k,trade,rng,door,garages)
    # Ease the last few centimetres between the actual footway and the timber sill.
    for left,right,reach in [(door-.919,door+.919,.62)]+[(l,r,.61) for l,r in garages]:
        for j in range(8):
            x=left+(right-left)*j/8
            u=x+(right-left)/8
            def toe(x):return (x,reach,z(*f.at(x,reach)[:2])-base+.039)
            stone.q((x,.056,.012),(u,.056,.012),toe(u),toe(x),'d6c6ab')
    if k==BRACE:
        for x in (-w/2+.23,-w/2+1.242):
            stem(f,(x,.497,-.065),pt(x,.464,-.21),.084,WOOD)
            stem(f,(x,.488,1.927),pt(x+.461,.392,-.224),.062,DARK)
        for i in range(6):
            a,b=pi*i/12,pi*(i+1)/12
            def post(v):return pt(-w/2+2.25*cos(v),-2.25*sin(v),.388)
            stem(f,post(a),post(b),.029,STRAW)
            if i==5:stem(f,post(b),(*post(b)[:2],post(b)[2]-.45),.038,DARK)
            if i%2==0:stem(f,post(a),(*post(a)[:2],post(a)[2]-.45),.038,DARK)
    if k in HERD:
        def height(X,Y):
            return base+roof((X-f.x)*f.c+(Y-f.y)*f.s,(Y-f.y)*f.c-(X-f.x)*f.s)
        animal=f.sub(.52,-.63,roof(.52,-.63),pi/2+.38*sin(k))
        _deer(Model(animal,.91,height),rng)
    for part in p['parts'][1:]:
        v=Frame(part['x'],part['y'],base,part['angle'],'Stone')
        u,b=part['w'],part['d']
        v.b(0,0,.635,u,b,3.41,'dcd0b7')
        layer(v,'LivingRoof').b(0,0,2.427,u+.08,b+.09,.228,colour)
        v.b(0,0,2.25,u+.085,b+.115,.128,DARK)
    metrics[k]=[round(gap,3),round(H,3)]


def hall(f):
    rng=Random(335)
    turf=layer(f,'LivingRoof')
    paper=layer(f,'RicePaper')
    # Each roof is an annulus. Beam ends and the open colonnade share its ellipse.
    for tier,(w,d,h,inner) in enumerate(((29,24,8,.656),(21,17.6,15,.64),(14.7,12.2,21,.45))):
        def pos(a,r,z=0):return w*r*cos(a),d*r*sin(a),h+z
        def top(a,r):
            t=(1-r)/(1-inner)
            return pos(a,r,3.5*t**1.47+.24*cos(4*a)*(1-t))
        for j in range(96):
            a,b=j*tau/96,(j+1)*tau/96
            for l in range(6):
                u=1-l*(1-inner)/6
                v=u-(1-inner)/6
                turf.q(top(a,u),top(b,u),top(b,v),top(a,v),shade(MOSS,1+.02*sin(j)))
                def under(t,r):
                    x,y,z=top(t,r)
                    return x,y,z-.49
                f.q(under(a,u),under(a,v),under(b,v),under(b,u),WOOD)
                if l==0 or l==5:
                    e=u if l==0 else v
                    f.q(top(a,e),top(b,e),under(b,e),under(a,e),DARK)
                    stem(f,under(a,e),under(b,e),.084,PALE)
            stem(f,under(a,1),under(a,.84),.123,DARK)
            for t in range(4):
                tuft(layer(f,'Sedge'),rng,*top(a+(b-a)*t/4,.975),rng.uniform(.27,.48),t==0)
            if tier:
                r=.854
                paper.q(pos(a,r,-4.2),pos(b,r,-4.2),pos(b,r,-.1),pos(a,r,-.1),PAPER)
                for t in (-3.48,-2.6,-.74):
                    stem(f,pos(a,r,t),pos(b,r,t),.092,DARK)
                stem(f,pos(a,r,-4.25),pos(a,r,0),.126,WOOD)
            if j%4==2:
                r=.841
                foot=-h-.9 if not tier else -6.
                f.rod(pos(a,r,foot),pos(a,r,0),.426,DARK,.29,n=12,solid=True)
                for sign in SIDES:stem(f,pos(a,r,-2.26),pos(a+sign*.116,.96,-.47),.155,WOOD)
                for t in (-1.8,-.655):stem(f,pos(a,r,t),pos(a,r,t+.18),.41,STRAW)
                if tier==0:
                    stem(f,pos(a,r,-8.4),pos(a,r,-7.22),.585,'c3b7a0')
                    lantern(f.sub(*pos(a,.953,-.65)),.39)
    # Fork the old trunk above the inner opening.
    trunk=[(0,0,-1),(-.9,.4,6),(1,.85,15),(-1,0,22),(.2,.5,28)]
    for i,(a,b) in enumerate(zip(trunk,trunk[1:])):
        f.rod(a,b,2.9-i*.57,'79604c',2.45-i*.57,n=12,solid=True)
    for i in range(14):
        a=tau*i/14
        stem(f,trunk[1],(cos(a)*5,sin(a)*5,-.16),.82,'725445',.24)
        r=rng.uniform(6,9)
        knee=(3*cos(a),3*sin(a),25+rng.random()*2)
        end=(r*cos(a),r*sin(a),rng.uniform(26.5,29.5))
        stem(f,trunk[3],knee,.83,'664c38',.62)
        stem(f,knee,end,.62,'674a38',.2)
        from reg_grove import _shade
        leaves=layer(f,'Leaves')
        for j in range(7):
            u,v=rng.uniform(-2.7,2.7),rng.uniform(-2.7,2.7)
            h=rng.uniform(-.45,3.1)
            tip=(end[0]+u,end[1]+v,end[2]+h)
            stem(f,end,tip,.152,'714c3c',.06)
            _shade(leaves.sub(*tip,a),rng,rng.uniform(2.1,3.97),
                   ('4b7641','629746','83b64f','a8c95c')[int(h+.45)])
        _shade(f.sub(3.6*cos(a),3.6*sin(a),31.7+sin(3*a),a),rng,5.63,'98bf58')


def tower(f):
    n=96
    def at(i,r,t=0):
        a=tau*i/n
        return r*cos(a),r*sin(a),38*i/(6*n)+t
    turf=layer(f,'LivingRoof')
    for j in range(12):
        for r in (2.99,5.82):
            i=j*8
            if j==0 and r>4:continue
            stem(f,at(i,r,-6.7),at(i,r,34.87),.159,DARK,.133)
            if r<4:
                for level in range(6):
                    if j==11 and level==5:continue
                    q=i+level*n
                    stem(f,at(q,r),at(q+8,r,3.28 if level==5 else 5.42),.094,WOOD)
    for i in range(n*6):
        def plank(g,r,s,h,t,c,solid=False):
            g.q(at(i,r,h),at(i,s,t),at(i+1,s,t),at(i+1,r,h),c,solid)
        loose=i in (226,227)
        z=.036 if loose else 0
        plank(f,3.08,5.74,z,0,'cc9b64' if loose or i%3 else WOOD,True)
        plank(f,5.74,5.74,0,-.19,DARK)
        plank(turf,2.87,5.99,4.42,3.39,MOSS)
        plank(f,2.87,5.99,4.21,3.18,WOOD)
        plank(f,5.99,5.99,3.39,3.18,DARK)
        if not i%4:stem(f,at(i,2.91,4.14),at(i,5.97,3.11),.082,DARK)
        for r in (3.13,5.68):
            if (r>5 and i<4) or (r<4 and i>=6*n-7):continue
            if not i%4:stem(f,at(i,r),at(i,r,1.1),.071,DARK)
            for h in (.49,1.05):stem(f,at(i,r,h),at(i+1,r,h),.052,PALE)
    # Top landing joins the last section on its inside edge.
    for k in range(n*6-6,n*6):
        def lip(i):return at(i,2.87,38-38*i/(6*n))
        f.q(at(k,3.08),at(k+1,3.08),lip(k+1),lip(k),WOOD)
    for j in range(12):
        a=tau*j/12
        x,y=2.82*cos(a),2.82*sin(a)
        stem(f,(x,y,37.65),(x,y,42.32),.107,DARK)
        stem(f,(x,y,40.06),(0,0,42.81),.111,WOOD)
    f.rod((0,0,37.79),(0,0,38),2.946,WOOD,n=48,solid=True)
    for i in range(n):
        a,b=tau*i/n,tau*(i+1)/n
        def tip(t):return (3.03*cos(t),3.03*sin(t),42.37)
        turf.tri(tip(a),tip(b),(0,0,43),MOSS)


def shelter(f,w,d,h,gate=False):
    if d>w:f,w,d=f.sub(0,0,0,pi/2),d,w
    for side in SIDES:
        a,b=w*.5,d*.5*side
        layer(f,'LivingRoof').q((-a,b,h),(a,b,h),(a,0,h+abs(b)*.42),(-a,0,h+abs(b)*.42),MOSS)
        f.b(0,b,h-.174,w,.19,.35,DARK)
        f.b(0,b*.78,h-.19,w,.33,.29,WOOD)
        n=ceil(w/4.55)
        for i in range(n+1):
            x=(w-.8)*(i/n-.5)
            stem(f,(x,b,h-.144),(x,0,h+abs(b)*.42-.12),.108,WOOD)
            if gate and abs(x)<4:continue
            f.b(x,b*.78,h/2-.61,.33,.34,h+1.14,DARK,True)
            stem(f,(x,b*.78,h-1.51),(x,b,h-.144),.11,WOOD)
            if i%2==1:lantern(f.sub(x,b*.915,h-.29),.208)


def biscuits(f,w,d,k):
    f.b(0,0,1.118,w,d,4.13,'efe0c4',True)
    facade(f.sub(0,d/2),w,lambda x:3.44,k,True,Random(k),0)
    for sign in SIDES:
        x=sign*w*.5
        f.tri((x,-d*.5,3.1),(x,d*.5,3.1),(x,0,6.08),PAPER)
        for j in range(20):
            y=sign*(d*.5+.66)*j/20
            v=sign*(d*.5+.66)*(j+1)/20
            h=6.1-2.9*j/20
            f.q((-4.7,y,h),(4.7,y,h),(4.7,v,h-.145),(-4.7,v,h-.145),'746c66')
            stem(f,(-4.7,v,h-.145),(4.7,v,h-.145),.047,'574e4c')
        stem(f,(x,-d*.5,3.2),(x,0,6.1),.119,DARK)
        stem(f,(x,d*.5,3.2),(x,0,6.1),.119,DARK)
        f.b(0,sign*(d*.5+.63),3.14,9.41,.188,.207,DARK)
        for j in range(3):lantern(f.sub(sign*(1.89+j*.67),d*.5+.485,3.06),.197)


def build(p,g,levels,z,info):
    k=p['id']
    base=levels[k][0]
    a=p['parts'][0]
    f=Frame(a['x'],a['y'],base,a['angle'],'Timber')
    if k==13458:return lookout(f)
    if k==339:return station(f)
    if k==335:return hall(f)
    if k==336:return tower(f)
    if 329<=k<=334 or k in (13301,340,341):
        return shelter(f,a['w'],a['d'],7 if k==334 else 3.64,k==334)
    if k in (2362,2363,337,13302,338,13559):
        frontage(f,a['w'],a['d'],levels[k][3],k,info)
        return
    if k==4541:return biscuits(f,a['w'],a['d'],k)
    if p.get('place')=='鹿鸣原' and p['kind']=='machiya':
        return turf_house(p,levels[k],z,info)
    site.build(p,g,levels,z)


low_lights=[]


def fixture(p,f,topo):
    k=p['kind']
    if k=='toro' and f.x>26600:
        # Retain the old stone markers at their original offsets behind the new lamps.
        f.rod((0,0,-.15),(0,0,.245),.171,'928574',.126,n=8)
        f.rod((0,0,.239),(0,0,.352),.118,'b1a587',n=8)
        f.rod((0,0,.343),(0,0,.444),.214,'6c7061',.064,n=8)
    elif k=='lowlamp':
        dx=.212 if hypot(f.x-26731.8,f.y-9232.2)<.11 else 0
        stem(f,(0,0,-.19),(dx,0,.79),.064,DARK,.043)
        f.rod((dx,0,.765),(dx,0,.872),.213,'594735',.072,n=11)
        layer(f,'PorchLight').rod((dx,0,.69),(dx,0,.765),.115,PAPER,.146,n=10)
        low_lights.append(f.at(dx,0,.675))
    elif k=='omikuji':
        for x in SIDES:f.b(x,0,.84,.127,.132,1.85,DARK)
        for j in range(3):
            h=.59+j*.473
            f.b(0,0,h,2.1,.046,.062,WOOD)
            for i in range(11):
                x=.168*(i-5)
                f.b(x,.041,h-.054,.091,.019,.21+.07*sin(i+j),PAPER if (i+j)%7 else 'db8369',rot=.23*sin(i))
                f.b(x,.041,h,.087,.031,.038,'ce8264')
    elif k=='windpump':
        import reg_props
        reg_props.mill(f,'windmill_c',1,Random(207))
        f.rod((0,0,-.18),(0,0,.54),.97,'ab9579',n=14)
        f.rod((0,0,.541),(0,0,.547),.797,'598491',n=14)
    elif k=='wagon':
        import reg_alpine
        reg_alpine.wagon(f,topo.z)
    elif k=='torii':
        import reg_banks
        reg_banks.shrine(f,p.get('scale',1))
    else:return False
    return True


def woven(line,z):
    f=Frame(key='Timber')
    n=max(1,ceil(line.length/.58))
    last=[]
    for i in range(n+1):
        p=line.interpolate(i/n,normalized=True)
        a,b=p.x,p.y
        h=z(a,b)
        stem(f,(a,b,h-.12),(a,b,h+.444+.032*sin(i*3.48)),.034,DARK)
        braid=[]
        for j in range(5):
            x=.026*(-1)**(i+j)
            q=(a+x,b-x,h+.073*j+.061)
            if i:stem(f,last[j],q,.022,PALE if j%2 else WOOD)
            braid.append(q)
        last=braid


def meadows(topo):
    from streets import _geometry
    # Platform lean-to is a fixture, separate from the railway building.
    hut=Frame(26015,9273,topo.z(26015,9273),.34,'Timber')
    shelter(hut,4.3,3.12,2.09)
    for i in range(-6,7):
        if i!=3:hut.b(i*.298,-1.178,.964,.288,.097,2.254,shade(WOOD,.76+.1*sin(i)))
    _deer(Model(hut.sub(0,.21,0,1.5),.89,topo.z),Random(118))
    field=sh.union_all([g for p,g in topo._rows('地块') if p['kind']=='turfgrass']+
                       [sh.Point(26320,9236).buffer(62),sh.Point(26732,9234).buffer(64)])
    skip=sh.union_all([g for p,g in topo.paves if field.intersects(g)]+
                      [g for p,g in topo._rows('房子') if field.intersects(g)]+
                      [g for p,g in topo._rows('地块') if p['kind'] in ('water','veg','vegbed') and field.intersects(g)])
    field=field.difference(skip.buffer(.36))
    sh.prepare(field)
    rng=np.random.default_rng(740335)
    x,y=rng.uniform(*np.array(field.bounds).reshape(2,2),size=(550000,2)).T
    keep=sh.contains_xy(field,x,y)
    x,y=x[keep],y[keep]
    z=topo.z(x,y)
    n=len(x)
    root=np.stack([x,y,z-.026],axis=1)
    clump=.5+.24*np.sin(x*.53+y*.34)+.23*np.sin(x*.67-y*1.24)
    heights=rng.uniform(.29,.67,n)*(.72+clump*.67)
    colors=np.array([[163,194,84],[198,214,106],[177,207,89],[222,213,119]])
    a=rng.uniform(0,tau,n)
    width=rng.uniform(.026,.077,n)
    edge=np.stack([np.cos(a)*width,np.sin(a)*width,np.zeros(n)],axis=1)
    tip=root+np.stack([.14+np.sin(a)*.134,-np.cos(a)*.132,heights*rng.uniform(.71,1.24,n)],axis=1)
    c=colors[rng.integers(0,4,n)]*(.83+.23*clump[:,None])
    _geometry('GrassSeed',np.stack([root-edge,root+edge,tip],axis=1),c)
    flowers=Frame(key='Sedge')
    gen=Random(138)
    for i in range(0,n,39):tuft(flowers,gen,x[i],y[i],z[i],heights[i],True)

def hip(f,w,d,h,rise):
    turf=layer(f,'LivingRoof')
    if d>w:f,w,d=f.sub(0,0,0,pi/2),d,w
    x,y=w*.5+.48,d*.5+.48
    for sign in SIDES:
        a,b=(x-y)*sign,x*sign
        turf.q((-x,sign*y,h),(x,sign*y,h),(x-y,0,h+rise),(-x+y,0,h+rise),MOSS)
        turf.tri((b,-y,h),(b,y,h),(a,0,h+rise),MOSS)
        f.b(0,sign*y,h-.108,x*2,.168,.271,DARK)
        f.b(b,0,h-.108,.168,2*y,.271,DARK)
        for side in SIDES:stem(f,(a,0,h+rise),(b,side*y,h),.128,'778747')
    f.b(0,0,h-.182,x*2,y*2,.167,WOOD)
    f.b(0,0,h+rise,w-d+.447,.246,.181,'788244')


def lookout(f):
    # The fire lookout is a timber truss, not a stack of residential floors.
    for i in range(5):
        z=i*3.11
        a,b=2.82-i*.185,2.82-(i+1)*.185
        f.b(0,0,z+3.02,2*b+.38,2*b+.38,.177,WOOD)
        for j in range(4):
            g=f.sub(0,0,z,pi*j/2)
            stem(g,(a,a,-.45 if not i else 0),(b,b,3.11),.166,DARK)
            stem(g,(-a,a,0),(b,b,3.07),.091,WOOD)
            stem(g,(a,a,0),(-b,b,3.07),.091,WOOD)
            if not i:g.b(a,a,-.1,.69,.71,1.41,'b9ac90')
        for side in SIDES:stem(f,(.278*side,0,z),(.278*side,0,z+3.11),.047,DARK)
        for j in range(10):stem(f,(-.29,0,z+.31*j),(.29,0,z+.31*j),.035,PALE)
    f.b(0,0,15.52,6.85,6.85,.36,DARK)
    f.b(0,0,16.201,4.28,4.28,1.03,WOOD)
    for j in range(4):
        t=f.sub(0,0,0,pi*j/2)
        for h in (16.2,16.75):t.b(0,3.27,h,6.67,.103,.11,PALE)
        quad(layer(t,'Windows'),0,2.111,17.575,4.227,1.76,'6693a1')
        for i in range(-3,4):
            t.b(i*1.084,3.27,16.21,.089,.09,1.081,DARK)
            t.b(i*.706,2.132,17.575,.107,.095,1.81,DARK)
    hip(f,5.4,5.4,18.43,2.14)


def station(f):
    # The survey has no door point here. Keep a clear passage on both sides.
    for sign in SIDES:
        f.b(sign*7.59,0,1.291,10.82,10,4.17,'dec99e')
        for side in SIDES:
            g=f.sub(0,side*5,0,0 if side==1 else pi)
            for i in range(4):
                x=sign*(3.56+2.553*i)
                quad(layer(g,'Windows'),x,.028,1.936,1.87,1.95,'81a5a3')
                for s in SIDES:
                    g.b(x+s*.957,.083,1.939,.116,.139,2.13,DARK)
                    g.b(x,.132,1.922+s*1.012,2.07,.258,.117,WOOD)
                g.b(x,.068,1.936,.058,.119,1.98,PALE)
                g.b(x,.073,2.39,1.833,.127,.062,PALE)
            g.b(sign*7.62,.014,.249,10.79,.174,.693,'a88362')
            g.b(sign*2.197,.037,1.6,.216,.28,3.58,DARK)
            lantern(g.sub(sign*1.969,.41,3.024),.264)
    hip(f,26,10,3.38,3.32)
    for j in range(5):f.b(0,(j-2)*2.24,3.124,4.3,.305,.183,DARK)
    for j in SIDES:
        f.b(2.19*j,0,1.61,.24,9.92,3.24,WOOD)
        for h in (1.33,2.21):f.b(2.06*j,0,h,.065,10,.108,PALE)


def frontage(f,w,d,H,k,info):
    height=max(3.23,H*.528)
    if k==337:
        height=4.32
        hip(f,w*.69,d*.7,H-2.53,2.53)
        f.b(0,0,(height+H-2.53)*.5,w*.637,d*.617,H-2.53-height,WOOD)
        hip(f,w*.81,d*.79,8.4,1.17)
        for i in range(4):
            side=f.sub(0,0,0,i*pi/2)
            width,depth=(w*.637,d*.617) if not i%2 else (d*.617,w*.637)
            facade_frame=side.sub(0,depth/2+.036)
            n=ceil(width/.88)
            for j in range(n):
                x=width*((j+.5)/n-.5)
                for h in (7.24,10.28):
                    quad(layer(facade_frame,'RicePaper'),x,0,h,width/n-.068,1.82,PAPER)
                    facade_frame.b(x,.034,h,width/n,.07,.059,DARK)
                    facade_frame.b(x-width/n*.5,.012,h,.079,.12,2.23,DARK)
                    facade_frame.b(x,.092,h-.95,width/n,.296,.135,PALE)
            for sign in SIDES:
                facade_frame.b(sign*width*.48,0,8.9,.157,.184,5.32,DARK)
    body=layer(f,'Stone')
    body.b(0,0,(height-1.22)*.5,w,d,height+1.22,'e4d7b8',True)
    hip(f,w,d,height,2.84 if k==337 else H-height)
    door=info['f']
    for i in range(4):
        g=f.sub(0,0,0,i*pi/2)
        a,b=(w,d) if i%2==0 else (d,w)
        g=g.sub(0,b/2)
        glass=layer(g,'RicePaper')
        center=(door.x-g.x)*g.c+(door.y-g.y)*g.s if cos(g.a-door.a)>.93 else None
        n=ceil(a/2.52)
        g.b(0,.086,.227,a,.215,.65,'a08e77')
        for j in range(n+1):
            x=a*(j/n-.5)
            if center is None or abs(x-center)>1.32:g.b(x,.052,height/2,.197,.176,height,DARK)
            x+=a/(2*n)
            if j==n or center is not None and abs(x-center)<1.35+a/(2*n):continue
            width=a/n-.391
            quad(glass,x,.065,1.833,width,1.8,PAPER)
            for h in (.9,1.65,2.397,2.74):g.b(x,.128,h,width+.16,.141,.067,WOOD)
            for l in range(6):g.b(x+width*(l/5-.5),.073,1.828,.054,.109,1.865,WOOD)
            if k==2362:stall(g,k,x,width,Random(i*10+j))
        if center is None:continue
        entry=g.sub(center,.21)
        for side in SIDES:
            entry.b(1.28*side,0,1.422,.189,.31,2.997,DARK)
            entry.b(side*.594,0,1.283,1.176,.138,2.613,WOOD)
            quad(layer(entry,'RicePaper'),side*.594,.089,1.592,.98,1.636,PAPER)
            entry.b(.119*side,.114,1.165,.06,.058,.35,DARK)
            for h in (1.26,1.81):entry.b(side*.594,.112,h,1.023,.047,.066,DARK)
            lantern(entry.sub(side*1.48,.29,2.803),.192)
        entry.b(0,.26,2.913,3.87,1.16,.163,'567965')
        if k==2363:
            for side in SIDES:
                entry.b(1.923*side,.068,1.923,.706,.14,.173,'519b88')
                entry.b(1.923*side,.067,1.923,.173,.142,.706,'519b88')
