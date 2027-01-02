"""Rounded alpine buildings, including continuous corners, rain collectors and bells."""
from math import pi, cos, sin, atan2, hypot, radians, ceil
import re
import shapely as sh
from mesh import shade
from facades5 import arch
from facade_trim import token

COPPER='7fa596'
STONE='a7a39b'

def clr(field):
    return re.search('#([0-9a-fA-F]{6})',field['说明'])[1]

def outline(w,d,r):
    r=min(w/2,d/2,r)
    points=[]
    for j,(x,y) in enumerate(((w/2-r,-d/2+r),(w/2-r,d/2-r),(-w/2+r,d/2-r),(-w/2+r,-d/2+r))):
        for i in range(9):
            t=(j-1+i/8)*pi/2
            p=(x+r*cos(t),y+r*sin(t))
            if not points or hypot(points[-1][0]-p[0],points[-1][1]-p[1])>1e-4:points.append(p)
    return sh.Polygon(points).simplify(.00001)

def ribbon(f,ring,b,h,col):
    for a,c in zip(ring,ring[1:]):f.q((*a,b),(*c,b),(*c,h),(*a,h),col)

def dome(f,shape,z,H,c,dished,repair):
    roof=f.sub(key='Roofs')
    fine=f.sub(key='Timber')
    ring=list(shape.exterior.coords)
    ribbon(f,ring,z-.113,z,'7fa596')
    prev=[(*q,z) for q in ring]
    for j in range(1,9):
        ratio=j/8
        t=1-ratio if dished else cos(ratio*pi/2)
        y=H*(ratio**1.67-.046*sin(ratio*pi)) if dished else H*sin(ratio*pi/2)
        curr=[(x*t,v*t,z+y) for x,v in ring]
        for i in range(1,len(ring)):
            tone='af9984' if repair and i==6 and j==2 else shade(c,.96+.04*(j%2)+.015*(i%3))
            roof.q(prev[i-1],prev[i],curr[i],curr[i-1],tone)
            if i%4==1:
                x,v,u=prev[i]
                a,b,d=curr[i]
                fine.q((x,v,u-.11),(x+.065,v,u-.11),(a+.065,b,d-.11),(a,b,d-.11),'af8a68')
        prev=curr
    f.rod((0,0,z+H-.02),(0,0,z+H+.45),.23,COPPER,.048,8)

def bell(g,x,y,z,count,wood=False):
    g.b(x,y,z,.48,.048,.052,'956f4c')
    for i in range(count):
        u=x+(i/max(count-1,1)-.5)*.39
        l=.31+.12*sin(i*1.4)
        g.rod((u,y,z),(u,y,z-l),.024,'bc925f' if wood else 'cc984e',n=4)

def cut(f,shape,level,t,col,e,taper,shared=()):
    """Interpolate jamb ends on the curved outside and inside rings at the same station."""
    edge=shape.exterior
    z=level.get('底',0)
    top=z+level['层高']
    h=f.sub(key='Walls')
    cuts=[0.]
    for a,b in zip(edge.coords,list(edge.coords)[1:]):cuts.append(cuts[-1]+hypot(b[0]-a[0],b[1]-a[1]))
    apertures=[]
    for s in list(level['窗'])+list(level['门'])+list(shared):
        if s.get('种')=='圆头门' and not s.get('接'):continue
        x,y=s['中']
        door='种' in s
        front=s.get('种')=='大门'
        w=e['门']['宽'] if front else s['宽']
        height=e['门']['高'] if front else s['高']
        station=edge.project(sh.Point(x,y))
        u,v=edge.interpolate(station).coords[0]
        a,b=edge.interpolate((station+.016)%edge.length).coords[0]
        theta=atan2(b-v,a-u)
        if not edge.is_ccw:theta+=pi
        foot=z+s.get('底',0)
        for shift in (-edge.length,0,edge.length):
            start=station+shift-w/2
            end=start+w
            if start<edge.length and end>0:
                apertures.append((start,end,foot,foot+height))
                cuts.extend((max(0.,start),min(edge.length,end)))
        if s.get('接'):continue
        g=h.sub(u,v,foot,theta)
        arch(g,0,0,w,height,.11,'d0c7ae')
        if door:
            g.b(0,.04,height/2,w,.07,height,clr(e['门']) if front else '956b48')
            g.b(w*.31,-.055,1.,.07,.1,.21,'ce9947')
            if s['种']=='吊桥门':
                g.b(0,-.85,-.1,2,1.7,.2,'a88159')
                for side in (-1,1):g.rod((side*.95,-.1,-.73),(side*.95,-1.5,-.1),.061,'906b49')
        else:
            g.sub(key='Pane5').panel(0,.086,0,w,height,'a9c5cc')
            g.panel(0,.04,0,.051,height,'b89970')
            g.panel(0,.043,height*.6,w,.056,'b89970')
        for side in (-.5,.5):
            x=w*side
            g.q((x,0,0),(x,t,0),(x,t,height),(x,0,height),'c8c2b4')
        for b in (0,height):g.q((-w/2,0,b),(w/2,0,b),(w/2,t,b),(-w/2,t,b),'cdc4b1')
    cuts=sorted(set(cuts))
    points=[edge.interpolate(s).coords[0] for s in cuts]
    ext=shape.bounds
    def side(p,u,m):
        return (p[0]*(1-(m+taper*(u-z))/(ext[2]+.0001)),p[1]*(1-(m+taper*(u-z))/(ext[3]+.0001)),u)
    for i,(x,y) in enumerate(zip(cuts,cuts[1:])):
        if y-x<.001:continue
        l,r=points[i],points[i+1]
        def span(u,v):
            if v-u<.001:return
            h.q(side(l,u,0),side(r,u,0),side(r,v,0),side(l,v,0),col)
            inner=t-.052 if taper else t
            high=inner-taper*(v-z)
            low=inner-taper*(u-z)
            h.q(side(r,u,low),side(l,u,low),side(l,v,high),side(r,v,high),'eee4d3')
        bottom=z
        for a,b,low,high in sorted(apertures,key=lambda q:q[2]):
            if a<(x+y)/2<b:
                span(bottom,low)
                bottom=max(bottom,high)
        span(bottom,top)

def cloud(f,h,terrain):
    if h['编号']==2261:
        import _reg_cloud,reg_homes
        _reg_cloud.fog_collector(reg_homes.fog_nets,terrain)
    tank='直径' in h
    w,d,r=(5,5,2.5) if tank else (h['宽'],h['深'],h['圆角'])
    g=f.sub(0,0 if tank else d/2)
    base=outline(w,d,r)
    down=min(terrain(*g.at(x,y)[:2]) for x in (-w/2,0,w/2) for y in (-d/2,0,d/2))-f.h-.35
    ribbon(g.sub(key='Stone'),list(base.buffer(.1,quad_segs=1,join_style='mitre').exterior.coords),min(down,-.2),0,STONE)
    if tank:
        ribbon(g,list(base.exterior.coords),0,1.,STONE)
        ring=list(base.exterior.coords)
        for a,b in zip(ring,ring[1:]):
            g.q((*a,1),(*b,1),(b[0]*.86,b[1]*.86,5.8),(a[0]*.86,a[1]*.86,5.8),'f1ebe1')
        dome(g,outline(5.54,5.54,2.77),5.8,2.04,'7f93a8',True,False)
        q=g.sub(0,-2.35,3.8)
        arch(q,0,0,.7,1.1,.1,'cfc5aa')
        q.sub(key='Windows').panel(0,0,0,.7,1.1,'98adb3')
        return
    e=h['外观'];tower='塔檐风铃'in e;roof=e['屋顶'];z=roof['檐口']
    col=clr(e['墙']);fault=e.get('坏掉的','')
    inside=e['二楼缩进']
    connections=[]
    for b in h['旁屋']:
        if b.get('跟主屋相通') and b.get('里面'):
            connections.extend(dict(s,接=True) for s in b['里面']['门'] if s['种']=='圆头门')
    for i,m in enumerate(h['里面']):
        setback=.35*m['底']/z if tower else inside if i else 0
        shape=outline(w-2*setback,d-2*setback,max(.1,r-setback))
        width=.55 if tower else .32 if setback else .4
        def shift(s):return dict(s,中=(s['中'][0],s['中'][1]-d/2))
        level=dict(m,窗=[shift(s) for s in m['窗']],门=[shift(s) for s in m['门']])
        cut(g,shape,level,width,col,e,.35/z if tower else 0,[] if i else [shift(s) for s in connections])
        if i==1 and inside:
            H=m['底']
            g.flat(base.difference(shape),H,'ccb898')
            ribbon(g,list(base.exterior.coords),H,H+.55,col)
            n=ceil(base.length/1.3)
            last=base.exterior.interpolate(0).coords[0]
            for j in range(1,n+1):
                pos=base.exterior.interpolate(j*base.length/n).coords[0]
                g.rod((*pos,H+.51),(*pos,H+1.03),.03,'826441',n=4)
                g.rod((*pos,H+1),(*last,H+1),.018,'ac9164',n=3)
                last=pos
    over=roof['出檐']-(.35 if tower else inside)
    canopy=outline(w+2*over,d+2*over,max(.13,r+over))
    dome(g,canopy,z,roof['升高'],clr(roof),roof['形']=='斗笠','石片'in fault)
    if tower:
        n=e['塔檐风铃']
        for i in range(n):
            t=i*2*pi/n
            bell(g.sub((w/2+.18)*cos(t),(d/2+.18)*sin(t),z,t+pi/2),0,0,-.08,3)
    front=f.sub(h['大门'],0,0)
    b=e['门灯'];x=b['偏'];H=b['高']
    front.b(x,-.19,H,.22,.21,.38,'6e5c4b')
    front.sub(key='PorchLight' if b['亮'] else 'Props').b(x,-.24,H,.174,.23,.26,'ffdc9b')
    if '裂'in fault:front.b(x,-.367,H,.19,.03,.046,'ebdabb')
    b=e['风铃'];x=b['偏'];H=b['高']
    front.b(x,-.28,H,.056,.65,.056,'845f43')
    bell(front,x,-.57,H,{'两':2,'四':4,'五':5,'六':6,'七':7}.get(b['样子'][0],4)-int('少了一根'in fault),'竹'in b['样子'] or '木'in b['样子'])
    if '招牌'in e:
        b=e['招牌']
        token(front,b['偏'],b['高'],'7c6246',b['样子'])
    b=e.get('石缸')
    if b:
        x,y=b['中']
        f.rod((x,y,0),(x,y,1.15),.47,STONE,.55,9)
        f.rod((x,y,1.15),(x,y,1.21),.56,'b2936b',n=9)
        f.rod((x,y,1.21),(x,y,z),.046,COPPER,n=5)
    for b in h['旁屋']:
        a=b.get('里面')
        x,y=b['中']
        poly=sh.Polygon([(u-x,v-y) for u,v in b['外边']])
        part=f.sub(x,y)
        if a:
            def local(s):return dict(s,中=[s['中'][0]-x,s['中'][1]-y],接=s.get('种')=='圆头门')
            cut(part,poly,dict(a,层高=b['檐口'],窗=[local(s) for s in a['窗']],门=[local(s) for s in a['门']]),.36,col,e,0)
        else:ribbon(part,list(poly.exterior.coords),0,b['檐口'],col)
        dome(part,poly.buffer(.2,join_style='mitre'),b['檐口'],b['屋顶升高'],clr(roof),True,False)
