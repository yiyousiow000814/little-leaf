"""Vaults in the clay quarter and hinged woven walls on the islands."""
from math import ceil, cos, pi, sin
import shapely as sh
import reg_homes
from mesh import shade
from city_homes import approach, band, face, foundation, opening, wall

WOOD='7a5b3c'
STONE='9a5e46'


def jar(f,x,y,z,h,c,lid=False):
    g=f.sub(x,y,z,key='Props')
    for a,b,r,s in [(0,.58,.25,.45),(.58,.94,.45,.26),(.94,1,.29,.3)]:
        g.rod((0,0,a*h),(0,0,b*h),r*h,c,s*h,n=8)
    g.rod((0,0,h),(0,0,h+.035),(.32 if lid else .24)*h,WOOD if lid else '452a20',n=8)


def hip(f,k,col):
    x,y,a,b=k['范围']
    m=k['檐']
    side=k.get('靠主屋')
    length=min(a-x,b-y)
    peak=k['顶']
    # The recorded pitch is rise per full span, as in the reference program.
    slope=(peak-k['墙顶'])*2/length
    u=(x+a)/2
    v=(y+b)/2
    upper=k.get('小屋顶')
    def layer(x,y,a,b,z,rise,width):
        p=(a-x-width)/2
        q=(b-y-width)/2
        t=min(p,q)
        outside=[(x,y,z),(a,y,z),(a,b,z),(x,b,z)]
        inside=[(x+t,y+t,rise),(a-t,y+t,rise),(a-t,b-t,rise),(x+t,b-t,rise)]
        for j in range(4):
            A,B,C,D=outside[j-1],outside[j],inside[j],inside[j-1]
            n=max(1,round(t/.3))
            for i in range(n):
                def mix(pt,end,l):
                    return tuple(o+(r-o)*l/n for o,r in zip(pt,end))
                f.q(mix(A,D,i),mix(B,C,i),mix(B,C,i+1),mix(A,D,i+1),shade(col,.95+.05*(i%2)))
            f.q(A,B,(*B[:2],z-.12),(*A[:2],z-.12),shade(col,.72))
            f.q(*[(*r[:2],r[2]-.12) for r in (A,B,C,D)],shade(col,.74))
            f.rod(A,D,.048,shade(col,.82),n=4)
    # Clip just the overhang along a shared wall.
    x-=0 if side=='左' else m
    a+=0 if side=='右' else m
    y-=0 if side=='前' else m
    b+=0 if side=='后' else m
    w=upper['宽'] if upper else 0
    layer(x,y,a,b,k['墙顶']-m*k['坡'],peak-w*slope/2,w)
    if upper:
        ext=upper['檐']
        x0,y0,x1,y1=k['范围']
        p=(x1-x0-length+w)/2
        q=(y1-y0-length+w)/2
        top=peak+upper['高出']
        for i in (-1,1):
            for j in (-1,1):f.b(u+i*p,v+j*q,top-w*slope/2-.28,.11,.11,.62,WOOD)
        layer(u-p-ext,v-q-ext,u+p+ext,v+q+ext,top-(w/2+ext)*slope,top,0)


def island(f,h,ground):
    e=h['外观']
    raised=e['底座']['种']=='木桩'
    wood=f.sub(key='Timber')
    for roof in e['屋顶']['块']:
        a,c,b,d=roof['范围']
        if raised:
            wood.b((a+b)/2,(c+d)/2,-.092,b-a,d-c,.184,'ad8158')
            m,n=ceil((b-a)/2.4),ceil((d-c)/2.4)
            for i in range(m+1):
                for j in range(n+1):
                    x,y=a+i*(b-a)/m,c+j*(d-c)/n
                    z=min(-f.h-.25,ground(*f.at(x,y)[:2])-f.h-.35)
                    wood.rod((x,y,z),(x,y,-.12),.12,WOOD,n=6)
        else:foundation(f,(a,b,c,d),ground,'c9bda2',.12)
        hip(f.sub(key='Roofs'),roof,e['屋顶']['颜色'])
    posts=set()
    for slot in e['格']+e['门']:
        door='层'in slot
        kind=slot['种']
        side=slot['面']
        at=slot['在']
        g,_,_,sign=face(wood,at,at,at,at,side)
        x=sign*(slot['中'] if door else (slot['从']+slot['到'])/2)
        w=slot['宽'] if door else slot['到']-slot['从']
        for u in (x-w/2,x+w/2):
            key=tuple(round(v,2) for v in g.at(u,0))
            if key not in posts:g.b(u,0,1.25,.14,.14,2.5,WOOD)
            posts.add(key)
        g.b(x,0,2.43,w,.14,.14,WOOD)
        if kind=='敞开':continue
        if kind=='货台':
            g.b(x,-.2,.66,w,.54,.12,'8f7350')
        elif not door:
            g.sub(key='Walls').b(x,0,.41,w,.12,.82,e['墙']['颜色'])
            g.b(x,0,.85,w,.19,.06,'8f7350')
        if kind in ('编墙','高编墙'):
            top=1.78 if kind=='高编墙' else 2.36
            g.panel(x,0,.88,w,top-.88,e['窗板颜色'])
            for i in range(5):
                if top==1.78:g.b(x,0,top+i*.12,w,.075,.061,WOOD)
        if kind in ('窗板','货台') or door:
            reg_homes.shutters.append([h['编号'],*g.at(x,-.08,2.32),-g.s,g.c,
                max(.1,w-.14),2.32 if door else 1.44,slot.get('撑开',-1 if door else 70),e['窗板颜色']])
        if door and side=='S':
            if not raised:approach(f,h,x,ground)
            else:
                line=sh.LineString([f.at(x,-t)[:2] for t in (0,30)])
                spans=[line.intersection(reg_homes.surfaces.geometries[i]) for i in reg_homes.surfaces.query(line,predicate='intersects')]
                reach=min((sh.Point(line.coords[0]).distance(s) for s in spans),default=0)
                if reach>.05:
                    wood.b(x,-reach/2,-.085,1.6,reach,.17,'ae8550')
                    for i in range(1,ceil(reach/2.4)):
                        for u in (-.7,.7):wood.rod((x+u,-i*2.4,-f.h-.4),(x+u,-i*2.4,0),.12,WOOD,n=6)
    for x,y,size in e['雨水缸']:
        if raised:wood.b(x,y,-.1,1.2,1,.18,WOOD)
        jar(f,x,y,0 if raised else ground(*f.at(x,y)[:2])-f.h,size,'a8643f',True)
    for x,y,height,species in e['门边的大叶子']:
        g=f.sub(x,y,ground(*f.at(x,y)[:2])-f.h,key='Vegetation')
        for i in range(6):
            leaf=g.sub(a=i*pi/3)
            w=height*(.08 if species=='芭蕉' else .055)
            leaf.q((0,0,0),(-w,.23*height,.79*height),(0,.47*height,height), (w,.23*height,.79*height),'679446')
    if laundry:=e.get('晾的布'):
        a,b=laundry['从'],laundry['到']
        colors=laundry['颜色']
        f.rod(a,b,.016,WOOD,n=4)
        for i,col in enumerate(colors):
            x,y,z=(u+(v-u)*(i+.5)/len(colors) for u,v in zip(a,b))
            f.sub(key='Linen').panel(x,y,z-.71,.64,.71,col)


def vault(f,r,col,wall_color):
    a,c,b,d=r['范围']
    cross=r['顺着']=='u'
    g=f.sub((a+b)/2,(c+d)/2,a=pi/2 if cross else 0,key='Roofs')
    length=(b-a if cross else d-c)/2
    w=r['跨']/2
    z=r['底']
    def pt(i,y,offset=0):
        u=i/10-1
        return (w*u,y,z+offset+r['高']*max(0,1-u*u)**.425)
    for j in range(20):
        for offset in (0,r['厚']):
            g.q(pt(j,-length,offset),pt(j+1,-length,offset),pt(j+1,length,offset),pt(j,length,offset),
                shade(col,.96 if j%2 else 1))
        for end in (-1,1):
            v=end*length
            g.q((pt(j,0)[0],v,z),(pt(j+1,0)[0],v,z),pt(j+1,v,.26),pt(j,v,.26),wall_color)
            g.q(pt(j,v,.26),pt(j+1,v,.26),pt(j+1,v-end*.28,.26),pt(j,v-end*.28,.26),'f2deb7')
            g.q(pt(j,v+end*.012,.26),pt(j+1,v+end*.012,.26),pt(j+1,v+end*.012,.13),pt(j,v+end*.012,.13),'f2deb7')
    for row in r['两头的罐子']:
        end=1 if row['头'] in ('后','左') else -1
        for i in range(row['个数']):
            x=(i-(row['个数']-1)/2)*row['间距']
            y=end*length
            bottom=row['底']
            g.rod((x,y,bottom),(x,y+end*.045,bottom),row['半径']+.035,col,n=7)
            g.rod((x,y,bottom),(x,y+end*.052,bottom),row['半径'],'583b31',n=7)


def clay(f,h,ground):
    e=h['外观']
    col=e['墙']['颜色']
    for r in e['拱']:
        a,c,b,d=r['范围']
        idx=r['层']
        if idx==1:foundation(f,(a,b,c,d),ground,STONE,.14)
        z=e['层'][idx-1]['底']
        for side in 'SNEW':
            g,l,u,sign=face(f,a,b,c,d,side)
            pos=(a,b,c,d)['WESN'.index(side)]
            holes=[]
            for s in e['门']+e['窗']:
                if s['层']!=idx or s['面']!=side or abs(pos-s['在'])>.43:continue
                x=s['中']*sign
                if not l<=x<=u:continue
                if s.get('式')=='圆窗':
                    k=z+s['底']+s['高']/2
                    g.rod((x,0,k),(x,-.064,k),s['宽']/2+.13,'f3e9d3',n=16)
                    g.sub(key='Windows').rod((x,0,k),(x,-.08,k),s['宽']/2,'adc7ce',n=16)
                else:holes.append(opening(g,h,s,z,x))
                if s.get('式')=='店面开口':g.b(x,-.375,.25,s['宽'],.75,.5,STONE)
                if '种' in s and side=='S' and idx==1:approach(g,h,x,ground)
            # Internal seams between two adjoining vaults remain open.
            mid=g.at((l+u)/2,-.05)
            dx,dy=mid[0]-f.x,mid[1]-f.y
            i,j=dx*f.c+dy*f.s,dx*f.s-dy*f.c
            if any(x<i<X and y<j<Y for x,y,X,Y in e['层'][idx-1]['范围组']):continue
            wall(g,l,u,z if idx==1 else z-.2,r['底'],.4,col,holes)
            if idx==1:
                band(g,l,u,0,e['墙脚']['高'],.14,STONE,holes)
                for strip in e['泥带']:band(g,l,u,strip['底'],strip['高'],.01,strip['颜色'],holes)
        roof=r
        for upper in e['拱']:
            x,y,X,Y=upper['范围']
            if upper['层']>idx and a==x and b==X and c<y<d:
                roof=dict(r,范围=[a,c,b,y])
        vault(f,roof,e['屋顶']['颜色'],col)
    for x,y,size,glaze in e['门边的坛子']:
        jar(f,x,y,ground(*f.at(x,y)[:2])-f.h,size,{'陶上绿釉':'507a68','深褐釉':'67422d'}.get(glaze,e['屋顶']['颜色']))
    for s in e.get('烟囱',[]):
        x,y=s['中']
        top=s['顶']
        for i in range(8):
            f.rod((x,y,top-.23*(i+1)),(x,y,top-.23*i),s['半径'],e['屋顶']['颜色'],.193,n=7)

    for level in h['里面']:
        for room in level['房间']:
            for u,v in (room.get('透光管') or {}).get('位置',[]):
                vault_spec=e['拱'][room['拱号']]
                a,c,b,d=vault_spec['范围']
                dist=u-(a+b)/2 if vault_spec['顺着']=='v' else v-(c+d)/2
                z=vault_spec['底']+vault_spec['高']*max(0,1-(2*dist/vault_spec['跨'])**2)**.425
                f.rod((u,v,z-.1),(u,v,z+.42),.13,'507a68',n=8)
                f.sub(key='Pane5').rod((u,v,z+.42),(u,v,z+.45),.15,'b6d8c2',n=8)
