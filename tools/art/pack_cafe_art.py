"""Pack the review sprites into Little Leaf's existing 4× atlas layouts."""
from __future__ import annotations

import argparse
from pathlib import Path
import json

import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageEnhance, ImageFilter

SCALE = 4
HEAD_SIZE = (160, 216)


def model_sprite(path: Path) -> Image.Image:
    """Read the offline target and remove premultiplication from its MSAA fringe."""
    source = np.asarray(Image.open(path).convert("RGBA"), dtype=np.float32)
    alpha = source[..., 3:4]
    unpremultiplied = np.divide(source[..., :3] * 255, alpha, out=np.zeros_like(source[..., :3]), where=alpha > 0)
    return Image.fromarray(np.concatenate((unpremultiplied.clip(0, 255), alpha), axis=2).astype(np.uint8))


def foot_shadow(img: Image.Image, center: tuple[int, int], radii: tuple[int, int]) -> Image.Image:
    shadow = Image.new("RGBA", img.size)
    x, y = center
    rx, ry = radii
    ImageDraw.Draw(shadow).ellipse((x-rx, y-ry, x+rx, y+ry), fill=(80, 58, 31, 37))
    shadow = shadow.filter(ImageFilter.GaussianBlur(7))
    return Image.alpha_composite(shadow, img)


def bake_furniture(game: Path, models: Path, dest: Path) -> None:
    original = Image.open(game / "assets/cache/furniture-atlas.png").convert("RGBA")
    regions = json.loads((models / "layout.json").read_text(encoding="utf-8"))
    assert max(y+h for x, y, w, h in regions.values()) == original.height
    index = []
    for name, (x, y, w, h) in regions.items():
        model = models / f"{name}.png"
        if not model.exists():
            continue
        sprite = model_sprite(model)
        assert sprite.size == (w, h), (name, sprite.size, (w, h))
        box = sprite.getchannel("A").getbbox()
        assert box and box[0] > 1 and box[1] > 1 and box[2] < w-1 and box[3] < h-1, (name, box, sprite.size)
        shadow = {"table_body-0": ((132, 202), (88, 30)),
                  "lamp-0": ((88, 346), (44, 15)), "plant-0": ((96, 299), (35, 12))}
        if name in shadow:
            sprite = foot_shadow(sprite, *shadow[name])
        original.paste(sprite, (x, y))
        index.append(name)
    assert len(index) == 47, index
    original.save(dest / "furniture.png", optimize=True)

    register = Image.new("RGBA", (344*2, 284*2+108*2))
    for turn in range(4):
        sprite = model_sprite(models / f"register-{turn}.png")
        assert sprite.size == (344, 284)
        register.paste(sprite, (344*(turn % 2), 284*(turn // 2)))
        screen = model_sprite(models / f"register_screen-{turn}.png")
        assert screen.size == (144, 108)
        register.paste(screen, (144*(turn % 2), 568+108*(turn // 2)))
    register.save(dest / "register.png", optimize=True)


class Head:
    def __init__(self) -> None:
        self.image = Image.new("RGBA", HEAD_SIZE)
        self.yy, self.xx = np.mgrid[:HEAD_SIZE[1], :HEAD_SIZE[0]]

    @staticmethod
    def pt(x: float, y: float) -> tuple[float,float]:
        return (x + 19)*SCALE, (y + 76)*SCALE

    def ellipse(self, x, y, rx, ry, top, bottom=None):
        if bottom is None:
            bottom = top
        px, py = self.pt(x,y)
        dx = (self.xx-px)/(rx*SCALE)
        dy = (self.yy-py)/(ry*SCALE)
        d = np.hypot(dx,dy)
        h = np.clip(.40 + dy*.39 + dx*.24 + d*.13, 0, 1)[...,None]
        a = np.array(ImageColor.getrgb(top))
        b = np.array(ImageColor.getrgb(bottom))
        alpha = np.clip((1.005-d)*SCALE*min(rx,ry),0,1) * 255
        raster = Image.fromarray(np.concatenate((a + (b-a)*h, alpha[...,None]),axis=2).clip(0,255).astype(np.uint8))
        self.image.alpha_composite(raster)

    @staticmethod
    def curve(points, steps=12):
        points = [np.asarray(point) for point in points]
        out = []
        for i, b in enumerate(points):
            a,c,d = points[i-1], points[(i+1)%len(points)], points[(i+2)%len(points)]
            for j in range(steps):
                t = j/steps
                v = .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
                out.append(v)
        return out

    def shape(self, points, top, bottom):
        mask = Image.new("L", HEAD_SIZE)
        ImageDraw.Draw(mask).polygon([self.pt(*xy) for xy in self.curve(points)], fill=255)
        x,y,w,h = mask.getbbox()
        ramp = np.clip((self.yy-y)/max(1,h-y)*.72+(self.xx-x)/max(1,w-x)*.28,0,1)[...,None]
        a = np.array(ImageColor.getrgb(top))
        b = np.array(ImageColor.getrgb(bottom))
        shade = (a+(b-a)*ramp).astype("uint8")
        layer = Image.fromarray(np.concatenate((shade,np.asarray(mask)[...,None]),axis=2))
        self.image.alpha_composite(layer)

    def line(self, points, color, width=.55):
        ImageDraw.Draw(self.image).line([self.pt(x,y) for x,y in points], fill=color, width=max(1,round(width*SCALE)), joint="curve")

    def eye(self, x, y, blink, blocked):
        if blink:
            self.line([(x-1.22,y+.28),(x-.57,y-.33),(x+.44,y-.38),(x+1.11,y+.14)], "#42362b", .57)
        else:
            self.ellipse(x,y,1.37,1.86,"#49382e","#251d1b")
            self.ellipse(x-.45,y-.63,.43,.46,"#fff2d6")
        if blocked:
            self.line([(x-1.03,y-2.55),(x+.71,y-2.26)],"#6e533a",.54)


def portrait(species: int, view: int, blink: bool, chef: bool, blocked: bool) -> Image.Image:
    h = Head()
    side, back = view==2, view==3
    fur = [("#fff8db","#d9c5a9"),("#efad64","#b9663d"),("#fff2cd","#cdb18e")][species]
    if species == 0:
        # Long spoon-shaped rabbit ears, asymmetric in depth.
        shift = -3 if side else 0
        for n,(x,y,t) in enumerate([(-6.9+shift,-65,-2.5),(3.7+shift,-70,-.2)]):
            h.shape([(x-2,-46),(x-3.6,y+1),(x+t,y-2.4),(x+2.8,y+.6),(x+3.3,-49)],*fur)
            if not back:
                h.shape([(x-1.5,-49),(x-2,y+1.8),(x+t*.5,y+.3),(x+1.48,y+2.8),(x+1.65,-50)],"#edc4b3","#c98c8b")
    elif species == 1:
        shift = -4 if side else 0
        for x,tip in [(-8.4+shift,-56),(8+shift,-59)]:
            h.shape([(x-4.5,-44),(x-4.05,tip+1),(x-2,tip),(x+5.3,-48),(x+4.65,-43)],*fur)
            if not back:
                h.shape([(x-3,-46),(x-2.7,tip+3),(x-1,tip+3.1),(x+2.9,-47)],"#d9a184","#9c552f")
    else:
        for x,y,rx,ry in [(-8.1 if not side else -9.2,-47.4,5.35,5.4),(7 if not side else -1.3,-49,5.65,5.45)]:
            h.ellipse(x,y,rx,ry,*fur)
            if not back:
                h.ellipse(x+.08,y+.4,rx*.55,ry*.52,"#e1bb91","#b38b6d")

    crown = [(-12,-43),(-8,-48),(-1,-50),(7,-48),(11,-43),(12,-38),
             (13 if side else 12,-33),(8,-27),(1,-25.5),(-8,-27.8),(-13,-34)]
    if back:
        crown = [(-13,-39),(-10,-47),(-3,-50),(4,-50),(11,-46),(13,-40),
                 (11,-32),(7,-27),(0,-25.8),(-8,-27),(-12,-31)]
    # Rabbit: finer jaw and full upper cheeks. Fox: tapered muzzle and a
    # stronger brow. Bear: broad, low cheeks with a short rounded chin.
    if species == 0:
        crown = [(x*(.90 if y>-33 else 1),y) for x,y in crown]
    elif species == 1:
        crown = [(x*(.81 if y>-30 else 1),y+(.6 if y<-42 else 0)) for x,y in crown]
    else:
        crown = [(x*(1.06 if y>-40 else .94),y+(.85 if y<-44 else 0)) for x,y in crown]
    h.shape(crown,*fur)
    if not back:
        if species == 1:
            h.shape([(-12,-37),(-7,-34),(-3,-35),(2,-33),(6,-35),(11,-35),
                     (12,-32),(8,-27),(1,-25.7),(-6,-27),(-10,-30)],"#fff3d8","#e6cfab")
            h.line([(-10,-39),(-8.3,-40),(-7,-40.3)],"#d58b50",.68)
        else:
            h.ellipse(5.3 if not side else 7.5,-33,7.0 if not side else 5.3,5.2,"#fffbea","#e6cfad")
        h.ellipse(1.2 if not side else 4.0,-33.6,2.45,1.28,"#ebb6a6","#dcaa96")
        eyes = [5.6] if side else [-.2,7.3] if view==0 else [1.0,8.2]
        for x in eyes:
            h.eye(x,-39.6,blink,blocked)
            if not blink and not blocked:
                h.line([(x-1.4,-42.45),(x-.4,-42.87),(x+.62,-42.68)],
                       ["#a68669","#a45f3f","#a0815f"][species],.42)
        muzzle = 11.2 if side else 9.2
        h.ellipse(muzzle,-34.6,1.48,1.02,"#ac7868" if species==0 else "#92664d","#593c33")
        h.line([(muzzle,-33.8),(muzzle-.45,-32.2),(muzzle-1.84,-31.75),(muzzle-2.65,-32.13)],"#986e58",.42)
        if species != 0:
            for i in range(3):
                h.ellipse(muzzle-3.9+i*.61,-33.5+(i%2)*.65,.17,.19,"#a08060")
    else:
        h.shape([(-11,-39),(-10,-33),(-5,-29),(2,-28),(7,-30),(10,-34),(9,-31),
                 (5,-27),(1,-25.8),(-7,-27.5),(-11,-32)],*fur)
        h.line([(-8.6,-42),(-7.4,-44),(-5.7,-45.2)],fur[0],.46)

    if chef:
        y = -51.75 if species != 0 else -49.2
        h.shape([(-9,y+1),(-11,y-3),(-10,y-7),(-6,y-9),(-2,y-8.5),
                 (1,y-10),(5.4,y-9.3),(9.35,y-6.1),(10.0,y-1.7),(7,y+.4)],
                "#fff9e6","#dbccb0")
        h.shape([(-9.0,y-1.4),(-3,y-.6),(4,y-1.1),(8.4,y-2.05),(8.4,y+1.75),
                 (1,y+2.8),(-5,y+2.8),(-8.8,y+2)],"#fff6dc","#dfc9a8")
        h.line([(-6.1,y+.72),(-3,y+1.4),(3.8,y+1.24),(6.8,y+.48)],"#cfb58d",.38)
    else:
        # A tied neckerchief is part of the rigid head sprite. Keep it above
        # the shoulders and outside the gameplay hand/payload envelope.
        scarf = [("#bc7d68","#8f514d"),("#aac4b2","#687f73"),("#d9ac60","#ac764e")][species]
        h.shape([(-4.0,-27.75),(1,-26.8),(6.75,-28),(6.9,-25.85),(4.9,-24.0),
                 (1,-23.55),(-2.7,-24.2),(-4.2,-25.6)],*scarf)
        knot = -2.5 if back else 4.8
        h.ellipse(knot,-25.45,1.06,.8,scarf[0],scarf[1])
    return h.image


def bake_heads(dest: Path) -> None:
    output = Image.new("RGBA", (1600, 1728))
    i = 0
    for species in range(3):
        for chef in (False, True):
            for view in range(4):
                variants = (False,) if view==3 else (False,True)
                for blink in variants:
                    for blocked in variants:
                        output.paste(portrait(species,view,blink,chef,blocked), ((i%10)*160,(i//10)*216))
                        i += 1
    assert i == 78
    output.save(dest / "heads.png", optimize=True)


def bake_joinery(dest: Path) -> None:
    # Parallel grooves preserve the installer geometry and the open window.
    strip = Image.new("RGB", (32, 128))
    draw = ImageDraw.Draw(strip)
    shades = ["#9a6a49","#ba8d61","#edcba1","#c5986f","#b78862","#a57451","#865a43"]
    for x, color in zip((0,3,6,9,16,23,27),shades):
        right = (3,6,9,16,23,27,32)[shades.index(color)]
        draw.rectangle((x,0,right-1,127),fill=color)
    for y in (19,52,114):
        draw.line((10,y,15,y+9),fill="#b58a65",width=1)
    strip.save(dest / "joinery.png", optimize=True)
    for height, name in [(128, "wall"), (58, "wall-half")]:
        wall = Image.new("RGB", (104,256), "#ffffff")
        d = ImageDraw.Draw(wall)
        rail = round(256*(1-36/height))
        for y in range(256):
            if y<rail:
                t = y/max(1,rail)
                d.line((0,y,96,y),fill=tuple(int(v-w*t) for v,w in zip((248,232,201),(16,17,17))))
            else:
                t = (y-rail)/(256-rail)
                d.line((0,y,96,y),fill=tuple(int(v-w*t) for v,w in zip((146,154,121),(33,30,27))))
        # Routed rails, raised panels and a warm kickboard.
        d.rectangle((0,rail-4,95,rail+2),fill="#a28559")
        d.line((0,rail-5,95,rail-5),fill="#f0d5a8",width=2)
        d.line((0,rail+3,95,rail+3),fill="#657359",width=2)
        for x in (4,49):
            d.rounded_rectangle((x,rail+10,x+42,245),radius=3,outline="#69795e",width=2)
            d.rounded_rectangle((x+3,rail+13,x+39,242),radius=2,outline="#aab493",width=2)
            d.line((x+7,rail+16,x+7,238), fill="#829174",width=1)
        d.rectangle((0,247,95,255),fill="#867350")
        d.line((0,247,95,247),fill="#b9a177",width=2)
        # Small painted sprigs make a quiet repeat at gameplay scale.
        for x,y in [(24,48),(74,94),(34,132)]:
            if y+11 >= rail-10:
                continue
            d.arc((x-5,y-10,x+10,y+9),160,255,fill="#c6ad86",width=1)
            d.ellipse((x+1,y-2,x+4,y+2),outline="#c6ad86",width=1)
            d.ellipse((x-5,y-4,x-2,y),outline="#c6ad86",width=1)
        wall.save(dest / f"{name}.png", optimize=True)


def bake_attire(dest: Path) -> None:
    image = Image.new("RGBA",(240,80))
    for view in range(3):
        cell = Image.new("RGBA",(160,160))
        draw = ImageDraw.Draw(cell)
        if view==2:
            draw.line((33,77,81,84,139,67),fill="#c09876",width=11)
            draw.line((33,74,81,81,139,65),fill="#ead2a1",width=6)
            draw.ellipse((73,72,92,88),fill="#d6ac7d",outline="#a98560",width=2)
            draw.line((80,85,72,106),fill="#dfc199",width=6)
            draw.line((88,85,92,106),fill="#caa682",width=5)
        else:
            right = 128 if view==0 else 108
            draw.polygon([(51,23),(right-25,30),(right,114),(46,112)],fill="#ccb28c")
            draw.rounded_rectangle((48,29,right-3,110),radius=13,fill="#ecdcba")
            draw.arc((52,86,right-6,112),2,180, fill="#b69a75",width=3)
            draw.line((47,13,55,46),fill="#d9b48c",width=7)
            draw.line((right-35,16,right-29,49),fill="#dbb691",width=7)
            draw.rounded_rectangle((61,63,right-15,91),radius=6,fill="#d7bc95",outline="#b89973",width=2)
            draw.line((66,66,right-20,66),fill="#fbebce",width=3)
            draw.line((72,86,75,77,82,72,88,76),fill="#7f9172",width=3)
        image.paste(cell.resize((80,80),Image.Resampling.LANCZOS),(80*view,0))
    image.save(dest/"attire.png",optimize=True)


def bake_surfaces(sources: Path, dest: Path) -> None:
    for name, intensity in [("oak",.62),("lawn",.69)]:
        picture = Image.open(sources/f"{name}.png").convert("RGB").resize((512,512),Image.Resampling.LANCZOS)
        picture = ImageEnhance.Color(picture).enhance(intensity)
        pigment = "#c39f76" if name=="oak" else "#a6b77d"
        Image.blend(picture,Image.new("RGB", picture.size,pigment),.24).save(dest/f"{name}.png",optimize=True)
    for name,size in [("oak-tree",(384,440)),("shrub",(256,160))]:
        source = Image.open(sources/f"{name}.png").convert("RGBA")
        alpha = source.getchannel("A")
        box = alpha.point(lambda value:255 if value>24 else 0).getbbox()
        source = source.crop(box)
        source.thumbnail(size,Image.Resampling.LANCZOS)
        canvas = Image.new("RGBA",size)
        canvas.paste(source,((size[0]-source.width)//2,size[1]-source.height-1))
        canvas.save(dest/f"{name}.png",optimize=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("models", type=Path)
    parser.add_argument("sources", type=Path)
    arguments = parser.parse_args()
    output = arguments.game / "assets/art_review"
    bake_furniture(arguments.game, arguments.models, output)
    bake_heads(output)
    bake_joinery(output)
    bake_attire(output)
    bake_surfaces(arguments.sources,output)
