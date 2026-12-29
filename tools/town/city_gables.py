"""Pitched roofs, galleries, high doors and coloured lantern bays."""
from math import atan2, ceil, hypot, pi
import shapely as sh
from city_homes import (BLUE, IRON, OAK, approach, band, face, foundation, jamb,
                        lantern, opening, pigment, shade, shop_sign, wall)

WHITE={'pl0':'f3f0e8','pl1':'ebe6da','pl2':'fbfaf6'}


def gable(f,h,r,rect,block,col,roof_col,holes):
    e=h['外观']
    crane=h['_place']=='白鹤城'
    forest=h['_place']=='森林小镇'
    x,X,y,Y=rect
    a,c,b,d=r.get('范围',(x,y,X,Y))
    cross=r.get('脊') in ('u','跟街平行') or r.get('脊') is None and h.get('敞顶',{}).get('脊向','u')=='u'
    z=r.get('檐口',r.get('檐高'))
    hgt=r['升高'] if '升高'in r else r['脊高']-z
    t=r.get('厚',e['屋顶'].get('厚',.16))
    center=((a+b)/2,(c+d)/2)
    g=f.sub(*center,a=pi/2 if cross else 0,key='Roofs')
    if crane:
        from city_eaves import Roof
        g=Roof(g,r.get('_cuts',[]))
    span=(d-c if cross else b-a)/2+r.get('出檐',.4 if crane else .35)
    length=(b-a if cross else d-c)/2+r.get('山墙出檐',.2 if crane else .25)
    def height(u,v):
        k=max(0,1-abs(u)/span)
        if not crane:return z+hgt*k
        up=.09*min(9,2*length)*abs(v/length)**2.2*(.35+.65*k)
        return z-.25+(hgt+.25)*(.72*k**1.7+.28*k)+up
    def uv(x,y):
        return (y-center[1],center[0]-x) if cross else (x-center[0],y-center[1])
    if r.get('形')=='四面坡':
        from _reg_tropic import hip
        hip(g,span,length,z,z+hgt,roof_col,False)
        return
    if '圆'in r.get('形',''):
        g.rod((0,0,z),(0,0,z+hgt),max(span,length),roof_col,.03,n=24)
        return
    if e.get('没盖好'):
        for i in range(7):
            p=length*(i/3-1)
            for sign in (-1,1):
                g.rod((sign*span,p,z),(0,p,z+hgt),.11,roof_col,n=4)
        return
    # Cut roof lights into both skins. Keep the window reveal along each edge.
    windows=[]
    if not block:
        for q in e.get('天窗',[]):
            l,bottom,u,top=q['范围']
            m,n=uv(l,bottom)
            j,k=uv(u,top)
            windows.append((min(m,j),min(n,k),max(m,j),max(n,k)))
    patch=r.get('补过一排新瓦')
    xs={-span,0,span}
    ys={-length,length}
    if crane:
        xs.update(span*i/5 for i in range(-4,5))
        ys.update(length*i/3 for i in range(-2,3))
        if length>.42:ys.update((.42-length,length-.42))
    if patch:ys.update((patch['从'],patch['从']+patch['宽']))
    for l,m,u,v in windows:
        xs.update((max(-span,l),min(span,u)))
        ys.update((max(-length,m),min(length,v)))
    xs,ys=sorted(xs),sorted(ys)
    for l,u in zip(xs,xs[1:]):
        for m,v in zip(ys,ys[1:]):
            pts=[(i,j,height(i,j)) for i,j in ((l,m),(u,m),(u,v),(l,v))]
            cap=[(i,j,k+t) for i,j,k in pts]
            color=roof_col
            if crane and (v<=-length+.421 or m>=length-.421):color='ffffff'
            if patch and l>=0 and m>=patch['从'] and v<=patch['从']+patch['宽']:color=patch['颜色']
            if any(p<=l and q<=m and a1>=u and b1>=v for p,q,a1,b1 in windows):
                g.sub(key='Pane5').q(*cap,'adc7ce')
                for i in range(4):g.rod(cap[i-1],cap[i],.048,IRON,n=4)
            else:
                g.q(*cap,color)
                g.q(*pts,BLUE if crane else shade(roof_col,.67))
            if r.get('_cuts'):g.fascia(pts,t,BLUE)
            for i,test in enumerate((l==-span,m==-length,u==span,v==length)):
                if test:
                    if crane and i in (1,3):
                        p,q=pts[i-1],pts[i]
                        g.q((*p[:2],p[2]-.12),(*q[:2],q[2]-.12),
                            (*q[:2],q[2]+.3),(*p[:2],p[2]+.3),'ffffff')
                    else:g.q(pts[i-1],pts[i],cap[i],cap[i-1],BLUE if crane else shade(color,.76))
    if crane:
        # Rod end caps are normal to the uphill tangent. Keep the bevel
        # within the same rake limit as the white gable flashing.
        g.cuts.extend(((0,1,length),(0,-1,length)))
    for m,v in zip(ys,ys[1:]):
        g.rod((0,m,height(0,m)+t),(0,v,height(0,v)+t),.12,BLUE if crane else OAK if forest else '5d7480',n=4)
    # Close the gable at the actual wall plane. Projected roof overhangs stay open.
    for side in ('WE' if cross else 'SN'):
        frame,lo,hi,sign=face(f,*rect,side)
        line=(x if side=='W' else X) if cross else (y if side=='S' else Y)
        axis=center[1] if cross else center[0]
        along=center[0]-line if cross else line-center[1]
        cut=holes[side][:]
        if not block and forest:
            for s in e.get('山墙窗',[]):
                cut.append(opening(frame,h,dict(s,式='木框十字窗'),0,sign*s['中']))
        if not block and crane and side=='S':
            for key in ('山墙格窗','小气窗'):
                if key in e:cut.append(opening(frame,h,dict(e[key],式='黑木细格窗'),0,e[key]['中']))
        points=sorted({lo,hi,*[sign*(axis+i) for i in xs if lo<sign*(axis+i)<hi]})
        profile=[(p,max(z+.001,height(sign*p-axis,along))) for p in points]
        outline=sh.Polygon([(lo,z),(hi,z),*reversed(profile)])
        for j,k,start,end in cut:
            if end>z:outline=outline.difference(sh.box(j,start,k,end))
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(outline)):
            frame.tri(*[(i,0,k) for i,k in list(tri.exterior.coords)[:3]],col)
        if r.get('山墙边'):
            for q,w in zip(profile,profile[1:]):
                frame.rod((q[0],0,q[1]+t),(w[0],0,w[1]+t),.17,'ddd6c8',n=4)


def beacon(f,h,s):
    import _reg_fog
    x,z=s['中'],s['底']
    g=f.sub(x,0,z,key='Timber')
    w,d,t=s['宽']/2,s['伸出'],s['高']
    pts=[(-w,0),(-.59*w,-d),(.59*w,-d),(w,0)]
    for i,((x,y),(u,v)) in enumerate(zip(pts,pts[1:])):
        q=g.sub(x,y,a=atan2(v-y,u-x))
        span=hypot(u-x,v-y)
        for j in range(2):
            for l in range(2):
                col='7fd08a' if s.get('补过') and i==l==0 else s['颜色']
                q.sub(key='BeaconGlass').panel(span*(j+.5)/2,0,l*t/2,span/2,t/2,col)
        for j in range(3):
            q.panel(span*j/2,-.02,0,.05,t,IRON)
            q.panel(span/2,-.025,t*j/2,span,.05,IRON)
        g.tri((x,y,t),(u,v,t),(0,0,t+.85*s['大小']),'79b3a4')
        g.tri((x,y,0),(u,v,0),(0,0,-.48*s['大小']),'6a4f48')
    _reg_fog.lights[h['编号']]=[*g.at(0,-d,t/2),s['颜色']]


def high_door(f,h):
    import _reg_crane
    e=h['外观']
    if s:=e.get('方灯'):
        lantern(f,s['中'],-s['离墙'],s['底']+.21,'ffe8b3',s['亮'],True)
    if s:=e.get('布帘'):
        door=next(i for i in e['门'] if i['面']=='S')
        w=door['宽']/s['片']
        for j in range(s['片']):
            f.sub(key='Linen').panel(door['中']+w*(j+.5-s['片']/2),-.17,s['到低'],w-.025,s['从高']-s['到低'],s['颜色'])
    if s:=e.get('腰檐'):
        a,b,z,d=s['左'],s['右'],s['从'],s['伸出']
        f.sub(key='Roofs').q((a,-d,z),(b,-d,z),(b,0,s['到墙']),(a,0,s['到墙']),e['屋顶']['颜色'][0])
        f.b((a+b)/2,-d,z-.05,b-a,.12,.1,BLUE)
    for p in e.get('盆栽',[]):
        g=f.sub(p['u'],p['v'])
        d=p['大小']
        g.b(0,0,.17,d,d,.34,'60718d')
        for j in range(3):g.rod((0,0,.32+j*.17),(0,0,.67+j*.17),d*(.74-j*.14),'476d54',.05,n=7)
    if '高门' not in e:return
    s=e['高门']
    w,d=s['宽'],s['高']
    g=f.sub(s['中'],0,s['底'],key='Timber')
    jamb(g,0,0,w,d,.1,BLUE)
    for k in (-1,1):
        g.b(k*w/4,.025,(d-.55)/2,w/2-.016,.08,d-.55,s['颜色'])
        g.sub(key='Pane5').panel(k*w/4,.035,d-.55,w/2-.01,.55,'bad6dd')
        g.panel(k*w/4,-.017,d-.55,.04,.55,s['颜色'])
    lamp=s['灯']
    lantern(f,lamp['中'],-lamp['离墙'],lamp['底']+.21,'ffe8b3',True,True)
    platform=s.get('落脚台')
    if not platform:
        for z in (.5,1.35):g.b(0,-.075,z,w+.28,.08,.13,BLUE)
        _reg_crane.flights[h['编号']]=(*g.at(0,0),0)
        return
    W,D,T=platform['宽'],platform['伸出'],platform['厚']
    g.b(0,-D/2,-T/2,W,D,T,BLUE)
    for sign in (-1,1):
        x=sign*(W/2-.25)
        g.rod((x,0,-1.1),(x,-D+.04,-T),.105,BLUE,n=4)
    g.rod((-W/2-.3,-D,.05),(W/2+.3,-D,.05),.07,BLUE,n=7)
    if vane:=s.get('风签'):
        x,z=vane['中'],vane['高']
        g.rod((x,-D,0),(x,-D,z),.024,BLUE,n=4)
        g.q((x,-D,z),(x+.17,-D,z+.1),(x+.38,-D,z+.085),(x+.12,-D,z-.05),'ffffff')
    _reg_crane.flights[h['编号']]=(*g.at(0,-D/2),D)


def gallery(f,h):
    e=h['外观']
    if s:=e.get('柴'):
        for j in range(4):
            for i in range(ceil(s['宽']/.18)):
                x=s['中']-s['宽']/2+.09+i*.18
                f.rod((x,0,.1+s['高']*j/4),(x,-.45,.1+s['高']*j/4),.093,'ae7b4a',n=5)
    if s:=e.get('门罩'):
        x=next(m['中']for m in e['门'] if m['面']=='S')
        w,d,z=s['宽']/2,s['伸出'],s['高']
        g=f.sub(x,0,z)
        g.q((-w,-d,0),(w,-d,0),(w,0,.34),(-w,0,.34),s['瓦'])
        for u in (-w,w):g.rod((u,0,-.48),(u,-d,0),.075,OAK,n=4)
    if '廊' not in e:return
    s=e['廊']
    a,c,b,d=s['范围']
    z=s['地板']
    col=s['柱色']
    def run(q,L,depth):
        q.b(L/2,depth/2,-.077,L,depth,.154,OAK)
        n=max(1,round(L/1.25))
        height=e['屋顶']['檐口']-z
        for j in range(n+1):
            x=.08+(L-.16)*j/n
            q.b(x,0,height/2,.16,.16,height,col)
            q.b(x,depth/2,-.19,.13,depth+.18,.14,col)
            for sign in (-1,1):
                if 0<x+.42*sign<L:q.rod((x,0,height-.4),(x+.42*sign,0,height),.075,col,n=4)
        n=max(1,round(L/.15))
        for j in range(n):q.panel(L*(j+.5)/n,0,0,L/n-.017,s['栏杆高'],pigment(s['栏杆']))
        q.b(L/2,0,s['栏杆高'],L,.16,.09,col)
    run(f.sub(a,c,z,key='Timber'),b-a,d-c)
    if s['绕到']!='不绕':
        q=f.sub(b,d,z,pi/2,'Timber') if s['绕到']=='右边' else f.sub(a,h['深'],z,-pi/2,'Timber')
        run(q,h['深']-d,.8)


def port_details(f,h):
    e=h['外观']
    for s in e.get('灯窗',[]):
        beacon(f if s['面']=='正面' else f.sub(0,h['深'],a=pi),h,s)
    if s:=e.get('吊梁'):
        g=f.sub(s['中'],0,s['底'])
        d,w=s['伸出'],s['粗']
        g.b(0,-d/2,w/2,w,d,w,'6a4f48')
        g.rod((0,-d,0),(0,-d,-.6),.025,IRON,n=4)
        g.rod((0,-d,-.6),(.1,-d,-.51),.033,IRON,n=5)
    if s:=e.get('布棚'):
        a,b,z,w,y=s['从'],s['到'],s['墙上高'],s['外边高'],-s['伸出']
        g=f.sub(key='Linen')
        g.q((a,y,w),(b,y,w),(b,0,z),(a,0,z),s['颜色'])
        g.panel((a+b)/2,y,w-.22,b-a,.22,s['颜色'])
        for x in (a,b):f.rod((x,0,w-.3),(x,y,w),.024,IRON,n=4)
    if s:=e.get('门口的木箱'):
        for j in range(s['几只']):
            f.sub(key='Timber').b(s['中']+.5*(j%2),-.39,.25+.51*(j//2),.48,.45,.5,'996749')


def build_gables(f,h,ground):
    e=h['外观']
    forest=h['_place']=='森林小镇'
    crane=h['_place']=='白鹤城'
    port=not (forest or crane)
    main=e['屋顶']
    roof_col=pigment(main['瓦']) if forest else main['颜色'][0] if crane else pigment(main['料'])
    base_color='8f8d80' if forest else 'cfccc6' if crane else 'bcb7b2'
    lip=.12 if forest else .05 if crane else .06
    for block,r in enumerate([main]+e.get('块屋顶',[])):
        a,c,b,d=r['范围'] if block else (-h['宽']/2,0,h['宽']/2,h['深'])
        rect=a,b,c,d
        foundation(f,rect,ground,base_color,lip)
        levels=e['层'][:r.get('层',len(e['层']))]
        eave=r.get('檐口',r.get('檐高'))
        roof_holes={k:[] for k in 'SNEW'}
        if not block:
            if s:=e.get('高门'):
                roof_holes['S'].append((s['中']-s['宽']/2,s['中']+s['宽']/2,s['底'],s['底']+s['高']))
            for s in e.get('灯窗',[]):
                key='S' if s['面']=='正面' else 'N'
                x=s['中'] if key=='S' else -s['中']
                roof_holes[key].append((x-s['宽']/2,x+s['宽']/2,s['底'],s['底']+s['高']))
        for i,level in enumerate(levels):
            z=level['底']
            top=levels[i+1]['底'] if i+1<len(levels) else eave
            if forest:color=e['墙'] if '墙'in e else e['楼上颜色' if i else '墙颜色']
            elif crane:color=WHITE[level['料']]
            else:color=pigment(e['墙料']) if i or '整个一楼' not in e['墙脚'] else base_color
            for side in 'SNEW':
                g,l,u,sign=face(f,*rect,side)
                if forest:g.key='Timber'
                if port:g.key='Timber' if '旧船木'in e['墙料'] else 'BeaconBrick' if i else 'Stone'
                holes=[]
                for s in e['窗']+e['门']:
                    if s['面']!=side or s['层']!=i+1 or s.get('块',0)!=block:continue
                    if s.get('式')=='灯窗':continue
                    x=sign*s['中']
                    hole=opening(g,h,s,z,x)
                    holes.append(hole)
                    if hole[3]>eave:roof_holes[side].append(hole)
                    if '种'in s and side=='S' and i==0 and not block:approach(g,h,x,ground)
                for s in h['里面'][i].get('内门',[]) if i<len(h['里面']) else []:
                    if s['向']!=('u' if side in 'SN' else 'v'):continue
                    if abs(s['在']-rect['WESN'.index(side)])>.45:continue
                    x=sign*s['中']
                    holes.append((x-s['宽']/2,x+s['宽']/2,z,z+s['高']))
                holes.extend(roof_holes[side])
                if e.get('没盖好'):
                    if side=='N':continue
                    if side=='E':u=min(u,d*2/3)
                    if side=='W':l=max(l,-d*2/3)
                    if side=='S':top=(top+z)/2
                wall(g,l,u,z,top,.4,color,holes)
                if not i:
                    ht=.45 if not port else .9 if '旧船木'in e['墙料'] else 3.05
                    band(g.sub(key='Stone'),l,u,0,min(top,ht),lip,base_color,holes)
                if crane:
                    joined=side=='W' and h['左边贴着同一栋'] or side=='E' and h['右边贴着同一栋']
                    if joined:continue
                    n=max(1,round((u-l)/4)) if side in 'WE' else 1
                    for j in range(n+1):
                        x=l+.1+(u-l-.2)*j/n
                        if not any(q<x<v for q,v,_,_ in holes):g.b(x,-.03,(z+top)/2,.14 if side in 'WE' else .2,.1,top-z,BLUE)
                    band(g,l,u,top-.14,.14,.045,BLUE,holes)
                elif forest and not i and '墙角'in e:
                    for j in range(round(top/.25)):
                        band(g,l,u,j*.25,.018,.014,shade(color,.65),holes)
                        if j%2==(side in 'WE'):
                            for x in (l,u):g.b(x,-.08,j*.25+.125,.21,.32,.225,color)
        gable(f,h,r,rect,block,color,roof_col,roof_holes)
    if forest:gallery(f,h)
    elif crane:high_door(f,h)
    else:port_details(f,h)
    if s:=e.get('门灯'):lantern(f,s['中'],-s.get('伸出',.26),s['高'],s.get('颜色','f4ac46'),s.get('亮',True))
    if s:=e.get('招牌'):shop_sign(f,s,port)
    for s in e.get('烟囱',[]):
        g=f.sub(s['u'],s['v'],s['顶'],key='Stone')
        if crane:
            g.rod((0,0,-1.82),(0,0,0),.07,IRON,n=6)
            g.rod((0,0,-.04),(0,0,.08),.15,IRON,.04,n=6)
        else:
            w,d=s['宽'],s['深']
            g.b(0,0,-1.23,w,d,1.95,pigment(s['料']))
            g.b(0,0,-.08,w+.16,d+.16,.15,'bcb7a7')
            if forest:
                for i in (-1,1):
                    for j in (-1,1):g.b(i*w*.4,j*d*.4,-.22,.13,.13,.22,base_color)
            else:
                for i in range(s['陶管']):
                    x=(i-(s['陶管']-1)/2)*.28
                    g.rod((x,0,0),(x,0,.45),.115,'a3644b',n=6)
