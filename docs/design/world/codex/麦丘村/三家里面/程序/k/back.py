# 窗外：自己家的前院、矮石墙、麦田和远山（外面那家画好后换成他们的）
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import gaussian_filter as gf
W,H=2400,1500;r=np.random.default_rng(3);hx=lambda h:np.array([int(h[i:i+2],16)/255 for i in(1,3,5)])
Y,X=np.mgrid[0:H,0:W].astype(float);ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));no=lambda s,a,b=None:(lambda q:(q-q.mean())/q.std())(gf(np.random.default_rng(s).normal(size=(H,W)),(b or a,a)))
mix=lambda a,b,t:a*(1-t[...,None])+b*t[...,None]
hz=800;c=mix(hx('#3f92de')*np.ones((H,W,3)),hx('#cfe9f4'),ss(0,hz,Y)**1.1)
cl=no(1,90,34)+.55*no(2,34,18)+.25*no(4,12,8);m=ss(.55,1.0,cl-.5*ss(430,760,Y)+.35*ss(60,350,Y)*(1-ss(500,700,Y)));shd=ss(-.2,1.2,no(1,90,34)-np.roll(no(1,90,34),26,0)*.9);c=mix(c,mix(hx('#fffaf0')*np.ones((H,W,3)),hx('#c6d3ee'),.55*(1-shd)),m*.95)
xs=np.arange(W)
def ridge(s,y,a,w):q=gf(np.random.default_rng(s).normal(size=W*2),w)[:W];return y+a*q/q.std()
def lay(top,c1,c2,d,tex=.03,s=9):
    global c;m=ss(-1.5,1.5,Y-top[None]);t=np.clip((Y-top[None])/d,0,1);b=mix(hx(c1)*np.ones((H,W,3)),hx(c2),t);b=b*(1+tex*no(s,40,5)[...,None]);c=mix(c,b,m)
lay(ridge(11,735,26,190),'#a8c3cf','#bcd2cf',90,.01);lay(ridge(12,772,16,150),'#9dbd9c','#b9cf9f',70,.02)
im=Image.fromarray((np.clip(c,0,1)*255).astype('u1'));d=ImageDraw.Draw(im)
def tree(x,y,s,cs):
    R=np.random.default_rng(int(x*7+y));d.rectangle([x-s*.05,y-s*.5,x+s*.05,y],fill='#6d5440')
    for k,cc in enumerate(cs):
        for i in range(34):a,q=R.random()*7,R.random()**.5;rr=s*(.20-.035*k);px=x+s*.42*q*np.cos(a)-s*.07*k;py=y-s*.78+s*.33*q*np.sin(a)-s*.09*k;d.ellipse([px-rr,py-rr*.8,px+rr,py+rr*.8],fill=cc)
for i in range(46):x=r.integers(0,W);tree(x,800+r.integers(-8,12),r.uniform(34,64),('#6f9878','#83ab7e','#9dc08a'))
c=np.asarray(im).astype(float)/255
lay(ridge(13,806,8,260),'#dcb863','#ecd083',120,.05,21);lay(ridge(14,905,7,300),'#d3a84e','#eccb76',130,.06,22)
im=Image.fromarray((np.clip(c,0,1)*255).astype('u1'));d=ImageDraw.Draw(im)
for i in range(5200):x=r.integers(0,W);y=r.integers(905,1030);h_=r.uniform(8,24)*(.5+(y-900)/110);d.line([x,y,x+r.uniform(-3,8),y-h_],fill=['#f4dc92','#c9983f','#e6c068','#fbeab0'][r.integers(4)],width=2)
tree(330,1010,400,('#4c7a45','#659450','#8ab862','#b3d67c'));tree(2120,990,300,('#527f49','#6d9c54','#93bf68','#bada84'))
# 矮石墙：一层层平的
y0=1010
for j in range(4):
    x=-r.integers(0,80);yy=y0+22+j*38
    while x<W:
        w=r.integers(70,135);b=hx('#c9b996')*r.uniform(.9,1.07)*(1-.045*j);d.rounded_rectangle([x+2,yy+2,x+w-2,yy+36],6,fill=tuple(int(min(1,v)*255) for v in b));d.line([x+8,yy+5,x+w-8,yy+5],fill=tuple(int(min(1,v*1.1)*255) for v in b),width=3);x+=w
for i in range(20):d.rounded_rectangle([i*126-20,y0,i*126+103,y0+23],5,fill=['#dccfae','#d5c6a2','#e1d5b6'][i%3])
c=np.asarray(im).astype(float)/255;lay(np.full(W,1186.)+6*no(5,60)[0],'#6f9c48','#9cc562',260,.05,31)
im=Image.fromarray((np.clip(c,0,1)*255).astype('u1'));d=ImageDraw.Draw(im)
for i in range(9000):x=r.integers(0,W);y=r.integers(1186,H);h_=r.uniform(8,22)*(.6+(y-1180)/170);d.line([x,y,x+r.uniform(-7,7),y-h_],fill=['#86b04f','#a8cf68','#6a9644','#bfe07e'][r.integers(4)],width=2)
for i in range(150):x=r.integers(0,W);y=r.integers(1180,1400);s=r.uniform(3,6);d.ellipse([x-s,y-s,x+s,y+s],fill=['#fffdf2','#f6d860','#e98a78','#8fa6e0'][r.integers(4)])
im.filter(ImageFilter.GaussianBlur(1.6)).save('tex/窗外.png')
