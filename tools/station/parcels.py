"""Station Street design ledger. Unnamed uses are study-only, not new canon.
Each row specifies two sides of the street elevation, stair centre in metres, floor, and upper-use plan.
"""
lots={
 # Windows: bow, picture, shutter, arcade, masonry, canopy, veranda, lattice
 1:('寄宿旅舍','VVV|AS',-8.65,'986349','sleep study'),
 2:('旧书店','LP|LLL',7.16,'905632','archive read'),
 3:('候车茶室','AAA|AAA',-9.25,'94afb1','tea sleep'),
 4:('陶器工房','PP|WSA',10.47,'ca8760','craft archive'),
 5:('邮局','WM|AAP',-8.67,'ab8060','post'),
 6:('烘焙坊','CC|VP',8.86,'c28852','meal study'),
 7:('装帧室','LSL|LP',-7.58,'744936','archive craft'),
 8:('玻璃工坊','P|PP',9.38,'8fa6ac','craft read'),
 9:('修钟铺','LA|PL',-7.43,'845137','study'),
 10:('河畔旅馆','VVV|VVV',10.09,'bcae94','sleep tea'),
 11:('花店','BP|PB',-9.44,'a8c28b','garden'),
 12:('Little Leaf Café','BCP|CCB',8.4,'b87d51','read'),
 13:('家具店','MW|PP',-9.70,'ac7841','craft'),
 14:('布行','SC|CLS',8.21,'b98a77','weave sleep'),
 15:('裁缝铺','BC|SL',-8.12,'b87a69','weave'),
 16:('木偶剧场','AVA|AWA',9.04,'874c38','stage craft'),
 17:('照相馆','AP|MP',-8.29,'6c5443','studio'),
 18:('乐器行','ML|LL',9.04,'865339','stage study'),
 19:('理发店','BB|AB',-10.18,'99adab','rest'),
 20:('灯具店','LW|SP',7.1,'996131','study craft'),
 21:('茶叶铺','LS|VV',-8.11,'928351','tea archive'),
 22:('水岸食堂','AA|VVA',9.17,'809d9d','meal rest'),
 23:('琴房','AL|PA',-7.16,'875846','stage sleep'),
 24:('画材铺','PCM|WP',10.35,'cea372','studio archive'),
 25:('测绘室','WP|AL',-8.1,'708989','study studio'),
 26:('果酱工房','CV|CS',9.58,'b76a48','meal garden'),
 28:('木工学校','MWP|VL',-9.1,'945535','craft study'),
 30:('河湾阅览室','AAA|VA',9.56,'9e865f','read archive'),
 87:('小苗圃','P|C',-4.63,'c58b54','garden study'),
 88:('织补间','LS|MC',6.58,'95674a','weave rest'),
 89:('旧楼','SSLS|WLSL',10.3,'835539','sleep study rest')
}
styles.update({87:('eee1b6','597857','9aaa64'),88:('e9c59b','803e4c','c78067'),89:('dcb69a','654e58','a67166')})
def lot_of(i,a):
 return {2087:87,2088:88,462:89}.get(i,a.get('number',0))
def elevation(num,front,w,h,n,dx):
 wall,ink,canvas=styles[num][:3];y=front
 rule=lots[num][1]
 for s,order in [(-1,rule.split('|')[0][::-1]),(1,rule.split('|')[1])]:
  edge=dx+s*1.24
  unit=(w/2-s*edge)/sum(dict(W=1.72,L=1,M=.48,A=.99,P=1.36,B=1.04,V=1.12,C=1,S=.72)[m] for m in order)
  for j,m in enumerate(order):
   b=unit*dict(W=1.72,L=1,M=.48,A=.99,P=1.36,B=1.04,V=1.12,C=1,S=.72)[m]
   u=edge+s*b/2
   if m=='M':
    block(u,y-.148,h/2,b,.3,h,wall)
    for k in range(1,int(h/.32)):
     block(u,y+.01,k*.32,b-.032,.082,.293,shade(ink,.99+.048*(k%4)))
    edge+=s*b
    continue
   width=b-min(.886,b*.338)
   L=.38 if m in 'BCPV' else .84
   if num in (8,13,15,17,19,23):L=.241
   top=2.64 if m!='S' else 2.34
   # actual storefront opening; glass and joinery are visible from both sides
   for t in [-1,1]:block(u+t*(b+width)*.25,y-.141,h*.5,(b-width)*.5,.282,h,wall)
   block(u,y-.141,L/2,width,.282,L,wall)
   block(u,y-.141,(top+h)/2,width,.282,h-top,wall)
   block(u,y+.041,L/2,b,.16,L,ink)
   block(u,y+.074,L,b-.18,.309,.097,iv)
   block(u,y+.073,top+.07,b-.126,.264,.159,ink)
   with surface('glass'):
    quad(point(u-width/2,y-.087,L),point(u-width/2,y-.087,top),point(u+width/2,y-.087,top),point(u+width/2,y-.087,L),'a5c4c7')
   frames=max(2,round(width/(.694 if m=='L' else 1.36)))
   for k in range(frames+1):
    a=u+width*(k/frames-.5)
    block(a,y-.092,(L+top)/2,.102 if k in (0,frames) else .057,.363,top-L,ink)
   block(u,y-.071,top-.465,width,.33,.063,ink)
   if m in 'AB':
    radius=min(.59,width*.234)
    for k in range(frames):
     a=u+width*((k+.5)/frames-.5)
     for q in range(10):
      def arc(t):return (a+.5*width/frames*cos(t),y+.097,top-radius+sin(t)*radius)
      beam(arc(pi*q/10),arc(pi*(q+1)/10),.044,gold)
   if m=='L':
    for k in [1,2]:block(u,y,.921+k*.367,width,.16,.052,ink)
   if m in 'CB' or num==11 or (num in (2,3,6,12,15,21,22,26) and m!='V'):canopy(u,y+.06,3.062,b-.21,canvas)
   if m=='V':
    block(u,y+.761,3.16,b,1.54,.197,ink,-.117)
    for t in [-1,1]:
     a=u+t*(b*.5-.192)
     z0=H(X+C*a-S*(y+1.397))-H0
     pole(a,y+1.397,z0,.116,3.07-z0,ink,.077)
     beam((a,y+1.397,2.45),(a-.535*t,y+1.397,3.059),.072,ink)
   if num in (1,10,11,12,21,87,89) and (m in 'SCB' or num==11):
    if not (num in [16,18,20,22,24,26] and s<0):flowerbox(u,y+.294,L-.118,b*.779,ink)
   if m=='W':
    for t in [-1,1]:
     for k in range(3):block(u+t*(width/2+.134),y+.178,.31+k*.89,.266,.209,.813,ink)
   for floor in range(1,n):
    z=3*floor

    cnt=max(1,round(b/(2.16 if m in 'LPW' else 3.54)))
    for k in range(cnt):
     x=u+b*((k+.5)/cnt-.5)
     size=min(b/cnt*.67,2.352)
     if floor==1 and abs(x-dx)<1.085+size*.5:continue
     window(x,y,z+.584,size,1.89,ink,m in 'CAB')
     if m in 'SC' and size>1.3:
      for t in [-1,1]:block(x+t*(size*.5+.198),y+.098,z+1.493,.303,.219,1.877,ink)
    if m in 'BV' or (m=='P' and floor==n-1 and num%2):
     block(u,y+.61,z+.278,b-.076,1.396,.211,ink)
     for zz in [.434,1.243]:block(u,y+1.26,z+zz,b-.1,.093,.103,gold)
     for k in range(int(b/.237)):pole(u-b*.5+.16+k*.237,y+1.247,z+.417,.028,.819,ink)
     for t in [-1,1]:flowerbox(u+t*b*.266,y+1.26,z+.854,b*.338,ink)
   block(edge,y+.085,h*.5,.18,.24,h,ink if m in 'LSVW' else iv)
   if num in (11,12,15,19,21,87) or m=='V':
    for k in range(3):cascade(edge+.104*k,y+.34,h-.163,random.uniform(.568,1.986),True,14)
   edge+=s*b
 # header above double door, transom, address
 block(dx,y-.145,(h+2.78)/2,2.48,.29,h-2.78,wall)
 for t in [-1,1]:
  block(dx+t*1.312,y-.043,1.395,.149,.427,2.79,ink)
  block(dx+t*1.395,y+.19,1.395,.158,.348,2.79,ink)
  if num not in (18,20) or t>0:lantern(dx+t*1.569,y+.225,2.26)
 for z in [2.797,3.14,h-.14]:block(dx,y+.163,z,2.998,.55,.126,ink)
 block(dx,y+.184,2.949,2.83,.256,.263,ink)
 if num<80:label(dx,y+.332,2.961,str(num).zfill(2),.204)
 if num==12:
  beam((dx,y,4.428),(dx,y+.326,4.428),.952,ink,steps=32)
  leaf(dx,y+.333,4.428,.961)
 elif num==9:
  beam((dx,y,4.536),(dx,y+.229,4.536),1.204,ink,steps=32)
  clock(dx,y+.233,4.536,1.041)
 else:
  window(dx,y,3.66,1.51,1.91,ink,num%2)
 if num in [5,9,13,14,19,23,25]:
  for q in [-1,1]:
   beam((dx,y+.944,3.596),(dx+q*1.994,y+.944,3.064),.106,gold)
   beam((dx+q*1.73,y+.13,2.568),(dx+q*1.73,y+.938,3.019),.056,ink)
   quad(point(dx,y,3.597),point(dx+q*2.018,y,3.067),point(dx+q*2.018,y+.986,3.067),point(dx,y+.986,3.597),canvas)
 for k in range(1,n):
  block(0,y+.116,k*3+.155,w+.092,.293,.13,ink)
  block(0,y+.172,k*3+.024,w+.14,.229,.103,iv)
 for t in [-1,1]:
  block(t*(w/2-.148),y+.066,h/2,.293,.303,h,ink)
