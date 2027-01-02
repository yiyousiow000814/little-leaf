from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',40)
def sheet(out,L,cols=2):
    w,h=1600,900;r=-(-len(L)//cols);o=Image.new('RGB',(w*cols+20*(cols-1),(h+70)*r),'#f6f2e8');d=ImageDraw.Draw(o)
    for i,(f,t) in enumerate(L):
        x,y=i%cols*(w+20),i//cols*(h+70);d.text((x+16,y+12),t,font=F,fill='#3a3230');o.paste(Image.open(f).convert('RGB').resize((w,h)),(x,y+70))
    o.save(out,quality=92)
D='story/车站设计/小叶车站/'
sheet(D+'22_西边人行道_改过_Godot测试场景.jpg',[('看_道_正面.jpg','正门前：门口跟地板一样平，两边慢慢接到街上（Godot 测试场景）'),('看_道_南近.jpg','南半边：街在下，雨棚在上，石挡墙和栏杆（Godot 测试场景）'),('看_道_南头.jpg','南头：十级石阶上到雨棚下面（Godot 测试场景）'),('看_道_北.jpg','北半边：街比站房高，雨棚收窄不落柱（Godot 测试场景）')])
sheet(D+'23_西边人行道_晚上_改过_Godot测试场景.jpg',[('看_夜_道_正面.jpg','晚上，正门前（Godot 测试场景）'),('看_夜_道_南头.jpg','晚上，南头石阶（Godot 测试场景）')])
a=Image.open(D+'22_西边人行道_改过_Godot测试场景.jpg').resize((1610,970));b=Image.open(D+'23_西边人行道_晚上_改过_Godot测试场景.jpg').resize((1610,485));o=Image.new('RGB',(1610,1455));o.paste(a,(0,0));o.paste(b,(0,970));o.save('/tmp/t/l.jpg')
