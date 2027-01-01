"""#740 A11. Run from repo root. CAFE_OUT and A11_CHART point at
the capture directory and 10da478fd's 色卡检查 folder respectively.
Run with no argument to write the three .views files, then capture:
godot --path game --rendering-method gl_compatibility --script ../tools/country/home_photo.gd -- base
Repeat with 'material --mai-colour' and 'light --mai-light' as user args.
Use d8c9ad6bf game assets and these capture tools for historical base.
Pass the name of a completed capture to measure its 20x20 patches.
For the delivered A07 scene, run with --village, capture "village" without
a lighting override, then run this script with the argument "village".
"""
import json
import os
from pathlib import Path
import sys

import numpy as np
from PIL import Image

ROOT=Path(os.environ["CAFE_OUT"])
VIEWS={
    "front":[7277.41351,65.2,8522.4292,7287.26,66.,8528.13,48,14],
    "entry":[7285.04255,65.2,8523.53839,7287.44742,64.72,8527.89575,57,14],
    "wall":[7296.8,64.71,8539.26,7294.65,64.38,8537.15,61,14],
    "air":[7297.25466,74.2,8538.0475,7294.61549,64.2,8534.46319,66,14],
}
HEX="ede0c4 c4b591 e06a3c 9dbd6c 7ea65a 2f6b52 b98f63 5a4636 c9d6e0 8a8f98 f3ead6 3a3a40".split()


def rgb(value):
    return np.array(list(bytes.fromhex(value)))/255.


def lab(c):
    # D65, matching 色卡检查/cmp.py
    linear=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
    xyz=np.array([[.4124,.3576,.1805],[.2126,.7152,.0722],[.0193,.1192,.9505]])@linear/[.9505,1,1.089]
    x,y,z=np.where(xyz>.008856,np.cbrt(xyz),7.787*xyz+16/116)
    return np.array([116*y-16,500*(x-y),200*(y-z)])


def measure(folder):
    sun=rgb("fff8ea")*1.04
    shade=.87*(rgb("d8c2b4")*.325+rgb("b3b2d6")*.675)
    def sample(image,x,y,tint,light):
        pixels=image[y-10:y+10,x-10:x+10]
        ref=np.clip(rgb(tint)*light,0,1)
        return np.linalg.norm(lab(pixels.mean((0,1)))-lab(ref))
    chart=np.array(Image.open(folder/"front.png").convert("RGB"))/255.
    errors=np.array([[sample(chart,270+i*60,493+j*60,t,k) for i,t in enumerate(HEX)]
                     for j,k in enumerate([sun,sun,shade])])
    print("chart mean / max",errors.mean(),errors.max())
    for row,col in np.argwhere(errors>5):
        print("check",row,HEX[col],errors[row,col])
    if (folder/"gate.jpg").exists():
        # A07 C-01. New gate view exposes both wall faces above the limestone
        # and an unobstructed slab on the path between the two metal leaves.
        gate=np.array(Image.open(folder/"gate.jpg").convert("RGB"))/255.
        patches=[sample(gate,984,337,"ede0c4",sun),sample(gate,476,274,"ede0c4",shade),
                 sample(gate,584,460,"c4b591",sun)]
    else:
        entry=np.array(Image.open(folder/"entry.jpg").convert("RGB"))/255.
        patches=[sample(entry,435,95,"ede0c4",sun),sample(entry,435,177,"ede0c4",shade),
                 sample(entry,682,414,"d8ccb0",sun)]
    print("sun wall / shaded wall / landing",np.round(patches,2))
    if max(patches)>10 or errors.max()>10:
        raise SystemExit(1)


if __name__=="__main__":
    if sys.argv[1:]==["--village"]:
        ROOT.mkdir(parents=True,exist_ok=True)
        views={"front":VIEWS["front"]+["chart","light"],
               "gate":[7281.0136,65.05,8523.1324,7287.26,65.35,8528.13,58,14]}
        (ROOT/"village.views").write_text(json.dumps(views),encoding="utf8")
    elif len(sys.argv)>1:
        measure(ROOT/sys.argv[1])
    else:
        ROOT.mkdir(parents=True,exist_ok=True)
        for mode in ("base","material","light"):
            views=dict(VIEWS,front=VIEWS["front"]+["chart",mode])
            (ROOT/(mode+".views")).write_text(json.dumps(views),encoding="utf8")
