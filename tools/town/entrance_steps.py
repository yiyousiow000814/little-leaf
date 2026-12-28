"""Street-facing landings and handrailed stairwells at the three exceptional cuts."""
from math import atan2, ceil
import numpy as np
import shapely as sh
from mesh import Frame

# Four flights turn back within the surveyed gap. The coastal landing continues
# farther out across a shallow garden. Start at the centre of the front door.
WELLS={'旧城区':(3386,10,6.72,2.48),'海边小镇':(3052,9,5.75,5.05),
       '云端城市':(4788,9,6.03,2.48)}
STONE='c1ad92'
IRON='3d615e'
WOOD='87523c'
PLATFORM=1.24
WIDTH=1.22

def wells(D):
    if D.name not in WELLS:return
    import facades5
    k,n,rise,length=WELLS[D.name]
    h=facades5.load(D)[k]
    p=h['位置'];x,y=p['门面正中'];dx,dy=p['往右']
    frame=Frame(x,y,p['一楼地板海拔'],atan2(dy,dx),'Stone')
    x=h['大门'] if D.name=='云端城市' else next(q['中'] for q in h['外观']['门'] if q['面']=='S' and q['层']==1)
    yield frame.sub(x,0),n,rise,length

def masks(D):
    return [sh.Polygon([f.at(x,y)[:2] for x,y in
             ((-1.86-.3*n,0),(.62,0),(.62,2*WIDTH),(-1.86-.3*n,2*WIDTH))])
             for f,n,_,_ in wells(D)]

def yard_clearance(D):
    # Keep walls, sliding gate panels and large shrubs outside the return
    # flights. Include the whole raised boardwalk at the seaside entrance.
    parts=masks(D)
    for g,_,_,length in wells(D):
        if length>2.5:
            parts.append(sh.Polygon([g.at(x,y)[:2] for x,y in
                ((-.62,2.4),(.62,2.4),(.62,length),(-.62,length))]))
    return sh.union_all(parts).buffer(.36)

def cut(D,topo):
    x,y=topo.bounds[:2]
    for f,n,rise,length in wells(D):
        i,j=int(f.x-x),int(f.y-y)
        Y,X=np.mgrid[j-8:j+9,i-8:i+9]
        u,v=X+x-f.x,Y+y-f.y
        a=f.c*u+f.s*v;b=-f.s*u+f.c*v
        # Include all terrain vertices whose support overlaps the lower flight.
        m=(a>=-2.98-.3*n)&(a<1.76)&(b>=-1.11)&(b<2*WIDTH+1.1)
        bed=topo._bed
        bed[Y[m],X[m]]=np.minimum(bed[Y[m],X[m]],f.h-.14)

def stair(g,n,rise,length):
    span=n*.30
    bottom=-.04
    step=(rise-bottom)/(4*n)
    rail=g.sub(0,0,key='Timber')
    def balustrade(a,b):
        x,y,z=a;u,v,h=b
        count=max(1,ceil(((x-u)**2+(y-v)**2)**.5/.52))
        for j in range(count+1):
            t=j/count
            k,l,m=x+t*(u-x),y+t*(v-y),z+t*(h-z)
            rail.rod((k,l,m-.09),(k,l,m+1.12),.028,IRON,n=5)
        for height in (.47,1.12):
            rail.rod((x,y,z+height),(u,v,h+height),.036 if height>.5 else .023,WOOD if height>.5 else IRON,n=6)
    # Masonry returns retain the cut soil. Keep the door and the top approach open.
    def wall(x,y,w,d):
        g.b(x,y,(rise-.32)*.5,w,d,rise+.32,'a58c75')
        g.b(x,y,rise-.02,w+.05,d+.04,.12,'ceb999')
    wall(-span-1.86,WIDTH,.14,WIDTH*2)
    setback=.55 if length>2.5 else 0
    if setback:
        g.b(.62,setback*.5,(rise-.87)*.5,.12,setback,rise-.23,'a58c75')
    wall(.62,WIDTH+setback*.5,.12,WIDTH*2-setback)
    wall(-span*.5-1.24,WIDTH*2,span+PLATFORM,.16)
    balustrade((-span-1.86,.1,rise),(-span-1.86,2*WIDTH,rise))
    balustrade((.62,.08+setback,rise),(.62,2*WIDTH,rise))
    balustrade((-span-1.86,2*WIDTH,rise),(-.62,2*WIDTH,rise))
    for i in range(5):
        x=-span-1.24 if i%2 else 0
        h=bottom+i*n*step
        inset=setback if i==4 else 0
        g.b(x,WIDTH+inset*.5,h-.092,1.24,2*WIDTH-inset,.184,STONE,True)
        if i==4:balustrade((-.55,.11+inset,h),(.55,.11+inset,h))
        if i==4:break
        sign=1 if i%2 else -1
        y=WIDTH*(1.5 if i%2 else .5)
        start=x+.62*sign
        for j in range(n):
            t=start+(j+.5)*.30*sign
            g.b(t,y,h+(j+1)*step-.13,.301,WIDTH,.26,STONE,True)
        for dy in (-.56,.56):
            balustrade((start,y+dy,h),(start+span*sign,y+dy,h+n*step))
    if length>2.5:
        g.b(0,WIDTH+length/2,rise-.11,PLATFORM,length-2*WIDTH,.22,STONE,True)
        for x in (-.56,.56):wall(x,WIDTH+length/2,.126,length-2*WIDTH)
        # The containing terrace buries the irregular cut edge, behind the hedge.
        g.b(-span*.5-1.24,WIDTH+length/2,(rise-.76)/2,span+PLATFORM,
            length-2*WIDTH,rise+.46,'9d895b')
        for x in (-.58,.58):balustrade((x,WIDTH*2,rise),(x,length,rise))

def landing(h,f,terrain):
    town=h['_place']
    if town=='云端城市':
        doors=[{'中':h['大门'],'宽':1.18}]
    else:
        doors=[s for s in h['外观']['门'] if s['面']=='S' and s['层']==1 and abs(s.get('在',0))<.1]
    for s in doors:
        g=Frame(*f.at(s['中'],0),f.a,'Stone')
        special=WELLS.get(town)
        if special and h['编号']==special[0]:
            stair(g,*special[1:])
            continue
        w=max(1.45,s['宽']+.32)
        # Stop the porch on the public side of the doorway. Grade runs from
        # a full-depth level landing to the local foot of the approach.
        dz=float(terrain(*g.at(0,1.32)[:2]))-g.h+.05
        n=min(7,round(abs(dz)/.17))
        step=(1 if dz>0 else -1)*min(.17,max(.15,abs(dz)/max(n,1)))
        g.b(0,.6,-.165,w,1.2,.23,STONE,True)
        for j in range(n):
            g.b(0,1.35+.3*j,-.155+(j+1)*step,w,.304,.21,STONE,True)
        if n>3:
            for i in (-1,1):
                x=i*(w*.5-.045)
                g.rod((x,1.2,.98),(x,1.2+.3*n,.98+n*step),.035,WOOD,n=5)
                for j in (0,n):
                    a=1.2+.3*j
                    g.rod((x,a,-.07+j*step),(x,a,.98+j*step),.024,IRON,n=5)
