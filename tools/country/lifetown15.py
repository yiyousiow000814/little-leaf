"""Additive H3 review. No edits to the master ledger, #740 or furniture."""
import csv
from collections import Counter
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import zlib

import audit_life as src

src.GAME = "5bbfd2a3b189a3678afef3c6a17f49dc7469d257"
DEST = src.ROOT / src.BASE / "lifetown15"
READ = "下雨天可以坐着看完再走。"
DRY = "柿子皮晒干了，装在枕头里。"
STONE = "桌面是一整块石板，搬家也搬不走。"
NORTH = "窗只开北边，太阳会把字晒跑。"
FIXED = {
    ("小叶镇","1038"): ("Round", "店面", ["圆饭桌","小圆桌"], "店面两桌均圆，楼后私人厨房不计"),
    ("星川","178"): ("Chess", "茶馆和棋室", ["棋桌_C","棋桌_B"], "有棋局但实拍桌椅下沉，楼板待查"),
    ("樱花小镇","4868"): ("Daybed", "店面", ["窗边长榻"], "长榻在最内侧，茶盘占用躺卧空间，未验动作"),
    ("旧城区","18020"): ("Dining", "店面", ["饭桌"], "三套同款桌椅互挤，少一把椅子未体现"),
}


def save(name, fields, rows):
    with (DEST/name).open("w",encoding="utf-8-sig",newline="") as f:
        w = csv.writer(f,lineterminator="\n")
        w.writerow(fields.split())
        w.writerows(rows)


def run(db):
    before = db.rows("lifenext/ledger.csv")
    todo = [r for r in before if r[4]=="待查" and r[0]!="城外"]
    assert len(todo)==3907 and len(before)==4232
    slugs = {a:s for a,s,*_ in db.rows("wheat/traces.csv")}
    shots = json.loads(Path(__file__).with_name("lifetown15_views.json").read_text())
    catalog = json.loads(db.raw(db.game["furnish/catalog.json"]))
    out, parts = [], []
    furniture = lru_cache(None)(lambda slug:src.furniture(db,slug))
    index = lru_cache(None)(lambda slug:src.index(db,slug))
    banks = lru_cache(None)(lambda name:db.raw(db.game[name]))
    @lru_cache(maxsize=3)
    def houses(path):
        data = db.spec(path)
        return {str(h['编号']):h for h in (data.values() if isinstance(data,dict) else data)}

    @lru_cache(None)
    def mesh(name):
        pos,sz,n,_,sha,_,_,*extra = catalog[name]
        assert hashlib.sha256(db.raw(db.maps['共用/家具/'+name+'.glb'])).hexdigest()==sha
        bank = "furnish/meshes"+(str(extra[0]) if extra else "")+".bin"
        raw = zlib.decompress(banks(bank)[pos:pos+sz])
        assert n==len(raw) and n>0
        return sha,hashlib.sha256(raw).hexdigest()

    for a,k,i,s,_,_,_,path,*_ in todo:
        fixed = FIXED.get((a,k))
        if not (fixed or s in (READ,DRY,STONE,NORTH)):continue
        if fixed and s not in ("每张桌子都是圆的，因为没有人坐角落。","六楼棋桌上永远留着一盘没下完的棋",
                               "最里面放着一张小床一样的长榻，末班车赶不上的人可以躺一会。","一张桌子少一把椅子，搬去后面垫脚了。"):
            continue
        slug = slugs[a]
        h = houses(path)[k]
        assert h["痕迹"][int(i)-1]==s
        loc = index(slug)[k]
        shot, state = "", "仅核线索"
        if s==NORTH:
            # S is the front facade in local space. Map axes are east and south.
            right,south = h["位置"]["往右"]
            assert math.dist([right,south],loc[4:6])<.001
            ns = {"S":right,"N":-right,"E":south,"W":-south}
            fronts = [round(ns[w["面"]],3) for w in h["外观"]["窗"]
                      if w["层"]==1 and w.get("间")=="作坊"]
            nonnorth = sum(c>-.707 for c in fronts)
            reason = "一楼作坊窗外法向南分量 "+str(fronts)
            state = "窗向待设计确认" if nonnorth else "窗向未排除"
            items = []
        else:
            if s==READ:
                shot,room,targets = "Rain"+k,"店面",["扶手椅","书架"]
                reason = "店内阅读位，雨天遮挡检查通过，未验人物坐读"
                state = "遮雨实测"
            elif s==DRY:
                room,targets,reason = None,["挂柿子的木架"],"一楼晾架不能证明枕头填料"
                if k=="5999":shot="Fruit"
            elif s==STONE:
                room,targets,reason = None,["石匠的锤子和石样"],"石样不是整片石桌，需核对指定桌"
                if k=="11114":shot="Stone"
            else:
                shot,room,targets,reason = fixed
                state = {"Round":"店面实物符合","Daybed":"部分","Dining":"实拍冲突","Chess":"实拍异常"}[shot]
            floor = h["里面"][5 if shot=="Chess" else 0]
            groups = [(r['名'], r['家具']) for r in floor['房间'] if '家具' in r]
            if shot=="Chess":
                groups = [(room,[f for f in floor["家具"] if f["房间"]==room])]
            live = furniture(slug)(k)
            items = []
            for where,group in groups:
                if room and room!=where:continue
                for f in group:
                    kind = f.get("东西",f["型号"])
                    if kind not in targets:continue
                    x,y,z,t = f["范围"]
                    ang = {"前":math.pi,"后":0,"左":math.pi/2,"右":-math.pi/2}[f["背靠"]]
                    pos = [(x+z)*.5,floor.get("地板高",0),-(y+t)*.5,ang]
                    key = f["型号"]
                    p, = [p for p in live if p[0]==key and math.dist(p[1:5],pos)<.0001]
                    live.remove(p)
                    parts.append([a,k,i,where,*p[:5],*mesh(key)])
                    items.append(kind)
                    if s==READ and kind=="扶手椅":
                        assert math.dist(shots[shot][3][:2],[p[1],-p[3]])<.001
            if fixed or s==READ:assert set(items)==set(targets),(k,items)
            if not items:reason="未核到目标型号，不代表缺物"
        if shot:
            assert shots[shot][:2]==[slug,k]
            assert (DEST/(shot+".jpg")).stat().st_size>1024
        out.append([a,k,i,s,state,reason,len(items),shot+".jpg" if shot else "",path,loc[1],loc[3]])
    assert len({tuple(x[:3]) for x in out})==len(out)
    save("ledger.csv","地区 编号 句序 原句 结论 备注 新核实例数 实拍 设计来源 门面东 门面南",out)
    save("models.csv","地区 编号 句序 房间 型号 右 高 前 旋转弧度 原GLB_SHA256 实装网格_SHA256",parts)
    print(len(out),len(parts),Counter(x[4] for x in out))
    print(Counter((x[0],x[6]) for x in out))

if __name__=="__main__":
    db = src.Reader()
    try:
        run(db)
    finally:
        db.close()
