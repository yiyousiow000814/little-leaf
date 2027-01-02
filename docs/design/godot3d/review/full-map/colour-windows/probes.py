"""Independent fixed crops. See README for the difference from the author's shot."""
from pathlib import Path
import sys
from PIL import Image, ImageStat
import json
root=Path(sys.argv[1])
here=Path(__file__).resolve().parent
boxes=[
 ("天空","platform-along",(95,81,178,101),"a0d3f1"),
 ("碎石与轨道","platform-along",(81,323,154,352),"827480"),
 ("月台石晒","platform-across",(55,200,245,217),"cdbca0"),
 ("月台石影","platform-along",(330,298,459,336),"a09aa9"),
 ("侧墙石","platform-across",(71,248,355,292),"978b87"),
 ("木柱","platform-along",(367,165,375,252),"906855"),
 ("顶板","platform-along",(400,13,548,88),"97786c"),
 ("草","cherry-1_roof",(113,178,185,191),"abba6a"),
 ("绿树","platform-across",(357,136,402,166),"738651"),
 ("樱花","platform-along",(566,133,638,182),"d3a2c2"),
]
def probe(folder,name,box):
    with Image.open(folder/((name if "_" in name else name+"_day")+".jpg")) as img:
        assert img.size==(1920,1080)
        return ImageStat.Stat(img.crop(tuple(i*3 for i in box))).median
rows=["|部位|参考|原版|候选|平均绝对通道差，原版 → 候选|","|---|---|---|---|---|"]
for key,name,box,ref in boxes:
    values=[probe(root/(mode+"shots"),name,box) for mode in ["stock","full"]]
    colours=["#%02x%02x%02x"%tuple(rgb) for rgb in values]
    delta=[sum(abs(a-b) for a,b in zip(bytes.fromhex(ref),rgb))/3 for rgb in values]
    rows.append(f"|{key}|#{ref}|{colours[0]}|{colours[1]}|{delta[0]:.1f} → {delta[1]:.1f}|")
print("\n".join(rows))
(here/"crops.md").write_bytes(("# 实机固定窗口抽样，非作者原图的遮罩复测\n\n"+"\n".join(rows)+"\n").encode())
