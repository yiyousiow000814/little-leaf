"""Interior surveys in building-local metres. Keep curved walls and stair openings."""
from math import sin, cos, radians, pi, atan2
import re
import shapely as sh
from interior_bake import WOOD, BEAM, OAK, PLASTER, TILE, CLOTH, RUG, VERTICAL, arc_path, cut


def stairs(q):
    for seg in q['段']:
        a=radians(seg['朝'])
        step=seg['深']
        for i in range(seg['级数']):
            u,v=seg['起']
            d=(i+.5)*step
            yield seg['从']+i, u+cos(a)*d,v+sin(a)*d,step,a,False
    for block in q.get('平台',[]):
        yield block['级'], *block['中'],q['宽'],radians(block['朝']),True


def hole(q):
    if '内' in q:
        return sh.Polygon(arc_path(q,q['内'])+arc_path(q,q['外'])[::-1]).buffer(.012)
    parts=[]
    for i,x,y,d,a,landing in stairs(q):
        if i<q['洞从']:continue
        parts.append(sh.Polygon([(x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a))
            for u,v in [(-d*.5,-q['宽']*.5),(d*.5,-q['宽']*.5),(d*.5,q['宽']*.5),(-d*.5,q['宽']*.5)]]))
    return sh.union_all(parts).buffer(.015,join_style='mitre').simplify(.003)


def flight(home,q,h):
    if '内' in q:
        home.circular(q,h,home.district!='sylvan')
        return
    rail=None
    for i,x,y,d,a,landing in stairs(q):
        w=q['宽']
        z=(i+1)*h/q['级数']
        riser=h/q['级数']
        home.box(x,y,z-riser*.5,d,w,riser,OAK,ang=a,solid=True)
        if landing:continue
        home.box(x-cos(a)*d*.43,y-sin(a)*d*.43,z-.018,.05,w,.046,'dbb583',ang=a)
        p=(x-sin(a)*(w*.5-.035),y+cos(a)*(w*.5-.035),z)
        top=(*p[:2],z+.85)
        home.rod(p,top,.02)
        if rail and i==rail[0]+1:home.rod(rail[1],top,.035)
        rail=i,top
    home.totals['steps']+=q['级数']


def color(label,default):
    found=re.search(r'#[\da-fA-F]{6}',label)
    return found[0] if found else default


def partition(home,f,wall,height,paint,trim):
    path=sh.LineString(wall['线'])
    gaps=[]
    for door in f['门']:
        if door['种'] in ('大门','平台门','后门'):continue
        p=sh.Point(door['中'])
        if path.distance(p)>.105:continue
        loc=path.project(p)
        w=door['宽']*.5
        h=door['高']
        gaps.append((loc-w,0,loc+w,h))
        if not .01<loc<path.length-.01:continue
        a,b=path.interpolate(max(0,loc-w)),path.interpolate(min(path.length,loc+w))
        ang=atan2(b.y-a.y,b.x-a.x)
        home.box(p.x,p.y,h+.022,2*w+.112,wall['厚']+.038,.085,OAK,ang=ang)
        for side in (-1,1):
            home.box(p.x+side*(w+.021)*cos(ang),p.y+side*(w+.021)*sin(ang),
                     h*.5,.058,wall['厚']+.037,h,OAK,VERTICAL,ang=ang)
        if door['种'] in ('木门','圆木门'):
            home.doors.append([p.x,home.z,-p.y,ang*2/pi,2*w,h,0])
    start=0
    for (x,y),(u,v) in zip(wall['线'],wall['线'][1:]):
        end=start+((u-x)**2+(v-y)**2)**.5
        ang=atan2(v-y,u-x)
        if near_bark(home,f,(u+x)*.5,(v+y)*.5):
            start=end
            continue
        for l,b,r,t in cut((start,0,end,height),gaps):
            m=(l+r)*.5-start
            for low,high,mat,style,extra in [(0,.084,BEAM,WOOD,.024),(.084,1,trim,VERTICAL,.009),
                                         (1,1.038,OAK,WOOD,.02),(1.038,height,paint,PLASTER,0)]:
                lo,hi=max(low,b),min(high,t)
                if hi>lo:
                    home.box(x+m*cos(ang),y+m*sin(ang),(hi+lo)*.5,r-l+.004,wall['厚']+extra,hi-lo,
                             mat,style,ang=ang,solid=True)
        start=end


def furnish_floor(home,f,i):
    home.z=f['底']
    colors=home.h.get('里面的颜色',{})
    deck=color(colors.get('地板',''),'b9936e')
    paint=color(colors.get('墙',''),colors.get('隔墙','e6d3b9'))
    trim=color(colors.get('墙裙',''),'ab8866')
    base=sh.Polygon(f['里面的边']).buffer(0)
    opening=f.get('楼梯口')
    floor=base.difference(hole(opening)) if opening else base
    home.slab(floor.buffer(.017,join_style='mitre'),0,.162,deck,WOOD)
    h=f['层高']
    if home.district=='sylvan':
        woven(home,f,base,h)
    sky=base
    if f.get('上楼'):
        q=f['上楼']
        flight(home,q,h)
        sky=sky.difference(hole(q))
    lid=h-.165 if i+1<len(home.h['里面']) else h
    if (i+1==len(home.h['里面']) or home.h['里面'][i+1]['底']-home.z>h+.3) and not f.get('斜顶'):
        home.slab(sky,lid+.035,.035,'d8b894',WOOD,solid=False)
    lining(home,f,lid,paint,trim)
    for q in f['窗']:
        if '纸' in q.get('样','') or home.district=='onsen':
            paper_window(home,q)
    for wall in f['隔墙']:
        partition(home,f,wall,lid,paint,trim)
    for room in f['房间']:
        poly=sh.Polygon(room['边']).buffer(0).intersection(sky)
        if poly.is_empty or poly.area<.05:continue
        pt=poly.centroid
        if not poly.contains(pt):pt=poly.representative_point()
        if poly.area>=2.1:
            home.lamp(pt.x,pt.y,lid)
        if room['名'] in ('洗澡间','厕所','洗衣间','浴室'):
            home.slab(poly.intersection(floor),.006,.018,'d8cfba',TILE,'b9ad94',False)
        for q in room['地毯']:
            if home.district=='sylvan':
                leaf_mat(home,q)
                continue
            home.box(*q['心'],.014,q['宽'],q.get('深',q['宽']),.015,CLOTH[q['色']%6],RUG,
                     kind=int(q['形']=='圆'),ang=radians(q.get('朝',0)))


def lining(home,f,height,paint,trim):
    # A narrow inner finish following the actual room perimeter. Do not plug
    # doors in the facade, including windows straddling two arc segments.
    poly=sh.Polygon(f['里面的边']).buffer(0)
    path=poly.exterior
    if home.district=='sylvan':paint=home.h['里面的颜色']['编枝墙'];trim=paint
    openings=[]
    for q in f['窗']+f['门']:
        pt=sh.Point(q['中'])
        if path.distance(pt)>.25:continue
        loc=path.project(pt)
        z=q.get('底',0)
        w=q['宽']*.5+.023
        for d in (-path.length,0,path.length):
            openings.append((loc+d-w,max(z-.018,0.),loc+d+w,z+q['高']+.02))
    start=0.
    ring=list(path.coords)
    for (x,y),(u,v) in zip(ring,ring[1:]):
        length=((u-x)**2+(v-y)**2)**.5
        if length<.001:continue
        a=atan2(v-y,u-x)
        if near_bark(home,f,(x+u)*.5,(y+v)*.5):
            start+=length
            continue
        for l,b,r,t in cut((start,0,start+length,height),openings):
            m=(l+r)*.5-start
            xx=x+m*cos(a)
            yy=y+m*sin(a)
            for bottom,top,mat,style,th in [(0,.09,BEAM,WOOD,.084),(.09,.99,trim,VERTICAL,.048),
                    (.99,1.035,OAK,WOOD,.072),(1.035,height,paint,PLASTER,.04)]:
                lo,hi=max(b,bottom),min(t,top)
                if hi>lo:
                    home.box(xx,yy,(lo+hi)*.5,r-l+.005,th,hi-lo,mat,style,ang=a)
        start+=length


def paper_window(home,q):
    from interior_bake import PAPER
    x,y=q['中']
    a=radians(q['朝'])
    w,h=q['宽'],q['高']
    z=q['底']+h/2
    def strip(u,d,t,l,b,k,col,style=WOOD):
        home.box(x+sin(a)*u-cos(a)*d,y-cos(a)*u-sin(a)*d,z+t,
                 l,b,k,col,style,ang=a-pi/2)
    paper='纸' in q['样']
    strip(0,.016,0,w,.018,h,'f3dfba' if paper else 'c7dcde',PAPER)
    for s in (-1,1):
        strip(s*w/2,.034,0,.066,.07,h+.074,BEAM,VERTICAL)
        strip(0,.034,s*h/2,w+.082,.086,.06,OAK)
    nx=max(2,round(w/(.32 if paper else .81)))
    ny=max(1,round(h/(.44 if paper else 1.2)))
    for i in range(1,nx):
        strip(w*(i/nx-.5),.036,0,.04 if i*2==nx else .018,.037,h,OAK,VERTICAL)
    for i in range(1,ny):
        strip(0,.034,h*(i/ny-.5),w,.031,.018,OAK)


def near_bark(home,f,x,y):
    if home.district!='sylvan' or '在' in f:return False
    tree=home.h['树']
    a,b=tree['心']
    return (x-a)**2+(y-b)**2 < (tree['半径']+.3)**2


def woven(home,f,poly,h):
    tree=home.h['外观']['树']
    x,y=tree['心']
    r=tree['半径']
    cols=home.h['叶子颜色']['五种']
    if '在' not in f and poly.distance(sh.Point(x,y)) < r+.32:
        # A collision core at the trunk radius, inside the surveyed bark.
        home.box(x,y,h*.5,2*r,2*r,h,tree['树皮'],VERTICAL,kind=1,solid=True)
    if '楼梯口' in f:
        opening=f['楼梯口']
        home.guard(arc_path(opening,opening['外']+.04))
    edge=poly.exterior
    for i in range(max(1,int(edge.length/1.22))):
        p=edge.interpolate(.44+1.22*i)
        if near_bark(home,f,p.x,p.y):continue
        if any(sh.Point(q['中']).distance(p)<q['宽']*.5+.1 for q in f['窗']+f['门']):continue
        v=(p.x,p.y,0)
        for j in range(1,5):
            t=j*.25
            end=(p.x+.058*sin(i+3*t),p.y+.051*cos(i*.5-t*4),t*h)
            home.rod(v,end,.055-.017*t,tree['树皮'])
            v=end
    for room in f['房间']:
        for item in room['家具']:
            link=item.get('接上去')
            if not link:continue
            centers=link['中'] if isinstance(link['中'][0],list) else [link['中']]
            for center in centers:
                home.rod((*center,link['从']),(*center,link['到']),link['半径'],tree['树皮'])
    for i,q in enumerate(f['窗']):
        a=radians(q['朝'])
        x,y=q['中']
        s=q['宽']*.39
        x+=s*sin(a)-.046*cos(a)
        y-=s*cos(a)+.046*sin(a)
        z=q['底']+q['高']
        home.rod((x,y,z),(x,y,z-.28),.009,'81704d')
        for j in range(3):
            u=(-1)**j*.044
            home.box(x+u*sin(a),y-u*cos(a),z-.135-.075*j,.118,.035,.081,
                     cols[(i+j)%5],PLASTER,ang=a-pi*.5,kind=3)


def leaf_mat(home,q):
    x,y=q['心']
    a=radians(q.get('朝',0))
    w=q['宽']
    d=q.get('深',w)
    colors=home.h['叶子颜色']['五种']
    if q['形']=='圆':
        home.box(x,y,.007,w,d,.012,'c7ac74',RUG,kind=1)
        for i in (0,1):
            r=w*(.44-i*.043)
            for j in range(36):
                t=j*pi/18
                home.rod((x+r*cos(t),y+r*sin(t),.014),
                         (x+r*cos(t+pi/18),y+r*sin(t+pi/18),.014),.008,colors[i])
    else:
        def at(u,v):return x+u*cos(a)-v*sin(a), y+u*sin(a)+v*cos(a)
        home.rod((*at(0,-d*.5),.014),(*at(0,d*.5),.014),.014,colors[3])
        for i in range(9):
            v=(i/9-.45)*d
            b=w*.48*(.18+.82*sin((i+.5)*pi/9)**.68)
            for s in (-1,1):
                poly=sh.Polygon([at(0,v),at(s*b*.46,v-d*.032),at(s*b,v+d*.106),
                                 at(s*b*.42,v+d*.093),at(0,v+.065*d)])
                home.slab(poly,.012,.012,colors[1 if i%3 else 4],RUG,solid=False)
