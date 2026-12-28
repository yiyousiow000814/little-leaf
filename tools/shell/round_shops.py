"""Retain the working shops on the curved plans in figure 12.

Plan U is local X and V points into the shell. The survey's polygons include
the shell lip, whereas the fitted plans are centred on the nominal inside
depth. Use that depth for joinery and the surveyed threshold for outdoors.
"""
from math import atan2, cos, sin, sqrt, pi, tau, dist
import json
import random
import numpy as np
from shapely.geometry import Polygon
from mesh import Frame, groups, collision, shade
from shop_parts import (arc, disk, globe, line, plate, shell, button, layer,
                        wood, oak, brass, iron, teal, tar, straw, ivory, coral,
                        pearl, rose)
from craft import roundbox
import grocery as gro
import smokehouse as grill
import buttonworks as buttons
from workshop_source import SOURCE


class Model:
    """Local triangle sets. Keep existing UV-free colours and material slots."""
    def __init__(self):
        self.mesh={}

    @classmethod
    def capture(cls, fn, *args):
        # Original procedural furnishings are built in their original room
        # frame. Their old collision hulls are replaced with the fitted ones.
        model=cls()
        start=len(collision)
        prefix='ShopRoundSource_'
        try:
            fn(Frame(key=prefix+'body'),*args)
        finally:
            del collision[start:]
            for key in list(groups):
                if key.startswith(prefix):
                    data=np.asarray(groups.pop(key))
                    model.mesh[key[len(prefix):]]=data[:,:3],data[:,3].astype(int)
        return model

    @classmethod
    def workshop(cls):
        # The accepted version was archived before the original fine-detail
        # generators disappeared. Use its object boundaries, never the old
        # room, frontage, floor or roof. Undo the survey transform once.
        model=cls()
        with np.load(SOURCE,allow_pickle=False) as src:
            origin,a=json.loads(str(src['meta']))['site']
            turn=np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])
            for key in ('body','punch','wheel0','wheel1','wheel3','drum0',
                        'drum1','carousel','seaGlass','water'):
                name='Shop2488_'+key
                model.mesh[key]=(src[name]-origin)@turn,src['rgb_'+name]
        if len(model.mesh['body'][0])!=204016:
            raise ValueError('Expected the original b45da5c5 workshop source')
        return model

    def place(self, t, origin, scale=(1,1,1), *, key=None, select=None,
              material=None):
        x,y=origin
        m=np.array([[t.c,t.s,0],[-t.s,t.c,0],[0,0,1]])
        for name,(v,c) in self.mesh.items():
            if key and key!=name:continue
            if select is not None:
                s=select(*v.mean(1).T) if callable(select) else select
                v,c=v[s],c[s]
            if not len(v):continue
            v=((v-(x,y,0))*scale)@m+(t.x,t.y,t.h)
            out=groups[layer(t,material or name).key]
            out.extend((*tri,tuple(col)) for tri,col in zip(v.tolist(),c.tolist()))


def piece(t,w,d,h):
    # Closed, low-cost physical volume for detailed imported pieces.
    i=len(groups[t.key])
    t.b(0,0,h*.5,w,d,h,tar,True)
    del groups[t.key][i:]


def ceiling(g,x,y,estimated):
    """Suspend hardware from the actual rib surface, including slight wear."""
    src=groups.get(g.key.split('_')[0]+'|nacre')
    if not src:return estimated
    u,v,z=g.at(x,y)
    points=np.asarray(src,dtype=float)[:,:3]-(u,v,z)
    a,b,c=points.transpose(1,0,2)
    def cross(m,n):return m[:,0]*n[:,1]-m[:,1]*n[:,0]
    w=np.stack([cross(b,c),cross(c,a),cross(a,b)],axis=1)
    hits=(np.abs(w.sum(1))>1e-10)&((w.min(1)>=-1e-10)|(w.max(1)<=1e-10))
    if not hits.any():return estimated
    return float(((w[hits]*points[hits,:,2]).sum(1)/w[hits].sum(1)).max())+.025


def shade_lamp(g,x,y,z,top,c,lights):
    top=ceiling(g,x,y,top)
    p=layer(g,'metal').sub(x,y,z)
    gro.wire(p,(0,0,.091),(0,0,top-z),.012,iron)
    gro.lathe(layer(p,'shade'),0,0,0,[(0,.222),(.048,.219),(.142,.119),(.159,.056)],c,22)
    arc(p,0,0,0,.219,brass,.009,n=24)
    disk(p,0,0,.191,.06,.076,brass)
    globe(layer(p,'lit'),0,0,-.019,.091,'ffe5b9',1,1.19,12)
    lights.append([p.at(0,0,-.173),'ffdfba',3.9])


def stock(t,w,index,food):
    board=layer(t,'wood')
    w-=.018
    board.b(0,-.19,1.049,w,.031,2.098,tar)
    for s in [-1,1]:
        board.b((w/2-.024)*s,0,1.05,.047,.416,2.1,wood)
    for j in range(6):
        z=.062+j*.398
        board.b(0,0,z,w,.423,.044,gro.drift)
        board.b(0,.207,z-.009,w,.029,.067,wood)
        if j==5:break
        q=t.sub(0,0,z+.022)
        kind=(index*2+j)%5
        c=[teal,gro.red,rose,gro.linen,'9eb573'][(index+j)%5]
        if food:
            if kind==0:
                gro.mixed_shelf(q,c)
            elif kind==1:
                for i in range(4 if index!=3 else 2):
                    p=q.sub((i-1.5)*.274,.023,0,.084*sin(i+index))
                    roundbox(p,0,0,.141,.207,.208,.281,c,.018)
                    p.b(0,0,.133,.018,.212,.281,straw)
                    p.b(0,0,.139,.211,.214,.014,straw)
                    shell(p,0,.114,.157,.061,ivory)
            else:
                for i in range(4):
                    if i==3 and j==3:continue
                    x=.291*(i-1.5)
                    if i==1 or (i==2 and j==2):
                        gro.jar(q,x,.034,0,.097,.327,c,(i+index+3*j)%6)
                    elif kind==3:
                        gro.bottle(q,x,.067,0,.076,.317,c if i else gro.brine)
                    else:
                        for k in range(2):
                            disk(layer(q,'metal'),x,.065,.151*(k+1),.093,.143,c if k else gro.brine,14)
                            disk(layer(q,'metal'),x,.065,.151*(k+1),.096,.014,brass,14)
        else:
            for i in [-1,0,1]:
                p=q.sub(i*.347,.014)
                if kind==0:
                    if i:gro.bottle(p,0,0,0,.081,.302,c)
                elif kind==1:
                    for v in range(3):arc(p,0,0,.158,.114-.026*v,oak,.015,True,13)
                    p.b(0,0,.273,.085,.061,.053,ivory)
                elif kind==2:
                    m=layer(p,'metal')
                    plate(m,0,.069,.134,.117,iron,.059,18)
                    arc(m,0,.073,.134,.103,brass,.009,True,15)
                    gro.wire(p,(.053,.04,.21),(.123,.04,.338),.018,wood)
                elif kind==3:
                    p.b(0,0,.16,.291,.023,.302,straw)
                    for n in range(6):
                        button(layer(p,'nacre'),(n%3-1)*.087,.038,.092+.129*(n//3),.034,[teal,ivory,rose][(n+i)%3])
                else:
                    for n in range(3+i):
                        layer(p,'cloth').b(0,.044,.031+.061*n,.271,.235,.058,[ivory,teal,c,gro.linen][n],rot=.071*sin(n+i))
    piece(t,w,.406,2.1)


def flag(g):
    # The pavement pinches to 13 cm at the doorway. The gap here is 57 cm.
    t=g.sub(-2.56,3.86)
    t.rod((0,0,-.69),(0,0,6.4),.075,ivory,.051,18,True)
    disk(layer(t,'stone'),0,0,.081,.132,.547,'8a7963')
    disk(layer(t,'metal'),0,0,.12,.113,.09,iron)
    globe(layer(t,'metal'),0,0,6.422,.078,brass)
    for z in [.251,.285,.321,5.59,6.31]:disk(t,0,0,z,.081,.032,wood)
    gro.wire(t,(-.08,0,.53),(-.061,0,6.319),.011,gro.linen)
    for s in [-1,1]:
        gro.wire(t,(-.058,0,.611),(-.133,0,.611+s*.11),.017,brass)
    cloth=layer(t,'flag')
    for i in range(26):
        def pt(j,z):return .055+j*1.05/26,0,z-.034*j/26
        cloth.q(pt(i,5.6),pt(i+1,5.6),pt(i+1,6.3),pt(i,6.3),'f8bc31')
    return t.at(0,0)


def grocery(g,items,report):
    kitchen=Model.capture(gro.kitchen)
    life=Model.capture(gro.life)
    for name,(t,w,d) in items.items():
        if '货架' in name:
            stock(t,w,int(name[-1]),name.startswith('吃'))
        elif '米缸' in name:
            if name.endswith('1'):
                kitchen.place(t,(-3.22,-7.643),select=lambda x,y,z:x<-2.6)
            else:
                kitchen.place(t,(-1.57,-7.648),(.83,.79,1),select=lambda x,y,z:(x>-2.6)&(x<-.7))
            piece(t,1.421,.563,.739)
        elif name=='煮饭的角落':
            kitchen.place(t,(-.21,-7.764),(.94,.88,1),select=lambda x,y,z:(x>-.7)&(x<.261)&(z<1.13))
            piece(t,.72,.449,.57)
        elif name=='冰柜':
            kitchen.place(t,(1.15,-7.76),(.977,.926,1),select=lambda x,y,z:x>.261)
            piece(t,1.639,.501,.892)
        elif name=='玻璃片木架':
            t.b(0,0,.083,1.309,.576,.162,wood,True)
            for i,h in enumerate([.82,1.1,.973,1.19,1.045]):
                y=(i-2)*.103
                a=(-.546,y,.16);b=(.546,y,.16);c=(.546,y+.025,h+.16);e=(-.546,y+.025,h+.16)
                layer(t,'seaGlass').q(a,b,c,e,'ecf6ed')
                line(t,[a,e,c,b],.006,'91b5a5')
                for x in [-.49,.49]:
                    for s in [-1,1]:t.b(x,y+.027*s,.206,.111,.034,.104,oak)
            for x in [-.604,.604]:
                for y in [-.24,.24]:t.b(x,y,.313,.084,.064,.618,wood)
                t.b(x,0,.546,.083,.559,.076,oak)
                for j in range(5):t.b(x,(j-2)*.102,.404,.05,.019,.251,wood)
            piece(t,1.151,.414,1.)
        elif name=='大家自己拿来卖的':
            life.place(t.sub(0,0,0,pi/2),(2.6,-3.425),(.95,.829,1),
                       select=lambda x,y,z:(x>2.26)&(y< -2.49))
            piece(t,1.414,.431,.78)
        elif '信格' in name:
            t.b(0,-.133,.443,1.019,.024,.879,tar,True)
            for j in range(5):t.b((j-2)*.25,0,.438,.024,.294,.877,oak)
            for j in range(4):t.b(0,0,.023+.28*j,1.019,.301,.037,gro.drift)
            for j in range(12):
                x=(j%4-1.5)*.25;z=.065+.28*(j//4)
                t.b(x,.121,z+.047,.219,.021,.117,wood)
                shell(layer(t,'nacre'),x,.145,z,.075,[ivory,gro.brine,'eb9061','efbc6c'][j%4])
                if (j+int(name[-1]))%3:t.b(x,.017,z+.102,.134,.046,.176,ivory,rot=.122*sin(j))
        elif name=='船柜台':
            q=t.sub(0,4.65)
            gro.hull(q)
            for s in [-1,1]:
                for j in range(4):
                    q.b(.549*s,-6.026,.234+.18*j,.073,.579,.168,oak)
                    gro.wire(q,(.502*s,-6.134,.234+.18*j),(.502*s,-5.93,.234+.18*j),.013,brass)
        elif name=='打牌的地方':
            life.place(t,(-2.92,-2.15),(.938,.938,1),select=lambda x,y,z:(x< -1.91)&(y> -3.23)&(y< -1.23))
            piece(t,.652,.642,.714)
            for a,b in [(-.602,.376),(-.305,-.553),(.573,-.384)]:piece(t.sub(a*.938,b*.938),.27,.27,.38)
        elif name=='还没拆完的货':
            life.place(t,(-2.27,-5.864),(.922,.858,1),select=lambda x,y,z:(x<0)&(y< -4.46))
            piece(t,.822,1.333,.483)

    # Grocery baskets travel between the racks on their original pulleys.
    gro.wire(g,(-4.373,-.469,2.977),(4.373,-.469,2.977),.016,tar)
    for x in [-4.373,4.373]:
        gro.wire(g,(x,-.469,2.977),(x,-.469,ceiling(g,x,-.469,3.42)),.015,iron)
    for i,x in enumerate([-2.,1.9]):
        t=layer(g,'basket'+str(i)).sub(x,-.469)
        plate(t,0,.03,2.946,.083,iron,.068)
        plate(t,0,.04,2.946,.035,brass,.018)
        for s in [-1,1]:gro.wire(t,(0,0,2.942),(s*.248,0,2.559),.012,wood)
        gro.coil(t,0,0,2.25,.271,.31,oak)
    for x,y,top in [(-2.34,1.509,5.014),(.037,1.081,5.773),(2.211,-1.93,4.592)]:
        shade_lamp(g,x,y,2.484,top,teal,report['lights'])
    report['extras']['flag']=flag(g)
    # Reuse loose produce, minus all price cards and roof signage.
    for j,(x,y) in enumerate([(-3.397,3.63),(-4.03,3.29),(-4.69,2.839)]):
        p=g.sub(x,y,-.209,.562)
        gro.crate(p,.642,.561,.528,gro.drift)
        p.b(0,0,.329,.62,.513,.123,wood,True)
        for i in range(18):
            r=p.sub(.133*((i%4)-1.5),.136*((i//4)%3-1),.447+.11*(i//12),i*.81)
            if j==2 and i%2:
                line(r,[(.091*cos(u*.314),0,.081-.109*sin(u*.314)) for u in range(11)],.024,'ffcb32')
            else:
                globe(r,0,0,0,.068,[gro.red,'9abc41','dfaa37'][j],.95,1.143,9)
                gro.wire(r,(0,0,.052),(.016,0,.093),.006,wood)
    bench=g.sub(4.177,3.198,-.113,-.632)
    for s in [-1,1]:
        for y in [-.18,.18]:bench.b(.751*s,y,.163,.085,.093,.566,wood,True)
        gro.wire(bench,(.764*s,-.181,.111),(.764*s,-.23,.861),.042,wood)
    for j in range(3):bench.b(0,(j-1)*.159,.414,1.887,.147,.064,gro.drift,True)
    bench.b(0,-.216,.782,1.893,.074,.132,coral)


def flue(f,h,report):
    # The shell cap is pierced to .32 m. Soot stays within the liner.
    hood=layer(f,'hood')
    grill.band(hood,2.33,1.124,3.03,.284,'c97245',72)
    grill.band(hood,3.03,.284,h-.24,.283,iron,48)
    for z,r,t,R,c in [(2.325,1.104,2.4,1.02,'633928'),(2.4,1.02,2.64,.751,'412926'),
                       (2.64,.751,3.03,.266,'241d1c'),(3.03,.266,h-.19,.265,'352422')]:
        grill.band(layer(f,'basalt'),z,r,t,R,c,48)
    for z,r,count in [(2.34,1.119,36),(2.91,.429,18)]:
        arc(hood,0,0,z,r,'8e482c',.017,n=64)
        for j in range(count):
            a=tau*j/count
            globe(hood,r*cos(a),r*sin(a),z,.022,'e2995b',n=7)
    copper=layer(f,'metal')
    for j in range(48):
        def curve(i):
            a=tau*i/48
            wear=.015*sin(7*a)+.009*sin(13*a)
            return [(r*cos(a),r*sin(a),h+z) for r,z in [
                (.351,-.31),(.306,-.353),(.251,-.332),(.251,.004+wear),
                (.277,.039+wear),(.311,.022+wear),(.335,-.049)]]
        a,b=curve(j),curve(j+1)
        for l,c in enumerate(['754232','643c2e','754637','bc764d','df9961','947456']):
            if l>=3 and sin(j*1.154)>.84:c='518279'
            copper.q(a[l],a[l+1],b[l+1],b[l],shade(c,.975+.068*sin(j)))
        if j%6==0:globe(copper,*a[5],.013,brass,n=8)
    for i in range(7):globe(layer(f,'smoke'),0,0,h+.14+i*.55,.193,'ece1cf',1,1.27,12)
    report['extras']['vent']=f.at(0,0,h)


def restaurant(f,items,report,height):
    prep=items['备鱼台和水槽'][0]
    Model.capture(grill.galley).place(prep,(0,-8.8),(.846,.816,1))
    piece(prep,2.545,.539,.897)
    old=Model.capture(lambda g:grill.family(g,g.sub(0,-5)))
    wash=items['洗碗盆'][0]
    old.place(wash,(-2.23,-8.28),(.938,.863,1),select=lambda x,y,z:(x<0)&(y< -7.62))
    piece(wash,.793,.578,.568)
    fuel=items['木炭'][0]
    old.place(fuel,(2.05,-8.43),(.862,.776,1),select=lambda x,y,z:(x>1.45)&(y< -7.62))
    piece(fuel,.683,.39,.474)
    for i in [1,2]:
        t=items['靠海的长凳 '+str(i)][0]
        for x in [-.481,.481]:
            t.b(x,0,.19,.092,.327,.38,wood)
            t.b(x,-.183,.513,.061,.066,.557,wood)
        for z in [.546,.734]:t.b(0,-.186,z,1.271,.071,.133,grill.cedar)
        t.b(0,0,.372,1.272,.436,.09,wood)
        for j in range(3):
            q=layer(t,'cloth').sub((j-1)*.408,0)
            roundbox(q,0,0,.452,.398,.406,.089,[coral,'cf9d65',ivory,gro.brine][(i+j)%4],.062,.027)
            for s in [-1,1]:
                q.b(.122*s,0,.497,.013,.342,.004,straw)
        piece(t,1.263,.407,.459)
    t=items['小桌'][0]
    old.place(t,(-3.52,-4.17),(.871,.871,1),select=lambda x,y,z:(x> -3.991)&(x< -2.9)&(y> -4.651)&(y< -3.71)&(z>.025))
    piece(t,.49,.49,.653)
    for j in range(44):
        a=-pi+.295+j*(tau-.59)/44
        b=a+(tau-.59)/44
        grill.segment(layer(f,'basalt'),1.938,2.417,a,b,0,.865,'403831',True)
        for row in range(4):
            offset=.044*(row%2)
            grill.volcanic_stone(f,1.916,2.44,a+(offset if j else 0),b+(offset if j<43 else 0),row*.213,.216,shade(grill.lava,random.uniform(.84,1.18)))
        grill.segment(f,1.903,2.449,a,b-.001,.85,.105,shade(grill.cedar,random.uniform(.91,1.097)))
    for j in range(8):
        p=items['吧台凳'+str(j)][0]
        disk(p,0,0,.563,.153,.562,wood,18,True)
        for k in range(5):disk(p,0,0,.272+.025*k,.174,.023,straw)
        disk(p,0,0,.613,.194,.081,oak,22,True)
        gro.lathe(p,0,0,.61,[(0,.193),(.014,.188),(.019,.163),(.019,0)],
                  [gro.red,gro.brine,tar,'bb7f48'][j%4],24)
        for r in [.099,.159]:arc(p,.005,-.001,.632,r,wood,.004,n=20)
        a=atan2(f.x-p.x,p.y-f.y)-f.a
        grill.service(f.sub(0,0,0,a),[0,2,1,4,3,5,1,0][j],(.025*sin(j),.098*cos(j)))
    for i in range(26):
        a=i*tau/26;b=(i+1)*tau/26
        for j in range(4):
            grill.segment(layer(f,'basalt'),.71,.936,a,b-.01,j*.194,.186,shade(grill.lava,random.uniform(.91,1.16)),True)
        grill.segment(f,.709,.95,a,b-.003,.752,.098,shade(grill.red,random.uniform(.93,1.1)))
    disk(f,0,0,.681,.85,.67,'3f2218',32,True)
    grill.embers(f)
    arc(layer(f,'metal'),0,0,.964,.807,iron,.023,n=52)
    for i in range(-11,12):
        x=i*.07;y=sqrt(.807**2-x*x)
        gro.wire(layer(f,'metal'),(x,-y,.96),(x,y,.96),.009,iron)
    grill.grill_load(f)
    report['lights'].append([f.at(0,0,1.51),'ff8b35',4.25])
    flue(f,height,report)
    for a,count in [(1.76,3),(2.432,4),(-1.301,2),(-2.117,4)]:
        q=f.sub(0,0,0,a)
        gro.wire(q,(-1.016,3.873,2.772),(1.016,3.873,2.772),.037,wood)
        for x in [-.958,.958]:gro.wire(q,(x,3.873,2.771),(x,3.873,ceiling(q,x,3.873,3.778)),.016,iron)
        for j in range(count):
            grill.dry_fish(q,(j-1.5)*.428,3.873,2.401+.083*sin(j+a),.151+.029*sin(j*1.77),['bd723d','bd563b','d79852'][j%3],j)
    for x,y in [(-2.66,1.184),(2.931,-1.13)]:shade_lamp(f,x,y,2.379,4.968,'c36642',report['lights'])
    boat=f.sub(-2.849,4.966,-.119,.352)
    grill.iceboat(boat)
    grill.market_fish(boat)


def workshop(g,items,report):
    old=Model.workshop()
    def fixed(t,origin,i,j,s=(1,1,1),material=None):
        old.place(t,origin,s,key='body',select=slice(i,j),material=material)
    def moving(t,key,origin,pivot,s=(1,1,1)):
        old.place(t,origin,s,key=key)
        report['parts'][layer(t,key).key]=[t.at(*pivot),t.a]

    # All four fitted workstations. The third archived press has its wheel
    # removed for repair; leave the loose belt, work cloth and tools in situ.
    axle=layer(g,'metal')
    gro.wire(axle,(-3.789,2.471,2.8),(3.987,2.471,2.8),.041,iron)
    for x in [-3.702,-1.53,1.892,3.91]:
        gro.wire(axle,(x,2.471,2.811),(x,2.471,ceiling(g,x,2.471,3.726)),.028,iron)
        axle.rod((x-.059,2.471,2.8),(x+.059,2.471,2.8),.082,brass,n=13)
    for j,(name,x,i,k) in enumerate([
            ('冲孔机 4',-4.35,92822,103042),('冲孔机 3',-2.75,103042,111897),
            ('冲孔机 1',2.6,111897,120403),('冲孔机 2',4.2,120403,129763)]):
        t=items[name][0].sub(0,0,0,pi)
        origin=(x,-.988)
        fixed(t,origin,i,k,(.992,.98,1))
        if j!=2:
            moving(t,'wheel'+str(j),origin,(.359*.992,-.122*.98,1.173),(.992,.98,1))
            old.place(t,origin,(.992,.98,1),key='punch',select=lambda u,v,h:abs(u-x)<.538)
        # A short universal joint between the common shaft and each angled pulley.
        X,Y,_=t.at(.365,-.356)
        x1=(X-g.x)*g.c+(Y-g.y)*g.s
        y1=(Y-g.y)*g.c-(X-g.x)*g.s
        gro.wire(axle,(x1,2.471,2.8),(x1,y1,2.8),.035,iron)
        globe(axle,x1,2.471,2.8,.074,brass,n=10)
        piece(t,1.236,1.02,.766)

    for j,(i,k,y) in enumerate([(131149,141157,-4.7),(141157,150489,-6.3)]):
        t=items['扣子柜 '+str(j+1)][0]
        t.b(0,-.048,1.099,1.58,.341,2.191,tar,True)
        fixed(t.sub(0,0,0,pi/2),(-5.119,y),i,k,(.674,.974,.978))
        for s in [-1,1]:t.b(.786*s,0,1.098,.024,.421,2.184,wood)
        for z in [.041,2.161]:roundbox(t,0,0,z,1.602,.442,.07,oak,.02)
        if j:
            for x in [-.577,-.16]:
                gro.wire(t,(x,.514,.008),(x,.237,2.128),.026,wood)
            for l in range(7):
                y1=.488-.039*l;z=.212+.285*l
                gro.wire(t,(-.604,y1,z),(-.137,y1,z),.021,oak)
    t=items['选扣圆桌'][0]
    fixed(t,(-1.6,-4.6),151109,151181)
    moving(t,'carousel',(-1.6,-4.6),(0,0,.78))
    piece(t,1.17,1.17,.8)
    for x,y in [(-1.131,.296),(1.192,-.363),(-.222,-1.16)]:
        gro.stool(t.sub(x,y),.169,.43,wood)
    t=items['卖扣子的柜台'][0]
    for i,k in [(151181,159411),(159429,159453),(160884,162266)]:
        fixed(t,(1.55,-3.6),i,k,(.969,.905,1),'paint')
    old.place(t,(1.55,-3.6),(.969,.905,1),key='seaGlass')
    piece(t,1.826,.538,.966)
    t=items['椅子'][0]
    fixed(t,(1.5,-4.3),162266,165332,(.71,.69,1))
    piece(t,.351,.343,.462)
    fixed(g,(.21,-4.04),165332,167516,material='nacre')
    t=items['拣好坏的长桌'][0]
    fixed(t,(4.2,-3.3),167516,178814)
    piece(t,2.048,.663,.78)
    for i in [-1,1]:piece(t.sub(.54*i,-.645),.28,.28,.401)
    for i in [1,2]:
        t=items['烘干架 '+str(i)][0]
        for s in [-1,1]:t.b(.846*s,0,.85,.068,.668,1.697,wood,True)
        for j in range(5):
            z=.261+.327*j
            for s in [-1,1]:t.b(0,.301*s,z,1.746,.047,.072,wood)
            for k in range(21):t.b((k-10)*.083,0,z,.011,.587,.013,'a38360')
            for k in range(9):t.b(0,.066*(k-4),z,1.686,.012,.011,'b99b78')
            for k in range(17-j*2):
                button(layer(t,'nacre'),-.757+k*.092,.193*sin(k*5.11+j+i),z+.026,.039,pearl,True)
        piece(t,1.713,.613,1.618)
    t=items['滚磨木桶'][0]
    fixed(t,(3.997,-6.1),129763,130885,(.91,.967,1))
    for i in [0,1]:
        moving(t,'drum'+str(i),(3.997,-6.1),((i-.5)*1.112*.91,0,.866),(.91,.967,1))
    for s in [-1,1]:gro.wire(t,(1.043,-.144*s,.867),(1.043,-.144*s,2.657),.026,wood)
    t.rod((1.003,0,2.66),(1.083,0,2.66),.147,iron,n=18)
    gro.wire(t,(1.043,0,2.657),(.878,.27,ceiling(t,.878,.27,3.211)),.035,iron)
    piece(t,1.946,.889,1.174)
    t=items['贝壳袋'][0]
    fixed(t.sub(0,0,0,pi/2),(2.435,-6.453),199768,204016,material='cloth')
    piece(t,.828,.397,.472)
    t=items['吃午饭的角落'][0]
    fixed(t,(-3.575,-7.225),192938,199768,(.958,.95,1))
    piece(t,1.617,.638,.654)

    # The throughway is on the negative-X side of the annex. Its three
    # stone troughs wrap the opposite wall and keep their water and contents.
    x=5865.8-g.x;y=15822.1-g.y
    annex=g.sub(x*g.c+y*g.s,y*g.c-x*g.s)
    report['extras']['baths']=[]
    for j,(i,k,y0) in enumerate([(10478,21008,-3.75),(21008,28494,-5.2),(28494,32256,-6.65)]):
        a=(1-j)*1.31
        t=annex.sub(1.169*cos(a),1.169*sin(a),0,a+pi/2)
        fixed(t,(7.2,y0),i,k,(.791,.833,1),'stone')
        old.place(t,(7.2,y0),(.791,.833,1),key='water',select=lambda x,y,z:abs(y-y0)<.64)
        piece(t,1.141,.892,.677)
        report['extras']['baths'].append(t.at(0,0))
    # The old shell pile and sorting apron, without street signs.
    fixed(g.sub(-3.664,4.446,-.177,.422),(-4.15,1.19),37464,80252,(.917,.873,1),'nacre')
    buttons.drying_line(g.sub(-2.451,4.529))
    for x in [-.041,2.439]:
        gro.wire(g,(x,-3.151,2.36),(x,-3.151,ceiling(g,x,-3.151,3.48)),.021,iron)
    buttons.tools_and_apron(g.sub(-.733,4.222))
    for y in [.589,2.321]:
        gro.wire(g,(4.704,y,2.04),(4.704,y,ceiling(g,4.704,y,3.018)),.023,iron)
    for x,y,top in [(-2.631,-.301,5.738),(1.162,1.107,6.018),(3.512,-.931,5.162)]:
        shade_lamp(g,x,y,2.589,top,ivory,report['lights'])


def build(f,row,poly,door,height,furniture):
    plan=furniture[row['名字']]
    g=layer(f,'body')
    report=dict(count=len(plan['家具']),lights=[],parts={},extras={},furniture=[])
    items={}
    half=plan['深']*.5
    for item in plan['家具']:
        name=item['名字']
        if name=='吧台凳':name+=str(sum(k.startswith(name) for k in items))
        x,v=item['中心'];y=half-v
        pts=[(u,half-v) for u,v in item['轮廓']]
        w=dist(pts[0],pts[1]);d=dist(pts[1],pts[2])
        a=0.
        if len(pts)==4 and name not in ('船柜台','打牌的地方','还没拆完的货','拣好坏的长桌','卖扣子的柜台','椅子'):
            a=atan2(pts[1][1]-pts[0][1],pts[1][0]-pts[0][0])
            if y*cos(a)-x*sin(a)>0:a+=pi
        items[name]=(g.sub(x,y,0,a),w,d)
        report['furniture'].append(dict(name=item['名字'],center=g.at(x,y),angle=g.a+a,
            clearance=round(poly.exterior.distance(Polygon(pts)),3)))
    state=random.getstate()
    try:
        random.seed(row['Codex编号'])
        if row['Codex编号']==12108:grocery(g,items,report)
        elif row['Codex编号']==2324:restaurant(g,items,report,height)
        else:workshop(g,items,report)
    finally:
        random.setstate(state)
    return report
