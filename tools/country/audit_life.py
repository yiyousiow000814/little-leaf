"""Reconcile H3 against fixed git objects. Reads neither a design checkout nor the live game."""
import csv, io, json, re, struct, subprocess, zlib
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = "docs/design/godot3d/homes/"
SPEC = "docs/design/world/codex/"
MAP = "e3ac664ec3fbb3d96a22d63b2249e707f51d8e19"
GAME = "3c06156ad4a49422c8a6976bf5ba73fe72da700b"


def git(*args):
    return subprocess.check_output(["git", "-c", "core.quotepath=false", *args], cwd=ROOT).decode()


def blobs(rev, prefix):
    return {k[len(prefix):]: v.split()[2] for v, k in
            (line.split("\t", 1) for line in git("ls-tree", "-r", rev, prefix).splitlines())}


class Reader:
    def __init__(self):
        self.proc = subprocess.Popen(["git", "cat-file", "--batch"], cwd=ROOT,
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        self.maps = blobs(MAP, SPEC)
        self.game = blobs(GAME, "game/town/")
        self.docs = blobs(GAME, BASE)

    def raw(self, sha):
        self.proc.stdin.write((sha + "\n").encode())
        self.proc.stdin.flush()
        header = self.proc.stdout.readline().split()
        payload = self.proc.stdout.read(int(header[2]))
        assert self.proc.stdout.read(1) == b"\n"
        return payload

    def spec(self, path):
        return json.loads(self.raw(self.maps[path]))

    def rows(self, path):
        return list(csv.reader(io.StringIO(self.raw(self.docs[path]).decode("utf-8-sig"))))[1:]

    def close(self):
        self.proc.stdin.close()
        self.proc.stdout.close()
        self.proc.wait()


def designs(db):
    groups = defaultdict(list)
    for path in db.maps:
        if not re.fullmatch(r'[^/]+/(?:里面/[^/]+|房子设计/(?:房子/[^/]+|(?:公共房子/|大房子/)?(?:公共房子|大房子|大型建筑)))\.json', path):
            continue
        area = path.split("/")[0]
        data = db.spec(path)
        for h in data.values() if isinstance(data, dict) else data:
            if not isinstance(h, dict) or "编号" not in h:
                continue
            key = area, str(h["编号"])
            if area=="星川" and h.get("名字")=="星川中央大楼":
                key=area,"1330702"
            for site in h.get("同样的还有", []):
                k=area,str(site["编号"])
                if k!=key:
                    groups[k].append((path,h.get("痕迹") or [],site))
            groups[key].append((path, h.get("痕迹") or [], h.get("位置", {})))
    return groups


def index(db, slug):
    raw = db.raw(db.game[f"interior_data/{slug}.bin"])
    n = struct.unpack_from("<I", raw)[0]
    return {row[0]: row for row in json.loads(raw[4:4+n])}


def save(name, fields, rows):
    dest = ROOT / BASE / "audit" / name
    with dest.open("w", encoding="utf-8-sig", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(fields.split())
        out.writerows(rows)


def furniture(db, slug):
    table = json.loads(db.raw(db.game[f"furnish/{slug}.json"]))
    raw = db.raw(db.game[f"furnish/{slug}.bin"])
    def lookup(key):
        if key not in table:
            return []
        start, size, n = table[key]
        data = zlib.decompress(raw[start:start+size])
        assert len(data) == n
        return json.loads(data)[0]
    return lookup


def report(db):
    groups = designs(db)
    slugs = {a:s for a,s,*_ in db.rows("wheat/traces.csv")}
    rooms = {s:index(db,s) for s in [*slugs.values(),"outland"]}
    pending = db.rows("wheat/pending.csv")
    doors = {tuple(x[:3]) for x in db.rows("wheat/doorway-pending.csv")}
    static = {tuple(x[:3]) for x in db.rows("wheat/static.csv")}
    todo = {tuple(x[:3]) for x in pending}
    # No later trace rebake or replacement of the outland rooms in this game snapshot.
    for rev, path in (("27154531","game/town/traces"),("899a0060","game/town/interior_data/outland.bin")):
        assert git("rev-parse",rev+":"+path)==git("rev-parse",GAME+":"+path)
    assert len(todo)==len(pending) and doors <= todo and not static & todo
    # Entry membership does not establish that any particular sentence was implemented.
    trace = {s:json.loads(db.raw(db.game[f"traces/{s}.json"])) for s in slugs.values()
             if f"traces/{s}.json" in db.game}
    output = []
    for a,uid,note,state,hint in pending:
        key = a,uid,note
        slug = slugs[a]
        hits = [(p,notes.index(note)+1) for p,notes,_ in groups[a,uid.partition("_")[0]] if note in notes]
        room = rooms[slug].get(uid)
        label = "保留待办" if len(hits)==1 else "来源待核"
        path, num = hits[0] if len(hits)==1 else ("","")
        output.append([a,uid,num,note,state,label,hint,int(key in doors),path,
                       room[1] if room else "",room[3] if room else "",len(trace.get(slug,{}).get(uid,[]))])
    print("district", Counter(x[5] for x in output), "outside room index",sum(x[9]=="" for x in output))
    assert all(x[5]=="保留待办" and x[9]!="" for x in output)
    save("life-town.csv","地区 编号 句序 原文 原状态 复核 旧复核建议 原305户子集 设计来源 游戏门面东 游戏门面南 同屋痕迹实例总量",output)
    source = {}
    outside = {}
    for kind in ["散屋","三间小车坊"]:
        for h in db.spec(f"城外/房子/{kind}/大房子.json"):
            uid = str(h["编号"])
            assert uid not in outside
            outside[uid] = h
            for n,note in enumerate(h.get("痕迹",[]),1):
                source[uid,str(n)] = note
    ext = json.loads(db.raw(blobs(GAME,"game/terrain/outland/")["index.json"]))
    marks = db.rows("outland/marks.csv")
    assert len(marks)==len(source) and {(r[0],r[1]):r[2] for r in marks}==source
    placed = set()
    counts = Counter()
    note_ids=defaultdict(set)
    for area,k,sentence in todo:
        note_ids[k,sentence].add(area)
    for uid,num,note,state,part,n,*_ in marks:
        assert uid in rooms["outland"]
        details = ext["details"].get(uid,{}).get(str(int(num)-1))
        if state=="静态细节":
            assert int(n)>0 and part
            placed.add((uid,num))
        elif state=="外观细节":
            assert details==part,(uid,num,details,part)
            placed.add((uid,num))
        else:
            assert not int(n) and not details
            counts[uid]+=1
        room = rooms["outland"][uid]
        # Compare matching IDs by place and note as well. Never collapse a different location.
        for a in note_ids[uid,note]:
            alt=rooms[slugs[a]].get(uid)
            assert alt and abs(alt[1]-room[1])+abs(alt[3]-room[3])>0.2
    save("life-outland.csv","编号 句序 原文 原状态 实现部分 实例数 位置 u v z 门面东 门面南 复核",
         [r+[rooms["outland"][r[0]][1],rooms["outland"][r[0]][3],
             "局部有记录" if tuple(r[:2]) in placed else "保留待办"] for r in marks])
    print("outland",len(placed),sum(counts.values()),len(counts))
    named = db.spec("共用/有名字的店/改了哪些.json")
    shop = []
    store = {}
    for d in named:
        path=d["地方"]+"/房子设计/"+d["文件"]
        records=db.spec(path)
        h,=[q for q in (records.values() if isinstance(records,dict) else records) if q["编号"]==d["编号"]]
        items=[t["型号"] for f in h["里面"]+[i["里面"] for i in h.get("旁屋",[]) if i.get("里面")]
               for room in f["房间"] for t in room.get("家具",[])+room.get("墙上",[]) if "型号" in t]
        shop.append(("分区",d["地方"],str(d["编号"]),d["名字"],items,0,path))
    for a,name in [("樱花小镇","花瓣信纸坊"),("枫林城","慢梭织布坊"),("白鹤城","一百二十片糕铺")]:
        path=f"共用/有名字的店/样板/{name}/家具和尺寸.json"
        d=db.spec(path)
        shop.append(("样板",a,str(d["id"]),name,[],len(d["items"]),path))
    for uid,a in [("20057","雪山村庄"),("20058","雪口驿"),("13330","沙漠绿洲")]:
        h=outside[uid]
        items=[t["型号"] for f in h["里面"] for t in f["家具"]]
        shop.append(("车坊",a,uid,h["名字"],items,0,"城外/房子/三间小车坊/大房子.json"))
    assert len({x[2] for x in shop})==len(shop)==48
    summary=[]
    for kind,a,uid,name,items,count,path in shop:
        slug="outland" if kind=="车坊" else slugs[a]
        if slug not in store:
            anchors=ext["anchors"] if slug=="outland" else json.loads(db.raw(db.game[f"{slug}/houses.json"]))["anchors"]
            store[slug]=anchors,furniture(db,slug)
        anchors,lookup=store[slug]
        actual=Counter(x[0] for x in lookup(uid))
        wanted=Counter(items)
        def fmt(diff):
            return "、".join(f"{k}×{v}" for k,v in sorted(diff.items()))
        if uid not in rooms[slug]:
            status="缺独立室内"
        elif kind=="样板":
            status="待对样板"
        elif wanted!=actual:
            status="型号数量有差异"
        else:
            status="室内型号数量一致"
        assert uid in anchors,(slug,uid)
        pos=anchors[uid]
        yard=""
        if kind=="车坊":
            planned = Counter(t["型号"] for t in outside[uid]["外面的东西"] if t["东西"]=="家具")
            assert planned==Counter(x[0] for x in lookup(uid+"_yard"))
            yard=sum(planned.values())
        summary.append([kind,a,uid,name,round(pos[0],3),round(pos[2],3),status,len(items) if items else "",sum(actual.values()),yard,
                        count or "",fmt(wanted-actual),fmt(actual-wanted),path])
    print("shops",Counter((x[0],x[6]) for x in summary))
    save("life-shops.csv","分组 地区 编号 店名 外观锚点东 外观锚点南 核对 设计室内件数 实装室内件数 车坊院内对齐件数 样板条目 缺型号 多出型号 资料",summary)


if __name__=="__main__":
    db=Reader()
    try:
        report(db)
    finally:
        db.close()
