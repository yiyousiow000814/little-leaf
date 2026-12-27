# Art direction per lot. Keep the approved footprint and ridge height.
# facade, joinery, canvas, main motif, feature offset, number of attic bays
styles={
1: ('ebcc9f','855640','c07952','gallery',-1,2),
2: ('eee1c8','3e675b','698c78','stud',1,3),
3: ('f8e5b4','56687b','7795a2','portico',0,0),
4: ('cc9675','664947','c48e4f','belvedere',1,1),
5: ('cf8059','7a342f','ba5f43','post',0,2),
6: ('eed3a5','845536','859c5f','terrace',1,4),
7: ('f3ddbf','4e796d','779a89','stud',-1,0),
8: ('dbaf8b','7f5144','c2693c','bay',1,0),
9: ('e6c58f','3a5a62','70898b','watch',-1,1),
10:('f1dfc4','47586c','557990','gallery',1,0),
11:('f8dfb3','577354','c89187','florist',0,2),
12:('feeac7','407568','81a67c','leaf',0,3),
13:('e6b985','754e32','d39051','joiner',1,2),
14:('f3d7bd','74535d','b88175','portico',0,4),
15:('f3cebb','774a62','b96978','tailor',-1,1),
16:('d8ab87','4c5947','9aaa5c','stud',1,2),
17:('d1b093','624133','926a51','studio',0,2),
18:('fce7bd','955939','d49353','bay',-1,1),
19:('f0e2c8','3d546b','71929a','barber',1,0),
20:('d8bca1','3d6555','9ba664','terrace',-1,0),
21:('efc197','714f3a','ac7951','stud',0,1),
22:('e6d2a1','7d5440','c58249','gallery',-1,3),
23:('e7bf9b','644356','a67c89','belvedere',-1,4),
24:('f3e1bd','487564','87ac87','bay',1,2),
25:('d9b793','425b6c','7d9da2','portico',1,1),
26:('ecc298','8a4b39','c66751','terrace',0,1),
28:('eec697','644b3f','956242','stud',-1,4),
30:('f6e5ba','435957','75917b','belvedere',0,3)}
def signature(w,d,h,r,num,c):
 wall,ink,awning,style,side,bays=styles[num];y=d/2
 if style=='leaf':return
 if style=='florist':
  # conservatory crown, verdigris ribs and hanging garlands
  for j in range(-4,5):
   u=j*.784
   block(u,y-1.197,h+1.071,.753,3.51,2.413,'678c85')
   block(u-.39,y+.561,h+1.088,.07,.087,2.29,'f3d4a4')
   for k in range(5):
    t=k*pi*.1;a=t+pi*.1
    def at(x,t):return point(x,y-2.307+2.92*cos(t),h+2.213+1.47*sin(t))
    quad(at(u-.388,t),at(u+.388,t),at(u+.388,a),at(u-.388,a),shade('95c8b1',.889+.141*sin(t)))
    beam((u-.39,y-2.307+2.92*cos(t),h+2.213+1.47*sin(t)),(u-.39,y-2.307+2.92*cos(a),h+2.213+1.47*sin(a)),.044,'f8dab0')
   cascade(u,y+.66,h+.28,random.uniform(.5,1.581),True,13)
  block(0,y+.62,h+2.19,7.222,.13,.123,gold)
  block(0,y+.613,h+.363,7.214,.17,.451,ink)
  for s in [-1,1]:
   pole(s*3.507,y+.6,h-.116,.099,2.466,ink)
   orb(s*3.507,y+.6,h+2.427,.139,gold)
 # Separate dominant roof masses. Ridge lines terminate inside the main slope.
 if style in ('stud','post','bay','watch','joiner','studio','belvedere','tailor'):
  x=w*.29*side
  a=w*(.167 if side else .24)
  b=min(r-.72,a*1.056)
  for s in [-1,1]:
   tri(point(x,y+.159,h+b),point(x+s*a,y+.159,h-.22),point(x,y+.159,h-.22),wall)
   quad(point(x,y+.794,h+b),point(x+s*a,y+.794,h-.16),point(x+s*a,y-d*.46,h-.16),point(x,y-d*.46,h+b),c)
   for yy,z,col,rad in [(.83,0,ink,.157),(.841,-.21,iv,.091)]:
    beam((x,y+yy,h+b+z),(x+s*a,y+yy,h+z-.16),rad,col)
   for k in range(1,int(a)):
    top=b-(b+.22)*k/a
    if k>1:block(x+s*k,y+.238,h+top*.51,.128,.136,top+.126,ink)
  block(x,y+.269,h-.02,a*2,.23,.214,ink)
  if style=='watch':
   clock(x,y+.39,h+1.47,1.127)
   torus(x,y+.539,h+1.47,1.32,.067,gold)
  elif style=='studio':
   disc(x,y+.34,h+1.812,1.38,ink)
   for t in range(8):
    u=t*pi/4
    tri(point(x+.48*cos(u),y+.39,h+1.812+.48*sin(u)),point(x+1.245*cos(u+.45),y+.39,h+1.812+1.245*sin(u+.45)),point(x+1.245*cos(u+1.2),y+.39,h+1.812+1.245*sin(u+1.2)),iv)
  elif style=='post':
   block(x,y+.435,h+1.973,3.12,.21,1.983,iv)
   for s in [-1,1]:beam((x+s*1.535,y+.573,h+2.835),(x,y+.573,h+1.81),.069,ink)
  else:window(x,y+.216,h+.275,1.936,2.15,ink,True)
def skyline(num,w,d,h,r,c):
 wall,ink,canvas,motif,side,_=styles[num]
 y=d*.5;cap=h+r
 if num in (3,6,10,11,14,19,25):
  # Copper roof lanterns recessed into the roof pitch
  width=w*{3:.45,6:.355,10:.572,11:.311,14:.622,19:.346,25:.29}[num]
  n=round(width/1.174)
  center={25:-w*.219,6:w*.248}.get(num,0)
  z=h+r*.716
  block(center,0,z-.575,width,6.179,1.495,ink)
  for s in [-1,1]:
   for j in range(n):
    x=center-width/2+(j+.5)*width/n
    block(x,s*3.122,z+.175,width/n-.098,.11,1.358,'86b8b4')
    block(x,s*3.211,z+.35,width/n-.098,.064,.057,gold)
    block(x-width/n*.5,s*3.14,z+.24,.119,.229,1.448,ink)
   block(center,3.19*s,z-.462,width+.38,.275,.166,ink)
   block(center,3.192*s,z+.852,width+.28,.183,.121,gold)
   for j in range(n):
    x=center-width*.5+(j+.5)*width/n
    # little sloping copper panels
    v0=z+.903;v1=cap+.053
    quad(point(x-width/n*.5,3.464*s,v0),point(x+width/n*.5,3.464*s,v0),point(x+width/n*.5,0,v1),point(x-width/n*.5,0,v1),shade('406965',.9+.13*(j%2)))
    beam((x-width/n*.5,3.464*s,v0),(x-width/n*.5,0,v1),.051,'acc1a3')
   x=center+width/2*s
   block(x,0,z+.367,.16,6.256,1.134,ink)
   tri(point(x,-3.46,z+.895),point(x,3.46,z+.895),point(x,0,cap),wall)
   for j in [-1,1]:beam((x,j*3.46,z+.915),(x,0,cap),.075,ink)
  block(center,0,cap+.08,width+.21,.304,.171,ink)
 if num in (1,4,5,8,9,12,15,17,23,28):
  for sign in [-1,1]:
   x=sign*w*(.466 if num!=8 else .173)
   pole(x,0,cap,.094,.795,ink,.046)
   orb(x,0,cap+.61,.127,gold)
   pole(x,0,cap+.63,.094,.502,gold,.009,8)
  for i in range(-int(w*.41),int(w*.41)+1):
   if num==8 and abs(i)>w*.17:continue
   for s in [-1,1]:
    beam((i-s*.379,0,cap+.096),(i,0,cap+.409),.042,ink)
   orb(i,0,cap+.439,.055,gold,1,1.45,5)
