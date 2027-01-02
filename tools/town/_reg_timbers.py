"""Log courses, sheltered upper galleries and snow-loaded roofs."""
from math import ceil,cos,pi,sin,tau
from shapely.geometry import Point
from mesh import Frame,shade
import architecture as site
from architecture import quad,trim,layer,free,edges,along
from _reg_streets import shared_face,FOREST,SNOW,hall,lamp,OAK,IRON


def boards(p,edge,f,story,main,L,h,foot,c,wall_runs,info):
    b=0 if story else foot
    n=max(1,round(L/.213))
    for l,r in ([(0,L)]if story else wall_runs):
        for i in range(1,n):
            x=L*i/n
            if l+.015<x<r-.015:
                quad(f,x,.006,(h+b)/2,.014,h-b,shade(c,.683))
    if story:trim(f,L/2,0,.04,L,.144,.129,shade(c,.816))


def logs(p,edge,f,story,main,L,h,foot,c,wall_runs,info):
    if story:
        boards(p,edge,f,story,main,L,h,foot,c,wall_runs,info)
        return
    n=max(3,round((h-foot)/.254))
    u=(h-foot)/n
    for l,r in wall_runs:
        if r-l<.124:continue
        for j in range(n):
            z=foot+u*(j+.5)
            dark=shade(c,.838+.058*cos(j*6.047))
            # A scalloped hewn face, with projecting round ends at the corners.
            f.q((l,.001,z-u/2),(l,.026,z-.014),(r,.026,z-.014),(r,.001,z-u/2),dark)
            f.q((l,.026,z-.014),(l,.001,z+u/2),(r,.001,z+u/2),(r,.026,z-.014),c)
            if not l and L>1 and (j+round(abs(f.c)))%2:
                f.rod((0,0,z),(-.164,0,z),u*.475,dark,n=6)


def gallery(p,i,h,tone,rng,surfaces):
    f=i['f']
    k=p['id']
    width=i['right']-i['left']-.276
    if width<2.1 or not p.get('door'):return
    a=i['left']+.138
    n=max(1,round(width/2.742))
    depth=.941
    for j in range(n+1):
        x=a+width*j/n
        if not free(f,x,depth+.14,k):return
    mid=a+width*.5
    f.b(mid,depth/2,2.993,width+.197,depth+.139,.211,OAK)
    f.b(mid,depth/2,h-.227,width+.32,depth+.236,.162,tone)
    for j in range(n+1):
        x=a+width*j/n
        f.b(x,depth,(h+2.761)/2,.162,.168,h-3.134,OAK)
        f.rod((x,.091,2.397),(x,depth-.046,2.892),.077,OAK,n=4)
        if j==n:continue
        span=width/n
        count=ceil(span/.193)
        for m in range(count):
            trim(f,x+span*(m+.5)/count,depth-.037,3.538,span/count-.009,.903,.074,shade(tone,1+.075*cos(m*3.26)))
        f.b(x+span/2,depth,4.014,span,.152,.078,OAK)
        for m in range(8):
            def at(r):
                return x+span*r/8,depth,h-.771+.369*sin(pi*r/8)
            v,u=at(m),at(m+1)
            f.q(v,(v[0],depth,h-.239),(u[0],depth,h-.239),u,shade(OAK,1.024))
            f.rod(v,u,.039,'cc9d64',n=4)
    for x in (a,a+width):f.b(x,.469,3.504,.086,depth,.948,tone)
    s=1 if i['right']>-i['left'] else -1
    lamp(f.sub(s*(i['width']/2+.248),.121,2.374),'ffcf82')
    if k%3==1 and not i['shop'] and width>5:
        x=a+.374 if s<0 else a+width-.374
        if surfaces is None or not len(surfaces.query(Point(f.at(x,.395)[:2]),predicate='dwithin',distance=.59)):
            for m in range(3):
                for j in range(5-m):
                    u=x+.133*j+s*.072*m
                    f.rod((u,.048,.124+.121*m),(u,.529+.086*sin(j),.124+.121*m),
                          .074,rng.choice(('865333','b47745','a37348')),n=6)


def stove(p,info,benches):
    k=p['id']
    f=info['f']
    x=None
    if not info['shop']:
        for l,r in sorted(info['bays'],key=lambda pair:pair[0]-pair[1]):
            if r-l>=1.368:
                x=(l+r)/2
                break
    if x is None:return None
    wall=f.sub(x,0,key='Paint')
    tone=('3f6f63','41617f','b98a3a','6f8a63','e0d4bb','aa6744')[k%6]
    wall.b(0,.046,1.164,1.369,.164,2.188,'d2bc94')
    for i in range(6):
        for j in range(9):
            quad(wall,(i-2.5)*.218,.136,.243+j*.22,.209,.212,shade(tone,1+.037*cos(i*11+j*2.7)))
    f.b(x,.265,.462,1.387,.388,.081,'9a7552',True)
    for s in (-1,1):f.b(x+s*.541,.233,.223,.117,.361,.452,OAK)
    benches.append([k,*f.at(x,.273,.502),-f.s,f.c])
    return x-.782,x+.782


def snowroof(p,h,total,base,rng,chimneys):
    k=p['id']
    for i,a in enumerate(p['parts']):
        w,d=a['w'],a['d']
        f=Frame(a['x'],a['y'],base,a['angle'],'Roofs')
        if d>w:w,d=d,w;f=f.sub(0,0,0,pi/2)
        W,D=w*.5+.461,d*.5+.473
        top=total if not i else h+(total-h)*.791
        ice=layer(f,'Paint')
        for s in (-1,1):
            A=(-W,0,top)
            B=(W,0,top)
            C=(W,s*D,h+.104)
            E=(-W,s*D,h+.104)
            snow='f3f6fa'
            if k==8134:
                for j in range(8):
                    t=j*pi/8
                    u=t+pi/8
                    def pt(a):return (-W+2*W*a/pi),0,top-.829*sin(a)
                    def lip(a):return (-W+2*W*a/pi),s*D,h-.484*sin(a)
                    f.q(pt(t),pt(u),lip(u),lip(t),snow)
                    layer(f,'Timber').rod(lip(t),lip(u),.081,OAK,n=4)
            else:
                f.q(A,B,C,E,snow)
                f.rod(E,C,.186,snow,n=8)
                f.rod(A,E,.128,snow,n=7)
                f.rod(B,C,.128,snow,n=7)
                for x in (-W,W):
                    layer(f,'Timber').rod((x,0,top-.251),(x,s*D,h-.128),.132,'705743',n=4)
                layer(f,'Timber').b(0,s*D,h-.149,W*2,.226,.14,OAK)
            n=max(3,round(w*1.49))
            for j in range(n):
                x=W*(2*(j+.5)/n-1)
                y=s*(D+.049)
                ice.rod((x,y,h+.029),(x,y,h-rng.uniform(.209,.731)),.055,'c2d5df',.004,5)
            layer(f,'Timber').tri((s*w*.5,-D,h-.111),(s*w*.5,0,top),(s*w*.5,D,h-.111),'99503c')
        if i or p['kind'] in ('shed','pdeck','canopy'):continue
        x=w*.216
        stone=layer(f,'Stone')
        stone.b(x,.736,top-.298,.797,.817,2.087,'94887e')
        for s in (-1,1):stone.b(x+.299*s,.736,top+.827,.122,.737,.233,'a49f98')
        stone.b(x,.736,top+.996,1.068,1.069,.122,'625f5c')
        ice.b(x,.736,top+1.091,1.091,1.093,.099,'ecf1f9')
        chimneys.append([k,*f.at(x,.736,top+1.171),-f.s,f.c])


def ski_garage(p,base,top,z):
    """Three covered floors plus the open roof. Local +Y points downhill."""
    a=p['parts'][0]
    w,d=a['w'],a['d']
    q=Frame(a['x'],a['y'],base,a['angle']+pi,'Stone')
    dx,dy=p['door'][0]-q.x,p['door'][1]-q.y
    entry=dx*q.c+dy*q.s
    pitch=(top-.78)/3
    # A continuous stone plinth follows the slope down to undisturbed ground.
    wood=layer(q,'Timber')
    rail=layer(q,'Iron')
    for side in (-1,1):
        for u in range(23):
            x=(u/22-.5)*(w-2)
            y=side*(d/2-.18)
            lo=min(-.55,z(*q.at(x,y)[:2])-base-.65)
            q.b(x,y,lo*.5,2.02,.35,-lo,'9b9389',True)
        for u in range(20):
            x=side*(w/2-.18)
            y=(u/19-.5)*(d-2)
            lo=min(-.55,z(*q.at(x,y)[:2])-base-.65)
            q.b(x,y,lo*.5,.35,2.,-lo,'9b9389',True)
    for level in range(4):
        h=pitch*level
        q.b(0,0,h-.143,w,d,.286,'adb0ab',True)
        for side in (-1,1):
            y=side*(d/2-.16)
            # Split the low parapet at the actual mapped access bay.
            intervals=[(-w/2,w/2)]
            if level==0 and side==1:intervals=[(-w/2,entry-3.18),(entry+3.18,w/2)]
            for l,r in intervals:
                mid=(l+r)/2
                q.b(mid,y,h+.29,r-l,.3,.58,'b9b2a7',True)
                wood.b(mid,y+side*.164,h+.51,r-l,.103,.186,'805038')
                rail.b(mid,y,h+.924,r-l,.078,.089,IRON)
                count=ceil((r-l)/1.87)
                for j in range(count+1):
                    rail.b(l+.05+(r-l-.1)*j/count,y,h+.741,.07,.084,.415,IRON)
                if level==3:q.b(mid,y,h+.994,r-l,.14,.074,'e8f1fa')
            q.b(side*(w/2-.15),0,h+.37,.30,d,.74,'bcb9ad',True)
            wood.b(side*(w/2-.15),0,h+.8,.33,d,.124,'844d31')
            for j in range(6):
                y=(j/5-.5)*(d-.75)
                if level<3:
                    q.b(side*(w/2-.26),y,h+pitch/2,.47,.51,pitch,'998c7b',True)
            if level<3:
                y=side*(d/2-.22)
                wood.b(0,y,h+pitch-.345,w,.47,.258,'553d32')
                for x in (-21.94,-17.25,-10.38,-3.46,3.46,10.38,17.25,21.94):
                    wood.b(x,y,h+pitch*.5,.36,.39,pitch,'774432',True)
                    for s in (-1,1):
                        if abs(x+s*.73)<w/2:
                            wood.rod((x,y,h+pitch-.99),(x+s*.73,y,h+pitch-.32),.105,'824635',n=4)
                    q.b(x,y,h+.305,.477,.485,.61,'958a7c')
                for x in (-13.8,0,13.8):
                    layer(q,'PorchLight').b(x,y-side*.85,h+pitch-.264,1.12,.22,.117,'ffe4ae')
        if level<3:
            for x in (-17.25,-10.38,-3.46,3.46,10.38,17.25):
                for y in (-10.5,0,10.5):
                    q.b(x,y,h+pitch*.5,.46,.46,pitch,'a0988d',True)
        # Three nine-space runs per deck, leaving the front aisle clear.
        for y in (-16.3,-4.8,6.9):
            for j in range(10):
                layer(q,'Paint').b((j-4.5)*2.86,y,h+.009,.085,4.98,.015,'f3e0b2')
    # Entrance snow hood, larch battens and a ramp spanning the verge.
    w0=d/2
    wood.b(entry,w0+.39,2.65,7.04,1.37,.19,'6b4835')
    q.b(entry,w0+.39,2.795,7.1,1.45,.113,'f1f6fc')
    for s in (-1,1):
        wood.b(entry+s*3.26,w0,1.35,.24,.46,2.7,'84432e')
        for j in range(4):
            layer(wood,'Paint').b(entry+s*3.26,w0+.242,.34+j*.30,.22,.04,.112,'f1c26b')
    for i in range(16):
        l=entry-3.12+i*.39
        def point(x,end):
            y=w0+(-.08 if not end else 2.5)
            return (x,y,.012 if not end else z(*q.at(x,y)[:2])-base+.019)
        q.q(point(l,0),point(l+.39,0),point(l+.39,1),point(l,1),'b1aaa2',True)


def build(p,g,levels,z,info,style,benches,chimneys,surfaces,rng):
    k=p['id']
    base,n,h,total,_=levels[k]
    kind=p['kind']
    a=p['parts'][0]
    if k==43:return hall(p,base,h,total,info,'766042')
    if kind=='pdeck':
        if style==SNOW:return ski_garage(p,base,total,z)
        q=Frame(a['x'],a['y'],base,a['angle'],'Stone')
        q.b(0,0,-.124,a['w'],a['d'],.242,'caced0',True)
        return
    if kind=='canopy' or k==2376:
        site.shelter(p,base,h,total,False)
        snowroof(p,h,total,base,rng,chimneys)
        return
    if style==FOREST:
        lower=rng.choice(('b0855a','a2764c','8c8068','a27749'))
        upper=shade('96693f',rng.uniform(.947,1.132))
        cfg=dict(style=style,walls=[('Timber',lower),('Timber',upper)],stone='8f8d80',
                 frame='d4b384',rise=total-h,base=.536,surface=logs)
    else:
        lower=rng.choice(('98412f','8a3a2b','a5513a','7a6a58','5e4a3a','98412f','a5513a','8a3a2b','98412f','b8863f'))
        cfg=dict(style=style,walls=[('Timber',lower)],stone='8f8c88',frame='dfbe8e',
                 rise=total-h,base=.893,surface=boards,landing=kind!='chalet')
        if kind=='chalet':cfg['occupied']=stove(p,info,benches)
    shared_face(p,g,base,h,n,z,info,cfg,rng)
    if style==FOREST:
        tone='61703f' if k%9==2 or k==2423 else rng.choice(('776650','83705a','756048'))
        if n>=2 and kind=='cabin':gallery(p,info,h,upper,rng,surfaces)
        if k==13249:
            f=Frame(a['x'],a['y'],base,a['angle'],'Timber')
            f.q((-4.16,-2.748,h),(4.16,-2.748,h),(1.774,.168,total),(-4.16,.168,total),tone)
            for j in range(7):
                x=j-3
                f.rod((x,-2.639,h),(x,1.954,h-.706*sin(j)),.088,OAK,n=4)
            return
        site.roofs(dict(p,parts=[dict(b,color=tone) for b in p['parts']]),base,h,total,
                   dict(info,shop=False),'Timber',upper,rng)
    else:
        snowroof(p,h,total,base,rng,chimneys)
        if k==8134:
            f=info['f']
            for s in (-1,1):
                f.rod((-.83,.216,1.026+.371*s),(.834,.216,1.293+.361*s),.096,'8e6138',n=4)
            for j in range(5):
                t=f.sub((j-2)*.405,.173,2.599)
                lamp(t,'9f593e',False)
