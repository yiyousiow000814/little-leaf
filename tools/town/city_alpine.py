"""Snow village. Local wall runs follow the exterior polygon, including side wings."""
from math import atan2, ceil, pi
import shapely as sh
import numpy as np
import reg_homes
from mesh import shade
from city_homes import approach, band, lantern, opening, pigment, shop_sign

SNOW='eef4fb'
STONE='8f8c88'
OAK='553d30'


def clear_gallery(d,topo,bed):
    """Keep the terrain skin below the new level floors and timber walks."""
    from city_homes import load
    x0,y0=topo.bounds[:2]
    for h in load(d).values():
        p=h['位置']
        x,y=p['门面正中']
        u,v=p['往右']
        floor=p['一楼地板海拔']
        pieces=[sh.Polygon(h['外边'])]
        for porch in h['外观'].get('雪檐',[]):
            pieces.append(sh.box(porch['从'],-porch['深'],porch['到'],0))
        polygon=sh.union_all(pieces)
        radius=ceil(max(abs(k) for k in polygon.bounds)*1.42)+3
        i,j=int(x-x0),int(y-y0)
        sl=np.s_[max(0,j-radius):j+radius+1,max(0,i-radius):i+radius+1]
        Y,X=np.mgrid[sl]
        dx,dy=X+x0-x,Y+y0-y
        dist=sh.distance(polygon,sh.points(u*dx+v*dy,v*dx-u*dy))
        bed[sl]-=np.maximum(bed[sl]-floor+.075,0)*topo._fade(dist,.9,1.65)


def planes(r,clinic):
    """Each half-roof is a rectangle with a linear local height ax+by+c."""
    for piece in r['块']:
        x0,y0,x1,y1=piece['边']
        along=piece['脊']=='左右'
        if clinic:y0=.7
        center=(y0+y1 if along else x0+x1)/2
        span=(y1-y0 if along else x1-x0)/2
        peak=piece['檐口']+piece['升高']
        for sign in (-1,1):
            lip=(r.get('后面出檐',.4) if sign>0 else 0) if clinic else r['出檐']
            slope=-sign*piece['升高']/span
            edge=center+sign*(span+lip)
            half=r['侧面出檐']
            if along:
                p,q=(x0-half,edge),(x1+half,edge)
                left,right=(x0-half,center),(x1+half,center)
            else:
                p,q=(edge,y0-half),(edge,y1+half)
                left,right=(center,y0-half),(center,y1+half)
            yield (sh.Polygon((p,q,right,left)),(0,slope,peak-slope*center) if along else
                   (slope,0,peak-slope*center),((p,q),(p,left),(q,right)))


def envelope(r,clinic):
    """Retain only the upper plane across a junction, including equal-height ties."""
    from city_eaves import clipped
    parts=list(planes(r,clinic))
    for i,(area,(a,b,c),edges) in enumerate(parts):
        for j,(other,(u,v,z),_) in enumerate(parts):
            if i==j or not area.intersects(other):continue
            # Subtract where ax+by+c <= ux+vy+z.
            if abs(a-u)+abs(b-v)<1e-9:
                if c<z or (c==z and i>j):area=area.difference(other)
            else:
                ring=clipped(list(other.exterior.coords)[:-1],[(a-u,b-v,z-c)])
                if len(ring)>=3:area=area.difference(sh.Polygon(ring))
        if area.area>1e-7:yield area,(a,b,c),edges


def roof(f,r,clinic,footprint):
    g=f.sub(key='SnowDrift')
    tiles=f.sub(key='Roofs')
    wood=f.sub(key='Timber')
    protected=footprint.buffer(.16)
    snow=r['雪厚']
    for area,(a,b,c),edges in envelope(r,clinic):
        def point(x,y,dz=0):
            return (x,y,a*x+b*y+c+dz)
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(area)):
            ring=list(sh.orient_polygons(tri).exterior.coords)[:3]
            tiles.tri(*(point(*p) for p in ring),'6a6c72')
            g.tri(*(point(*p,snow) for p in ring),SNOW)
        # Rakes and icicles belong to exposed edges only. A wing's eave
        # can run through a kitchen even when its ridge is outside the wall.
        for i,edge in enumerate(edges):
            line=sh.LineString(edge).intersection(area).difference(protected)
            for run in sh.get_parts(line):
                if run.length<.02:continue
                p,q=run.coords[0],run.coords[-1]
                g.q(point(*p),point(*q),point(*q,snow),point(*p,snow),SNOW)
                g.rod(point(*p,snow-.145),point(*q,snow-.145),.155,SNOW,n=6)
                if i:
                    wood.rod(point(*p,-.05),point(*q,-.05),.075,'c7a87e',n=5)
                else:
                    for j in range(ceil(run.length-.38)):
                        m=run.interpolate(j+.38).coords[0]
                        g.rod(point(*m,.06),point(*m,-.18-.07*(j*7%8)),.056,'c7e0ee',.004,n=4)


def underside(r,x,y):
    heights=[]
    for s in r['块']:
        a,c,b,d=s['边']
        if not a-.73<=x<=b+.73 or not c-.73<=y<=d+.73:continue
        t=abs(2*y-c-d)/(d-c) if s['脊']=='左右' else abs(2*x-a-b)/(b-a)
        heights.append(s['檐口']+s['升高']*(1-t))
    return max(heights,default=r['檐口'])


def snow(f,h,ground):
    e=h['外观']
    k=h['编号']
    color=pigment(e['墙']['说明'])
    clinic='插进诊所'in e
    poly=sh.orient_polygons(sh.Polygon(h['外边']))
    if clinic:poly=sh.orient_polygons(poly.intersection(sh.box(-100,.7,100,100)))
    perimeter=list(poly.exterior.coords)
    entry=h['宽']/2 if clinic else h['大门']
    doors=[(0,dict(e['门'],中=[entry,1.9] if clinic else [entry,.3],种='大门'))]
    rows=doors+[(l['底'],s) for l in h['里面'] for s in l['窗']]
    occupied={}
    edges=[sh.LineString([a,b]) for a,b in zip(perimeter,perimeter[1:])]
    for z,s in rows:
        point=sh.Point(s['中'])
        i=min(range(len(edges)),key=lambda j:edges[j].distance(point))
        occupied.setdefault(i,[]).append((z,s,edges[i].project(point)))
    for i,edge in enumerate(edges):
        (x,y),(u,v)=edge.coords
        if clinic and y==v==.7:continue
        g=f.sub(x,y,a=atan2(v-y,u-x),key='Timber')
        width=edge.length
        holes=[opening(g,h,s,z,m) for z,s,m in occupied.get(i,[])]
        base=min(-.18,min(ground(*g.at(q,0)[:2])-f.h-.17 for q in (0,width/2,width)))
        stone=g.sub(key='Stone')
        stone.b(width/2,.09,base/2,width,.34,-base,STONE)
        band(stone,0,width,0,.5,.08,STONE,holes)
        # Clip each plank at the upper envelope of the roof planes.
        n=max(1,round(width/.2))
        cuts=sorted({width*j/n for j in range(n+1)}|{q for a,b,_,_ in holes for q in (a,b) if 0<q<width})
        for j,(l,r) in enumerate(zip(cuts,cuts[1:])):
            t=(l+r)/2/width
            z=underside(e['屋顶'],x+(u-x)*t,y+(v-y)*t)
            # Only add the return surfaces at the true window jambs.
            strips=[(a,b,c,d) for a,b,c,d in holes if b>l and a<r]
            start=0
            for a,b,bottom,end in sorted(strips,key=lambda r:r[2])+[(0,0,z,z)]:
                if min(z,bottom)>start:
                    g.panel((l+r)/2,0,start,r-l,min(z,bottom)-start,shade(color,1-.017*(j%4)))
                start=max(end,start)
        for level in h['里面']:
            band(g,0,width,level['底'],.12,.027,OAK,holes)
        for a,b,bottom,top in holes:
            for t in (a,b):g.q((t,0,bottom),(t,.3,bottom),(t,.3,top),(t,0,top),color)
    roof(f,e['屋顶'],clinic,poly)
    # reg_gallery owns the shared planks, columns and eaves, including
    # interruptions at driveways. Only the stairs belong to the house.
    reach=max((p['深'] for p in e.get('雪檐',[]) if p['从']<entry<p['到']),default=0)
    front=f.sub(entry,1.9,a=pi/2) if clinic else f.sub(entry,0)
    if k==1:
        # The surveyed stone flight now meets the gallery directly.
        pass
    elif k==8132:
        # Eleven straight treads approach the surveyed garden gate. The
        # offset door is to their left, beside the stove bench.
        front.sub(key='Timber').b(.51,-.44,-.095,2.54,.88,.19,'946540')
    else:
        if reach:front.sub(key='Timber').b(0,-reach/2,-.096,1.6,reach,.18,'946540')
        approach(front,h,0,ground,reach)
    if s:=e.get('炉墙'):
        x=s['中']
        a,b=s['从'],s['到']
        w=s['宽']
        tile=pigment(s['瓷砖'])
        t=s['厚']
        f.b(x,-t/2,(a+b)/2,w,t,b-a,shade(tile,.63))
        m,n=round(w/.24),round((b-a)/.24)
        for i in range(m):
            for j in range(n):f.panel(x+w*((i+.5)/m-.5),-t-.008,a+j*(b-a)/n,w/m-.014,(b-a)/n-.014,tile)
        f.b(x,-t/2,b+.045,w+.09,t+.08,.09,STONE)
        f.rod((x,-t,1.15),(x,-t-.055,1.15),.14,'b17d4a',n=9)
        y=-t-s['长凳']['深']/2
        z=s['长凳']['高']
        f.b(x,y,z-.064,w,s['长凳']['深'],.128,'ab774a')
        for sign in (-1,1):f.b(x+sign*.4*w,y,z/2,.13,.41,z,OAK)
        reg_homes.benches.append([k,*f.at(x,y,z),-f.s,f.c])
    if s:=e.get('烟囱'):
        x,y=s['中']
        w=s['宽']
        a,b=s['从'],s['到']
        g=f.sub(x,y,key='Stone')
        g.b(0,0,(a+b-.32)/2,w,w,b-a-.32,STONE)
        for i in (-1,1):
            for j in (-1,1):g.b(i*w*.4,j*w*.4,b-.235,.11,.11,.26,STONE)
        g.b(0,0,b-.09,w+.22,w+.22,.15,STONE)
        g.b(0,0,b+.045,w+.21,w+.21,.12,SNOW)
        reg_homes.chimneys.append([k,*g.at(0,0,b+.12),-g.s,g.c])
    s=e['门灯']
    lantern(front,s['偏'],-.28,s['高'],'f3b359',s['亮'])
    if '招牌'in e:shop_sign(f,e['招牌'])
