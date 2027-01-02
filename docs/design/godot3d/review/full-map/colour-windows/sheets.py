from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import json,sys
u=Path(sys.argv[1])
q=Path(__file__).resolve().parent
def sheet(file,rows,width):
    h=width*9//16
    m=Image.new("RGB",(len(rows[0])*width,len(rows)*(h+30)),"#fcfaf2")
    draw=ImageDraw.Draw(m)
    font=ImageFont.truetype("segoeui.ttf",18)
    for r,row in enumerate(rows):
        for c,(mode,name) in enumerate(row):
            x,y=c*width,r*(h+30)
            with Image.open(u/(mode+"shots")/(name+".jpg")) as src:
                m.paste(src.resize((width,h),Image.Resampling.LANCZOS),(x,y+30))
            draw.text((x+10,y+3),mode+"   /   "+name,font=font,fill="#224845")
    m.save(q/(file+".jpg"),quality=92,subsampling=0)
def pair(name,pose):
    return [(m,name+"_"+pose) for m in ("stock","full")]
sheet("B61",[[("stock","garage-"+i+"_day") for i in group] for group in [["door","upper"],["angle","tower"]]],880)
for name in ("platform-along","platform-centre","platform-across","cherry-1","fogport-1","dukou-1","huwei-1","qiaotou-1","dongcha-1","crane-1","maple-1","leaf-1","wheat-1"):
    poses=["day","night","drizzle","rain"] if name.startswith("platform") else ["day","roof","far","night","drizzle","rain"]
    sheet(name,[pair(name,p) for p in poses],768 if name.startswith("platform") else 640)
