exec(open('/tmp/x/v6/sheet.py').read())
Z=8.4;rows=[(8,272),(268,532),(528,792),(788,1076)];W=2420;H=int(44*Z)
im=Image.new('RGB',(W,150+4*(H+92)),'#fffdf6');d=ImageDraw.Draw(im)
d.text((40,28),'站前街整条街的平面图  1084 米，从东头（第一行右边）往西走',font=FT(38),fill='#26302c')
d.text((40,84),'上面是北。数字是离东头多少米。黄点=路灯，绿圆=街树，红点=红绿灯，深绿长方=候车亭。没有放大到真的比例尺，细尺寸看后面几张。',font=FT(22),fill='#555')
for r,(a,b) in enumerate(rows):
  p,X=plan(a,b,Z,-22,22);x0=W-40-p.width;y0=140+r*(H+92)+40;im.paste(p,(x0,y0));Y=lambda q:(X(q)[0]+x0,X(q)[1]+y0)
  for s in range(int(a//20*20+20),int(b),20):x,y=Y((s,0));d.text((x,y0+p.height+4),str(s),font=FT(18),fill='#555',anchor='ma');d.line([x,y0+p.height-6,x,y0+p.height],fill='#555',width=2)
  for m in MT:
    if a+4<m['s']<b-4:x,y=Y((m['s'],m['sg']*19.5));tag(d,x,y,m['n'] if not m['n'].startswith('小巷') else '小巷',17,'#fff','#7a4a36')
  for z in ZEB:
    if a+3<z<b-3:x,y=Y((z,0));tag(d,x,y0-16,'斑马线'+('\n红绿灯' if min(abs(z-q) for q in(169,438.9,646,855))<.5 else ''),15,'#fff','#3a4e8c','mm') if 0 else tag(d,x,y0-14,('红绿灯斑马线' if min(abs(z-q) for q in(169,438.9,646,855))<.5 else '斑马线'),15,'#fff','#3a4e8c')
  for p_,q_,sd,k in BUS:
    c=(p_+q_)/2
    if a+6<c<b-6:x,y=Y((c,sd*14.2));tag(d,x,y,k+'停位',15,'#26302c','#f3cf6d')
  if a<438.9<b:
    for c,sd in((432.8,1),(445.,-1)):x,y=Y((c,sd*5));tag(d,x,y,'掉头',16,'#fff','#2f6fb5')
im.save('/tmp/x/v6/图纸1.png');print(im.size)
