"""From the repository root: python report.py OUT (Pillow, Windows)."""
from pathlib import Path
import subprocess,sys,io,json
from PIL import Image,ImageDraw,ImageFont
src=Path(sys.argv[1])
q=Path(__file__).resolve().parent
def make(name, rows, width=672):
    h=width*9//16
    img=Image.new("RGB",(width*len(rows[0]),(h+30)*len(rows)),"#f7f6f0")
    draw=ImageDraw.Draw(img)
    font=ImageFont.truetype("segoeui.ttf",17)
    for i,row in enumerate(rows):
        for j,(title,p) in enumerate(row):
            if isinstance(p,str):
                p=io.BytesIO(subprocess.check_output(["git","show","cca6c8423bc4:docs/design/world/codex/共用/"+p]))
            with Image.open(p) as shot:
                shot.thumbnail((width,h),Image.Resampling.LANCZOS)
                x,y=j*width,i*(h+30)
                img.paste(shot,(x+(width-shot.width)//2,y+30+(h-shot.height)//2))
                draw.text((x+10,y+4),title,font=font,fill="#225552")
    img.save(q/(name+".jpg"),quality=92,subsampling=0)
def shot(mode,name):
    return (mode+"   /   "+name,src/mode/(name+".jpg"))
for model,city,number in [("feng","枫林城","5056"),("jiu","旧城区","8557")]:
    a,b,c="stock-"+model,"test-"+model,"dusk-"+model
    rows=[[("740   /   exterior","车/"+city+"/图/游戏引擎_外面_测试场景.jpg"),("740   /   interior","车/"+city+"/图/游戏引擎_里面_测试场景.jpg")]]
    rows+=[[shot(a,k),shot(b,k)] for k in ["front","rear","bay","night"]]
    rows+=[[shot(b,"open"),shot(b,"seat")],[shot(b,"drive"),shot(b,"exit")]]
    make(model,rows)
    numbers=["5056","3923","8071"] if model=="feng" else ["8557","2201"]
    rows=[[shot(c,i+"_start"),shot(c,i+"_moved")] for i in numbers]
    rows+=[[shot(c,i+"_front"),shot(c,i+"_dash")] for i in numbers[:2]]
    if model=="jiu":rows.append([shot("clock-jiu","shut"),shot("clock-jiu","lit")])
    make(model+"-night",rows)
make("ferry",[[shot("stock-ferry",key),shot("test-ferry",key)] for key in ["whole","deck","stairs","room","bow","upper","upper2","between"]])
make("controls",[[shot("test-ferry",a),shot("test-ferry",b)] for a,b in [("rampon","up"),("door0","door1"),("turn","room")]])
with (q/"results.txt").open("w",encoding="utf8",newline="\n") as out:
    for p in sorted(src.glob("*.log")):
        if p.name.startswith(("bake","scout")):continue
        lines=p.read_text(encoding="utf8",errors="ignore").splitlines()
        print(p.name,file=out)
        errors=[l for l in lines if l.startswith(("ERROR:","SCRIPT ERROR","SHADER ERROR","TIMEOUT","FAIL"))]
        for msg in dict.fromkeys(errors):print(errors.count(msg),msg,file=out)
        for line in lines:
            if line.startswith(("CHECK","RESULT","OpenGL","Vulkan")):print(line.rstrip(),file=out)
        print(file=out)
(q/"frames.json").write_bytes((json.dumps({p.parent.name:json.loads(p.read_bytes()) for p in src.glob("*/frames.json")},indent=1)+"\n").encode())
