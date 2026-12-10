"""Crop illustrated review source layers into the existing Godot sprite layouts."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageOps

# These are existing atlas regions, with sprite bounds in that cell's 4× space.
FURNITURE = {
    "table_body": ([(688,1884,264,264)], [(32,48,232,249)]),
    "chair_seat": ([(1104,2364,168,172),(432,2564,168,172),(600,2564,168,172),(768,2564,168,172)],
                   [(16,36,152,162)] * 4),
    "chair_back": ([(1120,2160,152,168),(936,2564,152,168),(1088,2564,152,168),(0,2752,152,168)],
                   [(6,47,88,151),(6,17,88,122),(64,16,146,122),(64,47,146,150)]),
    "stove_base": ([(344,1608,344,276),(688,1608,344,276),(0,1884,344,276),(344,1884,344,276)],
                   [(18,34,326,263)] * 4),
    "counter": ([(0,1332,344,276),(344,1332,344,276),(688,1332,344,276),(0,1608,344,276)],
                [(18,33,326,255)] * 4),
    "sink": ([(0,392,344,328),(344,392,344,328),(688,392,344,328),(0,720,344,328)],
             [(20,44,324,307),(20,33,324,307),(20,33,324,307),(20,44,324,307)]),
    "plant": ([(1008,0,192,340)], [(12,116,180,310)]),
}

def trimmed(sprite):
    alpha = sprite.getchannel("A").point(lambda value: 0 if value < 35 else value)
    sprite.putalpha(alpha)
    bounds = alpha.point(lambda value: 255 if value > 100 else 0).getbbox()
    if not bounds:
        raise ValueError("Empty illustration cell")
    return sprite.crop(bounds)

def cell(sheet, column, top, bottom):
    width = sheet.width // 4
    return trimmed(sheet.crop((column * width, top, (column + 1) * width, bottom)))

def place(cell_image, sprite, bounds):
    x, y, right, bottom = bounds
    cell_image.paste(sprite.resize((right-x, bottom-y), Image.Resampling.LANCZOS), (x,y))

def chair_parts(sheet, column):
    # Hand-traced edge between the woven back and upholstered seat, in source
    # sheet coordinates. Both parts keep their original painter slots.
    left = column * (sheet.width // 4)
    image = sheet.crop((left,0,left + sheet.width // 4,366))
    edge = [(88,161),(138,151),(182,159),(219,184),(255,200),(270,199)]
    if column == 3:
        edge = [(95,186),(150,164),(183,167),(204,204),(270,245),(320,230)]
    edge = [(max(0,x),y) for x,y in edge]
    mask = Image.new("L",image.size)
    ImageDraw.Draw(mask).polygon([(0,0),(image.width,0),(image.width,edge[-1][1]),*reversed(edge),(0,edge[0][1])],fill=255)
    back = image.copy()
    back.putalpha(Image.composite(image.getchannel("A"), Image.new("L",image.size),mask))
    seat = image.copy()
    seat.putalpha(Image.composite(Image.new("L",image.size),image.getchannel("A"),mask))
    return trimmed(seat), trimmed(back)

def furniture(source, output):
    sheet = Image.open(source / "Furniture.png").convert("RGBA")
    atlas = Image.open(output / "furniture.png").convert("RGBA")
    fronts = {
        "table_body": cell(sheet,0,0,368),
        "stove_base": cell(sheet,0,368,699),
        "counter": cell(sheet,2,368,699),
        "sink": cell(sheet,0,699,sheet.height),
        "plant": cell(sheet,2,700,sheet.height),
    }
    backs = {
        "stove_base": cell(sheet,1,368,699),
        "counter": cell(sheet,3,368,699),
        "sink": cell(sheet,1,699,sheet.height),
    }
    chairs = [chair_parts(sheet, column) for column in (2,3)]
    for key,(regions,bounds) in FURNITURE.items():
        for turn, ((x,y,w,h),target) in enumerate(zip(regions,bounds,strict=True)):
            if key.startswith("chair"):
                sprite = chairs[int(turn in (1,2))][int(key=="chair_back")]
            else:
                sprite = backs[key] if key in backs and turn in (1,2) else fronts[key]
            if turn in (2,3):
                sprite = ImageOps.mirror(sprite)
            cell_image = Image.new("RGBA",(w,h))
            place(cell_image,sprite,target)
            atlas.paste(cell_image,(x,y))
    atlas.save(output/"painted-furniture.png",optimize=True)

def rabbit(source,output):
    sheet = Image.open(source/"Rabbit cutouts.png").convert("RGBA")
    atlas = Image.new("RGBA",(512,512))
    for row,(top,bottom) in enumerate(((0,269),(269,548),(548,850),(850,1086))):
        for column in range(4):
            # Padding prevents linear sampling from crossing into the next cell.
            sprite = cell(sheet,column,top,bottom)
            place(atlas,sprite,(column*128+2,row*128+2,column*128+126,row*128+126))
    atlas.save(output/"painted-rabbit.png",optimize=True)

def environment(source,output):
    wall = Image.open(source/"Wall.png").convert("RGB")
    # Retain the existing 96px face and 8px cap sample.
    for name,box in (("wall",(0,0,wall.width,wall.height)),
                     ("wall-half",(0,871,wall.width,wall.height))):
        face = wall.crop(box).resize((96,128),Image.Resampling.LANCZOS)
        canvas = Image.new("RGB",(104,128))
        canvas.paste(face)
        canvas.paste(wall.crop((220,1180,221,1181)).resize((8,128)),(96,0))
        canvas.save(output/f"painted-{name}.png",optimize=True)
    sheet = Image.open(source/"Garden.png").convert("RGBA")
    for name,box in {"oak":(19,19,612,565),"lawn":(641,19,1235,565)}.items():
        tile = sheet.crop(box).convert("RGB").resize((512,512),Image.Resampling.LANCZOS)
        if name=="lawn":
            # Blend only across the outer 24 pixels so opposite repeat edges
            # meet with the same pigment. No change to the drawing inside.
            data = np.asarray(tile).astype(float).copy()
            for axis in (0,1):
                view = np.swapaxes(data,0,axis)
                for offset in range(24):
                    weight = (24-offset)/48
                    near,far = view[offset].copy(),view[-1-offset].copy()
                    view[offset] = near*(1-weight)+far*weight
                    view[-1-offset] = far*(1-weight)+near*weight
            tile = Image.fromarray(data.astype(np.uint8))
            tile = ImageEnhance.Contrast(tile).enhance(.7)
            tile = Image.blend(tile,Image.new("RGB",tile.size,"#a1a666"),.16)
        tile.save(output/f"painted-{name}.png",optimize=True)
    for name,box,size in (("tree",(12,590,621,1185),(384,440)),("flowers",(647,736,1223,1114),(256,160))):
        sprite = sheet.crop(box)
        pixels = np.asarray(sprite).copy()
        rgb = pixels[:,:,:3].astype(float)
        # The author sheet preview includes a very pale neutral checker.
        chroma = rgb.max(2)-rgb.min(2)
        matte = np.maximum(255-rgb.min(2),chroma*2)
        pixels[:,:,3] = np.minimum(pixels[:,:,3],np.clip((matte-18)*6,0,255))
        sprite = trimmed(Image.fromarray(pixels))
        sprite.thumbnail(size,Image.Resampling.LANCZOS)
        canvas = Image.new("RGBA",size)
        canvas.paste(sprite,((size[0]-sprite.width)//2,size[1]-sprite.height))
        canvas.save(output/f"painted-{name}.png",optimize=True)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    furniture(args.source,args.output)
    rabbit(args.source,args.output)
    environment(args.source,args.output)
