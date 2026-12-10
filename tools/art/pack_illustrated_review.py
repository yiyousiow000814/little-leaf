"""Crop illustrated review source layers into the existing Godot sprite layouts."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

# These are existing atlas regions, with sprite bounds in that cell's 4Ã— space.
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

# Hand-registered marks on each painted worktop: left, back, right and
# near corners, then the same three visible corners at the cabinet base.
WORKTOP_MARKS = {
    "stove_base": (
        ((66,439),(183,380),(306,424),(209,475),(74,634),(205,671),(298,628)),
        ((421,430),(545,377),(656,424),(565,473),(431,626),(563,670),(648,620)),
    ),
    "counter": (
        ((744,449),(832,392),(1041,449),(967,502),(750,615),(967,680),(1038,630)),
        ((1113,454),(1323,391),(1398,444),(1185,504),(1118,616),(1185,679),(1396,612)),
    ),
    "sink": (
        ((50,824),(131,766),(315,824),(230,868),(63,1010),(232,1060),(308,1007)),
        ((409,806),(535,766),(673,802),(564,853),(415,1006),(564,1054),(668,1001)),
    ),
}

def warp_face(source, source_corners, target_corners, size):
    # Solve an inverse homography once per surface during export.
    rows, coordinates = [], []
    for (sx,sy),(x,y) in zip(source_corners,target_corners,strict=True):
        rows.extend(((x,y,1,0,0,0,-sx*x,-sx*y),(0,0,0,x,y,1,-sy*x,-sy*y)))
        coordinates.extend((sx,sy))
    inverse = np.linalg.solve(rows,coordinates)
    return source.transform(size,Image.Transform.PERSPECTIVE,inverse,Image.Resampling.BICUBIC)

def sink_tap(sheet,back,mirror):
    # The tap is upright. Do not apply the basin-plane homography to it.
    if back:
        edge = ((469,782),(483,766),(490,766),(500,730),(520,713),(545,709),
                (561,724),(557,753),(539,749),(531,742),(518,754),(516,773),
                (550,779),(564,786),(559,808),(495,819),(474,810))
    else:
        edge = ((159,753),(171,721),(184,714),(205,714),(221,732),(228,758),
                (230,759),(256,764),(267,778),(265,799),(238,808),(202,801),
                (173,789))
    box = (min(x for x,y in edge),min(y for x,y in edge),max(x for x,y in edge),max(y for x,y in edge))
    tap = sheet.crop(box)
    selection = Image.new("L",tap.size)
    ImageDraw.Draw(selection).polygon([(x-box[0],y-box[1]) for x,y in edge],fill=255)
    tap.putalpha(Image.composite(tap.getchannel("A"),Image.new("L",tap.size),selection))
    tap = tap.resize((87,105),Image.Resampling.LANCZOS)
    return ImageOps.mirror(tap) if mirror else tap

def project_worktop(sheet,key,turn,size):
    back = turn in (1,2)
    mirror = turn in (2,3)
    # Local kitchen projection is (34*(x-z),17*(x+z)); the existing
    # full-cell product span is 39/34. Atlas resolution is 4 pixels/unit.
    origin_x = 172
    origin_y = 240 if key=="sink" else (196 if key=="stove_base" else 188)
    top_height = {"counter":20,"stove_base":22,"sink":21}[key]
    top_y = origin_y - 4*top_height
    left,far,right,near = ((origin_x-156,top_y),(origin_x,top_y-78),
                           (origin_x+156,top_y),(origin_x,top_y+78))
    # Existing atlas cells leave a few pixels under each visible foot.
    base_y = min(size[1]-8,origin_y+78)
    foot_l,foot_n,foot_r = ((left[0],base_y-78),(origin_x,base_y),(right[0],base_y-78))
    target = (left,far,right,near,foot_l,foot_n,foot_r)
    marks = WORKTOP_MARKS[key][int(back)]
    # Limit reads to this one source drawing. Sink tap and burner texture can
    # extend above the top polygon, but may not sample neighboring sprites.
    x0,y0,x1,y1 = {"stove_base":(0,369,362,699),
                   "counter":(724,369,1086,699),
                   "sink":(0,699,362,1086)}[key]
    if back:x0+=362;x1+=362
    source = sheet.crop((x0,y0,x1,y1))
    marks = tuple((x-x0,y-y0) for x,y in marks)
    result = Image.new("RGBA",size)
    for indices in ((0,1,2,3),(0,3,5,4),(3,2,6,5)):
        reference = tuple(marks[i] for i in indices)
        destination = tuple(target[i] for i in indices)
        face = warp_face(source,reference,destination,size)
        mask = Image.new("L",size)
        ImageDraw.Draw(mask).polygon(destination,fill=255)
        result.paste(face,(0,0),mask)
    if mirror:
        result = ImageOps.mirror(result)
    if key=="sink":
        # KitchenWorktopGeometry.surface((0, SINK_TAP_BACK),30,turn).
        mount = ((201,142),(201,170),(143,170),(143,142))[turn]
        tap = sink_tap(sheet,back,mirror)
        result.alpha_composite(tap,(mount[0]-tap.width//2,mount[1]-tap.height))
    return result

def table_sprite(sprite,size):
    # Calibrate by tabletop radius and table service height, leaving the feet
    # in their existing anchor band. The illustrated cell is not a new footprint.
    result = Image.new("RGBA",size)
    width = 200
    contact_center = 204-27*4
    rim_half = 48
    scaled = sprite.resize((width,192),Image.Resampling.LANCZOS)
    result.paste(scaled,((size[0]-width)//2,contact_center-rim_half))
    return result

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
            if key in WORKTOP_MARKS:
                cell_image = project_worktop(sheet,key,turn,(w,h))
            elif key=="table_body":
                cell_image = table_sprite(sprite,(w,h))
            else:
                cell_image = Image.new("RGBA",(w,h))
                place(cell_image,sprite,target)
            if key in ("table_body","chair_seat","plant"):
                feet = {"table_body":(132,210,85,21),"chair_seat":(84,133,45,13),
                        "plant":(96,298,45,14)}[key]
                cell_image = Image.alpha_composite(contact_shadow((w,h),feet),cell_image)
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

def contact_shadow(size,feet):
    x,y,rx,ry = feet
    shadow = Image.new("RGBA",size)
    ImageDraw.Draw(shadow).ellipse((x-rx,y-ry,x+rx,y+ry),fill=(54,68,51,48))
    return shadow.filter(ImageFilter.GaussianBlur(9))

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
    oak = sheet.crop((19,19,612,565)).convert("RGB").resize((512,512),Image.Resampling.LANCZOS)
    oak = ImageEnhance.Contrast(oak).enhance(.70)
    oak = Image.blend(oak,Image.new("RGB",oak.size,"#bc9b77"),.30)
    oak.save(output/"painted-oak.png",optimize=True)

    # Keep only painted paper grain, eliminating the large shapes that repeat.
    # This stays on the existing four-vertex grass plane at runtime.
    wash = sheet.crop((641,19,1235,565)).convert("L").resize((192,192),Image.Resampling.LANCZOS)
    detail = np.asarray(wash).astype(float) - np.asarray(wash.filter(ImageFilter.GaussianBlur(3)))
    turf = np.asarray((157,172,137)) + np.clip(detail,-3,3)[:,:,None]
    Image.fromarray(turf.astype(np.uint8)).save(output/"painted-lawn.png",optimize=True)
    for name,box,size in (("tree",(12,590,621,1185),(384,440)),("flowers",(647,736,1223,1114),(256,160))):
        sprite = sheet.crop(box)
        pixels = np.asarray(sprite).copy()
        rgb = pixels[:,:,:3].astype(float)
        # The author sheet preview includes a very pale neutral checker.
        chroma = rgb.max(2)-rgb.min(2)
        matte = np.maximum(255-rgb.min(2),chroma*2)
        pixels[:,:,3] = np.minimum(pixels[:,:,3],np.clip((matte-18)*6,0,255))
        sprite = trimmed(Image.fromarray(pixels))
        if name=="tree":
            sprite.thumbnail((350,387),Image.Resampling.LANCZOS)
            root_y = 387
            canvas = contact_shadow(size,(192,396,81,16))
            roots = sheet.crop((656,935,1210,1100))
            pixels = np.asarray(roots).copy()
            rgb = pixels[:,:,:3].astype(float)
            matte = np.maximum(255-rgb.min(2),(rgb.max(2)-rgb.min(2))*2)
            pixels[:,:,3] = np.minimum(pixels[:,:,3],np.clip((matte-27)*2.5,0,176))
            roots = Image.fromarray(pixels).resize((122,29),Image.Resampling.LANCZOS)
            canvas.alpha_composite(roots,(130,root_y-9))
            canvas.alpha_composite(sprite,((size[0]-sprite.width)//2,root_y-sprite.height))
        else:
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
