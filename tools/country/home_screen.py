"""Prepare design footprints for district-by-district walk and ground tests."""
import csv
import json
import sys
import math
import subprocess
from pathlib import Path

BASE="docs/design/world/codex/"
HOLD={"南灯村","风草村","风沙驿","苔径口","椰影岛","忘归谷"}
FILES=["房子.geojson","房子高度.json","道路高度.json","地块.geojson","停车和过马路.json","路面.geojson"]


def extract(revision,folder):
    folder.mkdir(parents=True,exist_ok=True)
    tree=subprocess.check_output(["git","-c","core.quotepath=false","ls-tree","-r","--name-only",revision,BASE]).decode().splitlines()
    areas=[p[len(BASE):].split("/")[0] for p in tree if p.endswith("/地图/房子.geojson")]
    with subprocess.Popen(["git","cat-file","--batch"],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as git:
        def copy(name,path):
            git.stdin.write((revision+":"+BASE+name+"\n").encode())
            git.stdin.flush()
            row=git.stdout.readline().split()
            if row[-1]==b"missing":
                return
            buf=git.stdout.read(int(row[-1]))
            assert git.stdout.read(1)==b"\n"
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(buf)
        for area in areas:
            for file in FILES:
                if area in HOLD and file!="房子.geojson":
                    continue
                copy(area+"/地图/"+file,folder/area/file)
        for title in ["往后退的住家.csv","台阶压到人行道的房子.csv"]:
            copy("共用/"+title,folder/title)
        for path in tree:
            name=path[len(BASE):]
            if name.startswith("城外/格子/") and name.endswith("/房子.geojson"):
                area=name.split("/")[2]
                for file in ["房子.geojson","房子高度.json","路面.geojson","地块.geojson"]:
                    copy("城外/格子/"+area+"/"+file,folder/("城外"+area)/file)
            if name in ["贝壳岛/新平面.json","城外/房子/南角/房子/南角.json",
                        "城外/房子/散屋/大房子.json","城外/房子/三间小车坊/大房子.json"]:
                copy(name,folder/name)
        git.stdin.close()
    (folder/"regions.json").write_text(json.dumps(areas,ensure_ascii=False),encoding="utf8")

from collections import defaultdict, Counter
from shapely import STRtree, make_valid
from shapely.geometry import Point, Polygon, shape
from shapely.ops import nearest_points

def read(p):
    return json.loads(p.read_bytes())


def read_list(p):
    return read(p)["features"] if p.exists() else []


def samples(g,n=16):
    ring=g.exterior if g.geom_type=="Polygon" else g.convex_hull.exterior
    return [list(ring.interpolate(i/n,normalized=True).coords[0]) for i in range(n)]


def segment(a,b):
    return [[x+(y-x)*i/8 for x,y in zip(a,b)] for i in range(9)]


def catalog(folder):
    result={}
    groups=read(folder/"regions.json")+sorted(p.parent.name for p in folder.glob("城外*/房子.geojson"))
    for a in groups:
        for f in read_list(folder/a/"房子.geojson"):
            p=f["properties"]
            key=str(p["id"])
            owner={"欧洲旧城区":"旧城区","麦丘":"麦丘村"}.get(p.get("place"),p.get("place"))
            if key not in result or owner==a:
                result[key]=(a,f)
    return result


def prepare(folder):
    inventory=catalog(folder)
    axes=read(folder/"axes.json")
    shells={str(h["旧编号"]):h for h in read(folder/"贝壳岛/新平面.json")["改房子"]}
    records={}
    by_area=defaultdict(list)
    for key,(a,f) in inventory.items():
        p=f["properties"]
        reason=""
        if a in HOLD:reason="地区"
        elif a=="小叶镇" and p.get("street")=="站前街":reason="站前街"
        elif p["kind"]=="station" and a not in ["樱花小镇","小叶镇","森林小镇","海边小镇"]:reason="车站"
        records[key]=[a,p["kind"],p.get("name") or p.get("use",""),reason]
        if not reason:by_area[a].append((key,f))
    with (folder/"samples.jsonl").open("w",encoding="utf8") as dst:
        def save(area,rows):
            dst.write(json.dumps([area,rows],ensure_ascii=False)+"\n")
        for a,items in by_area.items():
            levels={str(r[0]):r[1] for r in read(folder/a/"房子高度.json")["房子"]}
            sidewalks=STRtree([make_valid(shape(k["geometry"])) for k in read_list(folder/a/"路面.geojson")
                               if k["properties"].get("material") in ["人行道石板","步道红砖"]])
            lots=defaultdict(list)
            for k in read_list(folder/a/"地块.geojson"):
                kind=k["properties"].get("kind","")
                group="车道" if kind.startswith("dv") else "院" if kind in ("yard","court","court_d","garden","jgarden","snowlot","sandlot") else "停车场" if kind=="parking" else None
                if group:lots[group].append(make_valid(shape(k["geometry"])))
            trees={k:STRtree(v) for k,v in lots.items()}
            rows=[]
            for key,f in items:
                p=f["properties"]
                geo=make_valid(shape(f["geometry"]))
                door=p.get("door")
                if a=="贝壳岛" and key in shells:
                    geo=make_valid(Polygon(shells[key]["边"]))
                    door=shells[key]["门"]
                center=geo.centroid
                point=Point(door) if door else center
                match=axes.get(key,[])
                axis=min(match,key=lambda r:point.distance(Point(r[1:3]))) if match else None
                probe=Point(axis[1:3]) if axis else point
                rings=[samples(geo.buffer(1.5,join_style=2)),[],[],[]]
                distance=None
                if len(sidewalks):
                    walk=sidewalks.geometries[sidewalks.nearest(point)]
                    distance=geo.distance(walk)
                    if (door or axis) and probe.distance(walk)<18:
                        rings[1]=segment(probe.coords[0],nearest_points(probe,walk)[1].coords[0])
                for j,k in enumerate(["院","车道"],2):
                    tree=trees.get(k)
                    if not tree:continue
                    idx=tree.nearest(point)
                    lot=tree.geometries[idx]
                    if lot.distance(point)<=8:
                        rings[j]=samples(lot,12)
                records[key]+=[levels.get(key),distance,axis[3] if axis else None,
                               point.distance(probe) if axis and door else None,
                               round(center.x,2),round(center.y,2)]
                rows.append([key,rings])
            # Each paved car park/driveway is also screened once, independently of ownership.
            for kind in ["停车场","车道","院"]:
                for i,g in enumerate(lots[kind]):
                    if g.area<1:continue
                    rows.append([kind+str(i),[samples(g)]])
            save(a,rows)
        parking=defaultdict(list)
        for i,(slug,offset,model,x,y,z,u,v) in enumerate(read(folder/"street.json")):
            if slug in ("coconut","lantern","moss","windgrass","sandpost"):continue
            pts=[[x+u*s-v*t,z+v*s+u*t] for s,t in [(-1.2,-.7),(-1.2,.7),(1.2,.7),(1.2,-.7)]]
            parking[slug].append(["车"+str(i),[pts]])
        for slug,rows in parking.items():save(slug,rows)
    (folder/"catalog.json").write_text(json.dumps(records,ensure_ascii=False),encoding="utf8")

def rural(folder):
    # Two train workshops have opposite-handed design axes. Keep them
    # pending rather than inventing or mirroring their approach vectors.
    import outland_walk
    temp=folder/"rural"
    for name in ["散屋","三间小车坊"]:
        f=Path("城外/房子")/name/"大房子.json"
        (temp/f).parent.mkdir(parents=True,exist_ok=True)
        entries=[h for h in read(folder/f) if h["编号"] not in (1966,1972)]
        (temp/f).write_text(json.dumps(entries),encoding="utf8")
    outland_walk.main(temp,folder)

def views(folder,area,slug):
    axes=read(folder/"axes.json")
    levels={r[0]:r[1] for r in read(folder/area/"房子高度.json")["房子"]}
    poses={}
    for f in read(folder/area/"房子.geojson")["features"]:
        p=f["properties"]
        key=str(p["id"])
        if p.get("street")=="站前街" or (p.get("place",area)!=area and p.get("place") not in ["麦丘","欧洲旧城区"]):continue
        center=shape(f["geometry"]).centroid
        x,z=p.get("door",[center.x,center.y])
        candidates=[r for r in axes.get(key,[]) if r[0]==slug]
        if candidates:
            _,x,z,y,tx,tz,_=min(candidates,key=lambda r:math.hypot(x-r[1],z-r[2]))
            u,v=-tz,tx
        else:
            y=levels[p["id"]]
            u,v=x-center.x,z-center.y
            d=math.hypot(u,v)
            u,v=(u/d,v/d) if d else (0,1)
        if (x-center.x)*u+(z-center.y)*v<0:u,v=-u,-v
        poses[key+"f"]=[x+u*7+v*1.8,y+1.7,z+v*7-u*1.8,x,y+2.45,z,63]
        if candidates:poses[key+"i"]=[x-u*1.05,y+1.58,z-v*1.05,x-u*4,y+1.22,z-v*4,75]
        poses[key+"y"]=[center.x+u*11-v*6,y+13,center.y+v*11+u*6,center.x+u*3,y,center.y+v*3,72]
    (folder/(slug+".views")).write_text(json.dumps(poses),encoding="utf8")

def repeat_snow(folder):
    old=read(folder/"snowgate.views")
    poses={}
    for key in ["12025","12026","12027","12028","12032","12034","12035","12037","12041","12029","2391","2164"]:
        x,y,z,u,h,v,fov=old[key+"f"]
        poses[key+"near"]=[u+(x-u)*.42,y,v+(z-v)*.42,u,h-.6,v,78]
    x,y,z,u,h,v,fov=old["2162i"]
    poses["2162return"]=[u,h+.12,v,x,y,z,84]
    poses["2162left"]=[u,h+.12,v,x+4*(z-v),y,z-4*(x-u),84]
    poses["2162right"]=[u,h+.12,v,x-4*(z-v),y,z+4*(x-u),84]
    (folder/"snow2.views").write_text(json.dumps(poses),encoding="utf8")

def near_snow(folder):
    axes=read(folder/"axes.json")
    poses={}
    for key in ["12025","12026","12027","12028","12019","12020","12036","12044","2312"]:
        _,x,z,y,c,s,_=axes[key][0]
        poses[key+"door"]=[x-1.48*s,y+1.56,z+1.48*c,x,y+1,z,84]
        poses[key+"back"]=[x-.84*s,y+1.56,z+.84*c,x-4*s,y+1,z+4*c,84]
    poses["12031ground"]=[6810.8,29.1,1206.3,6813.6,27.15,1208.76,70]
    poses["12031roof"]=[6814,44,1209,6813.6,27.15,1208.76,62]
    (folder/"snow3.views").write_text(json.dumps(poses),encoding="utf8")


def details(folder):
    axes=read(folder/"axes.json")
    poses={}
    for key in ["3542","3543","3544","3548","3549","3559","11547","11562","12563","11466","12715","2257","259","11059","11063","11066","11082"]:
        for i,(_,x,z,y,c,s,_) in enumerate(axes.get(key,[])):
            label=key+"_"+str(i)
            poses[label+"outside"]=[x-5*s+c,y+1.7,z+5*c+s,x,y+1.65,z,67]
            poses[label+"above"]=[x-7*s,y+18,z+7*c,x,y,z,74]
            poses[label+"inside"]=[x+s,y+1.6,z-c,x+4*s,y+1.2,z-4*c,76]
    (folder/"focus.views").write_text(json.dumps(poses),encoding="utf8")


def scans(folder):
    for path in sorted(folder.glob("*.rows")):
        for line in path.read_text(encoding="utf8").splitlines():
            yield json.loads(line)


def mismatch(r,axes):
    return min((math.dist([r[3],r[5],r[4]],p[1:4]) for p in axes.get(r[1],[]) if p[0]==r[0]),default=None)


def prior():
    records={}
    for f in ["crossing.csv","retry.csv"]:
        with (Path("docs/design/godot3d/folio174")/f).open(encoding="utf-8-sig") as fp:
            for r in csv.DictReader(fp):
                records[r["编号"]]=r
    return records


def queue(folder):
    axes=read(folder/"axes.json")
    catalog=read(folder/"catalog.json")
    old=prior()
    subjects={k for k,r in old.items() if r["结果"]!="直穿通过"}
    for r in scans(folder):
        if r[2]!="pass" or (mismatch(r,axes) or 0)>.1 or r[0]=="snowgate":
            subjects.add(r[1])
    tasks=[]
    for k in sorted(subjects):
        if k not in catalog or catalog[k][3]:continue
        row=catalog[k]
        for i,pos in enumerate(axes.get(k,[])):
            tasks.append([row[0],k+"#"+str(i),0,0,row[2],row[7],None,pos])
    for r in scans(folder):
        k=r[1]
        if r[0]=="outland" and r[2]!="pass" and k in catalog and not catalog[k][3]:
            tasks.append([catalog[k][0],k+"#land"+str(len(tasks)),0,0,"",None,None,
                          [r[0],r[3],r[5],r[4],r[6],r[7],r[8]]])
    tasks.sort(key=lambda r:(r[0],r[7][1],r[7][2],r[1]))
    (folder/"queue.json").write_text(json.dumps(tasks),encoding="utf8")
    print(len(tasks),"connected transects")

def write(path,headers,rows):
    with path.open("w",encoding="utf8",newline="") as out:
        dst=csv.writer(out,lineterminator="\n")
        dst.writerow(headers.split())
        dst.writerows(rows)


def num(x):
    return round(x,3) if x is not None else ""


def slope(pts,levels):
    if not pts:return None
    return max(abs(levels[i]-levels[i-1])*100/math.dist(p,pts[i-1])
               for i,p in enumerate(pts) if math.dist(p,pts[i-1])>.01)


def report(folder,dest):
    dest.mkdir(parents=True,exist_ok=True)
    axes=read(folder/"axes.json")
    data=read(folder/"catalog.json")
    old=prior()
    rooms=defaultdict(list)
    for f in ["rooms","extra"]:
        for line in (folder/(f+".jsonl")).read_text(encoding="utf8").splitlines():
            r=json.loads(line)
            if r[0]=="outland" and r[1] in rooms:continue
            rooms[r[1]].append(r)
    routes=defaultdict(list)
    failures=[]
    for r in scans(folder):
        k=r[1]
        if k in data and data[k][3]:continue
        routes[k].append(r)
        delta=mismatch(r,axes)
        if r[2]!="pass" or (delta or 0)>.10 or r[14] in ["open","unlocated"] or k not in data:
            failures.append([k,r[0],*map(num,r[3:6]),r[14],r[2],r[13],r[15],num(delta)])
    write(dest/"routes.csv","编号 区域 X Y Z 类型 批测 碰撞层 路线 偏离当前门位米",failures)
    connected={}
    for filename in ["crossing.csv","retry.csv"]:
        with (folder/filename).open(encoding="utf-8-sig") as f:
            for r in csv.reader(f):
                if r[1]!="编号":connected[r[1]]=r
    assert len(connected)==len(read(folder/"queue.json"))
    live=defaultdict(list)
    for k,r in connected.items():live[k.split("#")[0]].append(r[-1])
    write(dest/"live.csv","地区 编号及入口 区域 X Z 门宽 周边载入 正向 反向 最大单步 碰撞物 结果",
          [[*r[:2],*r[8:]] for r in connected.values()])
    shells={}
    details=[]
    for line in (folder/"shell.jsonl").read_text(encoding="utf8").splitlines():
        k,code,x,y,z,name,a,b=json.loads(line)
        assert k in data and k not in shells
        shells[k]="直穿通过" if min(a[0],b[0])>=1.9 and max(a[3],b[3])<=15 else "短程待查"
        details.append([k,code,name,*map(num,[x,y,z,*a,*b]),shells[k]])
    write(dest/"island.csv","地图编号 游戏编号 用途 X Y Z 进入米 上升 侧移 离地帧 离开米 上升 侧移 离地帧 结果",details)
    assert len(shells)==sum(r["id"]>0 for r in read(Path("game/shell/pearl.json"))["buildings"])
    surfaces={}
    parcels=[]
    parked=read(folder/"street.json")
    with (folder/"levels.jsonl").open(encoding="utf8") as src,(folder/"samples.jsonl").open(encoding="utf8") as f:
        for line in f:
            a,batch=json.loads(line)
            for k,rings in batch:
                name,key,*heights=json.loads(next(src))
                assert (a,k)==(name,key) and list(map(len,rings))==list(map(len,heights))
                points=rings[0]
                h=heights[0]
                if k.isdigit():
                    pad,walk,yard,drive=heights
                    reverse=sum(abs(x-y) for x,y in zip(walk,walk[1:]))-abs(walk[-1]-walk[0]) if walk else None
                    surfaces[k]=[max(pad)-min(pad),max(pad)-data[k][4],reverse/2 if walk else None,
                                 slope(rings[2],yard),slope(rings[3],drive)]
                else:
                    if k.startswith("车道"):kind="车道"
                    elif k.startswith("停车场"):kind="停车场"
                    elif k.startswith("院"):kind="院"
                    else:kind="停放点"
                    peak=slope(points,h)
                    car=parked[int(k[1:])] if kind=="停放点" else None
                    xy=car[3:6:2] if car else points[0]
                    limit={"车道":10,"停车场":2,"院":3,"停放点":2}[kind]
                    parcels.append([a,k,kind,*map(num,xy),car[2] if car else "",num(max(h)-min(h)),num(peak),limit,int(peak>limit)])
        assert not src.readline()
    write(dest/"surfaces.csv","地区 索引 类型 采样X 采样Z 车型 底地极差米 底地采样坡度百分比 筛查线 超线",parcels)
    by_area=defaultdict(Counter)
    from shutil import copyfile
    for name in ("paving","shells"):
        copyfile(folder/(name+".csv"),dest/(name+".csv"))
    with (dest/"shells.csv").open(encoding="utf8") as fp:
        shell_source={r["编号"]:r["来源"] for r in csv.DictReader(fp)}
    walks={}
    with (dest/"paving.csv").open(encoding="utf8") as fp:
        for q in csv.DictReader(fp):
            if q["类型"]=="人行道":walks[q["编号"]]=q["起伏米"] or "样点不足"
    viewed=set()
    for slug in ["focus","snowgate"]:
        poses=read(folder/(slug+".views"))
        for label in poses:
            if not (folder/slug/(label+".jpg")).is_file():raise FileNotFoundError(label)
            viewed.add(label.split("_")[0] if slug=="focus" else label[:-1])
    headers="地区 编号 类别 名称或用途 暂缓 中心X 中心Z 设计标高 图上距步道 图门偏差 门底 批测门数 批测未过 替代线数 门位待校 室内包 家具识别数 异常变换 复测 旧清单 旧直穿 基地极差 基地最高减地板 往返起伏 邻院坡度 邻车道坡度 外壳定位 人行道起伏米 取景"
    listing=[]
    for k,r in sorted(data.items(),key=lambda item:(item[1][0],int(item[0]))):
        a,kind,title,hold=r[:4]
        group="城外" if a.startswith("城外") else a
        c=by_area[group]
        c["建筑"]+=1
        if hold:
            c["暂缓"]+=1
            listing.append([a,k,kind,title,hold]+[""]*(len(headers.split())-5))
            continue
        floor,dist,base,offset,x,z=r[4:]
        real=[q for q in routes[k] if q[14] not in ["open","unlocated"]]
        failed=sum(q[2]!="pass" for q in real)
        stale=sum((mismatch(q,axes) or 0)>.1 for q in real)
        test=live[k] or ([shells[k]] if k in shells else [])
        entry="待载入" if "载入待核" in test else "待查" if any(q!="直穿通过" for q in test) else "直穿通过" if test else ""
        screen=surfaces[k]
        code=old.get(k,{})
        label="+".join(j for j in ["退距","台阶"] if code.get(j)=="1")
        assets=sum(q[3] for q in rooms[k]) if rooms[k] else None
        visual="多角取景" if k in viewed else ""
        listing.append([a,k,kind,title,hold,x,z,floor,num(dist),num(offset),num(base),len(real),failed,
                        len(routes[k])-len(real),stale,len(rooms[k]),assets,sum(q[4] for q in rooms[k]),entry,label,
                        code.get("结果",""),*map(num,screen),shell_source[k],walks.get(k,""),visual])
        flags={"测过门":bool(real) or k in shells,"批测门未过":failed>0,"门位待校":stale>0,
               "无实门测线":not real and k not in shells,"有室内包":bool(rooms[k]),"家具未识别":assets==0,
               "直穿复测":bool(test),"复测待查":entry in ("待查","待载入"),"底地差超15厘米":screen[0]>.15,
               "有邻步道测线":screen[2] is not None,"起伏超5厘米":(screen[2] or 0)>.05,"静态外壳未确定":shell_source[k]=="未确定",
               "步道完整测线":k in walks and walks[k]!="样点不足",
               "步道起伏超5厘米":k in walks and walks[k]!="样点不足" and float(walks[k])>.05,
               "多角取景":bool(visual)}
        c.update({key:int(v) for key,v in flags.items()})
    assert all(len(x)==len(headers.split()) for x in listing)
    write(dest/"homes.csv",headers,listing)
    columns=["建筑","暂缓",*flags]
    write(dest/"regions.csv","地区 "+" ".join(columns),[[area,*[c[k] for k in columns]] for area,c in by_area.items()])
    assert len(listing)==len(data) and len(surfaces)==sum(not row[3] for row in data.values())
    print(sum(by_area.values(),Counter()))
    print("Live",Counter(r[-1] for r in connected.values()),"Island",Counter(shells.values()))
    print("Terrain",Counter((r[2],r[-1]) for r in parcels))

if __name__=="__main__":
    cmd,work,*args=sys.argv[1:]
    folder=Path(work)
    if cmd=="extract":extract(args[0],folder)
    elif cmd=="rural":rural(folder)
    elif cmd=="prepare":prepare(folder)
    elif cmd=="views":views(folder,*args)
    elif cmd=="more":repeat_snow(folder)
    elif cmd=="near":near_snow(folder)
    elif cmd=="focus":details(folder)
    elif cmd=="queue":queue(folder)
    elif cmd=="report":report(folder,Path(args[0]))
    else:raise ValueError(cmd)
