"""Bake the twelve paint schedules and room-local chair rail spans from #740."""
from pathlib import Path
import json
import sys

STREET=(17655,17654,17653,17652,17651,17657,17656,17448,17449,17450,17451,17452)


def dado(h):
    f=h["里面"][0]
    for room in f["房间"]:
        if "护墙板" not in room:
            continue
        a,b,c,d=room["范围"]
        q=room["护墙板"]
        assert q["高"]==.95 and abs(b-.4)<.001
        assert a==.4-h["宽"]/2 or abs(a-.4+h["宽"]/2)<.001
        assert abs(c+ a)<.001 and d<h["楼梯"]["范围"][1]
        # The north side is a partition, not the parallel rear façade.
        # Butt side runs between the front and rear boards.
        for side,pos,lo,hi in [("S",b+.014,a,c),("N",d-.014,a,c),("W",a+.014,b+.027,d-.027),("E",c-.014,b+.027,d-.027)]:
            if side=="N":
                gaps=[o for o in f["内门"] if o["向"]=="u" and abs(o["在"]-d)<.07]
            else:
                gaps=[o for kind in ("窗","门") for o in h["外观"][kind]
                      if o["面"]==side and o["层"]==1]
            left=lo
            for gap in sorted(gaps,key=lambda g:g["中"]):
                sill=gap.get("底",0)
                if sill>=1:continue
                clearance=.003 if sill else .058
                l=max(lo,gap["中"]-gap["宽"]/2-clearance)
                r=min(hi,gap["中"]+gap["宽"]/2+clearance)
                if r<=l:continue
                if l>left:yield [side, pos, left, l, q["高"]]
                if sill:yield [side,pos,l,r,sill-.03]
                left=r
            if hi>left:yield [side,pos,left,hi,q["高"]]


def main(root):
    directory=root/"小叶镇/房子设计/房子"
    result={}
    for file in ("站前街","没有街名"):
        for h in json.loads((directory/(file+".json")).read_bytes()):
            if h["编号"] not in STREET: continue
            exterior=h["外观"]
            p=h["位置"]
            result[h["编号"]]=dict(paint=exterior["店面"]["颜色"],wall=h["里面"][0]["墙色"],
                ground=p["一楼地板海拔"],origin=p["门面正中"],inside=p["往屋里"],
                cloth=(exterior.get("布棚") or {}).get("颜色",[]),
                dado=[[s,*[round(x,4) for x in v]] for s,*v in dado(h)])
    assert set(result)==set(STREET)
    target=Path("game/terrain/places/station_paint.json")
    target.write_bytes((json.dumps(result,sort_keys=True)+"\n").encode())
    print(len(result),sum(bool(d["dado"]) for d in result.values()),sum(len(d["dado"]) for d in result.values()))


if __name__=="__main__":
    main(Path(sys.argv[1]))
