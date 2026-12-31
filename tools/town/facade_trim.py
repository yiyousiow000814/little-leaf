"""District-specific eaves, dormers, galleries, shutters and street fittings."""
from math import pi, sin, cos, radians, ceil
from mesh import shade
from facades5 import SEA, TILES, WALLS, GREEN, WOOD

def flower(f,x,y,z,s):
    f.rod((x,y,z-.15*s),(x,y,z+.02*s),s*.094,'aa5b40',s*.13,6)
    for i in (-1,0,1):
        f.rod((x,y,z),(x+i*.12*s,y,z+s*.14),.038*s,'5a7c44',n=3)
        f.panel(x+i*.12*s,y-.042,z+.12*s,.08*s,.082*s,'d66351')

def balcony(f,x,z,info):
    w=info['宽'];d=info['伸出'];g=f.sub(x,0,z)
    g.b(0,-d/2,-.06,w,d,.12,'ece6d6')
    for side in (-1,1):
        g.rod((side*w*.32,0,-.55),(side*w*.32,-d*.8,-.1),.06,'ece6d6',n=4)
        g.b(side*w*.5,-d/2,1,.05,d,.05,'47555b')
    g.b(0,-d,1,w,.045,.045,'47555b')
    n=round(w/.13)
    for i in range(n+1):g.panel(w*(i/n-.5),-d,0,.028,1,'47555b')
    if info['花盆']:flower(g,.28*w,-d+.13,.13,1.)

def roof(f,h,p,r,rect,i):
    old,sea,maple,rail=p['flags']
    x0,x1,y0,y1=rect;w=x1-x0;d=y1-y0
    e=h['外观'];main=e['屋顶'];z=r['檐口'];a=r['升高']
    color=(SEA if sea else TILES)[main['瓦']]
    wall=WALLS[r['料'] if i else e['层'][-1]['料']]
    from facade_extensions import special_roof
    if special_roof(h,f,r,rect,color,wall,i):return
    edge='4e5d7a' if maple else 'f6ead2' if rail else '7a5140'
    t=main['厚'];front=r['脊'] in ('山墙朝街','v')
    mono=r.get('形','').startswith('一面坡') or '一面坡'in r['脊']
    if mono and i:front=r.get('在') in ('E','W')
    g=f.sub((x0+x1)/2,(y0+y1)/2,0,0 if front else pi/2,'Roofs')
    L=(w if front else d)*.5
    B=(d if front else w)*.5
    over=main['出檐'] if not i else .16
    eave=main.get('山墙出檐',.55) if not i else .12
    peak=z+a
    high=1 if r.get('在')in ('W','S') else -1
    ridge=L*high if mono else 0.
    L0,L1=-L-over,L+over
    if mono and not i:L0=-L-main['前面出檐'];L1=L+main['后面出檐']
    B0,B1=-B-eave,B+eave
    if not front and not i:
        if h['左边贴着同一栋']:B1=B
        if h['右边贴着同一栋']:B0=-B
    def height(x):return peak-a*abs(x-ridge)/(L*(2 if mono else 1))
    for b in (-B,B):
        c=g.sub(key='Walls')
        c.tri((-L,b,z),(L,b,z),(ridge,b,peak),wall)
    if mono:g.q((ridge,-B,z),(ridge,B,z),(ridge,B,peak),(ridge,-B,peak),wall)
    skylight=e.get('天光脊') if not i else None
    holes=[]
    if skylight:
        sx,sy=skylight['半宽'],skylight['半长']
        holes=[(-sx,-sy,sx,sy)]
    if not i:
        for sky in e.get('天窗',[]):
            l,b,u,v=sky['范围']
            holes.append((l,b-d/2,u,v-d/2) if front else (b-d/2,-u,v-d/2,-l))
    def pt(x,y,dz=0):return (x,y,height(x)+dz)
    cuts=sorted({L0,L1,*([0.] if not mono else []),*(v for box in holes for v in (box[0],box[2]) if L0<v<L1)})
    for l,u in zip(cuts,cuts[1:]):
        spans=[(B0,B1)]
        for x,b,X,v in holes:
            if x<=(l+u)*.5<=X:
                spans=[(a0,b0) for a1,b1 in spans for a0,b0 in ((a1,min(b,b1)),(max(a1,v),b1)) if b0>a0]
        for b,v in spans:
            g.q(pt(l,b),pt(u,b),pt(u,v),pt(l,v),color)
            g.q(pt(l,b,-t),pt(l,v,-t),pt(u,v,-t),pt(u,b,-t),edge)
        for b in (B0,B1):
            g.q(pt(l,b),pt(u,b),pt(u,b,-t),pt(l,b,-t),edge)
    for x in (L0,L1):
        g.b(x,0,height(x)-t/2,.09,B1-B0,.32 if rail else t,edge)
    if not mono:g.b(0,0,peak+.025,.32 if maple else .2,B1-B0,.22 if maple else .13,'fffaf0' if maple else shade(color,1.09))
    if skylight:
        top=skylight['脊上']
        for side in (-1,1):
            x=sx*side
            g.sub(key='RicePaper').q(pt(x,-sy),pt(x,sy),(x,sy,top),(x,-sy,top),'fff7e2')
            g.q((0,-sy-.16,top+.38),(x*1.14,-sy-.16,top),(x*1.14,sy+.16,top),(0,sy+.16,top+.38),color)
            for j in range(7):g.b(x,sy*(j/3-1),(top+height(x))/2,.056,.064,top-height(x),WOOD)
            g.sub(key='RicePaper').panel(0,sy*side,peak,2*sx,top-peak,'fff7e2')
    if rail:
        for l,b,u,v in holes:g.sub(key='Pane5').q(pt(l,b),pt(u,b),pt(u,v),pt(l,v),'b8dacb')
        n=max(1,round(2*B/.55))
        for j in range(n+1):
            b=B0+(B1-B0)*j/n
            for l,u in ([(L0,L1)] if mono else [(L0,0),(0,L1)]):
                g.q(pt(l,b,.024),pt(l,b+.035,.024),pt(u,b+.035,.024),pt(u,b,.024),shade(color,.83))
        if not i and front:
            b=-B-.60
            for x in (-L,L):g.rod((x,b,z),(0,b,peak),.12,GREEN,n=5)
            g.rod((-L,b,z),(L,b,z),.12,GREEN,n=5)
            for j in range(-2,3):
                x=j*L/3
                g.rod((x,b,z),pt(x,b),.066,GREEN,n=4)
                if j:g.rod((x,b,z),pt(x*.55,b),.052,GREEN,n=4)
        if not i and mono:
            for j in range(round(2*B/1.7)+1):
                b=-B+2*B*j/max(1,round(2*B/1.7))
                g.rod((-L,b,peak-.65),(L0,b,height(L0)-.09),.062,GREEN,n=4)

def token(f,x,z,c,icon):
    g=f.sub(x,-.58,z-.47,pi/2,'Timber')
    g.b(0,0,.47,.95,.05,.06,'4d4a3b')
    for i in (-1,1):g.b(i*.15,0,.33,.035,.04,.26,'4d4a3b')
    g.rod((0,-.04,0),(0,.04,0),.28,c,n=14)
    g.rod((0,.04,0),(0,-.046,0),.27,c,n=14)
    paths={
        '剪刀':[[(-3,3),(3,-3)],[(3,3),(-3,-3)]],
        '鱼':[[(-4,0),(-1,2),(3,-1),(4,2),(4,-2),(-1,2)],[(-4,0),(-1,-2),(2,0)]],
        '钥匙':[[(-2,0),(4,0),(4,-2)],[(-2,0),(-4,2),(-2,3),(0,2),(-2,0)]],
        '一枝花':[[(0,-4),(0,3)],[(0,0),(-3,1),(0,-2),(3,1),(0,0)]],
        '汤碗和勺':[[(-4,1),(-2,-2),(2,-2),(4,1),(-4,1)],[(1,1),(3,4)]],
        '篮子':[[(-4,1),(-2,-2),(2,-2),(4,1),(-4,1)],[(-2,1),(0,4),(2,1)]],
        '伞':[[(-4,1),(0,3),(4,1),(-4,1)],[(0,1),(0,-3),(-1,-3)]],
        '铜壶':[[(-3,-2),(-2,2),(2,2),(3,-2),(-3,-2)],[(-2,1),(-4,2)],[(2,1),(4,1),(3,-1)]],
        '麦穗结面包':[[(-4,-1),(-2,2),(2,2),(4,-1),(-4,-1)],[(-2,2),(-1,0)],[(0,2),(1,0)]],
    }
    for sign in (-1,1):
        for line in paths.get(icon,[[(-3,0),(0,3),(3,0),(0,-3),(-3,0)]]):
            for (a,b),(u,v) in zip(line,line[1:]):g.rod((a*.049,.055*sign,b*.049),(u*.049,.055*sign,v*.049),.019,'f5dda7',n=4)

def details(f,h,p):
    old,sea,maple,rail=p['flags']
    e=h['外观'];w,d=h['宽'],h['深'];r=e['屋顶']
    trim=f.sub(key='Timber')
    for s in e['门']:
        if s['面']=='S' and s['层']==1:
            if '敞开'in s['种'] and e.get('布帘'):
                c=e['布帘']
                for j in range(c['片']):
                    f.sub(key='Linen').panel(s['中']+s['宽']*((j+.5)/c['片']-.5),-.094,c['到低'],s['宽']/c['片']-.022,c['从高']-c['到低'],c['颜色'])
    if e.get('招牌'):
        b=e['招牌'];token(f,b['中'],b['铁杆高'],b['颜色'],b['样子'])
    for column in e['烟囱']:
        x,y,z=column['u'],column['v'],column['顶']
        g=f.sub(x,y,z,key='Stone')
        c=WALLS.get(column['料'],'c3bcb8')
        if maple or p.get("pink"):
            g.rod((0,0,r['檐口']-z),(0,0,0),.08,'595250',n=7)
            g.rod((0,0,0),(0,0,.12),.17,'655e59',.02,7)
        else:
            g.b(0,0,(r['檐口']-z)/2,column['宽'],column['深'],z-r['檐口']+.1,c)
            g.b(0,0,-.05,column['宽']+.10,column['深']+.10,.12,shade(c,.83))
            if rail:g.rod((0,0,0),(0,0,.5),.1,GREEN)
            elif sea:g.b(0,0,.12,.60,.54,.1,SEA[r['瓦']])
            else:
                for j in (-1,1):g.rod((j*.18,0,0),(j*.18,0,.4),.124,'94583b',.086,n=6)
    for dormer in e['老虎窗']:
        g=f.sub(dormer['中'],dormer.get('离前墙',.75),dormer['底'])
        g.b(0,.65,.6,1.1,1.3,1.2,'dccaa6')
        g.sub(key='Windows').panel(0,-.02,.17,.7,.85,'87a6ac')
        for i in (-1,1):g.q((0,-.15,1.54),(i*.66,-.15,1.05),(i*.66,1.44,1.05),(0,1.44,1.54),TILES[r['瓦']])
    if e.get('山墙小窗'):
        b=e['山墙小窗']
        for y in (-e['层'][-1]['前墙伸出']-.022,d+.022):
            f.sub(key='Windows').panel(0,y,b['底'],b['宽'],b['高'],'8babae')
            f.panel(0,y-.002,b['底'],.05,b['高'],'bdab91')
    b=e.get('门灯') or e.get('双头灯') or e.get('纸灯')
    if b:
        x=b['中'];z=b.get('底',b['高'])+(.25 if maple else 0)
        offset=b.get('离墙',b.get('伸出',.24))
        g=trim.sub(x,-offset,z)
        g.b(0,offset/2,.26,.044,offset,.055,GREEN if rail else WOOD)
        if rail:g.b(0,0,.24,.7,.06,.07,GREEN)
        for i in ((-.32,.32) if rail else (0,)):
            lamp=g.sub(key='PorchLight' if b.get('亮',True) else 'Props')
            lamp.rod((i,0,-.2),(i,0,.22),.17 if maple else .115,'ffdda1',n=7)
            for z0 in (-.205,.22):g.b(i,0,z0,.25,.245,.063,WOOD if not rail else GREEN)
    for pot in e.get('盆栽',[]):flower(f,pot['u'],pot['v'],.19,pot['大小']*1.6)
    b=e.get('藤')
    if b:
        x=b['从'];z=0
        for j in range(1,13):
            u=b['从']+(b['到']-b['从'])*j/12+.11*sin(j)
            v=b['高']*j/12
            f.rod((x,-.13,z),(u,-.13,v),.029,'4e673b',n=3)
            f.panel(u,-.16,v,.16,.15,'c2527a' if sea and j%3==0 else '6c964b')
            x,z=u,v
    # Coastal plaster uses the wall finish. Detached wedges can get cut into door leaves.
    for s in ([] if sea else e.get('咬掉的灰泥',[])):
        x=s['从']
        f.tri((x,-.026,.3),(x+s['宽'],-.026,.3),(x+.32*s['宽'],-.026,s['高']),'c4ae88')
    for s in e.get('晾衣绳',[]):
        x,y,z=s['从'],s['到'],e['层'][s['层']-1]['底']+s['高']
        trim.b((x+y)/2,-.5,z,y-x,.02,.02,'715643')
        for a in (x,y):trim.b(a,-.25,z,.035,.53,.03,'6a6354')
        for i,c in enumerate(('fbf6ed','7dadae','bb7655','ddd3af')):
            f.sub(key='Linen').panel(x+(y-x)*(i+1)/5,-.51,z-.7,.46,.7,c)
    if e.get('腰檐'):
        b=e['腰檐'];v=-b['伸出'];z=b['低边'];x=w/2
        f.sub(key='Roofs').q((-x,0,b['高']),(x,0,b['高']),(x,v,z),(-x,v,z),TILES[r['瓦']])
        trim.b(0,v,z,w,.09,.13,'4e5d7a')
        for a in (-x+.28,0,x-.28):trim.rod((a,0,z-.47),(a,v,z),.065,WOOD,n=4)
    if e.get('雨棚') or e.get('布棚'):
        b=e.get('雨棚') or e['布棚']
        z=b.get('外边高',b.get('低边'));top=b.get('墙上高',b.get('高'))
        n=max(1,round((b['到']-b['从'])/b.get('宽条',.32)))
        v=-b['伸出'];cols=b.get('颜色',[TILES.get(r['瓦'])])
        for j in range(n):
            x=b['从']+(b['到']-b['从'])*j/n;u=x+(b['到']-b['从'])/n
            c=cols[j%len(cols)]
            f.q((x,0,top),(u,0,top),(u,v,z),(x,v,z),c)
            if rail:f.tri((x,v,z),(u,v,z),((x+u)/2,v,z-.3),'f6ead2')
            else:f.panel((x+u)/2,v,z-.2,u-x,.2,c)
        for x in b.get('铁架在',[b['从'],b['到']]):trim.rod((x,0,z-.32),(x,v,z),.055,GREEN if rail else WOOD,n=4)
    if e.get('信号臂'):
        b=e['信号臂'];x=b['u'];y=b['v'];z=b['底']+b['杆高']
        g=trim.sub(x,y,z)
        g.rod((0,0,-b['杆高']),(0,0,0),.09,GREEN,.06,n=6)
        a=0 if b['抬着'] else radians(52)
        for start,end,c in ((0,1.10,'dd4a3a'),(1.10,1.31,'fff1bf'),(1.31,1.5,'dd4a3a')):
            g.rod((start*cos(a)*b['朝'],0,-start*sin(a)),(end*cos(a)*b['朝'],0,-end*sin(a)),.204,c,n=4)
        trim.rod((x,y,z),(x,-.09,1.45),.016,'4a5148',n=3)
    if e.get('桥架廊') or e.get('晾线廊'):
        b=e.get('桥架廊') or e['晾线廊'];x=b['从'];u=b['到'];z=b['底'];v=-b['伸出']
        trim.b((x+u)/2,v/2,z-.07,u-x,-v,.14,WOOD)
        c=GREEN if rail else WOOD
        for level in (.08,1.15 if rail else .88):trim.b((x+u)/2,v,z+level,u-x,.1,.13,c)
        n=max(1,round((u-x)/1.15))
        for j in range(n+1):
            a=x+(u-x)*j/n
            trim.b(a,v,z+.56,.08,.08,1.14,c)
            if rail and j:trim.rod((a,v,z),(a-(u-x)/n,v,z+1.14),.069,c,n=4)
        if rail:
            for a in (x,u):trim.rod((a,0,z-1.1),(a,v,z),.073,GREEN,n=4)
            if b['花盆']:flower(f,x+.23,v+.23,z+.17,1.1)
            if b['晾布']:f.sub(key='Linen').panel(x+.55,v-.08,z+.34,.58,.86,'c9ae7b')
        else:
            top=r['檐口']-.15
            trim.b((x+u)/2,v,top,u-x,.06,.063,c)
            for j,col in enumerate(b['线色']):
                width=(u-x)/6
                f.sub(key='Linen').panel(x+(j+.5)*width,v,top-1,width*.82,1,col)
    if e.get('朝水的木廊'):
        b=e['朝水的木廊']
        trim.b(0,d+.75,-.08,w,1.5,.16,WOOD)
        trim.b(0,d+.7,2.58,w,1.5,.15,WOOD)
        for side in (-1,1):trim.b(side*(w/2-.12),d+1.3,-1.4,.18,.18,8,WOOD)
        for i,col in enumerate(b['晾布']):f.sub(key='Linen').panel(i*.9-.7,d+1.34,.66,.81,1.82,col)
        if b['石阶']:
            for i in range(7):f.b(0,d+1.62+.25*i,-.2*i-.1,1.3,.25,.2,'aba69d')
