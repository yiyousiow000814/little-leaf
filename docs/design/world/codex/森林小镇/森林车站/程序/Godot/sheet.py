# 拼给人看的图。sheet(出图, [(标题, 图)], 几列, 宽, 高, 下面的字)
from PIL import Image,ImageDraw,ImageFont
F='/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
def im_(p,w,h):i=Image.open(p).convert('RGB') if isinstance(p,str) else p;return i.resize((w,h),Image.LANCZOS)
def sheet(out,items,cols,w,h,note=(),pad=14,cap=46):
    r=(len(items)+cols-1)//cols;im=Image.new('RGB',(cols*(w+pad)+pad,r*(h+cap+pad)+pad+(40*len(note)+16 if note else 0)),'#f7f4ec');d=ImageDraw.Draw(im);ft=ImageFont.truetype(F,28);fn=ImageFont.truetype(F,24)
    for i,(t,g) in enumerate(items):x=pad+i%cols*(w+pad);y=pad+i//cols*(h+cap+pad);d.text((x+4,y+6),t,font=ft,fill='#3a3a38');im.paste(im_(g,w,h),(x,y+cap))
    for k,l in enumerate(note):d.text((pad+4,im.height-40*len(note)-8+40*k),l,font=fn,fill='#3a3a38')
    im.save(out,quality=92)
