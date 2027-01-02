"""Three first-row stalls at Dongcha. Bake with tools/shell/mesh.py conventions."""
from math import sin, cos, pi, sqrt, floor, tau
from random import Random
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'shell'))
from mesh import Frame, groups, shade, write_geometry, collision
rng = Random(722)
wood, rim, honey = '885f48', '734634', 'b38e6f'
dyes = ['457279','874850','ac8f4f','547d9b','76557a','868d58','c77a68']
cream='fff1ca'

def canopy(f, dye):
    for x in [-1.34,1.34]:
        for z in [-1,1]:
            f.b(x,z,.006,.205,.205,.35,'af9271')
            f.b(x,z,1.245,.086,.086,2.29,wood)
            f.b(x,z,.17,.128,.128,.054,rim)
            f.rod((x,z,1.82),(.71*x,z,2.32),.045,honey,n=4)
            f.rod((x,z,1.95),(x,z*.63,2.47),.04,wood,n=4)
            f.rod((x,z*1.19,2.24),(x,0,2.725),.055,honey,n=4)
    for z in [-1,0,1]:
        f.b(0,z,2.214 if z else 2.655,2.88,.085,.086,rim)
    for j in range(11):
        c = dye if not j%2 else cream
        for side in [-1,1]:
            def cloth(t,u):
                x=(j+u-5.5)*.283
                return x,1.26*side*t,2.837-.443*t-.078*sin(t*pi)-.107*(1-(x/1.56)**2)+.009*sin(2*pi*u)
            for i in range(8):
                l,r=i/8,(i+1)/8
                for s in range(6):
                    a,b=s/6,(s+1)/6
                    f.q(cloth(a,l),cloth(a,r),cloth(b,r),cloth(b,l),c)
                def hem(t):
                    x,z,y=cloth(1,t)
                    return x,z+.026*side,y-.062-.118*sqrt(max(0,1-(2*t-1)**2))
                f.q(cloth(1,l),cloth(1,r),hem(r),hem(l),c)
                f.rod(hem(l),hem(r),.005,shade(c,.89),n=4)
    for i in range(22):
        f.b((i-10.5)*.115,.755,.41,.113,.64,.83,shade('987055',rng.uniform(.91,1.06)))
    for i in range(5):f.b(0,.433+i*.157,.85,2.61,.155,.06,honey)
    for y in [.08,.765]: f.b(0,1.095,y,2.58,.05,.071,rim)
    for x in [-1.23,1.23]:f.b(x,1.082,.427,.083,.085,.85,wood)

def bolt(f,c,standing=False):
    def at(t,r,h):
        return (r*cos(t),r*sin(t),h) if standing else (r*cos(t),h,r*sin(t))
    end=.77 if standing else .43
    f.rod(at(0,0,0),at(0,0,end),.081,c,n=22)
    for k in range(67):
        def spiral(i):
            return at(i*.282,.011+.00098*i,end+.003)
        f.rod(spiral(k),spiral(k+1),.005,cream,n=4)
    f.rod(at(0,0,end),at(0,0,end+.004),.014,rim)

def cloths(f):
    f.rod((-1.36,-.72,2.21),(1.36,-.72,2.21),.032,rim)
    for j,end in enumerate([.61,.89,.73,.77,.63]):
        def curtain(t,y):
            return (-1.227+.497*j+.438*t,-.72+.039*cos(6*pi*t)+.016*sin(4*pi*t),y+.011*sin(9*t))
        for k in range(24):
            for lo,hi,c in [(end,end+.051,cream),(end+.051,end+.086,dyes[j]),(end+.086,end+.102,honey),(end+.102,end+.138,dyes[j]),(end+.138,end+.186,cream),(end+.186,2.233,shade(dyes[j],.84))]:
                f.q(curtain(k/24,lo),curtain(k/24,hi),curtain((k+1)/24,hi),curtain((k+1)/24,lo),c)
    for j,x in enumerate([-.99,-.54,-.09]):
        for k in range([5,4,6][j]):
            s=f.sub(x+rng.uniform(-.012,.012),.794,.908+k*.058,rng.uniform(-.067,.07))
            col=[['a14e42','af5340'],['6b5480','f5dab0'],['376d82','508a86']][j][k%2]
            s.b(0,0,0,.404,.401,.056,col)
            s.rod((-.2,.2,0),(.2,.2,0),.028,shade(col,1.03),n=10)
    for row in range(3):
        for j in range(5-row):bolt(f.sub(.373+.089*row+.174*j,.59+rng.uniform(-.059,.06),.963+row*.148),dyes[(j+3*row)%7])
    for i in range(23):
        x=.016+i*.025
        z=1.132+.008*cos(17*i)
        f.q((x,.48,.884),(x+.025,.48,.884),(x+.025,z,.887),(x,z,.887),'405988')
        for lo,hi,c in [(.36,.4,'4d527d'),(.4,.438,'efcb93'),(.438,.468,'844051'),(.468,.49,cream),(.49,.887,'465d87')]:
            f.q((x,z,hi),(x+.025,z,hi),(x+.025,z,lo),(x,z,lo),shade(c,.95+.039*sin(i*1.2)))
        f.rod((x,z,.36),(x+.008,z,.248+rng.random()*.05),.006,'d6b48e',n=4)
    for j in range(5):f.b(1.628,.67+j*.125,.22,.513,.12,.34,shade(wood,1+j*.046))
    for y in [.125,.366]:
        f.b(1.628,1.034,y,.556,.023,.054,rim)
        f.b(1.628,.352,y,.556,.023,.054,rim)
    for x in [1.391,1.861]:
        f.b(x,1.032,.219,.047,.012,.339,honey)
    for j in range(6):bolt(f.sub(1.53+.184*(j%2),.738+.174*(j//2),.18+rng.uniform(-.05,.11)),dyes[j],True)
    for i in range(10):f.rod((-1.67,.94,.04+i*.023),(-1.67,.94,.064+i*.023),.19+i*.007,[wood,honey][i%2],.198+i*.007,16)
    for j in range(5):f.ball(-1.67+.137*sin(j*1.3),.94+.137*cos(j*1.3),.27,.096,dyes[j],n=11)
    f.ball(-1.67,.94,.33,.105,'eece8e',n=12)

def pot(f,w,c):
    for (y,a),(h,b) in zip([(0,.56),(.17,.86),(.62,1.),(.98,.9),(1.24,.5),(1.43,.43)],[(.17,.86),(.62,1.),(.98,.9),(1.24,.5),(1.43,.43),(1.52,.54)]):
        f.rod((0,0,w*y),(0,0,w*h),a*w,c,b*w,24)
    f.rod((0,0,1.52*w),(0,0,1.525*w),.385*w,'512e31',n=24)

# Survey samples in centimetres over 66 m. One metre between nodes.
grade=[[67, 65, 63, 63, 62, 63, 63, 64, 65, 66, 66, 66, 66, 64, 62, 59, 56, 52, 49, 47, 45, 44, 43, 43, 44, 45, 46, 48, 50, 53, 55, 58], [67, 65, 63, 63, 62, 63, 63, 64, 65, 66, 66, 66, 66, 64, 62, 59, 56, 53, 50, 48, 46, 45, 44, 44, 45, 46, 47, 49, 51, 53, 56, 59], [68, 65, 64, 63, 63, 63, 64, 65, 65, 66, 66, 66, 66, 65, 63, 61, 59, 57, 54, 53, 51, 50, 50, 50, 51, 51, 52, 54, 55, 57, 59, 61], [68, 66, 64, 64, 64, 64, 65, 65, 66, 66, 66, 66, 66, 65, 65, 64, 62, 61, 60, 59, 59, 58, 58, 58, 58, 59, 59, 60, 61, 61, 62, 63], [68, 66, 65, 64, 64, 65, 65, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66], [68, 66, 65, 65, 65, 65, 66, 66, 66, 66, 66, 66, 66, 66, 67, 67, 68, 68, 69, 70, 70, 70, 70, 70, 70, 70, 70, 69, 69, 69, 68, 67], [68, 66, 65, 65, 65, 66, 66, 66, 67, 66, 66, 66, 66, 66, 67, 68, 69, 70, 70, 71, 72, 72, 72, 72, 72, 72, 71, 71, 70, 70, 69, 68], [67, 66, 66, 65, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 67, 68, 69, 69, 70, 71, 71, 72, 72, 72, 72, 71, 71, 71, 70, 70, 69, 68], [67, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 67, 67, 68, 68, 69, 70, 70, 70, 70, 70, 70, 70, 70, 69, 69, 69, 68, 67], [67, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 67, 67, 67, 68, 68, 68, 68, 68, 68, 68, 68, 68, 68, 67, 67, 67, 67], [66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66], [66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 66]]
def ground(x,z):
    u,v=x-10682,z-6815
    i,j=floor(u),floor(v)
    return 66+.01*sum(grade[j+b][i+a]*abs(1-a-(u-i))*abs(1-b-(v-j)) for a in range(2) for b in range(2))

hill=[[21, 23, 23, 23, 24, 24, 24, 27, 28, 28, 232, 240, 246, 249, 250, 250, 250, 250, 250, 250, 250, 250, 250, 250, 250, 250, 250, 250, 250, 250, 250, 250], [30, 29, 29, 28, 28, 29, 33, 40, 43, 41, 148, 164, 181, 198, 215, 231, 243, 249, 250, 250, 250, 250, 250, 250, 250, 250, 250, 250, 250, 250, 250, 250], [52, 51, 50, 50, 51, 52, 56, 61, 61, 58, 71, 82, 97, 119, 146, 177, 212, 237, 248, 251, 252, 252, 251, 251, 250, 250, 250, 250, 250, 250, 250, 250], [68, 67, 66, 67, 68, 69, 70, 70, 67, 64, 62, 63, 69, 81, 101, 127, 162, 198, 223, 238, 246, 250, 251, 250, 250, 248, 247, 247, 246, 245, 243, 241], [71, 70, 70, 71, 72, 73, 74, 73, 70, 67, 64, 65, 69, 78, 93, 113, 136, 160, 182, 200, 211, 218, 222, 222, 220, 218, 215, 213, 211, 206, 198, 187], [72, 70, 70, 70, 71, 73, 73, 72, 70, 68, 66, 65, 69, 75, 86, 100, 116, 133, 149, 161, 170, 175, 178, 177, 175, 170, 165, 158, 151, 140, 129, 116], [71, 69, 68, 69, 69, 70, 71, 71, 70, 68, 67, 67, 67, 71, 78, 87, 96, 107, 117, 124, 130, 133, 135, 134, 132, 130, 127, 123, 116, 110, 101, 91], [69, 68, 67, 66, 67, 67, 68, 68, 67, 67, 66, 67, 67, 69, 72, 75, 80, 84, 89, 92, 95, 96, 97, 96, 96, 95, 93, 92, 89, 86, 82, 76]]
def terrain(x,z):
    u,v=x-10682,z-6805
    i,j=floor(u),floor(v)
    return 66+.01*sum(hill[j+b][i+a]*abs(1-a-(u-i))*abs(1-b-(v-j)) for a in range(2) for b in range(2))

def eave(f,width,depth):
    for i in range(round(width/.37)):
        x=.16+i*.37
        f.b(x,-.42,-.095,.088,.775,.12,'a16949')
    for j in range(round((10.67 if depth>4 else 12.2)/.37)):
        f.b(.045,-.48-j*.37,-.096,.775,.088,.122,'996045')
    f.rod((-.038,-.1,-.115),(-.038,-10.67 if depth>4 else -12.2,-.115),.063,'75605b',n=12)
    f.b(width*.5,-.045,-.066,width,.101,.127,'71433a')
    f.rod((0,.036,-.115),(width,.036,-.115),.06,'75605b',n=12)
    f.rod((.19,.036,-.115),(.19,-.74,-.48),.054,'6d6159',n=12)
    f.rod((.19,-.74,-.48),(.19,-.74,-depth),.054,'786156',n=12)

def fence_green():
    f=Frame()
    for i in range(320):
        x=rng.uniform(10685.8,10707.9)
        z=6806.36+.138*(x-10685.84)+rng.uniform(.12,.74)
        h=terrain(x,z)
        for l in range(8):
            a,b=x+rng.uniform(-.16,.16),z+rng.uniform(-.1,.1)
            f.tri((a-.032,b,h-.13),(a+.032,b,h-.13),(a+rng.uniform(-.08,.08),b+.075,h+rng.uniform(.09,.32)),rng.choice(['91a951','92aa43','869340','afbb53']))

def lane():
    f=Frame()
    for row in range(4):
        x=10685+rng.random()*.75
        while x<10709:
            w=rng.uniform(.585,.945)
            z=6820.08+.149*(x-10698.2)+(row-1.5)*.421
            if rng.random()>(.23 if row in (0,3) else .058):
                corners=[(x+u,z+u*.149+v) for u,v in [(0,-.198),(w-.022,-.198),(w-.022,.198),(0,.198)]]
                c=shade('bdb19c',rng.uniform(.9,1.06))
                top=[(a,b,ground(a,b)+.037) for a,b in corners]
                f.q(*top,c)
                for i,(a,b,y) in enumerate(top):
                    l,m,h=top[i-1]
                    f.q((l,m,h-.077),(a,b,y-.077),top[i],top[i-1],shade(c,.74))
            x+=w
    for j in range(90):
        x=rng.uniform(10685,10709)
        z=6820.08+.149*(x-10698.2)+rng.choice([-1,1])*rng.uniform(.78,1.82)
        for k in range(rng.randint(3,9)):
            a,b=x+rng.uniform(-.13,.13),z+rng.uniform(-.11,.11)
            h=ground(a,b)
            f.tri((a-.016,b,h-.018),(a+.016,b,h-.018),(a+rng.uniform(-.065,.065),b+.041,h+rng.uniform(.058,.155)),rng.choice(['a1a548','829648','b9be63']))

if __name__=='__main__':
    for x,z,h,angle,dye in [(10691.2,6816.5,66.678,.159,'488483'),(10698.2,6817.,66.632,.188,'ff9654'),(10704.5,6818.3,66.622,.101,'509574')]:
        f=Frame(x,z,h,angle)
        canopy(f,dye)
        if x==10698.2:cloths(f)
        else:
            for i,w in enumerate([.247,.155,.232,.176,.153]):
                pot(f.sub(-.98+i*.463,.685+rng.uniform(-.094,.087),.88),w,['ab6848','dbad7c','957968','926254','c98b52'][i])
            for i,w in enumerate([.31,.21]):
                a=1 if x<10695 else -1
                pot(f.sub(a*(1.72+.52*i),.862,.06 if x>10698 else -.023),w,['a95d47','be9a68'][i])
    lane()
    eave(Frame(10699.646,6805.97,74.0275,.07859),11.698,5.31)
    eave(Frame(10674.963,6804.8457,69.0175,.01455),7.30,2.8)
    fence_green()
    collision.append(((0,0,0),)*3) # unused placeholder, three visual streams follow
    with Path('game/terrain/places/dongcha_cloth.bin').open('wb') as fp:
        write_geometry(fp,{})
