"""Maiqiu farm, courtyard and school objects. Survey scale is applied once."""
from math import cos, sin, pi, tau, hypot
from mesh import Frame, shade

OAK, BARK, WHEAT, STONE = 'b37b48','785334','e0b75a','c6b89c'
IRON, TIN, RED, MINT = '414742','96a198','b94d32','578573'
CREAM, WATER, SOIL = 'f5e7c7','719b99','80533b'
LEAVES = ('608444','749345','8ea74c','457543','537a36')
PAINT = (MINT,'668696',RED,'d9a24d','e5c593')
SIGNS = (-1,1)
region = 1


class Model(Frame):
    """Keep all dimensions, including rod radii and nested parts, in survey units."""
    def __init__(self, source, scale, ground):
        super().__init__(source.x,source.y,source.h,source.a,source.key)
        self.scale,self.ground = scale,ground

    def at(self,x,y,z=0):
        return super().at(x*self.scale,y*self.scale,z*self.scale)

    def sub(self,x,y,z=0,a=0,key=None):
        return Model(super().sub(x,y,z,a,key),self.scale,self.ground)

    def grade(self,x,y):
        if self.ground is None:
            return 0.
        return (self.ground(*self.at(x,y)[:2])-self.ground(self.x,self.y))/self.scale


def line(f, points, r, c, n=5):
    for a,b in zip(points,points[1:]):
        f.rod(a,b,r,c,n=n)


def blade(f,a,r,h,w,c):
    x,y = cos(a)*r,sin(a)*r
    dx,dy = -sin(a)*w,cos(a)*w
    root,tip = (0,0,0),(x,y,h*.81)
    for s in SIGNS:
        f.tri(root,(x*.51+s*dx,y*.51+s*dy,h*.86),tip,shade(c,1+.08*s))


def flower(f,c,r):
    # Face the sun with a small cup of petals around the seed head.
    for i in range(8):
        a = i*tau/8
        def point(t,d):
            return r*t*cos(a+d),r*t*sin(a+d)*.76,r*t*(.42+.59*sin(a+d))
        f.q(point(.17,-.18),point(.95,-.36),point(1.07,.22),point(.17,.26),c)
    f.rod((0,0,.03*r),(0,-r*.17,r*.33),r*.45,'804627' if r>.12 else WHEAT,n=7)


def planting(f,k,rng,occupied):
    u,pick = rng.uniform,rng.choice
    g = f.sub(0,0,key='Shrubs')
    if k in ('hedge','bush'):
        size = 1 if k=='hedge' else .54
        tone = pick(LEAVES)
        # Low, overlapping masses. Lower leaves root separately on the banks.
        for i in range(6):
            r = size*(1.07 if i else 0)
            x,y = r*cos(i*tau/5),r*sin(i*tau/5)
            z = f.grade(x,y)+size*(u(.32,.48) if i else .61)
            a = g.sub(x,y,z,u(0,tau))
            a.ball(0,0,0,size*u(.78,1.02),shade(tone,u(.89,1.13)),1.1,.91,5)
            for j in range(3):
                blade(a.sub(size*.58*cos(j*2),size*.58*sin(j*2),size*.47),
                      j*2,size*.31,size*.29,size*.108,shade(tone,u(1.06,1.35)))
        return
    if k in ('reeds','tuft'):
        reed = k=='reeds'
        for j in range(38 if reed else 22):
            a = j*2.4
            r = u(.05,1.31 if reed else .46)
            x,y = r*cos(a),r*sin(a)
            t = g.sub(x,y,f.grade(x,y)-.06)
            h = u(.8,1.66) if reed else u(.42,.99)
            blade(t,a,.36,h,.06,pick(LEAVES))
            if reed and j%3==0:
                t.rod((0,0,0),(.14,0,h),.016,'739451',n=4)
                t.rod((.14,0,h),(.18,0,h+.244),.051,'91633b',.036,6)
        return
    beds = {'greens':(3.06,1.25,6,3),'herbs':(1.9,.6,5,1),'flowerbed':(5.2,3,8,4),
            'blooms':(4.5,2,7,3),'potrow':(2.2,.6,4,1)}
    w,d,n,m = beds[k]
    # The 2D vegetable symbol is 4.2 m; the beds are repeatedly spaced
    # 2.69–2.88 m apart. Leave a seam and shorten ends against a house.
    if k=='greens' and occupied is not None:
        from shapely.geometry import Polygon
        while w>1.9:
            corners = [f.at(s*(w/2+.09),t*(d/2+.04))[:2] for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
            if not occupied.intersects(Polygon(corners)):
                break
            w -= .12
    if k in ('greens','flowerbed','herbs'):
        for i in range(n):
            x = (i/n-.5)*w
            y = x+w/n
            for j in SIGNS:
                f.q(*[(b,t,f.grade(b,t)+.136) for b,t in ((x,0),(y,0),(y,j*d/2),(x,j*d/2))],
                    shade(SOIL,u(.94,1.06)))
        for j in SIGNS:
            for i in range(n):
                x,y = ((i+.5)/n-.5)*w,j*(d/2-.058)
                f.b(x,y,f.grade(x,y)+.021,w/n-.008,.111,.377,STONE if k=='flowerbed' else OAK)
            x = j*(w/2-.055)
            f.b(x,0,f.grade(x,0)+.017,.11,d-.185,.38,STONE if k=='flowerbed' else BARK)
    variety = rng.randrange(4)
    flower_color = pick(('d9553b','f4b638','ffebbf','8197d9','d88480'))
    for i in range(n):
        for j in range(m):
            x = ((i+.5)/n-.5)*w
            y = ((j+.5)/m-.5)*d
            z = f.grade(x,y)
            if k=='potrow':
                a = f.sub(x,y,z)
                a.rod((0,0,-.046),(0,0,.354),.163,'b76240',.249,10)
                a.rod((0,0,.319),(0,0,.391),.269,'cc7c54',n=10)
                a.rod((0,0,.391),(0,0,.399),.224,SOIL,n=10)
                z += .399
            else:
                z += -.04 if k=='blooms' else .122
            a = g.sub(x,y,z,u(0,tau))
            r = u(.209,.294)
            if k=='greens':
                r = min(r,.55*w/n,.52*d/m)
            h = r*(2.22 if k=='herbs' or variety==1 else 1.24)
            for l in range(8):
                blade(a,l*2.399,r*u(.71,1.19),h*u(.65,1.23),r*.33,pick(LEAVES))
            if k=='greens':
                if variety in (2,3) and (i+j)%2:
                    a.ball(0,0,.118,.143,'cfd276' if variety==2 else 'd86f2d',1,.85,5)
            elif k!='herbs':
                tall = k=='flowerbed' and variety==0
                h = u(1.08,1.73) if tall else u(.37,.75)
                a.rod((0,0,0),(.08,0,h),.019,'668737',.012,4)
                flower(a.sub(.08,0,h),'efb331' if tall else flower_color,.216 if tall else .119)


def wheel(f,r,thick,tyre,spokes=8):
    # A hollow rim and visible spoke ends, axis along y.
    for i in range(16):
        a,b = i*tau/16,(i+1)*tau/16
        def pt(t,d,v):
            return r*d*cos(t),v*thick,r*d*sin(t)
        inner = .92 if spokes>8 else .77
        for j in SIGNS:
            f.q(pt(a,1,j),pt(b,1,j),pt(b,inner,j),pt(a,inner,j),tyre)
        f.q(pt(a,1,-1),pt(b,1,-1),pt(b,1,1),pt(a,1,1),shade(tyre,.79))
        f.q(pt(a,inner,-1),pt(b,inner,-1),pt(b,inner,1),pt(a,inner,1),shade(tyre,.73))
    if spokes:
        f.rod((0,-1.35*thick,0),(0,1.35*thick,0),r*.154,IRON,n=8)
        for i in range(spokes):
            t = i*tau/spokes
            f.rod((0,0,0),pt(t,.95,0),r*(.016 if spokes>8 else .049),TIN if spokes>8 else OAK,n=4)


def bicycle(f,c):
    a,b = (-.566,0,.35),(.561,0,.35)
    for hub in (a,b):
        wheel(f.sub(*hub),.35,.029,'403d37',12)
    crank,seat,stem = (-.08,0,.294),(-.25,0,.822),(.406,0,.793)
    line(f,[a,seat,crank,a],.022,c)
    line(f,[seat,stem,crank],.029,c)
    line(f,[b,stem,(.343,0,1.06)],.025,TIN)
    line(f,[(.261,-.265,1.088),(.343,0,1.06),(.261,.265,1.088)],.024,IRON)
    f.rod((-.275,0,.938),seat,.019,IRON)
    f.ball(-.269,0,.939,.134,BARK,.634,.33)
    f.rod((-.1,0,.31),(-.165,.174,-.015),.012,IRON)
    f.b(-.602,0,.751,.388,.214,.035,TIN)
    f.rod(a,(-.697,0,.75),.015,TIN)


def vehicle(f,k,rng):
    if k in ('bike','bik2'):
        if k=='bike':
            bicycle(f,rng.choice(PAINT))
        else:
            for j in SIGNS:
                bicycle(f.sub(0,.392*j,0,j*.126),MINT if j==1 else RED)
    elif k=='barrow':
        wheel(f.sub(-.956,0,.325),.325,.098,IRON)
        f.b(-.257,0,.422,1.16,.586,.084,TIN)
        for s in SIGNS:
            line(f,[(-.97,.161*s,.327),(.18,.319*s,.456),(1.431,.413*s,.838)],.048,OAK)
            line(f,[(.067,.263*s,.442),(.291,.297*s,-.06),(.548,.32*s,.536)],.027,IRON)
            f.q((-.838,.293*s,.426),(.321,.293*s,.426),(.445,.5*s,.879),(-1.13,.5*s,.879),MINT)
            x,y = (-.838,-1.13) if s<0 else (.321,.445)
            f.q((x,-.293,.426),(x,.293,.426),(y,.5,.879),(y,-.5,.879),'70937b')
        if rng.random()<.55:
            for i in range(4):
                f.ball(-.73+i*.274,0,.725,.246,SOIL,1.42,.83)
    elif k=='cart':
        for i in range(8):
            f.b(-.817,(i-3.5)*.212,.788,3.23,.204,.103,shade(OAK,rng.uniform(.83,1.15)),True)
        for s in SIGNS:
            wheel(f.sub(-.667,1.032*s,.729),.731,.115,BARK)
            f.rod((-.96,.55*s,.706),(2.494,.456*s,.461),.073,BARK,n=6)
            f.b(.57,.576*s,.342,.116,.155,.786,BARK)
            for j in range(3):
                f.b(-.817,.822*s,.908+j*.179,3.2,.074,.144,OAK)
                f.b(-2.39+1.55*j,.87*s,1.03,.104,.115,.706,BARK)
        f.rod((-.667,-1.234,.729),(-.667,1.234,.729),.104,IRON)
        f.b(-2.406,0,1.033,.083,1.622,.482,OAK)
    elif k=='tiller':
        for s in SIGNS:
            wheel(f.sub(-.658,.498*s,.547),.547,.142,IRON)
            line(f,[(.14,.276*s,.604),(1.845,.46*s,1.26),(2.19,.49*s,1.246)],.051,MINT)
            f.rod((-1.264,.378*s,.608),(-1.264,.378*s,1.414),.067,IRON)
            for j in range(5):
                a = f.sub(.73,s*(.114*j+.058),.368)
                a.rod((-.22,0,.289),(.22,0,-.289),.042,IRON,n=4)
                a.b(.282,0,.047,.212,.103,.073,TIN)
        f.b(-.83,0,.678,2.436,.708,.221,IRON,True)
        f.b(-1.25,0,1.002,1.415,.803,.52,RED)
        f.b(-1.23,0,1.28,1.463,.828,.068,'dd6543')
        for i in range(8):
            f.b(-1.662+i*.125,0,1.033,.061,.818,.272,IRON)
        f.b(.697,0,.746,.786,1.213,.117,MINT)
    else: # road roller
        for x in (-2.04,1.604):
            f.rod((x,-1.37,1.072),(x,1.37,1.072),1.072,TIN,n=24,solid=True)
            for s in SIGNS:
                f.rod((x,1.342*s,1.072),(x,1.395*s,1.072),1.071,IRON,.91,22)
                f.rod((x,1.393*s,1.072),(x,1.428*s,1.072),.615,WHEAT,n=12)
        f.b(.158,0,2.23,5.93,2.586,.36,'de9a2c',True)
        f.b(-1.73,0,2.815,2.266,2.32,.911,WHEAT)
        for s in SIGNS:
            for x in (.299,2.289):
                f.b(x,s*1.068,3.35,.119,.119,2.23,IRON)
        f.b(1.24,0,4.493,2.456,2.468,.144,WHEAT)
        f.b(1.58,0,2.931,.858,.872,.331,BARK)
        f.b(1.98,0,3.28,.148,.908,.754,IRON)

def hay(f,rng):
    f = f.sub(0,0,.866)
    for i in range(20):
        def pt(j,y):
            t = j*tau/20
            return .87*cos(t),y,.87*sin(t)
        f.q(pt(i,-.86),pt(i,.86),pt(i+1,.86),pt(i+1,-.86),shade(WHEAT,rng.uniform(.87,1.08)))
        for s in SIGNS:
            f.tri((0,.858*s,0),pt(i,.86*s),pt(i+1,.86*s),'d49d44')
            for j in range(3):
                t = tau*i/20
                r = .186+j*.225
                def roll(a,l):
                    return l*cos(a),s*.864,l*sin(a)
                f.q(roll(t,r),roll(t+.322,r+.02),roll(t+.322,r+.071),roll(t,r+.044),'edbd5f')
    for y in (-.56,.56):
        f.rod((0,y,0),(0,y+.048,0),.883,'a1763c',n=20)


def vessel(f,r,h,c,fill):
    f.rod((0,0,-.024),(0,0,h),r*.794,c,r,12)
    f.rod((0,0,h*.858),(0,0,h+.014),r*1.046,shade(c,1.14),n=12)
    f.rod((0,0,h+.014),(0,0,h+.019),r*.874,fill,n=12)


def well(f):
    for j in range(4):
        for i in range(14):
            g = f.sub(0,0,0,(i+j*.5)*tau/14)
            g.b(0,.922,.088+.225*j,.416,.372,.219,shade(STONE,.91+.11*sin(3*i+j)),True)
    f.rod((0,0,0),(0,0,.613),.791,WATER,n=16)
    for s in SIGNS:
        f.b(1.162*s,0,1.263,.192,.198,2.787,BARK)
        f.rod((s*1.159,0,2.921),(s*1.159,s*1.214,2.354),.097,OAK)
        for j in range(7):
            y = s*(j*.176+.094)
            f.b(0,y,2.966-abs(y)*.504,2.95,.208,.123,shade('aa5641',1.05-j*.021))
    f.rod((-1.315,0,1.778),(1.387,0,1.778),.102,BARK)
    f.rod((-.28,0,1.778),(.248,0,1.778),.156,OAK,n=12)
    line(f,[(1.382,0,1.778),(1.382,0,1.49),(1.564,0,1.49)],.04,IRON)
    f.rod((0,.15,1.78),(0,.15,1.162),.022,OAK)
    vessel(f.sub(0,.15,.839),.212,.338,TIN,WATER)


def farm(f,k,rng):
    if k=='hay':
        hay(f,rng)
    elif k=='well':
        well(f)
    elif k=='sacks':
        for j in range(5):
            x = -.985+.498*j
            a = f.sub(x,.18*sin(j*3.7),f.grade(x,0),rng.random())
            a.ball(0,0,.391,.351,rng.choice([CREAM,'d1af79','c7a775']),1.1,1.39,8)
            a.rod((0,0,.787),(0,0,.966),.068,OAK,.195,8)
            a.rod((0,0,.821),(0,0,.866),.117,BARK)
    elif k=='barrel':
        for i in range(14):
            a = f.sub(0,0,0,i*tau/14)
            c = shade(OAK,rng.uniform(.83,1.11))
            for s in SIGNS:
                a.q((.327,-.072,.476+s*.487),(.327,.072,.476+s*.487),(.384,.085,.476),(.384,-.085,.476),c)
        for h,r in ((.093,.37),(.32,.4),(.64,.4),(.87,.37)):
            f.rod((0,0,h-.031),(0,0,h+.031),r,IRON,n=14)
        f.rod((0,0,.901),(0,0,.946),.33,BARK,n=14)
        f.rod((.164,0,.943),(.164,0,.982),.056,OAK)
    elif k=='trough':
        for s in SIGNS:
            f.b(1.62*s,0,.32,.153,1.09,.793,STONE,True)
            f.b(0,.47*s,.32,3.092,.151,.793,STONE,True)
        f.b(0,0,.523,3.16,.831,.073,WATER)
        line(f,[(-1.385,0,.545),(-1.385,0,1.179),(-.979,0,1.179),(-.979,0,1.01)],.053,TIN)
    elif k=='birdt':
        f.rod((0,0,-.072),(0,0,.75),.203,STONE,.111,9)
        vessel(f.sub(0,0,.734),.388,.179,STONE,WATER)
    elif k=='woodpost':
        f.b(0,0,.652,.416,.416,1.689,BARK,True)
        f.b(0,0,1.396,.45,.452,.136,IRON)
        f.rod((0,0,1.484),(0,0,1.713),.379,OAK,.083,4)
    elif k in ('stump','stump3'):
        r = .706 if k=='stump' else .384
        f.rod((0,0,-.168),(0,0,.55),r*1.31,BARK,r,11,True)
        for i in range(5):
            f.rod((0,0,.546+i*.005),(0,0,.555+i*.005),r*(.895-.157*i),OAK if i%2 else 'd2ad79',n=11)
        if k=='stump':
            for i in range(8):
                f.sub(0,0,0,i*tau/8).rod((.468,0,.347),(1.73,0,-.193),.324,BARK,.134,6)
        else:
            f.b(.154,0,.672,.128,.316,.216,IRON)
            f.rod((.16,0,.72),(.845,0,1.432),.041,OAK)
    elif k=='ladder':
        for s in SIGNS:
            f.rod((s*.436,.658,-.081),(s*.436,-.651,2.738),.062,BARK)
        for i in range(9):
            y,z = .524-.131*i,.19+.282*i
            f.rod((-.438,y,z),(.438,y,z),.042,OAK)
    elif k=='tyres':
        for i in range(5):
            wheel(f.sub((i-2)*.961,0,.466),.469,.233,'323639',0)
    elif k=='tools':
        f.b(0,0,1.043,2.921,.153,.129,BARK)
        for s in SIGNS:
            f.b(s*1.391,0,.536,.131,.139,1.247,BARK)
        for j in range(5):
            x = (j-2)*.533
            f.rod((x,.261,.134),(x,.03,1.773),.038,OAK)
            f.b(x,.256,.284,.327,.085,.112,IRON)
            if j%2:
                f.b(x,.279,.137,.309,.066,.239,TIN)
            else:
                for i in range(4):
                    f.rod((x+(i-1.5)*.084,.264,.244),(x+(i-1.5)*.084,.3,.005),.013,IRON)
    elif k=='bale_y':
        for i in range(10):
            f.b(.053*sin(i*2.2),0,.066+i*.116,1.074,.966,.121,rng.choice([TIN,'87856c','a29174','777468']),rot=.054*cos(i))
        for s in SIGNS:
            f.b(s*.37,0,.571,.052,1.051,1.198,IRON)


def laundry(f,k,rng):
    if k in ('mops','washtub'):
        vessel(f,.302 if k=='mops' else .427,.416,TIN,WATER)
        if k=='mops':
            for s in SIGNS:
                f.rod((s*.13,0,.39),(s*.49,0,1.564),.026,OAK)
                f.rod((s*.14,0,.447),(s*.21,0,.676),.117,CREAM,.054)
        else:
            f.b(.259,0,.468,.824,.445,.082,CREAM)
            for i in range(6):
                f.b(.445+i*.028,0,.445-i*.057,.066,.41,.074,CREAM if i!=4 else RED)
        return
    wide = k=='cloth'
    half = 5.74 if wide else 2.475
    top = 2.51 if wide else 1.752
    for s in SIGNS:
        x = s*half
        bottom = min(top-.7,f.grade(x,0)-.16)
        f.rod((x,0,bottom),(x,0,top+.143),.074,BARK)
        if not wide:
            f.rod((x,0,top),(x,1.028,bottom),.06,OAK)
    def rope(x):
        return top-.28*(1-(x/half)**2)
    line(f,[(i*half/6,0,rope(i*half/6)) for i in range(-6,7)],.014,BARK)
    n = 6 if wide else 4
    for j in range(n):
        color = rng.choice([CREAM,CREAM,'b5c6bc','cedeeb','dda087'])
        center = ((j+.5)/n*2-1)*half
        width = .84*half/n
        h = rng.uniform(.521,.838)*top
        def sheet(i,t):
            x = center+(i/4-1)*width
            return x,.12*t*sin(i*2.24+j)+t*t*.221,rope(x)-t*h+.036*t*sin(i*1.7)
        for i in range(8):
            for lo,hi in ((0,.84),(.84,.89),(.89,1)):
                f.q(sheet(i,lo),sheet(i+1,lo),sheet(i+1,hi),sheet(i,hi),shade(color,.78 if lo==.84 else 1))
        for s in SIGNS:
            x = center+s*width*.91
            f.b(x,0,rope(x),.053,.054,.144,OAK)

def chair(f,c,back=True):
    for x in SIGNS:
        for y in SIGNS:
            f.b(x*.217,y*.191,.168,.061,.058,.514,BARK)
    for i in range(4):
        f.b(0,(i-1.5)*.121,.461,.545,.114,.057,c)
    if back:
        for s in SIGNS:
            f.rod((.215*s,-.2,.38),(.215*s,-.256,.948),.033,BARK)
        for i in range(2):
            f.b(0,-.252,.733+.147*i,.534,.068,.116,c)


def furniture(f,k,rng):
    if k=='seat_b':
        chair(f.sub(-.352,0),RED,False)
        for j in range(3):
            for s in SIGNS:
                f.b(.319,s*.233,.074+j*.123,.562,.046,.111,OAK)
                f.b(.319+s*.251,0,.074+j*.123,.053,.43,.111,BARK)
        for i in range(4):
            f.b(.319,(i-1.5)*.12,.401,.556,.114,.052,OAK)
    elif k=='chairs2':
        for s in SIGNS:
            chair(f.sub(.412*s,0,0,.123*s),MINT if s==1 else OAK)
    elif k=='bstep':
        for i in range(3):
            f.b(0,.321-.232*i,.054+i*.053,1.192,.232,.243+i*.107,STONE,True)
    else:
        f.rod((0,0,-.127),(0,0,.714),.175,BARK,.102,10)
        for s in SIGNS:
            f.b(0,0,.057,1.193,.125,.108,BARK,rot=s*pi/4)
        f.rod((0,0,.709),(0,0,.805),.823,OAK,n=16,solid=True)
        if k=='tableset':
            for i in range(4):
                a = f.sub(0,0,0,i*pi/2)
                chair(a.sub(0,-1.016,0,.044*sin(i*4)),rng.choice(PAINT))
                vessel(a.sub(0,-.481,.811),.079,.126,CREAM,BARK)
            vessel(f.sub(0,0,.805),.101,.179,MINT,WATER)
            for i in range(5):
                x,y = .155*cos(i*2.4),.155*sin(i*2.4)
                f.rod((0,0,.974),(x,y,1.16),.007,LEAVES[i],n=4)
                flower(f.sub(x,y,1.161),RED,.077)


def animals(f,k,rng):
    if k=='hen':
        tone = rng.choice(['ddac70',CREAM,'bd7342'])
        for s in SIGNS:
            f.rod((0,.064*s,-.014),(0,.064*s,.246),.021,OAK,n=5)
            f.rod((0,.063*s,.011),(.107,.072*s,.009),.015,OAK,n=5)
        f.ball(0,0,.297,.237,tone,.638,.774,8)
        for s in SIGNS:
            f.ball(-.034,.123*s,.314,.155,shade(tone,.83),.351,.646)
            f.rod((-.139,.061*s,.34),(-.34,.078*s,.564),.073,IRON,.024,6)
        f.ball(.194,0,.507,.118,tone,.866,1.242)
        for s in SIGNS:
            f.ball(.256,.083*s,.552,.016,IRON,n=5)
        for j in range(3):
            f.ball(.139+.059*j,0,.654,.046,RED,.515,1.26)
        f.rod((.283,0,.52),(.39,0,.492),.04,WHEAT,.003,6)
    else:
        # Curled up with muzzle on paws, hanging ears and closed eyelids.
        coat = rng.choice(['a86436','d4a367','a37d5b'])
        f.ball(-.116,-.018,.221,.499,coat,.597,.531,9)
        f.ball(-.412,.129,.195,.232,shade(coat,.85),1,.897)
        line(f,[(-.473,.107,.13),(-.588,.266,.111),(-.376,.397,.091),(-.103,.361,.085)],.061,coat,7)
        for x in (.121,.319):
            f.ball(x,.258,.073,.172,CREAM,.517,.443)
        f.ball(.322,.089,.233,.229,coat,.884,.87,8)
        f.ball(.327,.256,.17,.13,CREAM,1.07,.65)
        f.ball(.327,.371,.185,.06,IRON,.662,.64)
        for s in SIGNS:
            f.ball(.322+s*.199,.086,.211,.095,BARK,1.224,1.426)
            f.rod((.321+s*.097,.271,.26),(.321+s*.052,.275,.261),.011,IRON,n=5)


def public(f,k,rng):
    if k=='swing':
        for s in SIGNS:
            for j in SIGNS:
                f.rod((s*2.55,j*1.16,-.092),(2.55*s,0,2.919),.11,OAK,n=8,solid=True)
            f.rod((2.55*s,-.67,1.302),(2.55*s,.67,1.302),.081,BARK)
        f.rod((-2.904,0,2.936),(2.904,0,2.936),.126,BARK,n=10)
        for i in (-1,0,1):
            y = .131*sin(i*2.1)
            f.b(i*1.427,y,.616,.786,.37,.085,[RED,MINT,WHEAT][i])
            for s in SIGNS:
                x = i*1.427+.334*s
                f.rod((x,y,.643),(x,0,2.933),.022,IRON)
                f.rod((x-.051,0,2.936),(x+.051,0,2.936),.14,TIN)
    elif k=='goal':
        for j in SIGNS:
            y = j*2.211
            line(f,[(.841,y,-.105),(.841,y,2.342),(-.848,y,.009),(.841,y,.009)],.068,CREAM)
        f.rod((.841,-2.211,2.342),(.841,2.211,2.342),.073,CREAM)
        for i in range(1,12):
            t = i/12
            f.rod((-.848+1.689*t,-2.211,2.342*t),(-.848+1.689*t,2.211,2.342*t),.012,CREAM,n=4)
        for i in range(-9,10):
            f.rod((-.848,i*.22,.011),(.841,i*.22,2.342),.012,CREAM,n=4)
    elif k=='sandpit':
        f.b(0,0,.023,5.175,4.164,.182,'e6c591')
        for s in SIGNS:
            f.b(s*2.606,0,.086,.18,4.356,.358,OAK)
            f.b(0,s*2.103,.086,5.043,.18,.358,OAK)
            f.b(s*2.278,0,.264,.524,4.295,.069,OAK)
        for j in range(6):
            f.ball(.913+.595*cos(j),.536*sin(j),.109,.407,'d8b783',1,.575)
        vessel(f.sub(-1.021,.29,.117),.217,.385,RED,SOIL)
        f.rod((-.747,.128,.244),(-.453,-.096,.818),.026,MINT)
        f.b(-.764,.133,.194,.188,.067,.203,MINT)
    elif k in ('bin','bins2'):
        for j in (SIGNS if k=='bins2' else (0,)):
            x = .39*j
            c = MINT if j<=0 else '787c81'
            f.b(x,0,.447,.675,.639,.892,c,True)
            f.b(x,0,.918,.717,.687,.121,IRON)
            f.b(x,.337,.852,.438,.091,.074,TIN)
            for s in SIGNS:
                f.rod((x+.237*s,-.309,.095),(x+.332*s,-.309,.095),.12,IRON,n=9)
    elif k=='flag':
        f.rod((-1.62,0,-.121),(-1.62,0,5.11),.057,TIN)
        f.ball(-1.62,0,5.181,.094,WHEAT)
        for i in range(12):
            def point(j,h):
                return -1.62+.221*j,.19*sin(j*.74),4.974-.026*j-h
            for j in range(3):
                f.q(point(i,.487*j),point(i+1,.487*j),point(i+1,.487*(j+1)),point(i,.487*(j+1)),[RED,CREAM,MINT][j])
    elif k=='bell':
        for s in SIGNS:
            f.b(.898*s,0,1.14,.171,.167,2.525,BARK,True)
            f.b(.898*s,0,.101,.23,1.476,.18,OAK)
        f.b(0,0,2.381,2.344,.248,.226,BARK)
        f.rod((0,0,1.991),(0,0,2.283),.072,IRON)
        f.rod((0,0,1.341),(0,0,2.038),.509,'ad7738',.251,16)
        f.rod((0,0,1.243),(0,0,1.437),.663,'c68c47',.462,16)
        f.ball(0,0,1.222,.143,IRON)
        f.rod((0,0,1.249),(.082,.119,.335),.023,OAK)
    elif k=='board':
        for s in SIGNS:
            f.b(.878*s,0,.971,.117,.166,2.175,OAK)
        f.b(0,0,1.461,2.303,.161,1.18,BARK,True)
        f.b(0,0,2.099,2.416,.438,.133,RED)
        for i in range(4):
            f.b((i-1.5)*.494,.094,1.481+.087*sin(i),.409,.028,.557,[CREAM,'c1cfa4','d8b98d','acbfbe'][i])
            f.ball((i-1.5)*.494,.121,1.697+.087*sin(i),.023,RED)


def prop(f,p,rng,ground=None,occupied=None):
    k = p['kind']
    m = Model(f,p.get('scale',1.),ground)
    # Trim against house footprints without shifting a survey marker.
    if occupied is not None and k in ('hedge','bush','hay','swing'):
        from shapely.geometry import Point, Polygon
        if k in ('hedge','bush'):
            reach = 2.19 if k=='hedge' else 1.19
            m.scale = min(m.scale,max(.15,(occupied.distance(Point(m.x,m.y))-.04)/reach))
        else:
            w,d = (.91,.89) if k=='hay' else (2.93,1.31)
            while m.scale>.5 and occupied.intersects(Polygon([m.at(w*s,d*t)[:2] for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))])):
                m.scale -= .025
    if k in ('hedge','greens','bush','flowerbed','blooms','potrow','tuft','herbs','reeds'):
        planting(m,k,rng,occupied)
    elif k in ('barrow','bike','bik2','cart','tiller','roller'):
        vehicle(m,k,rng)
    elif k in ('hay','barrel','sacks','birdt','woodpost','well','bale_y','trough','stump','stump3','ladder','tyres','tools'):
        farm(m,k,rng)
    elif k in ('cloth','rack','mops','washtub'):
        laundry(m,k,rng)
    elif k in ('seat_b','table','tableset','bstep','chairs2'):
        furniture(m,k,rng)
    elif k in ('hen','dog'):
        animals(m,k,rng)
    elif k in ('sandpit','swing','goal','bin','bins2','bell','board','flag'):
        public(m,k,rng)
    elif k in ('rock','stone','rocks'):
        for i in range(6 if k=='rocks' else 1):
            x,y = (.87*cos(i*2.4),.92*sin(i*2.4)) if i else (0,0)
            m.sub(x,y,m.grade(x,y),rng.uniform(-.27,.27)).ball(
                0,0,.134,rng.uniform(.412,.739) if i else .821,rng.choice([STONE,'a6987d','93856f']),1.17,rng.uniform(.66,1.09),7)
    elif region != 1:
        from village_crafts import prop as local_prop
        return local_prop(m,p,rng,region)
    else:
        return False
    return True
