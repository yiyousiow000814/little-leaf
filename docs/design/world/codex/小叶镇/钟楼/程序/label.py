from PIL import Image,ImageDraw,ImageFont
import subprocess,sys
fp='/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
F=ImageFont.truetype(fp,30);f=ImageFont.truetype(fp,24)
for n,k,t in[(1,'far','外形：从站前街路口看'),(2,'front2','正门这一面，朝站前街的楼梯'),(3,'sq1','广场近图：树下的长椅'),(4,'top','俯视'),(5,'n_near','晚上八点半'),(6,'n_far','晚上，从站前街路口看'),(7,'sec','剖开看里面：楼梯、钟的机器、大钟'),(8,'door_in','门打开，门口跟广场一样平'),(9,'w3','二楼双窗近看')]:
    im=Image.open(f'/tmp/g/v/{k}.jpg').convert('RGB');o=Image.new('RGB',(im.width,im.height+64),'#f6f0e2');o.paste(im,(0,64));d=ImageDraw.Draw(o);d.text((24,13),t,font=F,fill='#3b4a42');s='设计图，在最新的游戏场景里试装';d.text((im.width-24-d.textlength(s,font=f),18),s,font=f,fill='#7a7365');o.save(f'{sys.argv[1]}/{n}_{t.split("：")[0].split("，")[0]}{"_远" if n==6 else ""}.jpg',quality=93)
