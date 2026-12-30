"""二次元的叶丛:一片片干净的大叶子,三种平的颜色,边上是清楚的叶尖。绿=深浅"""
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt
g=np.random.default_rng(12);S=2048;W=Image.new('L',(S,S),0);A=Image.new('L',(S,S),0);d=ImageDraw.Draw(W);e=ImageDraw.Draw(A)
def leaf(x,y,an,L,tone):
    t=np.linspace(0,1,12);w=.25*np.sin(np.pi*t**.82)**.9*L;b=.12*L*np.sin(np.pi*t)*g.normal(0,.6);c,s=np.cos(an),np.sin(an);f=lambda u,v:(x+u*c-v*s,y+u*s+v*c)
    up=[f(a*L,p+q) for a,p,q in zip(t,w,b)];dn=[f(a*L,-p+q) for a,p,q in zip(t,w,b)];md=[f(a*L,q) for a,q in zip(t,b)]
    d.polygon(up+md[::-1],fill=int(tone));d.polygon(dn+md[::-1],fill=int(tone*.88));e.polygon(up+dn[::-1],fill=255)
T=[]
while len(T)<150:
    x,y=g.uniform(.1,.9,2);an=np.arctan2(y-.5,x-.5);r=np.hypot(x-.5,y-.5)
    if r<.34+.045*np.sin(3*an+1)+.03*np.sin(5*an+2) and all(np.hypot(x-a,y-b)>.038 for a,b in T):T.append((x,y))
T.sort(key=lambda p:-np.hypot(p[0]-.5,p[1]-.5)+g.normal(0,.10))
for n,(x,y) in enumerate(T):
    f=n/len(T);tone=[92,128,160][int(np.clip(f*3+g.normal(0,.35),0,2))]+g.normal(0,5);o=np.arctan2(y-.5,x-.5)+g.normal(0,.5)
    for a in np.argsort(-np.abs(np.arange(7)-3)):leaf(x*S,y*S,o+(a-3)*.62+g.normal(0,.12),S*g.uniform(.085,.125)*(1-.05*abs(a-3)),tone*(1+.05*(a%2)))
w=np.array(W);a=np.array(A)>127;i=distance_transform_edt(~a,return_distances=False,return_indices=True);w=w[i[0],i[1]];q=np.stack([np.full_like(w,128),w,0*w,(a*255).astype('u1')],-1);im=Image.fromarray(q).resize((1024,1024),Image.BOX)
im.save('elder_foliage4.png');im.save('/tmp/rigz/town/elder_foliage.png');z=np.array(im);Image.fromarray(np.where(z[...,3:]>127,z[...,1:2]*np.array([[[.65,1.15,.4]]]),235).clip(0,255).astype('u1')).resize((600,600)).save('fo.jpg');print(a.mean())
