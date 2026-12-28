"""Geometry shared by the truck inspection shed and Changqiao's transfer forecourt."""
from math import pi
from mesh import Frame
from architecture import quad, edges, along, layer
from town_traffic import HEAVY, SIGNS
from _reg_viaduct import workshop, IRON, CREAM, TEAL, INK, GLASS, GILT, beam


def boarding(plots,z):
    decks=[g for p,g in plots if p['kind']=='platform' and g.centroid.y>7590]
    for deck in decks:
        l,b,r,t=deck.bounds
        x=(l+r)/2
        f=Frame(x,b,z(x,b),0,'traffic')
        # The end slabs slope all the way down to the plaza in both directions.
        def pt(u,v,dz=0):
            h=z(x+u,b+v)-f.h+.146*min(1,v/1.5,(t-b-v)/1.5)
            return u,v,h+.014+dz
        for n in range(26):
            a,c=n*(t-b)/26,(n+1)*(t-b)/26
            w=(r-l)/2
            f.q(pt(-w,a),pt(w,a),pt(w,c),pt(-w,c),'ddd3bb' if n%2 else 'd8ceb6',True)
            for j in SIGNS:
                u=j*w
                f.q(pt(u,a,-.24),pt(u,c,-.24),pt(u,c),pt(u,a),'a3957c',True)
                if n in range(3,23):
                    f.q(pt(u-.11*j,a,.009),pt(u-.11*j,c-.018,.009),
                        pt(u-.34*j,c-.018,.009),pt(u-.34*j,a,.009),'d1a352')
        pole=Frame(x,t-2.15,z(x,t-2.15)+.155,0,'traffic')
        pole.rod((0,0,0),(0,0,2.47),.054,IRON,n=10)
        pole.rod((0,0,0),(0,0,.336),.141,INK,.081)
        pole.rod((0,-.068,2.44),(0,.068,2.44),.314,IRON,n=24)
        for j in SIGNS:
            s=pole.sub(0,0,2.44,0 if j>0 else pi)
            quad(s,0,.076,.018,.31,.236,CREAM)
            quad(s,0,.083,.046,.251,.118,TEAL)
            for dx in (-.099,.099):quad(s,dx,.078,-.123,.062,.07,CREAM)
    return len(decks)


def inspection(p,poly,level,objects):
    base,_,_,peak,_=level
    a=p['parts'][0]
    roof=Frame(a['x'],a['y'],base,a['angle'],'Iron')
    h=4.78
    workshop(roof,a['w'],a['d'],h,peak)
    gates=[]
    for edge in edges(poly):
        q=along(edge,base,'Walls')
        width=edge.length
        slots=[]
        for meta,g in objects:
            if meta['kind']!='lorry':continue
            half=HEAVY['lorry'][0]*.5
            depth=half-edge.distance(g)
            if depth<=0:continue
            x=edge.project(g)
            if not 2.65<x<width-2.65:continue
            slots.append(x)
            gates.append([round(g.x,2),round(g.y,2),round(depth,3)])
        left=0
        for x in sorted(slots):
            # Cut the wall away instead of painting shutters over each truck.
            pier(q,left,x-2.56,h)
            f=q.sub(x,0)
            quad(f,0,0,4.535,5.12,.49,IRON,True)
            quad(f,0,-3.92,1.66,5.12,5.26,'36454a',True)
            f.q((-2.56,0,4.29),(2.56,0,4.29),(2.56,-3.92,4.29),(-2.56,-3.92,4.29),'514635')
            for side in SIGNS:
                u=side*2.56
                f.b(u,-1.96,1.66,.063,3.92,5.26,'695346',True)
                f.b(u,.097,2.12,.197,.223,4.34,IRON)
                f.b(u,.084,.55,.274,.325,1.24,INK)
                for y in (.18,.61,1.04):f.b(u,.086,y,.28,.338,.103,GILT)
                beam(f,(u,.09,3.55),(u,1.17,4.35),.053,TEAL)
            f.b(0,.69,4.37,5.61,1.46,.13,TEAL)
            layer(f,'PorchLight').b(0,.4,4.26,1.786,.154,.085,CREAM)
            for m in range(4):f.b(0,.027,4.43+m*.091,4.92,.081,.061,'7b9995')
            left=x+2.56
        pier(q,left,width,h)
    assert len(gates)==3 and all(0<d<2 for x,y,d in gates),gates
    return gates


def pier(q,l,r,h):
    if r-l<.001:return
    m=(l+r)*.5
    quad(q,m,0,(h-1.8)/2,r-l,h+1.8,'ece1cc',True)
    quad(layer(q,'Stone'),m,.017,-.12,r-l,1.53,'a69a85')
    n=max(1,round((r-l)/3.41))
    for i in range(n):
        x=l+(r-l)*(i+.5)/n
        w=(r-l)/n-.36
        if w<.59:continue
        quad(q,x,.038,3.46,w,1.23,IRON)
        quad(layer(q,'Windows'),x,.061,3.46,w-.16,1.072,GLASS)
        for s in (-1,0,1):quad(q,x+s*w*.238,.076,3.46,.048,1.075,TEAL)
        q.b(x,.071,2.81,w+.08,.227,.111,INK)
