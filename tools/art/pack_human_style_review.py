"""Register independent AI sprite studies to the existing cafÃƒÆ’Ã‚Â© atlas and rig."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageOps

from pack_illustrated_review import FURNITURE, contact_shadow, warp_face

MARKS = {
    "anime": (
        ((1379,145),(1551,59),(1723,143),(1556,212),(1398,336),(1574,389),(1705,327)),
        ((50,582),(221,502),(392,581),(224,655),(65,777),(240,830),(377,766)),
    ),
    "illustrated": (
        ((1379,116),(1507,51),(1723,139),(1608,207),(1399,326),(1609,405),(1712,333)),
        ((48,561),(179,495),(389,580),(270,650),(59,757),(269,847),(380,780)),
    ),
    "pixel": (
        ((1353,132),(1499,65),(1703,155),(1569,223),(1370,330),(1570,409),(1695,323)),
        ((79,541),(196,484),(407,570),(292,636),(88,727),(290,828),(395,738)),
    ),
}

def key_blue(image):
    values = np.asarray(image.convert("RGB")).astype(float)
    r,g,b = values.transpose((2,0,1))
    key = np.minimum((b-g-12)/12, (b-r-19)/19)
    alpha = np.clip(1-key,0,1)*255
    return Image.fromarray(np.dstack((values,alpha)).astype(np.uint8))

def key_anime_background(im,keep_filled=False):
    # Measure the fixed blue backdrop. For characters remove only connected
    # blue so the matching shades inside the chef's hair remain filled.
    pixels=np.asarray(im.convert("RGB")).astype(float)
    backdrop=np.median(pixels[:,:16].reshape(-1,3),axis=0)
    error=np.max(np.abs(pixels-backdrop),axis=2)
    background=Image.fromarray(np.where(error<23,0,255).astype(np.uint8)).copy()
    if keep_filled:
        ImageDraw.floodfill(background,(0,0),127)
        alpha=np.where(np.asarray(background)==127,0,255)
        if int(alpha[0,0])!=0:
            raise ValueError("Blue background flood did not clear the sheet boundary")
    else:
        alpha=np.where(error<23,0,255)
    return Image.fromarray(np.dstack((pixels,alpha)).astype(np.uint8))

def read_sheet(source,style,kind):
    raw=Image.open(source/f"{style}-{kind}.png")
    return key_anime_background(raw,kind=="people") if style=="anime" else key_blue(raw)

def crop_trim(im):
    bounds = im.getchannel("A").point(lambda v: 255 if v>=170 else 0).getbbox()
    if not bounds:raise ValueError("Blue-keyed cell has no art")
    return im.crop(bounds)

def select(im,points):
    mask = Image.new("L",im.size)
    ImageDraw.Draw(mask).polygon([(round(x*im.width),round(y*im.height)) for x,y in points],fill=255)
    out=im.copy()
    out.putalpha(Image.composite(im.getchannel("A"),Image.new("L",im.size),mask))
    return crop_trim(out)

def subcell(im,col,row,rows):
    w,h=im.size
    return im.crop((round(col*w/4),round(row*h/rows),round((col+1)*w/4),round((row+1)*h/rows)))

def pixel_pitch(im):
    # Measure the dominant spacing of color transitions. This is a source
    # diagnostic, not a substitute for a verified native generator canvas.
    a=np.asarray(im,dtype=np.float64)
    scores=[]
    for axis in (0,1):
        diff=np.abs(np.diff(a[...,:3],axis=axis)).sum(axis=2)
        trace=diff.sum(axis=1-axis)
        trace=trace-trace.mean()
        index=np.arange(len(trace))
        periods=np.linspace(3,10,141)
        magnitude=[abs(np.sum(trace*np.exp(2j*np.pi*index/p))) for p in periods]
        scores.append(round(float(periods[int(np.argmax(magnitude))]),2))
    return scores

def paste_into(canvas,im,rect,filter):
    x,y,w,h=rect
    canvas.paste(im.resize((w,h),filter),(x,y))

def people(source,out,style,stats):
    sheet=read_sheet(source,style,"people")
    factor=1 if style=="pixel" else 2
    size=64*factor
    sampler=Image.Resampling.NEAREST if factor==1 else Image.Resampling.LANCZOS
    atlas=Image.new("RGBA",(4*size,9*size))
    # Neck and skirt/vest hems, observed on the three independently generated
    # role rows and manually registered before export.
    necks=(.455,.397,.401) if style=="illustrated" else (.49,.423,.43)
    hems=(.837,.65,.803)
    if style=="anime":
        necks=(.435,.390,.397)
        hems=(.84,.751,.787)
    for role in range(3):
        for direction in range(4):
            patch=crop_trim(subcell(sheet,direction,role,3))
            if factor==1:
                stats.append({"source_role":role,"direction":direction,"inferred_pixel_pitch_yx":pixel_pitch(patch)})
            neck,hem=necks[role],hems[role]
            head=select(patch,[(0,0),(1,0),(1,neck-.02),(.67,neck+.018),(.32,neck+.018),(0,neck-.02)])
            torso=select(patch,[(.30,neck),(.66,neck),(.73,neck+.055),(.78,hem),(.23,hem),(.25,neck+.085)])
            # The existing artist mirrors the canvas for left-facing actors.
            # Canonicalize the matching authored view before storing it.
            if direction in (1,2):head=ImageOps.mirror(head);torso=ImageOps.mirror(torso)
            for layer,im in enumerate((head,torso)):
                dimensions=((28,26),(22,22))[layer] if factor==1 else (size-4,size-4)
                rect=(direction*size+2,(role+layer*3)*size+2,*dimensions)
                paste_into(atlas,im,rect,sampler)
            if direction!=0:continue
            # Author source cuts by role. Hands, trouser and shoe move on the
            # existing joint transforms instead of swapping full-body frames.
            paw=select(patch,[(.17,neck+.15),(.40,neck+.15),(.40,min(hem+.02,.81)),(.10,min(hem+.02,.81)),(.10,neck+.22)])
            leg=select(patch,[(.31,hem-.01),(.50,hem-.01),(.46,.94),(.28,.94)])
            shoe=select(patch,[(.19,.94),(.51,.94),(.51,1),(.19,1)])
            for column,part in enumerate((paw,leg,shoe)):
                dimensions=((5,13),(6,12),(8,4))[column] if factor==1 else (size-4,size-4)
                paste_into(atlas,part,(column*size+2,(role+6)*size+2,*dimensions),sampler)
    atlas.save(out/f"human-{style}-people.png")

def cabinet(sheet,style,turn):
    front=turn in (0,3)
    coords=MARKS[style][int(not front)]
    left,far,right,near=(16,108),(172,30),(328,108),(172,186)
    target=(left,far,right,near,(16,186),(172,264),(328,186))
    output=Image.new("RGBA",(344,276))
    # The generated burners drift across the worktop. Keep the real stove
    # vessel and its renderer-owned contact. A blank source enamel patch
    # supplies the correctly projected top under that separate vessel.
    tile=((1430,94,1485,120) if front else (166,520,221,547))
    if style=="anime":tile=((1436,133,1472,154) if front else (101,585,137,603))
    color_source=sheet.crop(tile).resize((55,26))
    top=warp_face(color_source,((0,13),(27,0),(54,13),(27,25)),(left,far,right,near),output.size)
    d=Image.new("L",output.size)
    ImageDraw.Draw(d).polygon((left,far,right,near),fill=255)
    output.paste(top,(0,0),d)
    for indices in ((0,3,5,4),(3,2,6,5)):
        src=tuple(coords[i] for i in indices)
        dst=tuple(target[i] for i in indices)
        face=warp_face(sheet,src,dst,output.size)
        mask=Image.new("L",output.size)
        ImageDraw.Draw(mask).polygon(dst,fill=255)
        output.paste(face,(0,0),mask)
    if turn in (2,3):output=ImageOps.mirror(output)
    return output

def props(source,out,style,stats):
    sheet=read_sheet(source,style,"props")
    sampler=Image.Resampling.NEAREST if style=="pixel" else Image.Resampling.LANCZOS
    atlas=Image.open(out/"painted-furniture.png").convert("RGBA")
    if style=="pixel":
        stats.append({"prop_source":"stove","inferred_pixel_pitch_yx":pixel_pitch(crop_trim(subcell(sheet,3,0,2)))})
    chair_regions=[FURNITURE[k][0] for k in ("chair_seat","chair_back")]
    for turn in range(4):
        front=turn in (0,3)
        sprite=crop_trim(subcell(sheet,int(not front),0,2))
        if turn in (2,3):sprite=ImageOps.mirror(sprite)
        chair=Image.new("RGBA",(168,228))
        top=28 if not front else 40
        paste_into(chair,sprite,(16,top,136,217-top),sampler)
        mask=Image.new("L",chair.size)
        # Split the photo-matte at the seat/back join, in a single registered
        # canvas. Recombining cannot create the earlier gap between pieces.
        split_y=101 if front else 129
        ImageDraw.Draw(mask).polygon([(0,0),(168,0),(168,split_y),(84,split_y-12),(0,split_y)],fill=255)
        empty=Image.new("RGBA",chair.size)
        for regions,is_back,offset in zip(chair_regions,(False,True),((0,56),(8,0)),strict=True):
            x,y,w,h=regions[turn]
            result=Image.composite(chair,empty,mask) if is_back else Image.composite(empty,chair,mask)
            cell=result.crop((offset[0],offset[1],offset[0]+w,offset[1]+h))
            if style=="pixel":cell=cell.resize((w//4,h//4),sampler).resize((w,h),sampler)
            atlas.paste(cell,(x,y))
        x,y,w,h=FURNITURE["stove_base"][0][turn]
        stove=cabinet(sheet,style,turn)
        if style=="pixel":stove=stove.resize((w//4,h//4),sampler).resize((w,h),sampler)
        atlas.paste(stove,(x,y))
    x,y,w,h=FURNITURE["table_body"][0][0]
    table=contact_shadow((w,h),(132,213,82,19))
    art=crop_trim(subcell(sheet,2,0,2)).resize((200,194),sampler)
    table.alpha_composite(art,(32,47))
    if style=="pixel":table=table.resize((w//4,h//4),sampler).resize((w,h),sampler)
    atlas.paste(table,(x,y))
    atlas.save(out/f"human-{style}-furniture.png",optimize=True)

    tree=crop_trim(subcell(sheet,2,1,2))
    tree=tree.resize((350,387),sampler)
    scene=contact_shadow((384,440),(192,398,80,19))
    scene.alpha_composite(tree,(17,0))
    if style=="pixel":scene=scene.resize((96,110),sampler)
    scene.save(out/f"human-{style}-tree.png")
    grass=crop_trim(subcell(sheet,1,1,2))
    base=grass.crop((grass.width//3,grass.height//3,2*grass.width//3,2*grass.height//3)).convert("L")
    detail=np.asarray(base.resize((64,64),sampler),dtype=float)
    # Quiet use of the sample's texture instead of tiling its visible clumps.
    turf=(169,188,144) if style=="anime" else (157,172,137)
    rgb=np.asarray(turf)+np.clip((detail-np.median(detail))*.14,-3,3)[:,:,None]
    Image.fromarray(rgb.astype(np.uint8)).save(out/f"human-{style}-lawn.png")

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--style",choices=("illustrated","pixel","anime"),action="append")
    args=parser.parse_args()
    stats=[]
    for style in (args.style or ("illustrated","pixel")):
        people(args.source,args.output,style,stats)
        props(args.source,args.output,style,stats)
    if stats:(args.source/"native-grid-observations.json").write_text(json.dumps(stats,indent=2),encoding="utf-8")
