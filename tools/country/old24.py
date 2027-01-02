"""Old city clock, cathedral and railway station: render #740 wall profiles, not legacy proxy boxes."""
import argparse
import copy
import math
import zlib
import json
from math import cos, sin, pi
from pathlib import Path
import numpy as np
import shapely as sh

import old_public22 as old
import through_walk as walk
from large_plan import polygon, footprint
from entry_finish import encode

REV = "37e10e89"
GOLD = "bc9150"
STONE = "d2bfa3"
TRIM = "eee1c4"
IRON = "453e38"
ROOF = "59636e"


class Frame:
    """Local x right, y inwards, z up. Godot uses clockwise front faces."""
    def __init__(self, h):
        p = h["位置"]
        x,z = p["门面正中"]
        c,s = p["往右"]
        self.rot = np.array([[c,0,s],[s,0,-c],[0,1,0]])
        self.origin = np.array([x,p["一楼地板海拔"],z])
        self.faces = []

    def poly(self,points,color,hint=None):
        rgb = [int(color[i:i+2],16)/255 for i in (0,2,4)]+[1.]
        for i in range(2,len(points)):
            tri = np.array([points[0],points[i-1],points[i]],dtype=float)
            a,b,c = tri
            n = np.cross(c-a,b-a)
            size = np.linalg.norm(n)
            if size<1e-7:continue
            n /= size
            if hint is not None and n@hint<0:
                n = -n
                tri = tri[::-1]
            self.faces.append(np.column_stack([tri@self.rot+self.origin,np.tile([*(n@self.rot),*rgb],(3,1))]))

    def extrude(self,shape,lo,hi,color):
        if shape.is_empty or hi-lo<.001:return
        for part in sh.get_parts(shape):
            if part.area<1e-6:continue
            for t in sh.constrained_delaunay_triangles(part).geoms:
                pts = t.exterior.coords[:3]
                self.poly([(*p,hi) for p in pts],color,[0,0,1])
                self.poly([(*p,lo) for p in pts],color,[0,0,-1])
            for edge in [part.exterior,*part.interiors]:
                for (a,b),(c,d) in zip(edge.coords,edge.coords[1:]):
                    sign=1 if edge.is_ccw==(edge==part.exterior) else -1
                    self.poly([(a,b,lo),(a,b,hi),(c,d,hi),(c,d,lo)],color,[sign*(d-b),sign*(a-c),0])

    def body(self,h):
        blocks=h["体量"]
        base=sh.union_all([footprint(v) for v in blocks if v["底"]==0])
        self.extrude(base-base.buffer(-.22,join_style="mitre"),-3.,-.02,"948877")
        # Interior walls are inset 16 mm. Carry only the outer skin here,
        # reusing the exact wall cuts around each surveyed window or arch.
        for floor in h["里面"]:
            z=floor["地板高"]
            for band in floor["墙"]:
                lo,hi=z+band["底"],z+band["顶"]
                active=[v for v in blocks if v["底"]<=lo and v["顶"]>lo]
                outline=sh.union_all([footprint(v) for v in active])
                skin=outline-outline.buffer(-.022,join_style="mitre")
                for item in band["块"]:
                    b=blocks[item["体量"]-1]
                    color=old.WALLS.get(b["墙料"][0],STONE)
                    self.extrude(polygon(item["形"])&skin,lo,hi,color)
            for door in floor["门"]:
                if door.get("大门") and "拱" in door["式"]:
                    at,normal=self.facing(door)
                    high=door["高"]
                    radius=.5*door["宽"]
                    for side in (-1.,1.):
                        x=side*(radius+.08)
                        self.extrude(sh.Polygon([at(x+i,0,d)[:2] for i,d in
                                         [(-.08,0),(.08,0),(.08,.135),(-.08,.135)]]),0,high-radius,STONE)
                    for j in range(18):
                        def arc(angle,r):
                            return at(r*cos(angle),high-radius+r*sin(angle),.13)
                        a,b=pi*j/18+.004,pi*(j+1)/18-.004
                        self.poly([arc(a,radius),arc(a,radius+.19),arc(b,radius+.19),arc(b,radius)],
                                  STONE if j%2 else TRIM,normal)
            for window in floor["窗"]:
                if "圆玻璃" not in window["式"]:self.light(window,z)
        for obj in h["外面的东西"]:
            what=obj["东西"]
            if what=="斜面":
                center=np.mean(obj["点"],axis=0)
                self.poly(obj["点"],obj["料"].split("#")[-1],[0,0,1])
            if what=="方块" and h["编号"]==91:
                if obj["底"]>=0 or obj["范围"][0]>20 or obj["高"]>1:
                    self.extrude(sh.box(*obj["范围"]),obj["底"],obj["底"]+obj["高"],obj["料"].split("#")[-1])
            if what=="方块" and h["编号"]==82:
                shape=sh.box(*obj["范围"])
                lo=obj["底"]
                if lo in (8.8,19.8,28.4):
                    # Projecting cornice, never a plate across the stair.
                    shape=shape-shape.buffer(-(.50 if lo==28.4 else .28),join_style="mitre")
                self.extrude(shape,lo,lo+obj["高"],"b9a68b" if lo<29 else STONE)
            if what=="钟面":self.clock(obj)
            if what=="钟":self.bell(obj)
            if what=="贴在墙上的假窗":self.light(obj,0,True)
            if what=="扶壁":
                at,normal=self.facing(obj)
                for z,top,dist in [(0,1.2,1.24),(1.2,7.3,1.),(7.3,obj["高"],.68)]:
                    shape=sh.Polygon([at(x,z,d)[:2] for x,d in [(-.36,0),(.36,0),(.36,dist),(-.36,dist)]])
                    self.extrude(shape,z,top,"b9a487")
                    self.extrude(shape.buffer(.05,join_style="mitre"),top-.16,top,TRIM)

    def facing(self,obj):
        face=obj["面"]
        a,b={"S":(1,0),"N":(-1,0),"W":(0,-1),"E":(0,1)}[face]
        u,v=(obj["中"],obj["在"]) if a else (obj["在"],obj["中"])
        return (lambda x,z,d:(u+a*x+b*d,v+b*x-a*d,z)),np.array([b,-a,0])

    def light(self,obj,z,blind=False):
        at,normal=self.facing(obj)
        z+=obj["底"]
        w,h=obj["宽"]*.5,obj["高"]
        def pane(x,y,width,height,d,color):
            self.poly([at(x,y,d),at(x+width,y,d),at(x+width,y+height,d),at(x,y+height,d)],color,normal)
        d=.018 if blind else -.03
        pane(-w,z,2*w,h,d,"98866d" if blind else "51717d")
        for x in (-w,0.,w):
            pane(x-.042,z,.084,h,.034,TRIM)
        for y in (z,z+h*.58,z+h):
            pane(-w-.06,y-.05,2*w+.12,.10,.042,STONE)
        if "尖拱" in obj.get("式",""):
            for n in range(5):
                for j in range(3):
                    pane(-w+j*2*w/3+.08,z+.1+n*h/5,2*w/3-.16,h/5-.18,.007,["748db0","ad6864","ddb57b"][(j+n)%3])
        if "百叶" in obj.get("式",""):
            for j in range(13):pane(-w+.03,z+.04+j*h/13,2*w-.06,.13,.019,"8a684e")

    def clock(self,obj):
        at,normal=self.facing(obj)
        z=obj["底"]
        def point(angle,r,t,depth):
            r *= obj["半径"]/2.25
            return at(r*sin(angle)+t*cos(angle),z+r*cos(angle)-t*sin(angle),depth)
        for i in range(64):
            a,b=i*pi/32,(i+1)*pi/32
            for inner,outer,d,color in [(0,2.15,.09,"f5e2ac"),(2.15,2.26,.13,IRON),(2.26,2.38,.16,GOLD)]:
                self.poly([point(q,r,0,d)for q,r in [(a,inner),(b,inner),(b,outer),(a,outer)]],color,normal)
        for angle,r1,r2,w,d in [(i*pi/6,1.78,2.06,.064,.113) for i in range(12)]+[(-1.05,-.20,1.21,.075,.132),(1.05,-.18,1.66,.047,.145)]:
            self.poly([point(angle,r,t,d) for r,t in [(r1,-w),(r2,-w),(r2,w),(r1,w)]],IRON,normal)

    def bell(self,obj):
        rings=[(.08,.1),(.84,.1),(.84,.21),(.67,.32),(.54,1.00),(.34,1.32),(.15,1.40),(.10,1.55)]
        for j in range(32):
            a,b=j*pi/16,(j+1)*pi/16
            def p(t,rz):
                r,z=rz
                return obj["u"]+r*cos(t),obj["v"]+r*sin(t),obj["底"]+z
            for i,(l,r) in enumerate(zip(rings,rings[1:])):
                self.poly([p(a,l),p(b,l),p(b,r),p(a,r)],GOLD if i in (1,4) else "795437",[cos(a),sin(a),r[0]-l[0]])
        self.extrude(sh.box(-.13,7.37,.13,7.63),31.34,33.2,IRON)

    def array(self):
        return np.asarray(self.faces,"<f4")

    def station(self,h):
        # The design's final group is at level zero. Its platform apertures
        # are cut by large_plan. Never cover the three live track centre lines.
        for i,v in enumerate(h["体量"]):
            a,b,c,d=v["范围"]
            top=v["顶"]
            rise=v["屋顶"]["升高"]
            u,w=(a+c)/2,(b+d)/2
            if i<3:
                # Hips meet at the ridge, with sloping end faces.
                rr=min((d-b)*.5,(c-a)*.5)
                left,right=(a+rr,w,top+rise),(c-rr,w,top+rise)
                points=[(a,b,top),(c,b,top),(c,d,top),(a,d,top)]
                for j,extras in enumerate([[right,left],[right],[left,right],[left]]):
                    self.poly([points[j],points[(j+1)%4],*extras],"59636e",[0,0,1])
            if i==3:
                shape=sh.box(a,b,c,d)
                self.extrude(shape-shape.buffer(-.28,join_style="mitre"),9.2,top,STONE)
                self.extrude(shape,top-.12,top,"7c948a")
                for j in range(32):
                    for k in range(9):
                        def p(l,m):
                            angle=l*pi/16
                            t=m*pi/18
                            return (u+6.5*cos(t)*cos(angle),w+7.5*cos(t)*sin(angle),top+rise*sin(t))
                        self.poly([p(j,k),p(j+1,k),p(j+1,k+1),p(j,k+1)],"6f8a86" if j%4 else "617975",[0,0,1])
            if i==4:
                for outer in (b,d):
                    self.poly([(a,outer,top),(c,outer,top),(c,w,top+rise),(a,w,top+rise)],"8aa8b5",[0,0,1])
                    for x in np.linspace(a+.3,c-.3,17):
                        self.poly([(x-.085,outer,top+.04),(x+.085,outer,top+.04),(x+.085,w,top+rise+.04),(x-.085,w,top+rise+.04)],"5f7a72",[0,0,1])
        for obj in h["外面的东西"]:
            typ=obj["东西"]
            if typ=="柱":
                shape=sh.Point(obj["u"],obj["v"]).buffer(obj["半径"],quad_segs=4)
                self.extrude(shape,0,obj["高"],"5f7a72")
            if typ=="杆":
                x,y,z=obj["起点"]
                xx,yy,h1=obj["终点"]
                if x==xx and y==yy:
                    self.extrude(sh.Point(x,y).buffer(obj["半径"],quad_segs=3),z,h1,"5f7a72")
            if typ=="栏杆":
                x,y=obj["起点"]
                end=obj["终点"][1]
                intervals=[(y,end)]
                if x<46:
                    intervals=[(y,15.5),(17.3,25.8),(27.6,42.6),(44.4,end)]
                for lo,hi in intervals:
                    for post in np.linspace(lo,hi,math.ceil((hi-lo)/1.2)+1):
                        self.extrude(sh.box(x-.036,post-.036,x+.036,post+.036),5.4,6.55,"5f7a72")
                    for high in (5.94,6.55):
                        self.extrude(sh.box(x-.044,lo,x+.044,hi),high-.065,high,"5f7a72")
            if typ=="露天直跑楼梯":
                a,b,c,d=obj["范围"]
                for side in [b,d]:
                    for i in range(9):
                        pos=a+.1+i*(c-a-.2)/8
                        level=obj["升高"]*(pos-a)/(c-a)
                        self.extrude(sh.box(pos-.027,side-.027,pos+.027,side+.027),level,level+1.10,"5f7a72")
                    for rail in (1.06,.53):
                        for offset in [-.02,.02]:
                            self.poly([(a,side+offset,rail),(c,side+offset,rail+5.4),(c,side+offset,rail+5.47),(a,side+offset,rail+.07)],"5f7a72",[0,offset,0])
                for step in range(32):
                    low=a+(c-a)*step/32
                    high=a+(c-a)*(step+1)/32
                    h1=obj["升高"]*(step+1)/32
                    self.extrude(sh.box(low,b,high,d),h1-.31,h1,"897258")

    def cathedral(self,h):
        for prop in h["里面的东西"]:
            if prop["东西"]!="一排拱":continue
            u,v=prop["起点"]
            end=prop["终点"][1]
            n=prop["数"]
            radius=(end-v)/n/2
            for j in range(n):
                m=v+(2*j+1)*radius
                for i in range(20):
                    a,b=i*pi/20,(i+1)*pi/20
                    for side in [-1.,1.]:
                        def crown(angle,r):
                            return (u+side*.30,m+r*cos(angle),prop["高"]-radius+r*sin(angle))
                        self.poly([crown(a,radius),crown(b,radius),crown(b,radius-.40),crown(a,radius-.40)],
                                  STONE,[side,0,0])
        # Transept and nave meet below the four pitched surfaces. Do not
        # cap the stair tower with either roof or the gallery's stonework.
        self.extrude(sh.box(4.45,0,12.45,8)-sh.box(5.1,.65,11.8,7.35),5,27,STONE)
        tower=sh.box(-10.55,.25,-2.55,8.25)
        self.extrude(tower-tower.buffer(-.65,join_style="mitre"),26.5,27,TRIM)
        nave=sh.box(-8.5,0,8.5,42)
        cross=sh.box(-17.15,18.05,18.85,30.05)
        ring=nave|cross
        self.extrude((ring-ring.buffer(-.52,join_style="mitre"))-tower-sh.box(4.45,0,12.45,8),12.2,13,TRIM)
        for i,block in enumerate(h["体量"]):
            x,y,u,v=block["范围"]
            top=block["顶"]
            m,n=(x+u)/2,(y+v)/2
            z=top+block["屋顶"]["升高"]
            if i>=2:
                edge=[(x,y,top),(u,y,top),(u,v,top),(x,v,top)]
                for a,b in zip(edge,edge[1:]+edge[:1]):
                    self.poly([a,b,(m,n,z)],ROOF,[0,0,1])
                self.extrude(sh.box(x-.1,y-.1,u+.1,v+.1),top-.21,top,TRIM)
                continue
            # Subtract the tower footprints, so no eaves cross upper rooms.
            for sign in [-1,1]:
                a,b=(x,m) if sign==-1 else (m,u)
                if i==0:
                    shape=sh.box(a,y,b,v)-tower-sh.box(4.45,0,12.45,8)
                else:
                    shape=sh.box(x,y,u,n) if sign==-1 else sh.box(x,n,u,v)
                def roof(cx,cy):
                    return z-(z-top)*(abs(cx-m)/(u-m) if i==0 else abs(cy-n)/(v-n))
                for tri in sh.constrained_delaunay_triangles(shape).geoms:
                    self.poly([(px,py,roof(px,py)) for px,py in tri.exterior.coords[:3]],"7d5a42",[0,0,1])
            if i==0:
                for side in [y,v]:
                    self.poly([(x,side,top),(u,side,top),(m,side,z)],STONE,[0,side-n,0])
            else:
                for side in [x,u]:
                    self.poly([(side,y,top),(side,v,top),(side,n,z)],STONE,[side-m,0,0])

    def leaf(self,gate):
        _,x,y,z,c,s,w,h,*_=gate
        loc=(np.array([x,y,z])-self.origin)@self.rot.T
        along=np.array([c,0,s])@self.rot.T
        front=np.array([-s,0,c])@self.rot.T
        def box(u,v,du,dv,z0,z1,paint):
            shape=sh.Polygon([(loc+along*i+front*j)[:2]for i,j in [(u,v),(u+du,v),(u+du,v+dv),(u,v+dv)]])
            self.extrude(shape,z0,z1,paint)
        for sign in [-1,1]:
            mid=sign*w*.25
            half=w*.25-.02
            box(mid-half,-.18,2*half,.09,.03,h-.025,"714929")
            for height in [.34,1.98,h-.41]:
                box(mid-half,-.09,2*half,.032,height,height+.087,"95603c")
            for x0 in [mid-half,mid+half-.085]:
                box(x0,-.09,.085,.035,.04,h-.05,"845632")
            box(sign*.17-.035,-.054,.07,.085,.93,1.24,GOLD)
        return self.array()


class OldHome(old.ib.Home):
    def guard(self,line):
        # F2 is set back 0.65 m. The default half-width guard for its
        # opening ends exactly on the centre of the return flight below.
        # Terminate it at the actual divider instead, preserving every tread.
        if self.h["编号"]==82 and self.z==9 and line==[(-5.75,3.4),(-4.5,3.4)]:
            line=[(-5.75,3.4),(-5.15,3.4)]
        super().guard(line)


def layout(h):
    h=old.lp.normalize(h,"oldcity")
    key=str(h["编号"])
    pos=h["位置"]
    x,z=pos["门面正中"]
    c,s=pos["往右"]
    level=pos["一楼地板海拔"]
    h["里面的东西"]=[o for o in h["里面的东西"] if o["东西"]=="栏杆"]
    for floor in h["里面"]:
        floor["墙色"]=old.WALLS.get(floor["墙色"],floor["墙色"])
        floor.pop("护墙板",None)
        for room in floor["房间"]:
            room.pop("地面",None)
            room.pop("吊灯",None)
            room["天花"]=None
        for col in floor.get("柱",[]):
            col["料"]={"wood":"v:#a97c4e","stone":"#"+old.WALLS["sto"],"iron":"m:#60666a"}[col["料"]]
    model=OldHome(h,"oldcity")
    payload,counts=model.export()
    flights,n,issues=old.steps.inspect(payload)
    if issues:
        assert set(issues)=={"foot"}
        payload=old.steps.extend(payload,"oldcity",key)
        assert old.steps.inspect(payload)==(flights,n,[])
    bounds=sh.union_all([footprint(q) for q in h["体量"]]).bounds
    record=[key,x,level,z,c,s,h["深"],h["宽"],0,0,len(payload),*counts,*bounds]
    doors=[]
    for u,v,a,q,style in old.entry.doors(h):
        b=math.radians(a)
        doors.append([key,x+u*c+v*s,level,z+u*s-v*c,c*cos(b)+s*sin(b),s*cos(b)-c*sin(b),
                      float(q["宽"]),float(q["高"]),style])
    return record,doors,zlib.compress(payload,4)


def bake(out, ids):
    walk.REV=REV
    old.KEYS=tuple(map(str,ids))
    old.WALLS["cb"]="d4c5af"
    db=walk.Source()
    designs={h["编号"]:h for h in db.read("旧城区/房子设计/大房子/大房子.json")}
    db.close()
    body=bytearray()
    records=[]
    gates=[]
    meshes={}
    owners={}
    for key in ids:
        h=designs[key]
        rec,group,b=layout(copy.deepcopy(h))
        if key==91:
            assert rec[11]==4 and h["里面"][-1]["地板高"]==0.
            rec[11]=3
        rec[8:10]=len(body),len(b)
        body.extend(b)
        records.append(rec)
        frame=Frame(h)
        frame.body(h)
        if key==83:frame.cathedral(h)
        if key==91:frame.station(h)
        pieces=[(-1,frame.array())]
        for gate in group:
            slide=not gate[-1].startswith("没有门扇")
            if slide:pieces.append((len(gates),Frame(h).leaf(gate)))
            gates.append([*gate[:-1],3 if slide else 0])
        meshes[key]=pieces
        for part in h["地图编号"]:
            if part!=16609:owners[part]=key  # independent WC, already streamed
    old.write(out/old.LOC,old.pack(records,body))
    changes={}
    raw=json.loads((old.entry.base/"oldcity/houses.json").read_bytes())
    for i,stream in enumerate(raw["streams"]):
        path=f"town/oldcity/houses{i:02}.bin"
        with (Path("game")/path).open("rb") as fp:
            for kind,key in stream:
                offset=fp.tell()
                size=int.from_bytes(fp.read(4),"little")
                fp.seek(offset)
                for j in range(4):old.entry.places.read(fp,False)
                if key not in owners:continue
                changes[path,offset]=([0,size//36],meshes.pop(key) if kind=="Stone" and key in meshes else [])
    assert not meshes
    old.write(out/old.ENTRY,encode(gates,changes))


def apply(out,ids):
    shard=out/"shard"
    bake(shard,ids)
    patch=old.region(Path("game"),shard)
    # All five tower storeys must remain loaded through the bell deck.
    areas=out/"game"/old.AREAS
    old.write(areas,patch[old.AREAS])
    (step,index),data=old.read(areas)
    record=index["oldcity"]
    start,length=record[6:8]
    count=record[9]-len(ids)
    cells=json.loads(zlib.decompress(data[start:start+length]))
    for c in cells:
        if 82 in ids and count+ids.index(82) in c[4]:c[3]=max(c[3],83.2+34)
    src=json.dumps(cells,separators=(',',':')).encode()
    enc=zlib.compress(src,6)
    record[7:9]=len(enc),len(src)
    record[4]=max(c[3] for c in cells)
    for district in index.values():
        if district[6]>start:district[6]+=len(enc)-length
    patch[old.AREAS]=old.pack([step,index], data[:start]+enc+data[start+length:])
    # 82 is open, so its three through-arches have no moving leaf.
    ledger=json.loads(patch[old.LEDGER])
    item,=[r for r in ledger if r[0]=="oldcity"]
    if 82 in ids:item[2]-=3
    if 91 in ids:item[2]-=1
    patch[old.LEDGER]=(json.dumps(ledger,indent=1)+"\n").encode()
    for file,b in patch.items():old.write(out/"game"/file,b)
    old.routes(out/"game",out)
    return patch


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("--ids",nargs="+",type=int,choices=(82,83,91),default=[82,83,91])
    parser.add_argument("--shard-only",action="store_true",help="Rebuild only new payloads; safe on an already merged game")
    args=parser.parse_args()
    if args.shard_only:
        bake(args.work/"shard",args.ids)
    else:
        apply(args.work,args.ids)
