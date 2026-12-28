"""Small exterior fixtures and survey landmarks used in areas 14–32."""
from math import cos,sin,pi,tau
from random import Random

import topo
from mesh import Frame,shade
from gardens import Model,line
from things import column,oval,ring,SIDES,WOOD,BARK,GOLD,IRON,CREAM,BLUE,RED,MINT,STONE,ZINC
from desert_props import camel,contour

KINDS=set('ballcourt stele pump hatch chime handcart rb_3 rb_24 culvert fall sawhorse mushlog churn tball bed snowheap camel pebbles rug rack2 deer rb_25 glow tiller bale_y smoke dune rb_14'.split())
COPPER='9f6944'
IVORY='f2e4ce'


def _court(f):
    # School 2257 has its sports ground on the flat roof (78.7 + 9.8 m).
    if (f.x,f.y)==(9975.1,10312.2):
        f.h=88.5
        f.ground=None
    def pt(x,y,h=.068):
        return x,y,f.grade(x,y)+h
    def mark(a,b):
        f.rod(pt(*a,.093),pt(*b,.093),.037,IVORY,n=5)
    for i in range(16):
        for j in range(10):
            x,y=i-8,(j-5)*.94
            f.q(pt(x,y),pt(x+1,y),pt(x+1,y+.94),pt(x,y+.94),
                'b4674b' if j in (0,9) else '689588' if i in (0,1,14,15) else '709d8e',True)
    for s in SIDES:
        for j in range(8):
            mark((s*(j*.87),3.76),(s*(j+1)*.87,3.76))
            mark((s*(j*.87),-3.76),(s*(j+1)*.87,-3.76))
            mark((s*6.96,(j-4)*.94),(s*6.96,(j-3)*.94))
            if s>0:
                mark((0,(j-4)*.94),(0,(j-3)*.94))
        for t in SIDES:
            mark((s*6.96,t*1.39),(s*4.22,t*1.39))
        mark((s*4.22,-1.39),(s*4.22,1.39))
        g=f.sub(7.52*s,0,f.grade(7.52*s,0),pi if s>0 else 0)
        column(g,0,0,-.16,3.533,.078,'57676c')
        g.rod((0,0,2.612),(.671,0,3.342),.058,IRON)
        g.b(.694,0,3.427,.092,1.671,1.05,IVORY)
        for t in SIDES:
            g.b(.746,.344*t,3.27,.025,.042,.418,RED)
            g.b(.746,0,3.27+.216*t,.025,.735,.043,RED)
        rim=g.sub(.987,0,3.064)
        ring(rim,.251,.212,'cc513b')
        for j in range(9):
            a=j*tau/9
            for sign in SIDES:
                v=a+sign*.67
                rim.rod((.223*cos(a),.223*sin(a),0),(.152*cos(v),.152*sin(v),-.329),.012,IVORY,n=4)
    for j in range(24):
        def arc(i):
            return 1.146*cos(i*tau/24),1.146*sin(i*tau/24)
        mark(arc(j),arc(j+1))


def _roundabout(f,k):
    for i in range(40):
        a=i*tau/40
        x,y=5.4*cos(a),5.4*sin(a)
        f.sub(x,y,f.grade(x,y),a).b(0,0,-.028,.343,.848,.353,'b9ae97' if i%2 else 'a79c8a')
    if k=='rb_3':
        for z,r,h in ((0,1.475,.215),(.213,1.271,.246),(.448,1.086,.226)):
            column(f,0,0,z,h,r,'ae9881',r-.063,12)
        for i in range(4):
            for j in range(8):
                g=f.sub(0,0,0,(j+.5*(i%2))*tau/8)
                h=.516 if i<3 else (.117,.076,.209,.386,.496,.407,.385,.248)[j]
                g.b(.717,0,.659+i*.509+h/2,.319,.596,h,
                    shade('b0a48e',1-.042*((j+i)%3)))
        column(f,0,0,.657,1.647,.659,'948575',n=10)
    elif k=='rb_24':
        column(f,0,0,-.285,.663,1.844,'9e9689',n=12)
        for s in SIDES:
            f.b(s*1.238,0,1.426,.219,.297,2.196,BARK)
            f.b(s*1.238,0,.562,.362,.407,.364,IRON)
        f.b(0,0,2.582,3.163,.317,.239,WOOD)
        column(f,0,0,2.076,.419,.089,IRON)
        column(f,0,0,1.331,.71,.621,'558375',.441,16)
        column(f,0,0,1.012,.345,.866,'6e9181',.627,16)
        for z,r in ((1.014,.871),(1.191,.76),(1.848,.534),(2.014,.47)):
            column(f,0,0,z,.055,r,'bb8c50',n=16)
        column(f,0,0,.781,.364,.06,IRON)
        oval(f,0,0,.791,.122,.122,.15,COPPER)
    elif k=='rb_25':
        f.rod((0,0,-.351),(0,0,1.183),2.371,'f4e9d7',.297,11)
        f.rod((0,0,.864),(0,0,1.196),.769,'fff9e6',.228,11)
        f.rod((1.698,0,.121),(.633,0,2.219),.054,WOOD)
        f.b(1.697,0,.125,.081,1.344,.096,BARK)
        for j in range(11):
            f.rod((1.697,(j-5)*.116,.132),(1.821,(j-5)*.116,.021),.021,WOOD)
    else:
        for i in range(3):
            a=i*tau/3
            g=f.sub(1.39*cos(a),1.39*sin(a),0,a)
            column(g,0,0,-.14,1.247,.712,'b57147',.939,14)
            column(g,0,0,1.106,.522,.938,'c9865e',.689,14)
            column(g,0,0,1.619,.144,.753,'a95c3a',n=14)
            column(g,0,0,1.756,.022,.671,'76b5bc',n=14)
            g.rod((.138,0,1.795),(1.063,0,2.25),.046,WOOD)
            oval(g,.108,0,1.813,.214,.166,.116,BARK)


def _wind_stones(f):
    # Each of the seven standing stones has an actual opening facing out to sea.
    for i in range(7):
        a=(i-3)*.304
        x,y=3.98*sin(a),3.98*cos(a)-3.96
        g=f.sub(x,y,f.grade(x,y),-a)
        h=(.924,1.163,1.281,1.104,1.417,1.033,.947)[i]
        c=('a49985','908979','b3a38a')[i%3]
        def pt(j,side,hole):
            v=tau*j/12
            r=.102+.009*(i%4)
            if hole:
                return r*cos(v),side*.188,h+r*sin(v)
            return .43*cos(v),side*.194,h*.816+.607*sin(v)
        for j in range(12):
            for side in SIDES:
                g.q(pt(j,side,False),pt(j+1,side,False),pt(j+1,side,True),pt(j,side,True),c)
            for hole in (True,False):
                g.q(pt(j,-1,hole),pt(j,1,hole),pt(j+1,1,hole),pt(j+1,-1,hole),shade(c,.704 if hole else .927))
        g.b(0,0,h*.232-.078,.662,.391,h*.57+.253,c,True)


def _pump(f):
    if f.x not in (11115.,11119.):
        # The other sites are volunteer fire houses with manual water pumps.
        from reg_wear import _pump as hand_pump
        hand_pump(f,'')
        column(f,.424,0,0,.353,.191,ZINC,.238,10)
        column(f,.424,0,.354,.017,.211,'6d9da3',n=10)
        return
    f.b(0,0,.084,1.758,1.044,.197,'afa698')
    f.b(0,0,.659,.72,.615,1.072,RED,True)
    f.b(0,0,1.369,.848,.688,.714,CREAM)
    f.b(0,0,1.773,.931,.769,.124,RED)
    for s in SIDES:
        f.b(0,s*.349,1.446,.61,.027,.259,IRON)
        for j in range(4):
            f.b(.139*(j-1.5),s*.368,1.442,.071,.022,.126,'bbd1b5')
        f.b(0,s*.318,.727,.396,.018,.117,CREAM)
    line(f,[(.349,0,.486),(.596,0,.193),(.883,0,.283),(.912,0,1.21),
            (.716,0,1.583),(.532,0,1.553),(.441,0,1.29)],.043,IRON,7)
    f.rod((.446,0,1.317),(.534,0,.917),.071,GOLD,n=6)

def _water(f,rng):
    def pt(x,y):
        u,v=f.at(x,y)[:2]
        h=topo.water(u,v) if hasattr(topo,'_water') else f.h-x*.48
        return x,y,(h-f.h)/f.scale+.132
    for j in range(14):
        y=(j-6.5)*.291
        low=rng.uniform(-4.55,-2.19)
        width=rng.uniform(.188,.299)
        c=rng.choice(('68bdc3','97d4d2','c9eded','95cdce'))
        for i in range(13):
            x=low+(4.56-low)*i/13
            u=low+(4.56-low)*(i+1)/13
            a=y+.121*sin(x*2+j)
            b=y+.121*sin(u*2+j)
            f.q(pt(x,a),pt(u,b),pt(u,b+width),pt(x,a+width),IVORY if (i+j)%7==0 else c)
        oval(f,*pt(rng.uniform(2,4.46),y),.315,.157,.096,'d6f3ed',6)


def _city(f,k,rng):
    if k=='ballcourt':
        _court(f)
    elif k=='stele':
        f.b(0,0,.023,5.926,3.241,.534,'9b927d',True)
        f.b(0,0,.409,4.451,2.368,.322,STONE)
        f.b(0,0,.743,3.123,1.817,.392,'8b887f')
        f.b(0,0,1.957,2.347,1.183,2.165,STONE,True)
        f.b(0,0,3.096,2.64,1.391,.186,'8b887f')
        f.b(0,0,3.279,2.354,1.123,.211,STONE)
        for side in SIDES:
            g=f.sub(0,.604*side,2.139)
            g.b(0,0,0,1.815,.06,1.39,'a0927f')
            ring(g.sub(0,.041*side,0),.463,.401,'d7c3a1',16,True)
            for s in SIDES:
                g.b(.181*s,.056*side,-.028,.128,.038,.506,'d7c3a1')
            g.b(0,.06*side,.148,.581,.038,.114,'d7c3a1')
    elif k=='hatch':
        # Twin recessed covers at the old city's underground waste collection point.
        f.b(0,0,-.06,2.779,2.778,.332,'ada497',True)
        for side in SIDES:
            f.b(.658*side,0,.121,1.28,2.627,.101,IRON)
            for i in range(8):
                f.b(.658*side,(i-3.5)*.312,.176,1.227,.284,.029,'75807b')
            for y in (-.859,.859):
                f.b(side*1.242,y,.191,.181,.283,.086,'99815a')
            line(f,[(side*.198,-.152,.187),(side*.198,-.152,.296),
                    (side*.198,.152,.296),(side*.198,.152,.187)],.031,IRON)
    elif k=='chime':
        if (f.x,f.y)==(11292.,9466.):
            _wind_stones(f)
            return
        column(f,-.392,0,-.148,2.512,.058,BARK)
        f.b(0,0,2.33,1.036,.098,.101,WOOD)
        f.rod((0,0,2.296),(0,0,1.975),.013,IRON)
        column(f,0,0,1.896,.108,.171,BARK,.098)
        for j in range(6):
            x,y=.13*cos(j*tau/6),.13*sin(j*tau/6)
            h=rng.uniform(1.491,1.614)
            column(f,x,y,h,1.913-h,.024,rng.choice((GOLD,COPPER,'87bec4')))
        column(f,0,0,1.353,.557,.011,IRON)
        oval(f,0,0,1.619,.059,.059,.059,BARK)
        f.q((-.046,0,1.374),(.051,0,1.374),(.12,.096,1.174),(.015,.096,1.185),RED)
    elif k=='pump':
        _pump(f)
    elif k=='handcart':
        from coast_port import _fixtures
        _fixtures(f,k,1,None,None,rng)
        for side in SIDES:
            f.rod((0,.617*side,.304),(0,.655*side,.304),.133,ZINC,n=9)
        for x in (-.449,.427):
            f.b(x,0,.611,.541,.609,.261,'c19260')
            f.b(x,0,.75,.087,.613,.037,BARK)
    elif k=='culvert':
        # The road passes across the ravine, with the outlet below the path.
        g=f.sub(0,-2.318,-3.822)
        for j in range(16):
            def pt(i,r,t):
                return r*cos(i*pi/16),t,r*sin(i*pi/16)
            for t in (-.298,.298):
                g.q(pt(j,2.147,t),pt(j+1,2.147,t),pt(j+1,1.641,t),pt(j,1.641,t),
                    'aaa394' if j%2 else '93877a')
            for r in (2.147,1.641):
                g.q(pt(j,r,-.298),pt(j+1,r,-.298),pt(j+1,r,.298),pt(j,r,.298),STONE)
            g.tri(pt(j,1.641,0),pt(j+1,1.641,0),(0,0,0),'344b4e')
        for side in SIDES:
            g.b(1.894*side,0,-.46,.506,.603,.961,'9c958a')
        g.b(0,0,-.43,3.316,.119,.876,'344b4e')
    elif k=='fall':
        _water(f,rng)


def fixture(p,f):
    k=p['kind']
    if k not in KINDS:
        return False
    rng=Random(f'{k}:{f.x}:{f.y}')
    ground=topo.z if hasattr(topo,'_surface') else None
    g=Model(f,p.get('scale',1.),ground)
    if k.startswith('rb_'):
        _roundabout(g,k)
    elif k in ('ballcourt','stele','hatch','chime','pump','handcart','culvert','fall'):
        _city(g,k,rng)
    else:
        _village(g,k,rng)
    return True


def _deer(f,rng):
    c=rng.choice(('c38149','bf815b','9e6140','ce965a'))
    contour(f,[(-.733,.813,.071,.104),(-.614,.841,.221,.288),(-.381,.854,.237,.291),
               (.068,.86,.224,.25),(.369,.872,.197,.271),(.496,.997,.146,.162)],c)
    pace=rng.uniform(-.166,.166)
    for s in SIDES:
        x=.459*s-.076
        for t in SIDES:
            y=t*.128
            foot=x+t*s*pace
            h=f.grade(foot,y)
            knee=x-.121 if s<0 else x+.042
            f.rod((x,y,.876),(knee,y,.493),.104,c,.053,7)
            f.rod((knee,y,.494),(foot,y,h+.071),.05,shade(c,.792),.029,6)
            oval(f,foot+.016,y,h+.037,.065,.045,.052,IRON,5)
        for i in range(6):
            x=-.533+.133*i
            oval(f,x,s*.221,.915+.058*sin(i*2),.031,.019,.03,CREAM,5)
    f.rod((-.652,0,.866),(-.846,0,1.04),.101,IVORY,.038,6)
    lift=rng.uniform(-.23,.086)
    end=(.666,0,1.407+lift)
    f.rod((.271,0,.857),end,.207,c,.116,8)
    q=f.sub(*end,rng.uniform(-.512,.471))
    oval(q,.056,0,.041,.166,.139,.167,c,8)
    oval(q,.217,0,-.023,.144,.096,.09,'d6a774')
    oval(q,.338,0,-.021,.061,.076,.052,'49372e')
    antlers=rng.random()<.42
    for s in SIDES:
        oval(q,.109,s*.124,.073,.028,.02,.031,'362734')
        q.rod((-.02,s*.072,.113),(-.109,s*.246,.275),.059,c,.019,7)
        if antlers:
            line(q,[(0,s*.065,.144),(-.12,s*.153,.452),(-.037,s*.279,.712)],.029,BARK)
            q.rod((-.113,s*.153,.438),(.108,s*.168,.601),.025,BARK,.011,5)
            q.rod((-.08,s*.203,.54),(-.232,s*.262,.711),.023,BARK,.009,5)


def _farm(f,k,rng):
    if k=='camel':
        camel(f,rng)
    elif k=='deer':
        _deer(f,rng)
    elif k=='churn':
        column(f,0,0,-.047,.552,.19,'a2afa8',n=12)
        column(f,0,0,.49,.109,.191,ZINC,.122,12)
        column(f,0,0,.598,.097,.122,IRON,.119,10)
        column(f,0,0,.694,.038,.143,'bec4b2',n=10)
        for s in SIDES:
            line(f,[(s*.152,0,.479),(s*.241,0,.479),(s*.241,0,.371),(s*.164,0,.371)],.016,IRON)
        line(f,[(-.064,0,.722),(-.064,0,.784),(.064,0,.784),(.064,0,.722)],.014,BARK)
    elif k=='sawhorse':
        for side in SIDES:
            x=1.478*side
            for s in SIDES:
                y=.597*s
                f.rod((x,y,f.grade(x,y)-.08),(x,-.274*s,1.269),.101,WOOD,n=4)
            f.b(x,0,.496,.096,.905,.109,BARK)
        f.b(0,0,.679,3.331,.132,.175,BARK)
        f.rod((-2.39,0,1.239),(2.41,0,1.275),.281,'73543d',.202,9)
        f.rod((-2.39,0,1.239),(-2.409,0,1.239),.232,'dea763',n=9)
        f.rod((2.41,0,1.275),(2.426,0,1.275),.179,'dfa869',n=9)
        for i in range(3):
            f.rod((-2.407-i*.004,0,1.239),(-2.411-i*.004,0,1.239),.165-i*.047,
                  'c98b4a' if i%2==0 else 'e3b67e',n=8)
    elif k=='rack2':
        for x in (-2.068,2.068):
            for y in (-.594,.594):
                z=f.grade(x,y)
                f.b(x,y,(z+.92)/2,.119,.111,1.158-z,BARK)
        for i in range(12):
            f.b(0,(i-5.5)*.124,.998,4.626,.11,.073,WOOD)
        for j in range(43):
            x=.417*(j%11-5)+rng.uniform(-.068,.068)
            y=.305*(j//11-1.5)
            oval(f,x,y,1.061,.224,.133,.058,rng.choice(('934552','884038','af5044')),5)
    elif k in ('mushlog','glow'):
        glow=k=='glow'
        if not glow:
            for s in SIDES:
                y=.251*s
                f.rod((-2.39,y,.213+f.grade(-2.39,y)),(2.39,y,.213+f.grade(2.39,y)),.23,BARK,n=9)
                f.rod((2.39,y,.213+f.grade(2.39,y)),(2.414,y,.213+f.grade(2.39,y)),.218,WOOD,n=9)
        for j in range(12):
            x=rng.uniform(-.653,.653) if glow else (j%6-2.5)*.701+rng.uniform(-.18,.156)
            y=rng.uniform(-.579,.601) if glow else (-.259 if j<6 else .259)
            z=f.grade(x,y) if glow else .368+(f.grade(-2.39,y)*(2.39-x)+f.grade(2.39,y)*(2.39+x))/4.78
            h=rng.uniform(.179,.492 if glow else .229)
            column(f,x,y,z-.05,h+.053,.047,IVORY,.029,6)
            g=f.sub(x,y,z+h,key='PorchLight' if glow else f.key)
            color=rng.choice(('88e7ce','f7dc81','9ce8a1') if glow else ('a27453','ba7951','855939'))
            column(g,0,0,-.033,.061,.133,CREAM,.159,8)
            column(g,0,0,.025,.094,.161,color,.051,8)
    elif k=='tiller':
        f.b(.234,0,.612,2.188,.373,.233,IRON)
        f.b(.791,0,.878,1.013,.674,.489,RED,True)
        f.b(.844,0,1.112,.877,.623,.126,CREAM)
        f.b(1.299,0,.883,.037,.447,.247,IRON)
        for i in range(5):
            f.b(1.329,(i-2)*.081,.883,.023,.043,.247,ZINC)
        column(f,.578,.091,1.073,.368,.042,IRON)
        for s in SIDES:
            f.rod((.437,s*.263,.423),(.437,s*.623,.423),.408,IRON,n=12)
            f.rod((.437,s*.623,.423),(.437,s*.644,.423),.219,CREAM,n=10)
            for i in range(12):
                a=i*tau/12
                f.rod((.437+.403*cos(a),s*.294,.423+.403*sin(a)),
                      (.437+.403*cos(a+.244),s*.596,.423+.403*sin(a+.244)),.04,'393d39',n=4)
            f.rod((-.521,.193*s,.519),(-1.87,.477*s,1.045),.047,MINT)
            f.rod((-1.813,.471*s,1.039),(-2.185,.502*s,1.046),.065,IRON)
        f.rod((1.394,-.687,.282),(1.394,.687,.282),.076,IRON)
        for j in range(5):
            f.rod((1.387,.299*(j-2),.277),(1.674,.299*(j-2),.041),.083,BARK,n=4)
    elif k=='bale_y':
        for j in range(5):
            f.b(0,0,.081+j*.154,rng.uniform(1.061,1.153),rng.uniform(.866,.961),.176,
                rng.choice(('b99b65','897965','bd9b64','988e82')))
        for x in (-.387,.387):
            for s in SIDES:
                f.b(x,.482*s,.427,.049,.042,.792,'6e877c')
            f.b(x,0,.824,.049,1.009,.028,'6e877c')


def _village(f,k,rng):
    if k in ('pebbles','snowheap','dune'):
        snow=k=='snowheap'
        pebble=k=='pebbles'
        n=38 if pebble else 7
        for i in range(n):
            a=i*2.39996
            r=(i/n)**.5
            x,y=r*cos(a)*(3.148 if pebble else 1.274),r*sin(a)*(2.543 if pebble else .674)
            c=rng.choice(('788584','b39f91','959e95','857e71') if pebble else
                         ('ebf4f7','dfeaf5','edf0f2') if snow else ('d8aa67','e2b268','eabf76'))
            size=rng.uniform(.097,.351) if pebble else 1.051-r*.48
            oval(f,x,y,f.grade(x,y)-.021,size,.814*size,(.5 if pebble else .832)*size,c,7)
    elif k=='rug':
        tone=rng.choice(('974a44','a75535','41807b'))
        for j in range(11):
            y=(j-5)*.191
            for i in range(16):
                x=(i-7.5)*.207
                diamond=abs(i-7.5)+abs(j-5)
                c=CREAM if diamond in (2.5,4.5) else GOLD if i in (1,14) or j in (1,9) else tone
                def pt(u,v):
                    return u,v,f.grade(u,v)+.071
                f.q(pt(x-.104,y-.096),pt(x+.104,y-.096),pt(x+.104,y+.096),pt(x-.104,y+.096),c)
            for s in SIDES:
                f.rod(pt(1.641*s,y),pt(1.74*s,y+.032),.022,CREAM,n=4)
    elif k=='tball':
        f.b(0,0,.77,3.493,1.128,.086,'487e73',True)
        for x in (-1.344,1.344):
            for y in (-.426,.426):
                z=f.grade(x,y)
                f.b(x,y,(z+.689)*.5,.083,.083,.83-z,IRON)
        for s in SIDES:
            f.b(0,s*.53,.818,3.478,.032,.009,IVORY)
            f.b(s*1.709,0,.818,.033,1.116,.009,IVORY)
        for j in range(5):
            f.b(0,0,.84+.03*j,.012,1.191,.009,IVORY)
        for j in range(16):
            f.b(0,(j-7.5)*.079,.901,.012,.012,.165,IRON)
        f.rod((1.171,.129,.822),(1.171,.129,.854),.096,RED,n=10)
        f.b(1.289,.128,.836,.201,.048,.038,WOOD)
        oval(f,.618,-.226,.845,.028,.028,.028,CREAM)
    elif k=='bed':
        f.b(0,0,.491,2.116,1.007,.109,'619897',True)
        f.b(0,0,.613,2.038,.961,.148,'fff4de')
        f.b(.261,0,.728,1.481,.981,.118,'92c7c6')
        f.b(-.396,0,.799,.241,.981,.041,IVORY)
        oval(f,-.783,0,.76,.21,.423,.111,'fffbeb',9)
        for s in SIDES:
            for y in (-.43,.43):
                z=f.grade(s,y)
                column(f,s,y,z+.08,.826-z,.036,ZINC,n=6)
                f.rod((s,y-.034,z+.077),(s,y+.034,z+.077),.088,IRON,n=8)
            f.rod((s,-.44,.907),(s,.44,.907),.04,'528280')
    elif k=='smoke':
        # The smoke marker sits downwind of the mapped chimney. Keep the
        # base attached to its cap and let the puffs drift towards this point.
        x,y=12412.,6616.5
        stack=Frame(x,y,(topo.z(x,y) if f.ground else f.h)+18.677*1.6,0,f.key)
        for i in range(7):
            t=i/5
            oval(stack,t*(f.x-x),t*(f.y-y),i*1.145+.469,1.095+.198*i,
                 .953+.157*i,1.337+.133*i,'dacdbd' if i<4 else 'ebe1d1',9)
    else:
        _farm(f,k,rng)
