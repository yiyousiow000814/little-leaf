"""Repairs, disused objects and abandoned boats from the regional wear survey."""
import json
from functools import lru_cache
from math import cos, sin, pi, tau
from pathlib import Path

from mesh import Frame, shade
from gardens import Model, line, blade
from things import column, oval, WOOD, BARK, GOLD, MINT, RED, IRON, STONE, CREAM, ZINC, BLUE
from coast_port import _boat

DARK, RUST, CORD, WHITE, JADE = '433638', 'a25e42', 'deb879', 'ffefd7', '288782'
MOSS, GREEN, LIME = '697e40', '479254', '9abb53'
SIDES = (-1,1)


@lru_cache(None)
def _survey(D):
    items=json.loads((D.parent/'共用'/'坏掉的东西.json').read_bytes())['东西']
    rows={(r['地图上的种类'],r['x'],r['y']):r for r in items
            if r['地方']==D.name and '房子id' not in r
            and r['地图上的种类'] not in ('lamp','gaslamp','glowlamp')}
    if not rows:
        return {}
    # The damage register is rounded to decimetres. Resolve its anchors once
    # for both omission of the intact prop and placement of its replacement.
    points={(a['properties']['kind'],*a['geometry']['coordinates'])
            for a in json.loads((D/'地图/小物件.geojson').read_bytes())['features']
            if a['geometry']['type']=='Point'}
    for key in list(rows):
        kind,x,y=key
        if key in points or rows[key].get('位置'):
            continue
        matched=[p for p in points if p[0]==kind and abs(p[1]-x)<=.051 and abs(p[2]-y)<=.051]
        if len(matched)==1:
            rows[matched[0]]=rows.pop(key)
    return rows


def skip(D,p,x,y):
    row=_survey(Path(D)).get((p['kind'],x,y))
    return bool(row and not row.get('位置'))


def _rail(f,a,b):
    # Brass pins sit proud on the face of the paddle.
    f.rod((a,-.132,b),(a,-.111,b),.022,'f8c064',n=8)
    f.rod((a,-.111,b),(a,-.106,b),.009,IRON,n=6)


def _paddle(f):
    f.rod((-1.15,-.18,.787),(.63,-.18,.84),.05,'d39757',.059,10)
    f.rod((-1.12,-.18,.69),(-1.12,-.18,.883),.046,BARK,n=8)
    for x in (-.94,-.87,.32,.38):
        h=.821+.03*x
        f.rod((x,-.18,h),(x+.04,-.18,h+.001),.061,JADE,n=8)
    parts=[(.456,.053),(.612,.12),(.95,.163),(1.045,.151),(1.105,.132),(1.164,.081),(1.18,.022)]
    def pt(p,t,s):
        return (p[0],-.18+s*.046,.821+.03*p[0]+p[1]*t)
    for i,(a,b) in enumerate(zip(parts,parts[1:])):
        c=('c8824d',JADE,WHITE,RED,JADE,JADE)[i]
        for s in SIDES:
            f.q(pt(a,-1,s),pt(a,1,s),pt(b,1,s),pt(b,-1,s),c)
            f.q(pt(a,s,-1),pt(a,s,1),pt(b,s,1),pt(b,s,-1),shade(c,.8))
    for x in (-.74,.74):
        _rail(f,x,.821+x*.03)
    for x,l in ((-.44,.205),(.14,.125)):
        f.b(x,-.246,.643,l,.078,.095,BARK)
        f.tri((x-l*.5,-.208,.688),(x,-.208,.714),(x+l*.5,-.208,.688),CORD)


def _bench(f,name):
    if name=='红岩村':
        _inlaid_stone(f)
        return
    if name in ('森林小镇','雪山村庄'):
        _crooked_bench(f,name=='森林小镇')
        return
    c={'云端城市':'a09a8f','海门村':'d0bfa5','苔径口':'775641'}.get(name,'b2784c')
    for s in SIDES:
        for y in (-.204,.204):
            x=.74*s
            low=f.grade(x,y)-.065
            f.b(x,y,(low+.39)*.5,.099,.093,.39-low,BARK)
        f.b(.74*s,0,.381,.13,.51,.073,BARK)
        if name!='长滩村':
            f.b(.74*s,-.27,.65,.085,.086,.527,BARK)
    if name=='长滩村':
        _surf(f)
        return
    if name=='青榄村':
        _olive(f)
        return
    for j in range(4):
        f.b(0,.195-.13*j,.449,2.04,.122,.072,shade(c,.9+.06*(j%3)),True)
    if name=='热带岛屿':
        f.b(0,-.234,.603,1.99,.066,.096,WOOD)
        _paddle(f)
        return
    for j in range(2):
        f.b(0,-.22,.625+.163*j,2.025,.071,.142,shade(c,1+.09*j))
    _seat_detail(f,name)


def _morning_glory(f,a):
    # A deep corolla with a pale star at its throat and a fluted edge.
    q=f.sub(0,0,0,a)
    for i in range(10):
        def pt(j,r,h):
            t=j*tau/10
            return (r*cos(t),r*sin(t)*.84+.54*h,h-.54*r*sin(t))
        x,y=pt(i,.045,.095),pt(i+1,.045,.095)
        q.tri((0,0,0),x,y,'fff1cf')
        q.q(x,y,pt(i+1,.119,.125+.021*(i%2)),pt(i,.119,.146-.021*(i%2)),
            'b86cdd' if i%2 else 'd18afa')
    q.rod((0,0,0),(0,.057,.099),.019,'ffca50',n=6)


def _beach_vine(f,path):
    line(f,path,.018,'609142',5)
    for j,(x,y,z) in enumerate(path):
        a=j*2.48
        for s in SIDES:
            q=f.sub(x,y,z,a+s*.81)
            c=(GREEN,'65af4e','94c550')[j%3]
            # The leaves are cleft at the outer tip like little hoof prints.
            for t in SIDES:
                q.q((0,0,0),(.093,t*.096,.054),(.173,t*.071,.054),(.132,0,.05),shade(c,1+.09*t))
                q.tri((0,0,0),(.132,0,.05),(.072,t*.01,.039),'b4d36d')
        if j%3==1:
            _morning_glory(f.sub(x,y,z),a*.17)


def _hermit(f):
    f.ball(0,-.029,.116,.122,'e29759',1.14,.96,9)
    for j in range(4):
        f.ball(.073+j*.033,-.058,.135,.09-.017*j,'f2bd83' if j%2 else 'c67543',1,1,8)
    f.ball(0,.071,.089,.079,'ea623f')
    for s in SIDES:
        for j in range(3):
            x,y=s*(.119+.012*j),.074-.043*j
            line(f,[(0,y,.065),(x,y,.083),(x*1.19,y+.014,0)],.014,'ea6c34')
        f.rod((.051*s,.113,.071),(.094*s,.19,.078),.022,RED,n=6)
        f.ball(.094*s,.19,.078,.039 if s>0 else .054,'f68144')
        f.rod((.038*s,.117,.098),(.045*s,.144,.158),.012,'ff9c55')
        f.ball(.045*s,.144,.163,.021,'362743')
        f.ball(.041*s,.16,.171,.008,WHITE)


def _castaway(f):
    slope=(f.grade(2,0)-f.grade(-2,0))/4
    q=f.sub(0,0,-.07)
    _boat(q,'rowboat',5.1,1.82,'b9573e',1.175,slope,repair=True)
    for s in SIDES:
        path=[]
        for j in range(11):
            x=s*(.366+.192*j)
            y=-.39-.091*j+.12*sin(1.6*j)
            path.append((x,y,f.grade(x,y)+.033))
        _beach_vine(f,path)
    path=[(-1.64,-.7,.04),(-1.52,-.64,.26),(-1.39,-.6,.48),(-1.2,-.56,.71),
          (-.98,-.47,.949),(-.76,-.32,1.022),(-.54,-.299,1.022),(-.33,-.375,1.023),
          (-.13,-.392,1.014),(.06,-.38,1.016),(.26,-.36,.98),(.45,-.372,.972)]
    _beach_vine(f,[(x,y,z+x*slope) for x,y,z in path])
    _hermit(f.sub(.44,-.634,f.grade(.44,-.634),pi-.54))


def _inlaid_stone(f):
    for s in SIDES:
        x=s*.702
        h=f.grade(x,0)-.097
        f.b(x,0,(.304+h)/2,.275,.391,.304-h,'985647')
        f.b(x,0,.29,.34,.466,.081,'c87b55')
    f.b(0,0,.408,2.024,.543,.179,'a84b38',True)
    f.b(0,0,.499,2.047,.556,.032,'cb7351')
    # Let the two gold seams branch and turn over the lip.
    crack=[(-.36,-.273,.336),(-.325,-.274,.459),(-.37,-.28,.518),(-.204,-.115,.518),
           (-.243,-.044,.518),(-.075,.071,.518),(-.145,.183,.518),(.054,.279,.518),(.103,.273,.422),(.05,.273,.351)]
    for pts,r in ((crack,.016),([crack[3],(-.056,-.165,.518),(.104,-.125,.518),(.31,-.279,.518),(.299,-.274,.377)],.009),
                  ([crack[4],(-.456,.049,.518),(-.49,.11,.518),(-.604,.157,.518)],.008)):
        line(f,pts,r,'fac540')
        line(f,[(x+.002,y,z+.007) for x,y,z in pts],r*.52,'ffed90')


def _fern(f,size=1):
    for i in range(6):
        a=i*2.4
        q=f.sub(0,0,0,a)
        def pt(t):
            return (.31*t*t*size,0,(.536-.28*t)*t*size*(1+.37*sin(a)))
        line(q,[pt(t/5) for t in range(6)],.006*size,'94af4a')
        for k in range(1,6):
            t=k*.159
            x,y,z=pt(t)
            r=(.127-.089*t)*size
            for s in SIDES:
                q.q((x,0,z),(x+r*.31,s*r*.79,z+.025*size),(x+r,s*r,z+.041*size),
                    (x+r*.55,0,z+.028*size),('588d43','8eb13e','9abc52')[(i+k)%3])


def _moss(f,x,y,z,r):
    for i in range(7):
        a=i*2.4
        oval(f,x+r*.64*sin(a),y+r*.49*cos(a),z,r*.59,r*.48,r*(.24+.11*(i%3)),
             (MOSS,'899946','758641')[i%3])


def _well(f,name):
    column(f,0,0,-.206,.91,.809,'675f54',n=14)
    for j in range(4):
        for i in range(14):
            a=(i+.5*(j%2))*tau/14
            r=.788 if j!=3 else .809
            c=('9a9989','a59684','928c83','bbab93','b3ac9b')[(i*7+j)%5]
            f.b(r*cos(a),r*sin(a),.085+.185*j,.23 if j!=3 else .29,.349,.18,c,rot=a)
    for i in range(-3,4):
        y=.231*i
        f.b(.033*sin(i),y,.779,1.95-.055*i*i,.222,.093,shade(WOOD,.885+.044*(i%4)),True)
    for s in SIDES:
        f.b(s*.526,0,.853,.129,1.64,.071,BARK)
        for y in (-.66,-.24,.24,.66):
            column(f,s*.526,y,.888,.015,.021,RUST)
    f.b(0,0,.85,.127,.167,.045,'714836')
    f.rod((0,-.073,.872),(0,.073,.872),.038,RUST,n=8)
    line(f,[(.135+.135*cos(t*pi/8),.135*sin(t*pi/8),.86) for t in range(17)],.024,RUST)
    for a,h in ((.42,.361),(1.746,.545),(3.7,.18),(4.58,.55)):
        _fern(f.sub(.916*cos(a),.916*sin(a),h,a),.684)


def _roots(f):
    for j in range(3):
        y=(j-1)*.224
        path=[(-1.25,y-.24),(-.87,y+.015),(-.69,y+.09),(-.337,y-.018),(.38,y+.34)]
        for i,(a,b) in enumerate(zip(path,path[1:])):
            r=(.09,.175,.135,.069,.015)
            f.rod((*a,f.grade(*a)+r[i]*.245),(*b,f.grade(*b)+r[i+1]*.245),
                  r[i],shade(BARK,.78+.13*j),r[i+1],7)


def _toro(f,name):
    fallen=name=='森林小镇'
    if fallen:
        _roots(f)
        f.rod((-.756,0,.292),(.308,0,.307),.164,'8a8a77',.11,7)
        f.rod((-.897,0,.291),(-.788,0,.29),.346,STONE,n=7)
        f.b(.301,0,.322,.11,.57,.584,STONE)
        for y in SIDES:
            for z in SIDES:
                f.b(.515,.189*y,.322+.189*z,.37,.081,.081,'878578')
        f.b(.752,0,.347,.121,.758,.742,'717469')
        f.rod((.77,0,.34),(1.12,0,.345),.352,'858875',.084,6)
        f.ball(1.133,0,.345,.119,STONE)
        for x,y,z,r in ((-.84,-.09,.551,.23),(-.54,.029,.432,.315),(-.03,.012,.413,.269),(.362,-.193,.522,.144),(.78,.076,.687,.202)):
            _moss(f,x,y,z,r)
        _fern(f.sub(-.711,.113,.431))
    else:
        column(f,0,0,-.12,.31,.368,'8c8974',.28)
        column(f,0,0,.184,.792,.185,'938b7e',.122)
        f.b(0,0,.993,.588,.573,.108,STONE)
        for s in SIDES:
            for t in SIDES:
                f.b(s*.212,t*.212,1.233,.081,.081,.376,'97937e')
        edge=[(-.386,-.386),(.386,-.386),(.386,.071),(.051,.386),(-.386,.386)]
        for i,(x,y) in enumerate(edge):
            u,v=edge[i-1]
            f.q((x,y,1.406),(u,v,1.406),(u,v,1.493),(x,y,1.493),'797766')
            f.tri((x,y,1.493),(u,v,1.493),(0,0,1.809),'969784')
        q=f.sub(.482,.474,f.grade(.482,.474),.285)
        q.rod((0,0,.026),(0,0,.173),.256,'8c8875',.144,5)
        q.ball(0,0,.215,.112,STONE)
        _moss(q,.084,.06,.166,.152)
        _moss(f,-.227,-.138,1.537,.144)
        _fern(f.sub(-.26,.247,.037),.624)


def _kitten(f):
    c='d48749'
    f.ball(-.035,-.014,.155,.317,c,.735,.536,10)
    f.ball(.179,.11,.172,.165,'e59952',1,.947,10)
    f.ball(.173,.238,.132,.095,WHITE,.601,.68)
    for s in SIDES:
        x=.18+.095*s
        f.rod((x,.102,.26),(x+.028*s,.137,.388),.073,c,.01,5)
        f.tri((x-.046,.153,.281),(x+.039,.159,.281),(x+.019*s,.151,.362),'e89683')
        x=.18+.069*s
        line(f,[(x-.034,.241,.188),(x,.261,.178),(x+.033,.24,.187)],.007,DARK)
        oval(f,.127*s,.216,.064,.082,.104,.056,CREAM)
    f.ball(.179,.29,.164,.018,'843d39')
    line(f,[(-.194,-.08,.144),(-.321,.079,.119),(-.267,.201,.087),(-.124,.261,.083)],.058,c,7)
    f.rod((-.136,.255,.085),(-.036,.278,.077),.057,CREAM,.039,n=8)
    for j in range(3):
        x=-.176+.069*j
        f.rod((x,-.018,.311),(x-.052,.126,.269),.022,'ae653e',.009,n=5)


def _boatyard(f):
    _boat(f.sub(0,0,1.204),'rowboat',5.1,1.77,'487082',pi,up=True,repair=True)
    for s in SIDES:
        q=f.sub(1.42*s,0)
        q.b(0,0,.463,.235,1.822,.14,BARK)
        for t in SIDES:
            low=f.grade(1.42*s,.726*t)-.054
            q.rod((0,.726*t,low),(0,.637*t,.444),.105,WOOD,n=5)
    _kitten(f.sub(.021,.612,f.grade(.021,.612),-.18))
    # Fresh plank on the bilge, nails driven at one end.
    for j in range(3):
        y=.186+j*.118
        h=1.502-(y-.153)*.56
        f.b(-.584,y,h,1.025-j*.062,.131,.043,shade('d29350',.92+.061*j))
        column(f,-.955,y,h+.018,.012,.021,IRON)
    q=f.sub(-1.7,-1.323)
    for s in SIDES:
        q.b(.563*s,0,.671,.091,.094,1.51,BARK)
        q.b(.563*s,0,.049,.202,.567,.102,WOOD)
    q.b(0,0,1.278,1.48,.096,.175,WOOD)
    for i in range(4):
        x=-.408+.276*i
        q.rod((x,0,1.29),(x,.157,1.29),.021,IRON)
        q.b(x,.123,1.079,.047,.057,.422,CORD)
        q.b(x,.123,.861,.203 if i%2 else .103,.087,.129 if i%2 else .244,IRON if i!=2 else RUST)
        q.b(x,.123,.804 if i%2 else .74,.202 if i%2 else .102,.089,.026,ZINC)


def _vessel(f,name):
    if name=='热带岛屿':
        _castaway(f)
    elif name=='旧城区':
        _boatyard(f)
    elif name=='西湾村':
        _keel(f)
    elif name=='长滩村':
        _mooring(f)
    elif name=='鹭湾村':
        _nest(f)
    else:
        raise KeyError(name)


def _mushrooms(f):
    for j in range(5):
        x=.162*cos(2.5*j)
        y=.113*sin(2.5*j)
        h=.131+.048*cos(2.4*j)
        column(f,x,y,-.073,h+.073,.026,CREAM,.015)
        column(f,x,y,h-.009,.024,h*.489,WHITE,h*.538)
        column(f,x,y,h+.014,.053,h*.545,('c56a3a','d79732','a64c39')[j%3],.024)


def _logs(f,name):
    for i in range(6):
        oval(f,-.93+.37*i,0,.062,.51,.714,.198,'654635' if i%2 else MOSS)
    for i in range(3):
        y=.381*(i-1)
        f.rod((-1.159,y,.246),(1.165,y,.325),.203,shade(BARK,.83+.09*i),n=9)
        f.rod((1.15,y,.326),(1.177,y,.326),.164,CORD,n=9)
        f.rod((-1.142,y,.244),(-1.191,y,.244),.164,WOOD,n=9)
        _mushrooms(f.sub(.41-.49*i,y,.474))
        _moss(f,-.827+.71*i,y,.449,.192)
    q=f.sub(-.34,.14,.328)
    q.rod((0,0,0),(-.063,.01,.818),.034,BARK,.011)
    for j in range(10):
        blade(q.sub(-.025,0,.324+.046*j),2.39*j,.298-.018*j,.167,.085,(GREEN,LIME,MOSS)[j%3])


def _hive(f,name):
    for i in range(5):
        h=.107+i*.139
        for s in SIDES:
            x=.051*i
            f.rod((x-.427,s*.267,h+.078),(x+.427,s*.267,h-.079),.104,shade(WOOD,.87+.084*(i%3)),n=4)
            f.b(.051*i+s*.386,0,h-s*.072,.085,.566,.148,BARK)
    f.rod((-.279,0,.871),(.75,0,.659),.367,'60756b',n=4)
    f.b(.019,.353,.198,.325,.056,.05,DARK)
    f.b(.016,.377,.154,.406,.126,.04,CORD)
    _mushrooms(f.sub(.304,.373,.267))
    _mushrooms(f.sub(-.278,-.31,.142))
    _fern(f.sub(.384,.259,.012))
    for j in range(13):
        blade(f.sub(.317,-.276),j*2.4,.344,.387,.051,LIME if j%2 else GREEN)


def _crooked_bench(f,forest):
    if forest:
        _roots(f)
    def top(x):
        return (.552 if forest else .404)-.104*x
    for x in (-.726,.726):
        for y in (-.194,.194):
            h=f.grade(x,y)-.04
            if forest and x<0:
                h+=.227
            if not forest and x>0 and y>0:
                h=.222
            f.b(x,y,(h+top(x))/2,.108,.108,top(x)-h,BARK)
        f.b(x,0,top(x)-.049,.134,.48,.103,BARK)
        f.b(x,-.269,top(x)+.209,.106,.092,.512,BARK)
    for j in range(7):
        y=.211-.14*j if j<4 else -.215
        z=.028 if j<4 else .162+(j-4)*.138
        f.rod((-1,y,top(-1)+z),(1,y,top(1)+z),.081,shade(WOOD,.793+.069*(j%3)),n=6,solid=True)
    if forest:
        _fern(f.sub(-.718,.302,.089))
    else:
        for j in range(6):
            x=-.94+.364*j
            oval(f,x,-.086,top(x)+.097,.214,.188,.082,'eef5ff')
            oval(f,x,-.221,top(x)+.51,.214,.096,.069,'e9f4ff')
        oval(f,.748,.203,.067,.315,.249,.157,'e6f4ff')
        f.rod((.714,.31,.104),(.841,.423,.054),.061,BARK,n=5)


def _lantern(f,name):
    snow=name=='雪山村庄'
    c='49616d' if snow else '88503a'
    column(f,0,0,-.093,2.521,.083,c,.063)
    column(f,0,0,0,.276,.142,'716968',.101)
    f.rod((-.17,0,2.299),(.731,0,2.299),.061,c)
    f.rod((0,0,2.02),(.361,0,2.299),.035,c)
    q=f.sub(.571,0)
    column(q,0,0,2.02,.25,.016,IRON)
    column(q,0,0,1.949,.129,.281,c,.063)
    column(q,0,0,1.462,.057,.228,c)
    column(q,0,0,1.519,.21,.048,CREAM)
    for i in range(8):
        a=i*pi/4
        def pt(j,h):
            return (.208*cos(j*pi/4),.208*sin(j*pi/4),1.518+h)
        q.rod(pt(i,0),pt(i,.441),.014,c)
        if i not in (1,5):
            q.q(pt(i,0),pt(i+1,0),pt(i+1,.438),pt(i,.438),'a1b7c9' if snow else 'efbc83')
        else:
            for s in (0,1):
                tip=(.183*cos(a+.391),.183*sin(a+.391),1.699+.125*s)
                q.tri(pt(i,.438*s),pt(i+1,.438*s),tip,'9ab5c6' if snow else 'ffdda3')
                line(q,[pt(i,.438*s),tip,pt(i+1,.438*s)],.007,WHITE)
    if snow:
        oval(q,0,.054,1.567,.166,.141,.078,'e5f6ff')
        column(q,0,0,1.993,.118,.236,'e5f6ff',.051)
    else:
        q.rod((0,0,1.721),(.034,0,1.762),.011,DARK,.007)


def _rack(f,name):
    for x in (-.93,.93):
        for s in SIDES:
            f.rod((x,.418*s,f.grade(x,.418*s)-.065),(x,-.044*s,1.631),.046,WOOD)
    f.rod((-.972,0,1.522),(.042,0,1.438),.048,BARK)
    f.rod((.963,0,1.519),(.117,0,1.337),.041,BARK)
    for s in SIDES:
        def pt(i,j):
            x=-.38+i*.096
            return (x,.084*s+.041*s*sin(i*1.9)+j*.028*s,1.523-.074*sin(.446*i)-j*(.193+.022*s))
        for i in range(9):
            for j in range(4):
                f.q(pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1),shade(JADE if j==3 else CREAM,.88+.05*(i%3)))
            if s>0:
                f.q(pt(i,0),pt(i+1,0),(-.284+i*.096,-.108,pt(i+1,0)[2]),(-.38+i*.096,-.108,pt(i,0)[2]),CREAM)


def _board(f,name):
    for s in SIDES:
        h=.255 if s==1 else -.093
        f.rod((s*.819,0,h),(s*.819-.385,-.24,2.026+h),.094,BARK,n=5)
        h=f.grade(s*.678,-1.17)
        column(f,s*.678,-1.17,h-.048,.326,.063,BARK)
        line(f,[(s*.678,-1.17,h+.15),(s*.752-.172,-.714,.912),(s*.819-.358,-.238,1.871+.174*s)],.022,CORD)
    for i in range(6):
        h=1.049+.151*i
        f.rod((-1.211,-.179,h-.205),(.71,-.179,h+.181),.105,shade(WOOD,.92+.05*(i%2)),n=4)
    f.rod((-1.445,-.251,1.886),(.784,-.251,2.327),.164,JADE,n=4)


def _seat_detail(f,name):
    if name=='苔径口':
        for i in range(6):
            _moss(f,-.841+i*.319,.076*sin(i*2),.486,.243)
        _fern(f.sub(-.532,-.052,.51),1.106)
        _fern(f.sub(.683,.003,.517),.721)
    if name=='云端城市':
        for s in SIDES:
            f.rod((s*.728,-.25,.72),(s*.806,.278,.706-.068*s),.051,'bdb1a2',n=6)
            f.b(s*.741,.207,.561,.067,.073,.181,BARK)
            f.rod((s*.728,-.23,.72),(s*.845,-.23,.72),.024,IRON)
    if name=='海门村':
        for j in range(4):
            for s in SIDES:
                column(f,s*.72,.201-.127*j,.473,.052 if j%2 else .031,.015,IRON)
        for j in range(6):
            x=.196-.314+j*.106
            c=RED if j in (1,4) else CREAM
            f.b(x,.032,.503,.107,.488,.033,c)
            f.b(x,.263,.394,.107,.032,.223+.051*sin(j*1.74),c)


def _olive(f):
    for j in range(6):
        y,z=(.195-.13*j,.449) if j<4 else (-.22,.632+.162*(j-4))
        for s in SIDES:
            f.b(s*.511,y,z,1.015,.122 if j<4 else .074,.072 if j<4 else .134,
                shade('d6a156' if s>0 else '81644c',1+.04*(j%3)),j<4)
        for k in SIDES:
            def pt(i):
                x=.055+i*.075
                w=.024*k+.012*sin(i*.7+j)+k*.017*sin(i*.286)**6
                return (x,y+w,z+.036) if j<4 else (x,y+.037,z+w)
            line(f,[pt(i) for i in range(13)],.005,'9b6737',4)


def _surf(f):
    stations=[(-1.157,.023),(-1.04,.131),(-.864,.211),(-.503,.26),(.025,.274),(.59,.263),(.988,.234),(1.094,.15)]
    for (a,b),(x,y) in zip(stations,stations[1:]):
        f.q((a,-b,.487),(x,-y,.487),(x,y,.487),(a,b,.487),'27a8aa',True)
        for s in SIDES:
            f.q((a,b*s,.487),(x,y*s,.487),(x,y*s,.416),(a,b*s,.416),'137980')
            f.q((a,b*.71*s,.491),(a,b*.84*s,.491),(x,y*.84*s,.491),(x,y*.71*s,.491),WHITE)
    f.b(0,0,.491,2.191,.044,.007,GOLD)
    line(f,[(.14,-.264,.494),(.276,-.135,.494),(.167,-.074,.494),(.358,.128,.494),(.294,.172,.494),(.401,.266,.494)],.014,DARK)
    for s in SIDES:
        f.b(.284,s*.137,.501,.221,.039,.011,'e2bc7e',rot=-.178)


def _wheel(f,kind):
    c=RUST if kind=='盐湾' else BARK
    r=.369 if kind=='青榄村' else .263
    def pt(i,y=0):
        return (r*cos(i*pi/8),y,r*sin(i*pi/8))
    f.rod((0,-.096,0),(0,.104,0),.079,c)
    for i in range(16):
        if kind=='南灯村':
            a,b=pt(i,-.091),pt(i+1,-.091)
            def end(p):
                return p[0]*.68,.092,p[2]*.68
            f.q(a,b,end(b),end(a),GOLD if i%2 else RED)
            f.rod(a,b,.022,IRON)
            f.rod(end(a),end(b),.017,IRON)
            if i%3==0:
                f.rod(end(a),(0,.086,0),.017,IRON)
        elif kind!='盐湾' or i not in (0,5,9):
            f.rod(pt(i),pt(i+1),.029 if kind=='盐湾' else .043,c,n=6)
            if i%2==1:
                f.rod(pt(i),(0,0,0),.021,c,n=5)


def _barrow(f,name):
    wheel=f.grade(.623,0)
    _wheel(f.sub(.623,0,wheel+.263),name)
    c=RUST if name=='盐湾' else BLUE
    for s in SIDES:
        f.rod((-.951,.317*s,.63),(.687,.092*s,wheel+.273),.042,WOOD)
        f.rod((-.52,.259*s,f.grade(-.52,.259*s)),(-.343,.189*s,.511),.031,c)
        f.q((-.34,.213*s,.487),(.367,.213*s,.336),(.554,.352*s,.683),(-.487,.352*s,.813),c)
        f.rod((-.487,.352*s,.813),(.554,.352*s,.683),.016,ZINC)
    f.q((-.34,.213,.487),(-.34,-.213,.487),(-.487,-.352,.813),(-.487,.352,.813),shade(c,.92))
    f.q((-.34,.213,.487),(.367,.213,.336),(.367,-.213,.336),(-.34,-.213,.487),shade(c,.756))
    f.q((.367,.213,.336),(.554,.352,.683),(.554,-.352,.683),(.367,-.213,.336),shade(c,.931))
    if name=='盐湾':
        for i in range(8):
            x,y=.608+.173*sin(2*i),.256*cos(i*1.43)
            f.b(x,y,f.grade(x,y)+.013,.042,.076,.024,CREAM if i%2 else RUST,rot=i)


def _cart(f,name):
    c='864b2e'
    for s in SIDES:
        _wheel(f.sub(0,.511*s,f.grade(0,.511*s)+.37),name)
        f.b(.159,.326*s,.476,2.371,.088,.102,BARK)
        f.b(-.132,.428*s,.681,1.64,.073,.194,c)
        for i in range(10):
            blade(f.sub(0,.507*s),i*2.39,.241,.384+.177*sin(i),.036,GREEN if i%2 else LIME)
    for i in range(6):
        y=-.319+.127*i
        f.b(-.132,y,.554,1.623,.122,.071,shade(c,.874+.073*(i%4)))
        line(f,[(-.67,y,.592),(-.449,y+.023,.592),(.176,y+.011,.592)],.006,'c18745')
    line(f,[(-.942,.016,.592),(-.653,-.056,.592),(-.326,.049,.592),(.18,-.076,.592)],.017,'382921')


def _pump(f,name):
    rust=name=='半山驿'
    c=RUST if rust else MINT
    column(f,0,0,-.117,.266,.358,'9c9586',.352)
    column(f,0,0,.13,.27,.199,c,.113)
    column(f,0,0,.39,.831,.113,c,.125)
    for h in (.185,.46,.945,1.217):
        column(f,0,0,h,.055,.154,IRON)
    line(f,[(0,0,.859),(.303,0,.842),(.372,0,.8),(.372,0,.728)],.058,c,8)
    column(f,.372,0,.701,.063,.068,IRON)
    line(f,[(.095,0,1.182),(-.19,0,1.231),(-.47,0,1.012),(-.668,0,.963)],.038,IRON)
    f.rod((-.669,0,.963),(-.837,0,.953),.047,WOOD)
    f.rod((-.108,-.134,1.203),(-.108,.134,1.203),.031,GOLD)
    if rust:
        line(f,[(.018,.118,.446),(-.046,.109,.539),(.017,.118,.571),(-.024,.108,.738)],.012,DARK)
        f.b(-.012,-.09,1.284,.162,.138,.062,RED)
        oval(f,0,.072,1.285,.098,.11,.061,'427b85')
        for j in range(4):
            x=-.061+j*.042
            f.rod((x,.123,1.29),(x,.155,1.151+.024*(j%2)),.023,'427b85',n=6)
        f.rod((-.062,.062,1.296),(-.135,.127,1.235),.029,'427b85')


def _tent(f,name):
    def pt(x,t,s):
        return (x,1.045*s*t,1.614-1.434*t)
    for s in SIDES:
        f.b(0,1.044*s,.106,2.417,.042,.169,'b7744d')
        for t in SIDES:
            f.rod((1.214*s,0,1.585),(1.327*s,t*1.147,f.grade(1.327*s,t*1.147)),.014,CORD)
            f.tri((1.203*s,0,1.611),(1.203*s,1.044*t,.168),(1.203*s,.235*t,.019),RUST)
        for j in range(7):
            x=.235*sin(j*1.86)*.45
            x2=.235*sin((j+1)*1.86)*.45
            a,b=j/7,(j+1)/7
            for t in SIDES:
                gap=.067 if s>0 and j==4 else .005
                f.q(pt(t*1.206,a,s),pt(t*1.206,b,s),pt(x2+t*gap,b,s),pt(x+t*gap,a,s),
                    'e6b875' if t<0 else 'dca667')
            if s>0 and j in (1,2,3,5):
                for k in range(4):
                    t=(k+.22)/4
                    u=(j+t)/7
                    w=x+t*(x2-x)
                    f.rod(pt(w-.051,u,s),pt(w+.051,u+.018,s),.009,BARK)
                    f.rod(pt(w-.046,u+.018,s),pt(w+.047,u,s),.008,RUST)
    f.rod((-1.25,0,1.614),(1.25,0,1.614),.033,WOOD)


def _keel(f):
    def center(t):
        return (3.41*t,0,.206+.54*t**4)
    line(f,[center(i/12) for i in range(-12,13)],.105,BARK,7)
    for i in range(-9,10):
        x,y,z=center(i/10)
        r=1.243*(1-(i/10)**2)
        if i in (-6,0,6):
            f.b(x,0,z-.117,.208,1.88,.169,BARK)
            for s in SIDES:
                f.rod((x,s*.737,f.grade(x,s*.737)-.12),(x,.682*s,z-.13),.092,BARK,n=5)
        for s in SIDES:
            line(f,[(x,0,z),(x,s*r*.556,z+.134),(x,s*r*.853,z+.395),(x,s*r,z+.873)],.056,shade(WOOD,.91+.059*(i%3)),6)


def _mooring(f):
    _boat(f.sub(0,0,.267),'rowboat',4.71,1.723,'899b79',.127,repair=True)
    h=f.grade(3.15,-.74)
    column(f,3.15,-.74,h-.11,.682,.089,BARK)
    line(f,[(2.217,-.055,1.02),(2.4,-.482,.442),(2.653,-.781,.248),(3.161,-.74,h+.33)],.021,CORD)
    for i in range(3):
        column(f,3.15,-.74,h+.31+.031*i,.03,.108,CORD)


def _nest(f):
    _boat(f.sub(0,0,.288),'rowboat',5.41,1.963,'597a72',-.073,repair=True)
    q=f.sub(.185,0,.803)
    for i in range(25):
        a=i*2.41
        r=.386+.043*sin(3*a)
        q.rod((r*cos(a),r*sin(a),.038+.034*sin(a)),(r*cos(a+1.42),r*sin(a+1.42),.155+.076*cos(a)),.022,shade(WOOD,.84+.095*(i%4)))
    for i in range(3):
        oval(q,.114*cos(i*2.1),.114*sin(i*2.1),.056,.072,.069,.093,'c7e5e3')
    q.ball(-.086,-.036,.249,.324,'fcf5e1',.586,.577,9)
    for s in SIDES:
        oval(q,-.108,.139*s,.25,.269,.083,.111,'e5e8df')
    line(q,[(.079,0,.284),(.221,0,.416),(.116,0,.593),(.133,0,.692),(.208,0,.745)],.056,WHITE,8)
    q.ball(.245,0,.749,.093,WHITE,.82,.948)
    q.rod((.311,0,.751),(.551,0,.701),.038,'f4ab35',.006)
    for s in SIDES:
        q.ball(.273,.069*s,.767,.018,DARK)


def _net(f,name):
    for j in range(23):
        a=j*2.43
        r=.316+.161*cos(1.83*j)
        path=[]
        for i in range(17):
            t=i*tau/16
            x=.352*sin(a)+r*1.211*cos(t)
            y=.227*cos(a)+r*sin(t)
            z=(.421+.178*sin(2*t+a))*(1-.657*min(1,x*x+y*y))+.043*cos(j)
            path.append((x,y,z))
        line(f,path,.017,(JADE,'5a8078','38728b')[j%3],4)
    for i in range(5):
        a=i*1.29
        x,y=.642*sin(a),.424*cos(a)
        f.ball(x,y,.362,.129,CREAM if i%2 else 'eb7345')
    q=f.sub(-.236,.177,.542,.787)
    oval(q,0,0,0,.115,.195,.036,'f8b738',9)
    line(q,[(-.107,-.031,0),(0,.147,.088),(.107,-.031,0)],.021,RED)


def _puncture(f,name):
    for x in (-1.401,1.324):
        for y in SIDES:
            oval(f,x,.497*y,.122,.338,.274,.271,'82857f' if y>0 else 'a19a92',8)
    _boat(f.sub(0,0,.983),'rowboat',4.516,1.7,'637d8d',pi,up=True,repair=True)
    # Follow the inverted second chine. A jagged recessed patch and a
    # hand-drawn chalk circle mark the section awaiting replacement.
    def pt(i,r):
        a=i*tau/17
        x=-.498+r*cos(a)
        y=.324+.833*r*sin(a)
        return x,y,1.302-(y-.149)*.574
    for i in range(17):
        a,b=pt(i,.106+.026*cos(i*2)),pt(i+1,.106+.026*cos((i+1)*2))
        f.tri(pt(0,0),a,b,'302c2c')
        f.rod(a,b,.01,BARK,n=4)
        f.rod(pt(i,.189),pt(i+1,.189),.012,WHITE,n=4)


HANDLERS=dict(boat=_vessel,bench=_bench,well=_well,toro=_toro,hive=_hive,logs=_logs,
              lantern=_lantern,rack=_rack,board=_board,barrow=_barrow,cart=_cart,
              pump=_pump,tent=_tent,net=_net,rowboat=_puncture)
# These three entries are explicitly marked approximate and have no marker.
SHORE={'热带岛屿':(6716,15313,2.87), '旧城区':(11073,10305,pi/2), '石滩':(2058.12,8485.353,.017)}


def build(D,topo):
    from reg_port import surface
    D=Path(D)
    rows=_survey(D)
    if not rows:
        return {}
    z=surface(D,topo)
    props={}
    for obj in json.loads((D/'地图'/'小物件.geojson').read_bytes())['features']:
        p=obj['properties']
        key=(p['kind'],*obj['geometry']['coordinates'])
        if key in rows:
            props[key]=p
    result={}
    for key,row in rows.items():
        kind,x,y=key
        if row.get('位置') or (key not in props and kind in ('boat_flip','boat_sand') and D.name in SHORE):
            x,y,angle=SHORE[D.name]
            scale=1.
        else:
            p=props[key]
            angle,scale=p['angle'],p['scale']
        h=z(x,y)
        f=Model(Frame(x,y,h,angle,'Props'),scale,z)
        if kind in ('boat_sand','boat_flip'):
            kind='rowboat' if D.name=='石滩' else 'boat'
        HANDLERS[kind](f,D.name)
        result[row['东西']]=[x,y,float(h),angle,scale]
    if D.name=='旧城区':
        import reg_walls
        result['fortifications']=reg_walls.build(D,topo)
    return result
