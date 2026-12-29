"""Xingchuan #740, in local right / inward / above coordinates.
Keep the outline cut by the planner. An opening's parent edge may predate
a 5 cm step or a recess. Project the centre to the matching finished edge.
"""
from collections import defaultdict,Counter
from math import hypot,atan2,pi,ceil,sin,cos
from mesh import shade
from facades5 import wall

audit=Counter()


def frame(f,edge):
    a,b,c,d=edge
    return f.sub(a,b,0,atan2(d-b,c-a)),hypot(c-a,d-b)


def edges(loops,scheduled=()):
    for loop in loops:
        # Door/window schedules bridge centimetre-scale jogs in long runs.
        # Collapse only the seam on a straight frontage, never a recess.
        skip=set()
        for j,q in enumerate(loop):
            r=loop[(j+1)%len(loop)]
            if hypot(q[0]-r[0],q[1]-r[1])>.061:continue
            p,s=loop[j-1],loop[(j+2)%len(loop)]
            if (*p,*s) not in scheduled and (*s,*p) not in scheduled:continue
            if (q[0]-p[0])*(s[0]-r[0])+(q[1]-p[1])*(s[1]-r[1])>.5:
                skip.update((j,(j+1)%len(loop)))
        if skip:loop=[p for j,p in enumerate(loop) if j not in skip]
        def corner(p,q,r):
            return abs((q[0]-p[0])*(r[1]-q[1])-(q[1]-p[1])*(r[0]-q[0]))>.0001
        cleaned=[p for j,p in enumerate(loop) if corner(loop[j-1],p,loop[(j+1)%len(loop)])]
        if len(cleaned)>=3:loop=cleaned
        pairs=list(zip(loop,loop[1:]+loop[:1]))
        if sum(a*d-b*c for (a,b),(c,d) in pairs)<0:
            pairs=[(b,a) for a,b in reversed(pairs)]
        for (x,y),(u,v) in pairs:
            if hypot(x-u,y-v)>.001:
                yield x,y,u,v


def along(edge,s,i=0):
    x,y,u,v=edge
    n=hypot(u-x,v-y)
    return x+((u-x)*s-(v-y)*i)/n,y+((v-y)*s+(u-x)*i)/n


def project(edge,p):
    x,y,u,v=edge
    n=hypot(u-x,v-y)
    dx,dy=p[0]-x,p[1]-y
    return ((u-x)*dx+(v-y)*dy)/n,((u-x)*dy-(v-y)*dx)/n


def match(candidates,edge,s,i=0):
    if not i and tuple(edge) in candidates:return tuple(edge),s
    p=along(edge,s,i)
    def error(e):
        k,d=project(e,p)
        a,b,c,f=e
        x,y,u,v=edge
        cos_a=((u-x)*(c-a)+(v-y)*(f-b))/(hypot(u-x,v-y)*hypot(c-a,f-b))
        return hypot(d,max(-k,k-hypot(c-a,f-b),0))+1-cos_a
    e=min(candidates,key=error)
    if error(e)>.115:audit['unmatched']+=1
    return e,project(e,p)[0]


def openings(h,levels):
    e=h['外观']
    table=defaultdict(list)
    for kind in ('窗','橱窗','门','空调外机'):
        for obj in e[kind]:
            j=obj.get('层',1)
            edge,k=match(levels[j],obj['墙'],obj.get('沿墙',obj['中']))
            table[j,edge].append((k,kind,obj))
    # The balcony schedule also exists where a slider is absent from the
    # window schedule. The interior opening is authoritative in those cases.
    doors={}
    sides={}
    for b in e['阳台']:
        j=b['层']
        depth=b['深'] if b['式']=='凹进屋里' else 0
        s=b['趟门打开的位置']
        edge,p=match(levels[j],b['墙'],s,depth)
        if depth:
            for q in levels[j]:
                pts=[project(b['墙'],pt) for pt in [q[:2],q[2:]]]
                if all(b['沿'][0]-.03<=x<=b['沿'][1]+.03 and -.03<=y<=depth+.03 for x,y in pts):
                    sides[j,q]=b['里墙']['颜色']
        opts=[(abs(x-p),x,obj) for x,k,obj in table[j,edge] if obj.get('种')=='落地趟门' and id(obj) not in doors]
        if opts and min(o[0] for o in opts)<2:
            _,x,obj=min(opts,key=lambda o:o[0])
            doors[id(obj)]=p
        else:
            obj=dict(种='落地趟门',宽=1.02,底=.05,高=2.25,往里=.14)
            doors[id(obj)]=p
            table[j,edge].append((p,'窗',obj))
            audit['from_inside']+=1
        audit['sliders']+=1
    # Some projecting balconies retained a waist-high window with its
    # original sill. In those records the interior slider supersedes the
    # centre of that window. Keep the remaining glass on either side.
    for key,items in table.items():
        gaps=[]
        for x,k,obj in items:
            p=doors.get(id(obj))
            if p is not None:
                gaps.append((min(x-obj['宽']/2,p-.51),max(x+obj['宽']/2,p+.51)))
        if not gaps:continue
        result=[]
        for x,k,obj in items:
            if k!='窗' or id(obj) in doors:
                result.append((x,k,obj))
                continue
            radius=obj['宽']/2
            parts=[(x-radius,x+radius)]
            for a,b in gaps:
                if x+radius<a-.13 or x-radius>b+.13:continue
                parts=[(l,r) for i,j in parts for l,r in ((i,min(a-.14,j)),(max(b+.14,i),j)) if r-l>=.24]
            for l,r in parts:result.append(((l+r)/2,k,dict(obj,宽=r-l)))
        table[key]=result
    return table,doors,sides


def glazing(g,x,z,obj,trim,opened):
    w,h=obj['宽'],obj['高']
    frame=obj.get('框')
    d=obj.get('往里',.11)
    a,b=x-w/2,x+w/2
    if opened is not None:
        a=min(a,opened-.51)
        b=max(b,opened+.51)
        w=b-a
        x=(a+b)/2
    top=z+h
    if frame:
        color=frame['颜色']
        thick=frame['厚']
        reach=frame['伸出']
        if obj.get('凸窗'):
            for p in (a,b):
                g.b(p,-reach/2,z+h/2,thick,reach+.04,h,color)
            d=.04-reach
        for s in (-1,1):
            if s==1 and frame['式'].endswith('窗台'):continue
            g.b(x,-reach/2,(z if s<0 else top)+s*thick/2,w+2*thick,reach+.03,thick,color)
        if frame['式'].startswith('四边'):
            for p in (a,b):g.b(p,-reach/2,z+h/2,thick,reach+.04,h,color)
    # Open frames, never stack a full opaque backing behind the glass.
    for p in (a+.03,b-.03):g.panel(p,d,z,.06,h,trim)
    for u in (z,top-.06):g.panel(x,d,u,w-.12,.06,trim)
    if opened is not None:
        for l,r in ((a+.06,opened-.45),(opened+.45,b-.06)):
            if r-l<.003:continue
            g.sub(key='Pane5').panel((l+r)/2,d+.018,z+.06,r-l,h-.12,'a1c9db')
            g.panel(l+.024 if l>opened else r-.024,d-.01,z+.06,.048,h-.12,trim)
    else:
        lit=obj.get('夜里')
        if '竖梃间距' in obj or (obj.get('层')==1 and not lit):
            g.sub(key='Pane5').panel(x,d+.021,z+.06,w-.12,h-.12,'a1c9db')
        else:
            tone=(0,0,0)
            if lit:
                palette=['#ffc98a','#ffd6a0','#ffe6c0','#f3ead0']
                tone=(round(lit['开']*2),round(lit['关']*2),palette.index(lit['颜色'])+1)
            g.sub(key='StarPane').panel(x,d+.021,z+.06,w-.12,h-.12,tone)
        if w>1.:
            n=ceil(w/obj.get('竖梃间距',1.5 if w>2.6 else .75))
            for i in range(1,n):g.panel(a+w*i/n,d-.01,z+.06,.06,h-.12,trim)
    return a,b,z,top


def entrance(g,x,z,obj):
    w,h=obj['宽'],obj['高']
    tint=obj['颜色']
    for s in (-1,1):
        g.b(x+s*w/2,.11,z+h/2,.074,.31,h,tint)
    g.b(x,.11,z+h,w+.1,.31,.093,tint)
    glass=obj['种'] in ('店门','大堂的门')
    # Runtime splits the moving part at its hinges, so leave the jambs
    # straddling the surveyed edges and bake the moving leaves closed.
    n=1 if obj['开法']=='往里开' else 2
    for i in range(n):
        width=(w-.1)/n-.006
        leaf=g.sub(x+(i-.5*(n-1))*(width+.006),.14,z+.032,key='StarDoor')
        lo=.14 if glass or n==2 else 1.04
        ht=h-.087
        leaf.b(0,0,lo/2,width,.053,lo,tint)
        leaf.b(0,0,ht-.048,width,.053,.096,tint)
        for s in (-1,1):
            leaf.b(s*(width/2-.045),0,(ht+lo-.096)/2,.09,.053,ht-lo-.096,tint)
        leaf.sub(key='StarDoorGlass').panel(0,0,lo,width-.18,ht-lo-.096,'87b1c4')
        leaf.b((1-2*i)*(width/2-.061),-.066,1.02,.039,.095,.29,'d8bc82')
    rise=obj['比路面高']
    n=round(rise/.17) if rise>1.4 else obj['门前台阶']
    if n:
        stair=g.sub(x,0,z)
        span=w+.4
        if obj.get('台阶走向'):
            sign=1 if '右' in obj['台阶走向'] else -1
            stair.b(0,-.55,-rise/2,1.4,1.1,rise,'bdb3a7')
            stair=stair.sub(sign*.7,-.55,0,sign*pi/2)
            span=1.1
            stair.rod((sign*-.51,0,.9),(sign*-.51,-n*.3,.9-rise),.025,tint)
            for j in range(0,n,3):stair.b(sign*-.51,-.15-j*.3,.43-j*rise/n,.043,.043,.88,tint)
        for j in range(n):
            t=rise*(1-j/n)
            stair.b(0,-.15-j*.3,t/2-rise,span,.3,t,'c7bdb0')
    elif abs(rise)>.01:
        a,b=x-w/2-.2,x+w/2+.2
        g.q((a,-1,z-rise),(b,-1,z-rise),(b,0,z),(a,0,z),'d3c8b7')


def shell(f,h,grade,lid):
    e=h['外观']
    tiers=h['轮廓']
    spans={tuple(b['墙']) for b in e['阳台']}
    levels={i:list(edges(t['轮廓'],spans)) for t in tiers for i in range(t['从层'],t['到层']+1)}
    table,doors,sides=openings(h,levels)
    paints={j:g['颜色'] for g in e['构件'] if g['种'] in ('底层墙面','顶层墙面')
            for j in range(g['层'][0],g['层'][1]+1)}
    for tier in tiers:
        i=tier['到层']
        level=h['每层'][i-1]
        top=level['地板']+level['层高']
        lid(f,tier['轮廓'],top-.035,'b6bec4')
        for edge in levels[i]:
            g,w=frame(f,edge)
            if tier['从层']==1:
                under=min(grade(*g.at(k,0)[:2])-g.h for k in (0,w))-.12
                g.panel(w/2,0,min(under,-.1),w,max(-under,.1),'948679')
            for j in range(tier['从层'],i+1):
                level=h['每层'][j-1]
                z=level['地板']
                end=z+level['层高']
                holes=[]
                for x,kind,item in table[j,edge]:
                    lo=z+item.get('底',0)
                    if kind=='空调外机':
                        ac(g.sub(key='StarDetail'),x,0,lo)
                    elif kind=='门':
                        entrance(frame(f,item['墙'])[0],item['沿墙'],z,item)
                        holes.append((x-item['宽']/2,x+item['宽']/2,z,z+item['高']))
                    else:holes.append(glazing(g,x,lo,item,e['窗框']['颜色'],doors.get(id(item))))
                # A surveyed entrance may straddle two chords of a curved frontage.
                if j==1:
                    for entry in e['门']:
                        if tuple(entry['墙']) in levels[1]:continue
                        p=along(entry['墙'],entry['沿墙'])
                        k,r=project(edge,p)
                        half=entry['宽']/2
                        if abs(r)<.39 and -.01-half<k<w+half and not any(l<k<u for l,u,_,_ in holes):
                            holes.append((k-half,k+half,z,z+entry['高']))
                color=sides.get((j,edge),paints.get(j,e['墙']['颜色']))
                wall(g,0,w,z,end,.25,color,holes)
            if i==h['层数'] and e['屋顶'].get('女儿墙'):
                k=e['屋顶']['女儿墙']
                g.b(w/2,k['厚']/2,top+k['高']/2,w,k['厚'],k['高'],e['墙']['颜色'])
    return top


def ac(g,x,y,z):
    g.b(x,y-.17,z+.29,.8,.34,.58,'dadfd9')
    for s in (-1,1):g.b(x+s*.31,y-.19,z-.033,.046,.4,.066,'69747b')
    for i in range(7):
        g.panel(x-.073,y-.35,z+.104+i*.053,.51,.033,'718594')
    g.panel(x+.28,y-.35,z+.37,.094,.108,'849aab')

def greens(g,a,b,y,z,h,climb=False):
    # A rounded canopy with overlapping lobes. Each lobe is shared by a
    # close pair of stalks emerging through the soil, never a vertical card.
    from random import Random
    rng=Random(round(311*g.x+907*g.y+509*z+a))
    g.b((a+b)/2,y,z+.16,b-a,.31,.32,'bc987b')
    g.b((a+b)/2,y,z+.315,b-a+.025,.345,.05,'e5c59c')
    g.b((a+b)/2,y,z+.34,b-a-.043,.28,.023,'65564a')
    count=max(2,ceil((b-a)*3.35))
    tone=('61934f','50875a','74a45d','83ab51','6a9454','739e55')
    for i in range(count):
        x=a+(i+.5)*(b-a)/count
        p=y+rng.uniform(-.053,.053)
        canopy=z+.26+(h-.31)*(.48+.23*sin(x*2.1+a)**2+rng.random()*.24)
        c=rng.choice(tone)
        r=rng.uniform(.185,.26)
        for j in range(1 if not climb else 3):
            q=z+.37+(canopy-z-.37)*(j+1)/(3 if climb else 1)
            block=shade(c,.85+j*.06 if climb else 1.)
            tip=(x,p,q+.087)
            ring=[(x+r*cos(m*2*pi/5),p+.185*sin(m*2*pi/5),
                   q-rng.uniform(.034,.122)) for m in range(5)]
            # A second, low belt keeps long beds from looking like a
            # row of upside down cones. Leaves overlap at the root line.
            bottom=z+.332 if j==0 else q-(canopy-z-.37)*.53
            belt=[(x+(vx-x)*.93,p+(vy-p)*.82,bottom+(vz-bottom)*.23)
                  for vx,vy,vz in ring]
            for k,v in enumerate(ring):
                w=ring[k-1]
                g.tri(v,w,belt[k],shade(block,.86))
                g.tri(w,belt[k-1],belt[k],shade(block,.86))
                g.tri(w,v,tip,shade(block,1.07))
                g.tri(belt[k],belt[k-1],(x,p,bottom),shade(block,.69))
        for k in range(4):
            ang=(k+rng.random()*.65)*pi/2
            length=rng.uniform(.17,.32)
            dx,dy=cos(ang),sin(ang)
            end=(x+length*dx,p+length*dy,canopy+rng.uniform(.07,.21))
            mid=(x+length*.58*dx,p+length*.58*dy,canopy+.075)
            root=(x,p,canopy-.085)
            for side in (-1,1):
                elbow=(mid[0]-side*.071*dy,mid[1]+side*.071*dx,mid[2])
                g.tri(root,elbow,end,shade(rng.choice(tone),1.16))
        if rng.randrange(6)==0:
            bud=(x,p-.121,canopy+.121)
            c=rng.choice(('f68e8d','ffacbe','ff5f56'))
            for k in range(5):
                dx,dy=.069*cos(k*2*pi/5),.069*sin(k*2*pi/5)
                g.tri(bud,(x+dx-dy*.58,p-.175,bud[2]+dy+dx*.58),
                      (x+dx+dy*.58,p-.175,bud[2]+dy-dx*.58),c)
            g.panel(x,p-.157,bud[2]-.018,.036,.036,'ffd678')


def accents(f,h):
    e=h['外观']
    levels=h['每层']
    for k in e['构件']:
        name=k['种']
        if name in ('底层墙面','顶层墙面'):continue
        g,w=frame(f,k['墙'])
        a,b=k['沿']
        first,last=k['层']
        low,high=k['高']
        depth,reach=k['伸']
        color=k['颜色']
        z=levels[first-1]['地板']
        top=levels[last-1]['地板']+high
        if name in ('露台上的花草','爬墙的绿藤'):
            climb=name=='爬墙的绿藤'
            runs=[(a,b)]
            for bal in e['阳台']:
                if bal['层']!=first:continue
                pts=[project(k['墙'],pt) for pt in bal['范围']]
                if min(y for _,y in pts)>1.08 or max(y for _,y in pts)<-.14:continue
                x0=min(x for x,_ in pts)-.48
                x1=max(x for x,_ in pts)+.48
                runs=[(l,r) for i,j in runs for l,r in ((i,min(j,x0)),(max(i,x1),j)) if r-l>.25]
            for l,r in runs:
                greens(g.sub(key='StarDetail'),l,r,-.19 if climb else .51,z,high,climb)
            continue
        if name in ('竖木条','百叶','楼顶格栅','板缝','检修走道'):g=g.sub(key='StarDetail')
        y=-(depth+reach)/2+.004
        thick=reach-depth+.008
        if '在' in k:
            for x in k['在']:
                g.b(x,y,(z+low+top)/2,k['宽'],thick,top-z-low,color)
            continue
        if name in ('立柱','窗间竖板','竖鳍','竖梃','竖条墙板'):
            g.b((a+b)/2,y,(z+low+top)/2,b-a,thick,top-z-low,color)
            continue
        segments=[(a,b)]
        if k.get('让门'):
            for door in e['门']:
                if door['墙']!=k['墙']:continue
                x=door['沿墙']
                r=door['宽']/2+.1
                segments=[(l,u) for i,j in segments for l,u in ((i,min(j,x-r)),(max(i,x+r),j)) if u>l]
        for j in range(first,last+1):
            mid=levels[j-1]['地板']+(low+high)/2
            for l,u in segments:g.b((l+u)/2,y-.005,mid,u-l,thick,high-low,color)


def railing(g,a,b,z,rail):
    h=rail['高']
    k=rail['式']
    c=rail['颜色']
    x=(a+b)/2
    g.b(x,0,z+h-.027,b-a,.071,.054,rail['扶手'])
    if k=='玻璃':
        g.sub(key='Pane5').panel(x,0,z+.068,b-a,h-.122,'add6e1')
        g.b(x,0,z+.034,b-a,.065,.068,c)
    elif k in ('半墙','铝板'):
        wall=k=='半墙'
        g.b(x,0,z+h/2-.082,b-a,.13 if wall else .043,h+(.056 if wall else -.076),c)
        if not wall:
            for p in (a+.1,x,b-.1):g.b(p,0,z+h-.09,.031,.031,.1,'3b4650')
    else:
        g.b(x,0,z+.085,b-a,.04,.036,c)
        wood=k=='木条'
        n=max(1,round((b-a)/(.12 if wood else .115)))
        d=g.sub(key='StarDetail')
        r=.025 if wood else .009
        for j in range(n):
            s=a+(j+.5)*(b-a)/n
            d.panel(s,0,z+.102,r*2,h-.155,c)
            d.q((s,-r,z+.102),(s,r,z+.102),(s,r,z+h-.054),(s,-r,z+h-.054),c)


def terrace(f,h,b):
    level=h['每层'][b['层']-1]
    z=level['地板']-b['地板比屋里低']
    g,_=frame(f,b['墙'])
    a,u=b['沿']
    x=(a+u)/2
    depth=b['深']
    inside=b['式']=='凹进屋里'
    out=0 if inside else -depth
    y=out+depth/2
    g.b(x,y,z-.085,u-a,depth,.17,'e7e1d5')
    under=b['天花']['颜色']
    g.b(x,y+.008,z-.185,u-a,depth-.016,.03,under)
    ceil_z=z+level['层高']-.2
    if b['层']==h['层数']:
        g.b(x,y,ceil_z+.093,u-a,depth,.186,under)
    elif inside:
        # A setback can expose this ceiling to open sky. Close its front
        # edge and extend the soffit back to meet the glazing recess.
        g.b(x,y,ceil_z-.019,u-a,depth,.038,under)
        g.b(x,y,ceil_z+.017,u-a,depth,.034,'d9d5cc')
        g.b(x,.045,ceil_z+.122,u-a,.114,.24,h['外观']['墙']['颜色'])
    if b.get('开口的上角'):
        r=b['开口的上角']['半径']
        for s,p in ((1,a),(-1,u)):
            def arc(i):
                ang=i*pi/12
                return p+s*r*(1-cos(ang)),ceil_z-r*(1-sin(ang))
            for j in range(6):
                x0,z0=arc(j)
                x1,z1=arc(j+1)
                for v in (0,.125):g.tri((p,v,ceil_z),(x0,v,z0),(x1,v,z1),h['外观']['墙']['颜色'])
                g.q((x0,0,z0),(x1,0,z1),(x1,.125,z1),(x0,.125,z0),under)
    rail=b['栏杆']
    railing(g.sub(0,out+.046),a,u,z,rail)
    for p in (a+.042,u-.042):
        if '几家' in b['式']:
            g.b(p,y,z+.9,.04,depth-.17,1.8,'ccd7d8')
            g.b(p,out+.1,z+1.39,.054,.058,2.78,'79858b')
        elif not inside:railing(g.sub(p,out,0,pi/2),.078,depth,z,rail)
    if b.get('外面加玻璃'):
        t=z+rail['高']
        g.sub(key='Pane5').panel(x,out+.065,t,u-a,ceil_z-t,'b1d5e0')
        for i in range(5):g.b(a+(u-a)*i/4,out+.053,(t+ceil_z)/2,.036,.051,ceil_z-t,'768490')
    d=g.sub(0,out,z,key='StarDetail')
    for obj in b['东西']:
        l,r=obj['沿']
        i,j=obj['从外边']
        c=obj.get('颜色','#c5c9c2')
        mid=(l+r)/2
        v=(i+j)/2
        name=obj['东西']
        if name=='空调外机':ac(d,mid,j,.06)
        elif name=='长花盆':greens(d,l,r,v,0,obj['高'])
        elif name=='小桌和椅子':
            d.b(mid,v,.72,.43,.47,.055,c)
            d.b(mid,v,.35,.063,.063,.7,c)
            d.b(mid,v,.022,.34,.32,.044,c)
            for s in (-1,1):
                p=mid+s*.38
                d.b(p,v,.43,.31,.37,.041,c)
                d.b(p+s*.14,v,.63,.031,.37,.39,c)
                for t in (-1,1):d.b(p,v+t*.14,.21,.25,.029,.42,c)
        else:
            for t in (.32,1.31):
                for m in range(12):
                    def spoke(i):
                        q=i*pi/6
                        return mid+.28*cos(q),v,t+.28*sin(q)
                    d.rod(spoke(m),spoke(m+1),.018,'414f56',n=3)
                d.rod((mid,v,t),(mid+.17,v,.76),.025,c,n=5)
            d.rod((mid,v,.32),(mid,v,1.31),.025,c,n=5)
    if b.get('晾衣'):
        q=b['晾衣']
        l,r=q['沿']
        d.b((l+r)/2,.45,q['杆高'],r-l,.029,.03,'83969e')
        for p in (l,r):d.b(p,.45,(q['杆高']+2.8)/2,.019,.024,2.8-q['杆高'],'83969e')
        n=len(q['衣服'])
        for i,t in enumerate(q['衣服']):
            c=t['颜色']
            name=t['东西']
            w,hgt={'衬衫':(.5,.7),'毛巾':(.35,.6),'床单':(1.,1.1),'裤子':(.35,.95),'小衣服':(.3,.35)}[name]
            u0=l+(i+.5)*(r-l)/n
            span=min(w,(r-l)/n-.036)
            item=d.sub(u0,.45,q['杆高'],key='StarDetailWash')
            if name=='裤子':
                for s in (-1,1):item.panel(span*.26*s,0,-hgt,span*.46,hgt,c)
            else:
                item.panel(0,0,-hgt,span,hgt,c)
                if name in ('衬衫','小衣服'):
                    for s in (-1,1):item.panel(s*.58*span,0,-.33*hgt,span*.16,.3*hgt,c)
    if b.get('竹帘'):
        q=b['竹帘']
        l,r=q['沿']
        for j in range(18):d.panel((l+r)/2,.129,q['从']+j*(q['到']-q['从'])/18,r-l,(q['到']-q['从'])/18-.007,q['颜色'])

def roofline(f,roof,z,wall_c):
    parts=roof.get('每块',[])
    for tile in parts:
        a,b,c,d=tile['范围']
        e=tile['挑檐']
        x,y=(a+c)/2,(b+d)/2
        w,v=(c-a)/2+e,(d-b)/2+e
        h=tile['屋脊比墙顶高']
        tint=tile['颜色']
        dark=shade(tint,.78)
        if '一面' in tile['形']:
            g=f.sub(x,y,z,key='Roofs')
            g.q((-w,-v,h),(w,-v,h),(w,v,0),(-w,v,0),tint)
            g.panel(0,-v+e,0,2*(w-e),h*(1-e/2/v),wall_c)
            for s in (-1,1):
                r=s*(w-e)
                g.tri((r,-v+e,0),(r,v,0),(r,-v+e,h*(1-e/2/v)),wall_c)
            g.b(0,-v,h,w*2,.1,.12,dark)
            g.rod((-w,v,0),(w,v,0),.067,dark,n=8)
            continue
        if tile.get('屋脊方向')=='前后':
            w,v=v,w
            g=f.sub(x,y,z,pi/2,'Roofs')
        else:g=f.sub(x,y,z,key='Roofs')
        hip='四面' in tile['形']
        r=max(.01,w-v) if hip else w
        for s in (-1,1):
            g.q((-s*w,-s*v,0),(s*w,-s*v,0),(s*r,0,h),(-s*r,0,h),tint)
            g.tri((s*w,-s*v,0),(s*w,s*v,0),(s*r,0,h),tint if hip else wall_c)
            g.b(0,s*v,0,2*w,.1,.12,dark)
            g.rod((-w,s*(v+.055),-.048),(w,s*(v+.055),-.048),.064,dark,n=8)
        g.b(0,0,h,2*r,.15,.12,shade(tint,1.05))
    for obj in roof['东西']:
        if '范围' not in obj:continue
        a,b,c,d=obj['范围']
        x,y=(a+c)/2,(b+d)/2
        w,v=c-a,d-b
        ht=obj['高']
        g=f.sub(x,y,z)
        kind=obj['东西']
        if kind=='烟囱':
            for tile in parts:
                u,l,r,t=tile['范围']
                if u<=x<=r and l<=y<=t:
                    e=tile['挑檐']
                    X,Y=(r-u)/2+e,(t-l)/2+e
                    dx,dy=abs(x-(r+u)/2),abs(y-(l+t)/2)
                    p=(t+e-y)/(2*Y)
                    if '一面' not in tile['形']:
                        if tile.get('屋脊方向')=='前后':X,Y,dx,dy=Y,X,dy,dx
                        p=(min(X-dx,Y-dy) if '四面' in tile['形'] else Y-dy)/Y
                    ht+=tile['屋脊比墙顶高']*p
                    break
            g.b(0,0,ht/2,w,v,ht,'bda18d')
            g.b(0,0,ht,w+.12,v+.12,.14,'8c796a')
            g.b(0,0,ht+.075,w-.1,v-.1,.02,'464550')
        elif kind=='水箱':
            g.rod((0,0,0),(0,0,ht),w/2,'a0b9c3',n=20)
            for dz in (.16,ht-.15):g.rod((0,0,dz),(0,0,dz+.06),w/2+.04,'627882',n=20)
        elif kind=='空调外机':ac(g,0,.17,.048)
        elif kind=='花盆排':greens(g.sub(key='StarDetail'),-w/2,w/2,0,0,ht)
        elif kind=='晒衣架':
            for s in (-1,1):
                g.b(s*w/2,0,ht/2,.044,.044,ht,'7d8f9d')
                g.b(s*w/2,0,ht,.042,v,.044,'7d8f9d')
                g.b(0,s*v/2,ht,w,.041,.04,'899999')
        elif kind=='太阳能板':
            for s in (-1,1):
                for t in (-1,1):
                    h=.5 if t==-1 else ht
                    g.b(s*.4*w,t*v/2,h/2,.047,.052,h,'778695')
            g.q((-w/2,-v/2,.5),(w/2,-v/2,.5),(w/2,v/2,ht),(-w/2,v/2,ht),'405470')
        else:
            g.b(0,0,ht/2,w,v,ht,'acb1ac')
            g.b(0,0,ht,w+.1,v+.1,.08,'808889')
