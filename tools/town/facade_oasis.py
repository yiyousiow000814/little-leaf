"""Surveyed oasis compounds. Roof openings use the same courts as the room schedules."""
from math import pi, sin, cos
import shapely as sh
from mesh import shade
from facades5 import door,window,wall,arch,face

def vault(f,x,y,z,r,h,c,open_top=0):
    def pt(i,j):
        t=i*pi/16;a=j*pi/16
        rad=open_top+(r-open_top)*cos(a)
        return x+rad*cos(t),y+rad*sin(t),z+h*sin(a)
    for j in range(8):
        for i in range(32):
            f.q(pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1),shade(c,1.01 if i%4==1 else 1.))

def mud(h,f,p,terrain):
    e=h['外观'];c=e['墙']['颜色'];p['dune']=True
    tint=shade(c,.93);dome=e.get('圆顶',[])
    court=e.get('院子天井')
    for i,level in enumerate(e['层']):
        z=level['底'];top=level['墙顶']
        boxes=level['范围组'] if '范围组'in level else [level['范围']]
        wallt=e['墙']['楼上厚' if i else '一楼厚']
        if not i:boxes=boxes+[s['范围'] for s in h['旁边的块']]
        if level.get('楼梯间'):boxes=boxes+[level['楼梯间']]
        area=sh.union_all([sh.box(*a) for a in boxes]).buffer(.012,join_style='mitre').buffer(-.012,join_style='mitre')
        ceiling=z+level['高']
        roof=area
        for b in dome:
            if abs(ceiling-b['底'])<=1.5:roof=roof.difference(sh.Point(*b['中']).buffer(b['半径']-.08))
        if court:roof=roof.difference(sh.box(*court['范围']))
        if i+1<len(e['层']):
            upper=e['层'][i+1]
            for a in upper.get('范围组',[]):roof=roof.difference(sh.box(*a))
            if '楼梯间'in upper:roof=roof.difference(sh.box(*upper['楼梯间']))
        f.flat(roof,ceiling,tint)
        for part in sh.get_parts(area):
            if part.geom_type!='Polygon':continue
            for ring in [part.exterior,*part.interiors]:
                for (x,y),(u,v) in zip(ring.coords,list(ring.coords)[1:]):
                    if max(abs(x-u),abs(y-v))<.08:continue
                    side=('N' if u>x else 'S') if abs(x-u)>abs(y-v) else ('W' if v>y else 'E')
                    if part.exterior.is_ccw:side=dict(N='S',S='N',E='W',W='E')[side]
                    g,l,r,sign=face(f,min(x,u),max(x,u),min(y,v),max(y,v),side)
                    holes=[]
                    for key,func in (('门',door),('窗',window)):
                        for o in e[key]:
                            if o['层']!=i+1 or o['面']!=side:continue
                            a=sign*o['中'];bt=z+o.get('底',0)
                            if not l<=a<=r or abs(o['在']-(x if side in 'EW' else y))>wallt+.08:continue
                            holes.append((a-o['宽']/2,a+o['宽']/2,bt,bt+o['高']))
                            func(g,dict(o,中=a),p,z)
                    wall(g,l,r,z,top,wallt,c,holes)
                    if i==0:
                        foot=min(-.09,min(terrain(*g.at(a,0)[:2])-f.h for a in (l,r))-.14)
                        g.b((l+r)*.5,.21,foot/2,r-l,.43,-foot,tint)
                    g.b((l+r)/2,.165,top-.062,r-l,.34,.124,c)
                    for j in range(int((r-l)/.62)):
                        g.b(l+.29+j*.62,-.061,top-1.1,.104,.151,.103,'906247')
    for b in dome:
        x,y=b['中'];rad=b['半径'];z=b['底']+b['鼓高']
        for i in range(32):
            g=f.sub(x,y,0,i*pi/16)
            g.q((rad,0,b['底']),(rad*cos(pi/16),rad*sin(pi/16),b['底']),(rad*cos(pi/16),rad*sin(pi/16),z),(rad,0,z),c)
        for j in range(b['小窗']):
            g=f.sub(x,y,0,2*pi*j/b['小窗'],key='Windows')
            g.panel(0,-rad-.015,b['底']+.1,.44,b['鼓高']-.18,'8eaaab')
        vault(f,x,y,z,rad,b['高'],'38849b' if '蓝'in b['料'] else c)
    if court:
        x,y,u,v=court['范围'];H=court['边墙高'];z=e['层'][0]['高']
        for a in (x,u):f.b(a,(y+v)/2,z+H*.5,.2,v-y,H,c)
        for a in (y,v):f.b((x+u)/2,a,z+H*.5,u-x,.2,H,c)
        if court.get('遮阳布'):
            b=court['遮阳布']
            if b['边']=='右':x=(x+u)/2
            else:u=(x+u)/2
            f.sub(key='Linen').q((x,y,z+H),(u,y,z+H),(u,v,z+H),(x,v,z+H),b['颜色'])
    if e.get('风塔'):
        t=e['风塔'];x,y=t['中'];r=t['边'];z=t['底'];H=t['高']
        f.b(x,y,z+(H-.82)/2,r,r,H-.82,c)
        for j in (-1,1):
            for k in (-1,1):f.b(x+j*(r-.18)/2,y+k*(r-.18)/2,z+H-.48,.18,.18,.91,c)
        f.b(x,y,z+H-.06,r+.11,r+.11,.12,c)
    if e.get('门前拱廊'):
        b=e['门前拱廊'];w=h['宽']/b['拱'];g=f.sub(-h['宽']/2,-b['深'],0)
        for i in range(b['拱']+1):
            g.b(i*w,0,b['高']/2,b['柱宽'],b['柱宽'],b['高'],c)
            if i<b['拱']:arch(g,(i+.5)*w,0,max(.24,w-b['柱宽']),b['高']-.12,.18,c)
        g.b(h['宽']/2,b['深']/2,b['高'],h['宽']+.64,b['深']+.44,.18,'b28652')
    if e.get('门前草棚'):
        b=e['门前草棚'];x=b['从'];u=b['到'];z=b['低边'];y=-b['伸出']
        f.q((x,0,b['高']),(u,0,b['高']),(u,y,z),(x,y,z),'be935b')
        for a in (x,u):f.rod((a,y,0),(a,y,z),.06,'90633f',n=5)
    if e.get('门外土凳'):
        b=e['门外土凳']
        f.b((b['从']+b['到'])/2,-b['深']/2,b['高']/2,b['到']-b['从'],b['深'],b['高'],tint)
    if e.get('门边水罐'):
        b=e['门边水罐'];x=b['中'];z=b['高'];col=b['颜色']
        f.ball(x,-.36,z*.45,.33,col,rz=1.35,n=8)
        f.rod((x,-.36,z*.73),(x,-.36,z),.16,col,n=8)
    if isinstance(e.get('门灯'),dict):
        lamp=e['门灯']
        f.sub(key='PorchLight' if lamp['亮'] else 'Timber').b(lamp['中'],-.13,lamp['高'],.2,.24,.31,'ffc775')
