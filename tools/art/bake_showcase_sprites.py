"""Small authored showcase sheets packed for the existing gameplay anchors."""
import argparse
from pathlib import Path
import random

import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFilter

from pack_cafe_art import Head

S = 2


def cell(width=128, height=128):
    return Image.new("RGBA", (width*S, height*S))


def ellipse(image, box, top, bottom):
    height, width = image.height, image.width
    x0,y0,x1,y1 = (v*S for v in box)
    yy,xx = np.mgrid[:height,:width]
    u,v = (2*xx-x0-x1)/(x1-x0), (2*yy-y0-y1)/(y1-y0)
    d = np.hypot(u,v)
    blend = np.clip(.23+.31*v+.21*u+.25*d,0,1)[...,None]
    light = np.array(ImageColor.getrgb(top))
    dark = np.array(ImageColor.getrgb(bottom))
    alpha = np.clip((1.0-d)*(y1-y0)*.5+.4,0,1)*255
    sample = np.concatenate((light+(dark-light)*blend,alpha[...,None]),2)
    image.alpha_composite(Image.fromarray(sample.astype("uint8")))


def path(image, points, color, width=None):
    d = ImageDraw.Draw(image)
    if width:
        d.line([(x*S,y*S) for x,y in points],fill=color,width=max(1,round(width*S)),joint="curve")
    else:
        curve = Head.curve(points)
        d.polygon([(x*S,y*S) for x,y in curve],fill=color)


def oval(image, box, color):
    ImageDraw.Draw(image).ellipse(tuple(v*S for v in box),fill=color)


def torso(species, view):
    im=cell()
    # Vellum wool cardigan, canvas work shirt and rounded canvas overalls.
    breadth = [40,36,46][species] - (5 if view==1 else 0)
    neck = [23,28,30][species]
    cent = 65 if view==1 else 63
    silhouette = [(cent-neck,23),(cent+neck,22),(cent+breadth-6,38),
                  (cent+breadth,74),(cent+breadth-6,99),(cent+12,106),
                  (cent-22,103),(cent-breadth+5,95),(cent-breadth+1,67),(cent-breadth+5,40)]
    mask=cell().getchannel("A")
    ImageDraw.Draw(mask).polygon([(x*S,y*S) for x,y in Head.curve(silhouette)],fill=255)
    fill=cell()
    ellipse(fill,(5,4,120,123),["#fff7e9","#fff5e2","#fff8e8"][species],["#856f66","#8e8376","#856d5f"][species])
    fill.putalpha(mask)
    im.alpha_composite(fill)
    path(im,[(cent-breadth+6,73),(cent-breadth+11,90),(cent-17,99),(cent+15,101),
             (cent+breadth-10,91)],"#aa9785",1.3)
    path(im,[(cent-breadth+9,42),(cent-breadth+15,34),(cent-12,30)],"#fff8e9",2.4)
    if view==2:
        path(im,[(cent-25,32),(cent-12,42),(cent+5,41),(cent+25,32)],"#9f8e83",1.9)
        if species==2:
            path(im,[(cent-15,35),(cent-9,67),(cent+13,68),(cent+22,36)],"#d5c1a4",3.0)
        return im
    if species==0:
        path(im,[(cent-21,26),(cent-9,31),(cent+5,50),(cent+21,29),(cent+26,24)],"#fbf1dc",4.3)
        path(im,[(cent+4,50),(cent+6,71),(cent+5,93)],"#7f746c",2.0)
        for y in (59,72,84): ellipse(im,(cent+3,y,cent+9,y+6),"#f4e7c9","#8a7569")
    if species==1:
        path(im,[(cent-24,28),(cent-8,40),(cent+1,35),(cent+18,27),(cent+12,42),(cent,46)],"#eee0c4")
        path(im,[(cent-24,68),(cent-11,66),(cent-7,79),(cent-18,86),(cent-26,80)],"#cabcab")
        path(im,[(cent-24,74),(cent-19,76),(cent-14,73)],"#786d60",1.6)
    if species==2:
        path(im,[(cent-26,29),(cent-22,70),(cent+23,71),(cent+27,29),(cent+19,34),
                 (cent+15,54),(cent-15,54),(cent-19,33)],"#ded3bd")
        path(im,[(cent-19,58),(cent+18,59)],"#eee8d0",2)
        for x in (cent-19,cent+18): ellipse(im,(x-3,57,x+3,63),"#fff7e0","#938375")
    return im


def wardrobe(out):
    atlas=Image.new("RGBA",(640,384))
    def paste(im,column,row):
        atlas.paste(im.resize((128,128),Image.Resampling.LANCZOS),(128*column,128*row))
    for species in range(3):
        for view in range(3):paste(torso(species,view),view,species)
    for leg in (0,1):
        layer=cell()
        ellipse(layer,(2,4,124,123),"#fff4db" if not leg else "#e7dbb9","#aa8d73")
        path(layer,[(18,38),(37,24),(83,30)],"#efe2cb",4)
        if not leg:
            for y in (45,65,82):path(layer,[(100,y),(112,y+7)],"#bd9e82",2)
        paste(layer,3,leg)
    for rear in (0,1):
        shoe=cell()
        ellipse(shoe,(0,11,122,118),"#694735","#382b26")
        ellipse(shoe,(2,6,123,105),"#c49065","#634932")
        path(shoe,[(21,91),(52,99),(92,93),(111,74)],"#625140",5)
        for x in ([26,36] if rear else [61,73]):
            path(shoe,[(x,37),(x+9,62)],"#ead7a9",4)
        paste(shoe,4,rear)
    atlas.save(out/"wardrobe.png",optimize=True)


def dish(stage):
    rng=random.Random(19)
    im=cell(128,72)
    ellipse(im,(6,15,122,70),"#746247","#7e684d")
    # Keep the shadow soft at the rim and replace the top with glazed ceramic.
    im.putalpha(im.getchannel("A").point(lambda a: a//5))
    ellipse(im,(7,9,119,62),"#f1e1be","#907d58")
    ellipse(im,(7,7,119,57),"#fff8e7","#c0ad87")
    ellipse(im,(12,10,114,55),"#e2cb9d","#c3a878")
    ellipse(im,(14,11,112,54),"#f6e7c4","#ded0a1")
    path(im,[(17,31),(23,22),(33,17),(48,14)],"#fff6de",1.5)
    if stage<4:
        # Roast chicken against potato puree, green beans and roasted tomatoes.
        portion=1-stage*.14
        ellipse(im,(23,19,23+38*portion,44),"#ffedbd","#c79c59")
        for i in range(10-stage*2):
            x=26+rng.random()*25*portion
            y=24+rng.random()*11
            oval(im,(x,y,x+2.8,y+1.4),["#fce7b2","#d9b67a"][i%2])
        if stage<3:
            path(im,[(58,25),(67,18),(86,18),(99,27),(101,36),(88,44),(67,44),(58,36)],"#995732")
            path(im,[(59,25),(69,18),(87,19),(97,26),(94,34),(83,39),(68,37)],"#d3924c")
            for x in (68,76,85):path(im,[(x,22),(x-1,28),(x-5,33)],"#a6653b",1.5)
        if stage<2:
            for i in range(4-stage*2):
                x=58+i*4
                path(im,[(x,12+i%2*2),(x+8,15+i%2*2),(x+12,22)],["#52784e","#7c9a5c"][i%2],2.7)
            for x,y in [(88,44),(99,39)]:
                ellipse(im,(x-5,y-4,x+5,y+3),"#f18a54","#a64937")
                oval(im,(x-2,y-2,x+1,y),"#ffd18a")
    if stage in (3,4):
        for x,y in [(64,33),(83,39),(51,41),(39,30)]:
            ellipse(im,(x-2,y-1,x+2,y+1),"#b58c55","#9e7552")
    return im


def glass(level, shadow):
    im=cell(48,60)
    if shadow:
        oval(im,(6,48,46,60),"#58493332")
    # The 12px nominal sprite puts the lip at the same -9px spout anchor.
    path(im,[(9,12),(39,12),(35,46),(32,51),(16,51),(13,47)],"#d8e0c8bd")
    if level:
        h=48-23*level/12
        path(im,[(13,h),(35,h),(32,48),(16,48)],"#cf8f45")
        ellipse(im,(13,h-3,35,h+4),"#ffe09b","#e6ad5b")
    path(im,[(10,17),(12,37),(15,47),(29,49)],"#fffae7",1.6)
    path(im,[(38,17),(36,37),(34,47),(27,51)],"#8daca0",1.5)
    ellipse(im,(9,6,39,17),"#fcf2d9","#879e90")
    ellipse(im,(11,8,37,15),"#bbcdb7","#d6dfc5")
    path(im,[(11,10),(19,7),(27,7)],"#fff8e4",1)
    if level>=9:
        path(im,[(29,27),(31,20),(36,18),(40,21),(37,25),(31,27)],"#739259")
    return im


def tableware(out):
    atlas=Image.new("RGBA",(128*6,132))
    for i in range(6):
        atlas.paste(dish(i).resize((128,72),Image.Resampling.LANCZOS),(i*128,0))
    for shadow in range(2):
        for filled in range(2):
            atlas.paste(glass(12*filled,shadow).resize((48,60),Image.Resampling.LANCZOS),((2*shadow+filled)*48,72))
    atlas.save(out/"tableware.png",optimize=True)


def wall_picture(out, painting):
    im=Image.new("RGBA",(120,124))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((5,6,116,121),radius=6,fill="#604a36")
    d.rounded_rectangle((3,3,114,118),radius=6,fill="#987252")
    d.rounded_rectangle((7,7,109,113),radius=3,outline="#d9aa71",width=3)
    d.rectangle((13,13,104,107),fill="#f5e0b7")
    pic=Image.open(painting).convert("RGB").resize((82,84),Image.Resampling.LANCZOS)
    im.paste(pic,(18,18))
    im.save(out/"wall-art.png",optimize=True)


def garden_pocket(out):
    image = cell(192,112)
    oval(image,(8,58,185,109),"#4f533c30")
    for x,y,w in [(24,78,32),(65,73,48),(118,57,38),(152,68,24)]:
        path(image,[(x,y+13),(x+6,y+1),(x+w-10,y),(x+w,y+9),(x+w-9,y+23),(x+3,y+24)],"#888575")
        path(image,[(x+2,y+11),(x+7,y),(x+w-10,y-1),(x+w-2,y+7),(x+w-11,y+18),(x+7,y+18)],"#bcb193")
        path(image,[(x+7,y+2),(x+w*.51,y+3),(x+w-8,y+8)],"#d3c39e",1.5)
    for x,y in [(15,81),(53,83),(109,66),(165,84),(135,90)]:
        path(image,[(x-8,y+8),(x-9,y-7),(x-5,y-3),(x,y+5),(x+3,y-14),(x+6,y+5),(x+13,y-1),(x+8,y+12)],"#81925d")
    for x,y in [(10,79),(16,72),(107,60),(112,54)]:
        for dx,dy in [(-2,0),(2,0),(0,-2),(0,2)]:
            oval(image,(x+dx-2,y+dy-2,x+dx+2,y+dy+2),"#f6d5a4")
        oval(image,(x-1,y-1,x+1,y+1),"#bb8b4a")
    image.resize((192,112),Image.Resampling.LANCZOS).save(out/"garden.png",optimize=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    parser.add_argument("--painting",type=Path)
    args=parser.parse_args()
    wardrobe(args.output)
    tableware(args.output)
    garden_pocket(args.output)
    if args.painting:
        wall_picture(args.output,args.painting)
