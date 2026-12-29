"""#740 e3ac664e: 115 recessed facades, with open doors and shop hatches."""
import json
from collections import Counter
from pathlib import Path
from random import Random
from math import sin, cos, pi, ceil
import numpy as np
import shapely as sh

from bough_mesh import Pages, source

TWIG = np.array([111, 72, 49])
LASH = np.array([166, 136, 77])
RIND = np.array([140, 95, 62])
MOSS = np.array([128, 153, 71])
stats = Counter()


def rgb(s):
    return np.array(list(bytes.fromhex(s[1:])))


def unit(x):
    return x / np.linalg.norm(x)


class Front:
    def __init__(self, home):
        self.h = home
        self.w = home["外观"]
        self.floor = home["里面"]
        self.d = next(q for q in self.floor[0]["门"] if q["种"] == "大门")
        self.x = self.d["中"][0]
        self.r = Random(home["编号"] * 13)
        self.wood = list(map(rgb, self.w["墙色"]))
        self.leaf = list(map(rgb, self.w["叶色"]))
        self.dark = TWIG * self.r.uniform(.89, 1.1)
        self.damage = self.w.get("坏掉的", "")
        self.geometry = {False: [], True: []}


    def mesh(self, points, faces, color, solid=False, lit=False):
        v = np.asarray(points, float)
        f = np.asarray(faces, int)
        col = np.empty((len(v), 4))
        col[:, :3] = color
        col[:, 3] = 255 if lit else 0
        self.geometry[solid].append((v, f, col))

    def tube(self, path, radii, col=TWIG, n=6, lit=False):
        # Parallel sections with a shaped profile. Keep the seam away from
        # the face of the post and lighten the exposed sapwood at the tip.
        spine = np.asarray(path)
        direction = unit(spine[-1]-spine[0])
        axis = unit(np.cross(direction, [0,1,0] if abs(direction[1]) < .9 else [0,0,1]))
        other = np.cross(direction,axis)
        theta = np.arange(n)*2*pi/n+.17
        ring = np.cos(theta)[:,None]*axis+np.sin(theta)[:,None]*other
        radii = np.broadcast_to(radii,(len(path),))
        points = spine[:,None,:]+ring[None,:,:]*radii[:,None,None]
        faces = []
        for j in range(0,(len(path)-1)*n,n):
            for a in range(n):
                i,b = j+a, j+(a+1)%n
                faces.extend(((i,b,i+n),(b,b+n,i+n)))
        for i in range(1,n-1):
            faces.extend(((0,i+1,i),(j+n,j+n+i,j+n+i+1)))
        self.mesh(points.reshape(-1,3),faces,np.asarray(col)*np.tile(1+.044*np.cos(theta*2),(len(path),1)).reshape(-1,1),lit=lit)

    def plank(self,x,v,z,w,d,h,col=RIND,skew=0,fall=0):
        verts = [(x+a*w, v+b*d+skew*a, z+c*h-fall*a)
                 for c in (-.5,.5) for b in (-.5,.5) for a in (-.5,.5)]
        faces = [(0,2,3),(0,3,1),(4,5,7),(4,7,6),(0,1,5),(0,5,4),
                 (2,6,7),(2,7,3),(0,4,6),(0,6,2),(1,3,7),(1,7,5)]
        self.mesh(verts,faces,np.array([.88]*4+[1.04]*4)[:,None]*col)

    def blade(self,p,delta,w,col):
        a = np.array(p)
        d = np.array(delta)
        u = unit(np.array([d[1],-d[0],0.]))*w
        ridge = a+d*.47+[0,0,.33*w]
        vertices = [a,ridge-u,ridge+[0,0,w*.42],ridge+u,a+d]
        self.mesh(vertices,[(0,1,2),(0,2,3),(1,4,2),(2,4,3)],
                  np.array([.72,.98,1.13,.9,1.08])[:,None]*col)

    def fern(self,x,v,z,r):
        for i in range(6):
            angle = i*2.4
            self.blade([x,v,z],[r*cos(angle),r*sin(angle),r*(.4+.22*i)],r*.27,
                       MOSS*self.r.uniform(.77,1.11))

    def shell(self, surface):
        # Continuous split timber core. Reverse the room-facing triangles.
        pieces = sh.constrained_delaunay_triangles(surface)
        front = self.wood[1]*.63
        inside = rgb(self.h["里面的颜色"]["编枝墙"])
        for tri in pieces.geoms:
            pts = list(tri.exterior.coords)[:3]
            if not tri.exterior.is_ccw:
                pts.reverse()
            for v,order,col in ((-.193,(0,1,2),front),(0,(2,1,0),inside)):
                self.mesh([(x,v,z) for x,z in pts],[order],col,True)
        for shape in sh.get_parts(sh.orient_polygons(surface)):
            for loop in [shape.exterior,*shape.interiors]:
                for (x,z),(a,b) in zip(loop.coords,list(loop.coords)[1:]):
                    self.mesh([(x,-.193,z),(x,0,z),(a,0,b),(a,-.193,b)],
                              [(0,1,2),(0,2,3)],self.wood[1]*.88,True)

    def boards(self, wall, opening):
        # Clip each strip to the original outline and all actual holes.
        contour = sh.Polygon(wall["轮廓"]).buffer(.50,quad_segs=3)
        left,_,right,_ = contour.bounds
        roof = self.w.get("叶顶")
        if roof:
            top = lambda u: wall["墙顶"] + roof["斜"]*(u-(roof["从"]+roof["到"])*.5)
            contour = contour.intersection(sh.Polygon([(left,-.1),(right,-.1),(right,top(right)),(left,top(left))]))
        else:
            contour = contour.intersection(sh.box(left,-.1,right,wall["墙顶"]))
        surface = contour.difference(sh.union_all(opening))
        self.shell(surface)
        repaired = False
        for i,floor in enumerate(self.floor):
            panels = [p for p in wall["板"] if p["层"]==i+1]
            for k,p in enumerate(panels):
                a = p["从"] if k else left
                b = p["到"] if k<len(panels)-1 else right
                bottom = floor["底"] if i else -.1
                upper = self.floor[i+1]["底"] if i+1<len(self.floor) else contour.bounds[3]
                region = surface.intersection(sh.box(a,bottom,b,upper))
                kind = p["做法"]
                stats[kind] += 1
                strip = kind=="竖木片"
                weave = kind=="编枝"
                bark = kind=="树皮片"
                start,stop = (a,b) if strip else (bottom,upper)
                index=0
                while start < stop:
                    end = min(stop,start+(self.r.uniform(.103,.145) if weave else self.r.uniform(.19,.36)))
                    n = max(1,round((b-a)/.437)) if weave else 1
                    for j in range(n):
                        cut = (sh.box(start,bottom,end,upper) if strip else
                               sh.box(a+j*(b-a)/n,start,a+(j+1)*(b-a)/n,end))
                        part = region.intersection(cut)
                        if part.area < .0002:
                            continue
                        shade = (index+j)%2
                        tone = (RIND if bark else self.wood[shade if weave else self.r.randrange(2)])
                        if self.damage.startswith("前墙") and not repaired and part.area>.22:
                            tone = self.wood[0]*1.13
                            repaired = True
                        col = tone*self.r.uniform(.94,1.04)
                        v = -.215-self.r.uniform(.002,.012)-.014*(weave and shade)
                        # Insets give a shadow groove, without coincident faces.
                        for g in sh.get_parts(part.buffer(-.004,join_style="mitre")):
                            if g.area < .0001:
                                continue
                            g=sh.orient_polygons(g)
                            def point(x,z):
                                return (x,v-.019*(end-z)/(end-start) if bark else v,z)
                            if weave and shade and len(g.exterior.coords)==5 and g.equals(g.envelope):
                                # Bow each exposed reed over the neighbouring
                                # upright. Shaded, flatter underpasses keep
                                # the weave legible without a tiled grid.
                                left_,z0,right_,z1=g.bounds
                                verts=[]
                                shades=[]
                                for turn,xx in enumerate((left_,(left_+right_)*.5,right_)):
                                    bow=.019 if turn==1 else 0
                                    for dz,zz in enumerate((z0,z1)):
                                        verts.append((xx,-.222-bow+.003*dz,zz))
                                        factor=1.025 if turn==1 else .972
                                        shades.append((col*.5+self.wood[1-shade]*.5)*factor*(.89+.16*dz))
                                self.mesh(verts,[(0,2,1),(1,2,3),(2,4,3),(3,4,5)],shades)
                            elif len(g.exterior.coords)==5 and g.equals(g.envelope):
                                verts = [point(x,z) for x,z in list(g.exterior.coords)[:4]]
                                under=(col*.64+self.wood[1]*.36)*.903 if weave else col
                                self.mesh(verts,[(0,1,2),(0,2,3)],under)
                            else:
                                for tri in sh.constrained_delaunay_triangles(g).geoms:
                                    coords = list(tri.exterior.coords)[:3]
                                    if not tri.exterior.is_ccw:
                                        coords.reverse()
                                    self.mesh([point(x,z) for x,z in coords],[(0,1,2)],col)
                            if not weave:
                                for (x,z),(u,h) in zip(g.exterior.coords,list(g.exterior.coords)[1:]):
                                    self.mesh([point(x,z),(x,-.193,z),(u,-.193,h),point(u,h)],
                                              [(0,1,2),(0,2,3)],col*.8)
                    start=end
                    index+=1
        return contour

    def window(self,q,bounds,patched,loose):
        a,l,b,h=bounds
        shop=q.get("样")=="店窗"
        for x in (a,b):
            self.tube([(x,-.25,l-.03),(x+self.r.uniform(-.015,.015),-.26,h+.03)],.057,self.dark)
        for z in (l,h):
            self.tube([(a-.05,-.27,z),(b+.05,-.27,z+.009)],.052,self.dark)
        if shop:
            self.plank((a+b)/2,-.33,l-.035,b-a+.16,.54,.07,self.wood[1])
            self.tube([(a-.10,-.599,l-.03),(b+.10,-.599,l-.03)],.047)
            for z in (l+.35,l+.7):
                self.plank((a+b)/2,-.10,z-.019,b-a,.19,.038,RIND)
            for z,v in ((l,-.426),(l+.35,-.10),(l+.7,-.10)):
                for x in np.arange(a+.15,b-.09,.30):
                    self.goods(x+self.r.uniform(-.032,.032),v+self.r.uniform(-.021,.021),z,self.h["架子上"])
            return
        mid=l+(h-l)*self.r.uniform(.50,.66)
        count=max(1,round((b-a)/.45))
        for x in np.linspace(a,b,count+1)[1:-1]:
            self.tube([(x,-.204,l),(x+.013,-.204,h)],.022,RIND,5)
        self.tube([(a,-.20,mid),(b,-.20,mid+.012)],.022,RIND,5)
        if patched:
            self.plank(a+(b-a)/count*.5,-.16,(h+mid)*.5,(b-a)/count,.042,h-mid,RIND*.84)
            stats["窗格修补"]+=1
        if q.get("窗台"):
            self.plank((a+b)/2,-.396,l-.064,b-a+.17,.34,.075,RIND)
            for x in np.arange(a+.125,b-.05,.38):
                self.tube([(x,-.413,l-.029),(x,-.413,l+.108)],[.070,.095],RIND*1.1,7)
                self.fern(x,-.413,l+.103,.121)
        if q.get("木窗板"):
            side=-1 if q["木窗板"]=="左" else 1
            x=a-.042 if side<0 else b+.042
            width=min(.45,(b-a)*.55)
            # Fold toward the front, clear of the entrance path.
            if min(x,x+side*width)<self.x+.6 and max(x,x+side*width)>self.x-.6 and l<2.3:
                width=max(.055,abs(x-self.x)-.61)
            tilt=.11 if loose else 0
            for j in range(3):
                t=(j+.5)/3
                self.plank(x+side*t*width,-.31-.171*t,(l+h)*.5-t*tilt,width/3-.004,
                           .047,h-l,self.wood[j%2]*.78,-side*.057,side*tilt/3)
            for t in (.19,.83):
                z=l+(h-l)*t
                self.tube([(x,-.339,z),(x+width*side,-.51,z-tilt)],.024,self.dark,5)
            if loose:
                self.tube([(x,-.295,h),(x+.39*width*side,-.436,h-.17),
                           (x+.82*width*side,-.511,h-.11)],.017,LASH,5)
                stats["松窗板"]+=1

    def canopy(self,kind,q):
        mode=q.get("做法","叶瓦")
        center = self.x if kind=="门檐" else q.get("中",[0])[0]
        if "宽" in q:
            a,b=center-q["宽"]*.5,center+q["宽"]*.5
        else:
            a,b=q["从"],q["到"]
        drop=q["高"] if kind=="门檐" else q["前面高"]
        depth=q["伸出"]
        stats[kind]+=1
        def point(x,t,height=0):
            z=q["后面高"]*(1-t)+drop*t+q.get("斜",0)*(x-(a+b)*.5)
            return np.array([x,-.12-depth*t,z+height])
        if mode=="垂叶":
            self.tube([point(a,1),point(b,1)],.117,self.dark,8)
            for j in (0,1):
                for x in np.arange(a+.15,b,.308):
                    length=q["垂"]*self.r.uniform(.74,1.08)*(1-.4*j)
                    self.blade(point(x,1-.17*j,.03),[.012,-.17-.079*j,-length],.23,
                               self.r.choice(self.leaf))
            return
        if kind in ("门檐","店檐"):
            for x in (a+.16,b-.16):
                self.tube([(x,-.22,1.9),point(x,.87,-.13)],.052,self.dark,6)
        self.tube([point(a,1,-.117),point((a+b)*.5,1,-.125),point(b,1,-.123)],
                  [.064,.079,.056],self.dark)
        # Lower skin and overlapping upper courses follow the sloped wall.
        self.mesh([point(a,0,-.063),point(a,1,-.063),point(b,1,-.063),point(b,0,-.063)],
                  [(0,2,1),(0,3,2)],RIND*.74)
        for x in np.linspace(a,b,max(3,ceil((b-a)/1.31))):
            self.tube([point(x,0,-.122),point(x,1,-.142)],.049,RIND)
        courses=max(2,ceil(depth/.415))
        tiles=max(3,ceil((b-a)/.406))
        width=(b-a)/tiles
        for j in range(courses):
            for k in range(tiles):
                t=j/courses
                x=a+width*(k+.5+.14*(j%2)+self.r.uniform(-.05,.05))
                s=self.r.uniform(1.02,1.28)/courses
                r=width*self.r.uniform(.565,.70)
                end=.036 if mode=="树皮瓦" else self.r.uniform(.10,.16)
                bump=self.r.uniform(.085,.186) if mode=="厚苔" else self.r.uniform(.035,.085)
                vertices=[point(x-r,t,-.055),point(x+r,t,-.055),point(x-r,t+s*.74,.012),
                          point(x+r,t+s*.74,.012),point(x+.12*r,t+s*.53,bump),
                          point(x-.61*r,t+s,.037),point(x+.61*r,t+s,.033),
                          point(x+self.r.uniform(-.26,.26)*r,t+s+end/courses,self.r.uniform(-.046,.024))]
                color=self.r.choice(self.leaf)
                if mode=="树皮瓦":
                    color=RIND
                elif mode=="厚苔":
                    color=MOSS
                    if self.r.random()<.24:
                        self.fern(*point(x,t+.12,.07),.19)
                if kind=="门檐" and self.damage.startswith("门檐") and j==courses-1 and k in (0,2):
                    color=np.array([209,147,68])
                self.mesh(vertices,[(0,4,1),(0,2,4),(1,4,3),(2,5,4),(3,4,6),(4,5,7),(4,7,6)],
                          color*self.r.uniform(.90,1.05)*np.array([.72,.75,.96,1.,1.095,.97,.91,.89])[:,None])
        if mode=="厚苔":
            for x in np.arange(a+.23,b,.53):
                p=point(x,1,-.03)
                length=self.r.uniform(.25,.84)
                if abs(x-self.x)<.73:
                    length=max(.10,min(length,p[2]-1.99))
                self.tube([p,p+[.027,-.092,-.55*length],p+[.012,-.15,-length]],
                          [.021,.017,.012],MOSS*.7,4)
                for j in range(3):
                    self.blade(p+[.01,-j*.056,-j*length*.37],[(-1)**j*.15,-.07,-.12],.069,MOSS*1.23)

    def construct(self):
        wall=self.w["前墙"]
        apertures=[]
        for floor in self.floor:
            for q in floor["窗"]:
                x,z=q["中"][0],q["底"]+floor["底"]
                apertures.append((q,(x-q["宽"]/2,z,x+q["宽"]/2,z+q["高"])))
        for q in wall.get("气窗",[]):
            x,z=q["u"],q["z"]-q["高"]*.5
            apertures.append((q,(x-q["宽"]/2,z,x+q["宽"]/2,z+q["高"])))
        assert self.d["宽"]==1.2 and self.d["高"]==2.3
        door=sh.box(self.x-.60,-.4,self.x+.60,2.3)
        outline=self.boards(wall,[door]+[sh.box(*b) for _,b in apertures])
        for side in (-1,1):
            x=self.x+side*.685
            self.tube([(x,-.255,-.07),(x+.025*side,-.274,1.15),(x,-.255,2.41)],
                      [.084,.081,.071],self.dark,8)
            for z in (2.23,2.255,2.28):
                self.tube([(x,-.257,z),(x,-.257,z+.022)],.079,LASH,8)
        self.tube([(self.x-.86,-.267,2.391),(self.x,-.279,2.441),(self.x+.88,-.271,2.395)],
                  [.085,.10,.081],self.dark,8)
        for idx,q in enumerate(wall["柱子"]):
            a,b,x,r=q["从"],q["到"],q["u"],q["粗"]
            line=sh.LineString([(x,a-.16),(x,b+.083)]).intersection(outline)
            if line.is_empty:
                continue
            a,b=line.bounds[1::2]
            tilt=q["上头歪"]
            contact = [item["高"] for item in self.w["门前"]["摆"]
                       if item["高"]>a and abs(item["心"][0]-x)<r+item["宽"]*.5]
            if contact:
                # Half-lap the hidden side into the wall. Curve the exposed
                # face back out above the fixed porch props.
                z=min(max(contact)+.03,b-.12)
                self.tube([(x,-.251,a),(x+tilt*.22,-.251,z),
                           (x+.57*tilt,-.278,min(z+.53,b-.06)),(x+tilt,-.245,b)],
                          [r,.95*r,.90*r,.79*r],self.dark,8)
                wood=self.geometry[False][-1][0]
                wood[:16,1]=-.219+(wood[:16,1]+.251)*.024/r
                stats["收柱脚"]+=1
            else:
                self.tube([(x,-.251,a),(x+.57*tilt,-.278,(a+b)/2),(x+tilt,-.245,b)],
                          [r,.89*r,.79*r],self.dark,8)
            stats["柱子"]+=1
            if not idx and self.damage.startswith("一根柱子"):
                for z in (.30,.314,.328):
                    aa=x+tilt*z
                    self.tube([(aa,-.264,a+(b-a)*z),(aa,-.264,a+(b-a)*z+.034)],r*.99,LASH,9)
        for q in wall["横梁"]:
            a,b,z,r=q["从"],q["到"],q["z"],q["粗"]
            self.tube([(a-.31,-.266,z-.03),((a+b)*.5,-.276,z+.035),(b+.31,-.253,z)],
                      [r,.94*r,.83*r],self.dark,8)
            stats["横梁"]+=1
        loose=self.damage.startswith("一扇木窗板")
        for idx,(q,bounds) in enumerate(apertures):
            stats[q.get("样","气窗")]+=1
            self.window(q,bounds,not idx and self.damage.startswith("窗上"),loose)
            if q.get("木窗板"):
                loose=False
        for k in ("叶顶","腰檐","门檐","店檐"):
            if k in self.w:
                self.canopy(k,self.w[k])
        for q in self.w["门灯"]:
            x,z=self.x+q["偏"],q["高"]
            self.tube([(x,-.222,z),(x,-.404,z+.18),(x,-.57,z+.112),(x,-.57,z-.021)],
                      [.039,.036,.026,.018],self.dark)
            self.tube([(x,-.57,z-u) for u in (.017,.052,.094,.153,.194,.246,.285,.293)],
                      [.031,.073,.112,.129,.124,.097,.043,.022],[252,196,91] if q["亮"] else LASH,12,bool(q["亮"]))
            stats["门灯"]+=1
        # Core is flush with the room. Outside lath sits within 8 cm of v=0,
        # the reserved reveal behind every porch item.
        for solid,entries in self.geometry.items():
            for verts, _, _ in entries:
                if solid:
                    verts[verts[:,1]<0,1] += .16
                else:
                    verts[:,1] += .16
        for item in self.w["门前"]["摆"]:
            self.porch(item)
            stats["摆"]+=1

    def export(self,pages):
        pos=self.h["位置"]
        right,inside=pos["往右"],pos["往屋里"]
        basis=np.array([[*right,0],[*inside,0],[0,0,1]])
        origin=np.array([*pos["门面正中"],pos["一楼地板海拔"]])
        assert np.linalg.det(basis)>.999
        for solid,entries in self.geometry.items():
            points,faces,colors=zip(*entries)
            offsets=np.cumsum([0]+[len(p) for p in points])
            verts=np.concatenate(points)
            tris=np.concatenate([f+i for f,i in zip(faces,offsets)])
            stats["碰撞三角形" if solid else "装饰三角形"]+=len(tris)
            # Check the solid wall in local coordinates, including jambs.
            if not solid:
                x,y,z=verts.T
                assert not ((abs(x-self.x)<.29)&(z<1.82)&(z>0)&(y<.06)).any()
            if solid:
                opening=sh.box(self.x-.599,.001,self.x+.599,2.299)
                assert not sh.intersects(sh.polygons(verts[tris][:,:,[0,2]]),opening).any()
            pages.add(verts@basis+origin,tris,np.concatenate(colors),solid)
        stats["大门"]+=1

    def vessel(self,x,y,z,r,h,col,inside=TWIG,n=9):
        # Turned lip, recessed opening and a dark interior. Unlike the
        # timbers the top of a basket or basin must never be a solid cap.
        profile=[(.64,.0),(1,.75),(.97,1.),(.80,1.),(.73,.66)]
        verts=[(x+r*w*cos(2*pi*i/n),y+r*w*sin(2*pi*i/n),z+h*e)
               for w,e in profile for i in range(n)]
        faces=[]
        for j in range(0,4*n,n):
            for a in range(n):
                i,b=j+a,j+(a+1)%n
                faces.extend(((i,b,i+n),(b,b+n,i+n)))
        faces.extend((4*n,4*n+i,4*n+i+1) for i in range(1,n-1))
        self.mesh(verts,faces,np.repeat([col*.76,col,col*1.12,col,inside],n,axis=0))

    def goods(self,x,y,z,kind):
        r=self.r.uniform(.072,.091)
        if kind=="toy":
            # Three simple carved animals: paired ears, face, body and paws.
            skin=self.r.choice([LASH,RIND,self.wood[0],TWIG])
            first=len(self.geometry[False])
            self.tube([(x,y,z),(x,y,z+.08),(x,y,z+.13)],
                      [.054,.069,.041],skin*.92,7)
            self.tube([(x,y,z+.107),(x,y,z+.165),(x,y,z+.212)],
                      [.049,.078,.05],skin,7)
            eyeline=self.r.uniform(-.017,.017)
            for e in (-1,1):
                self.tube([(x+.035*e,y,z+.2),(x+.052*e,y,z+.245)],[.023,.011],skin,5)
                self.tube([(x+.024*e+eyeline,y-.055,z+.16),(x+.024*e+eyeline,y-.078,z+.16)],
                          .009,TWIG*.41,4)
            scale=self.r.uniform(.72,1.19)
            for v,_,_ in self.geometry[False][first:]:
                v[:,2]=z+(v[:,2]-z)*scale
        elif kind in ("bowl","jar","sprout"):
            self.vessel(x,y,z,r,r*1.18,RIND,n=6)
            if kind=="sprout":
                self.fern(x,y,z+.98*r,.075)
        elif kind in ("shoe","old","soap","rope"):
            col=LASH if kind=="rope" else self.r.choice(self.wood)
            self.tube([(x-r,y,z+.044),(x+.068,y,z+.044)],[.047,.038],col)
            if kind=="shoe":
                self.tube([(x-r*.6,y,z+.066),(x-r*.6,y,z+.132)],.052,self.dark)
        else:
            col={"toy":[218,125,90],"veg":[153,180,85],"bread":[222,159,77],
                 "nut":[151,87,44],"sweet":[221,90,99]}.get(kind,LASH)
            self.tube([(x,y,z),(x,y,z+r*.68),(x+.008,y,z+1.39*r)],
                      [.45*r,r,.49*r],col,7)
            if kind in ("veg","nut","toy"):
                self.blade([x,y,z+r*1.38],[.063,-.035,.057],.027,MOSS)

    def porch(self,q):
        assert q["朝"]==-90.
        t=q["东西"]
        x,y=q["心"]
        w,d,h=q["宽"],q["深"],q["高"]
        r=min(w,d)*.48
        if "盆" in t and "花" not in t:
            self.vessel(x,y,0,r,h,np.array([151,145,125]),np.array([97,155,162]),11)
        elif "墩" in t or "桶" in t or "桩" in t:
            for off in ((-.24,.24) if "两张" in t else (0,)):
                a=x+off
                self.tube([(a,y,0),(a,y,h*.85),(a,y,h)],[r,r*.82,r*.8],RIND,11)
                self.tube([(a,y,h-.005),(a,y,h+.005)],r*.72,LASH,10)
                if "桶" in t or "桩" in t:
                    for z in (.16,.71):
                        self.tube([(a,y,h*z),(a,y,h*z+.02)],r*(1.05-.22*z),TWIG,10)
        elif "花盆" in t or "木槽" in t:
            if "花盆" in t:
                for off in (-.37,-.12,.12,.37):
                    self.vessel(x+off,y,0,.107,h*.56,RIND,n=7)
                    self.fern(x+off,y,h*.53,.112)
            else:
                self.plank(x,y,.28*h,w,d,h*.55,RIND)
                self.plank(x,y,.56*h,w-.074,d-.072,.024,self.dark)
                if "香草" in t:
                    for a in np.arange(x-.4*w,x+.49*w,.24):
                        self.fern(a,y,h*.57,.123)
        elif "果篮" in t or "筐" in t or "篮子" in t:
            n=3 if "叠" in t or "摞" in t else 1
            for j in range(n):
                self.vessel(x,y,j*h/n,r*(1-j*.08),h/n,LASH,n=8)
            if n==1:
                for i in range(6):
                    a=x+.55*r*cos(i*pi/3)
                    b=y+.55*r*sin(i*pi/3)
                    if "蘑菇" in t:
                        self.mushroom(a,b,h*.67)
                    else:
                        self.goods(a,b,h*.67,"nut" if "橡" in t else "veg")
        elif "蘑菇" in t or "枯枝" in t:
            if "蘑菇" in t:
                self.tube([(x-w*.5,y,.116),(x+w*.5,y,.124)],[.119,.127],RIND,9)
                for a in (-.39,-.12,.01,.31):
                    self.mushroom(x+a,y,.232)
            else:
                for j in range(4):
                    for k in range(4-j):
                        a=y+(k-1.5+j*.5)*.101
                        z=.058+j*.099
                        self.tube([(x-w*.46,a,z),(x+w*self.r.uniform(.38,.5),a,z+.021)],
                                  [.051,.045],self.dark*self.r.uniform(.85,1.19),5)
                for a in (x-.21,x+.21):
                    self.tube([(a,y,.215),(a+.036,y,.215)],.234,LASH,7)
        elif "喂鸟" in t:
            self.tube([(x,y,0),(x+.019,y,h*.96)],[.06,.044],RIND)
            self.vessel(x+.019,y,h*.943,r,.068,LASH,n=8)
            for i in range(5):
                a=x+self.r.uniform(-.081,.08)
                self.tube([(a,y,h-.019),(a,y+.038,h-.014)],.017,LASH,4)
        elif "靴子" in t:
            for a in (x-.091,x+.091):
                self.tube([(a,y,.07),(a,y+.041,h)],[.066,.073],self.dark,8)
                self.tube([(a,y+.06,.073),(a,y-.147,.057)],[.077,.054],RIND*.72,8)
                self.tube([(a,y+.04,h-.04),(a,y+.04,h)],.076,LASH,8)
        elif "梯" in t or "两根弯枝" in t:
            for side in (-1,1):
                self.tube([(x+side*w*.42,y-d*.37,0),(x+side*w*.4,y,.54*h),
                           (x+side*w*.39,y+.37*d,h)],.037,self.dark)
            if "梯" in t:
                for k in range(1,6):
                    v=y+d*.74*(k/6-.5)
                    self.tube([(x-w*.39,v,h*k/6),(x+w*.39,v,h*k/6)],.032,RIND)
        elif "小船" in t:
            self.tube([(x-.3,y,.11),(x-.02,y,.115),(x+.30,y,.133)],
                      [.029,.12,.026],RIND,7)
            self.plank(x,y,.199,.29,.144,.021,LASH)
        elif "晾着的布" in t:
            for a in (x-w*.48,x+w*.48):
                self.tube([(a,y,0),(a,y,h)],.033)
            self.tube([(x-w*.48,y,h),(x,y,h-.063),(x+w*.48,y,h)],.017,LASH,4)
            for i,a in enumerate((x-.62,x,x+.63)):
                self.plank(a,y,h-.41,.46,.023,.806-.038*i,self.leaf[i],.04)
        else:
            seat="椅" in t or "凳" in t
            for i in range(4):
                if i==0 and "少一条" in t:
                    continue
                a=x+(-.41 if i%2 else .41)*w
                b=y+(-.38 if i<2 else .38)*d
                high=h if (not seat or (i>=2 and "椅" in t)) else h*.52
                self.tube([(a,b,0),(a,b,high)],.033,RIND)
            if "椅" in t:
                for z in (.71*h,.94*h):
                    self.plank(x,y+.38*d,z,w*.87,.043,h*.11,self.wood[1])
            for z in ((h*.52,) if seat else (.21*h,.57*h,.92*h)):
                self.plank(x,y,z-.025,w,d,.05,self.wood[1])
                if not seat:
                    design="shoe" if "鞋" in t else "bowl" if "碗" in t else "sprout" if "苗" in t else "bread" if "面包" in t else "soap"
                    for a in (x-w*.28,x,x+w*.28):
                        self.goods(a,y,z,design)

    def mushroom(self,x,y,z):
        h=self.r.uniform(.069,.126)
        self.tube([(x,y,z),(x+.012,y,z+h)],[.029,.018],self.wood[0],5)
        self.tube([(x+.012,y,z+h*.88),(x+.01,y,z+h+.046)],[.069,.024],
                  np.array([197,102,54]),7)

def main():
    homes=[h for name in ("住家","店","公共屋子")
           for h in source("屋子/房子/"+name+".json") if h["木洞"]]
    assert len({h["编号"] for h in homes})==115
    pages=Pages("hollows_pending")

    for h in homes:
        facade=Front(h)
        facade.construct()
        facade.export(pages)

    print(stats)
    path=pages.save()
    path.replace(path.with_name("hollows.bin"))
    report=Path("docs/design/godot3d/homes/hollows15")
    report.mkdir(exist_ok=True)
    (report/"counts.json").write_bytes((json.dumps(dict(stats),indent=2,ensure_ascii=False)+"\n").encode())


if __name__=="__main__":
    main()
