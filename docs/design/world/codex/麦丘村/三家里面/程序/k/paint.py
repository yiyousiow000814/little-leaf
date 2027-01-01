# 二次元画法（跟这家外面同一个世界）：本色 × 分层的光；受光是暖奶油色，背光是蓝紫；金属和发亮的另外画
import sys,json,numpy as np
from scipy.ndimage import gaussian_filter as gf
from PIL import Image
from exr import exr
f='/室内/k/out/'+sys.argv[1];ev=float(sys.argv[2]) if len(sys.argv)>2 else 0;J=json.load(open(f+'.json'))
get=lambda n:{(k.split('.',1)[1] if k.count('.')>1 else k):v for k,v in exr(n).items()}
q=get(f+'_n.exr');m0=get(f+'.exr');P=lambda d,n,c='RGB':np.stack([d[f'{n}.{x}'] for x in c],-1);ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
C=np.maximum(P(m0,'Combined'),0);N=P(q,'Normal','XYZ');Z=q.get('Depth.Z',q.get('Depth.V'));EM=P(q,'Emission') if 'Emission.R' in q else P(q,'Emit');I=np.round(q[[k for k in q if 'Index' in k][0]]);dn='Diffuse Color' if 'Diffuse Color.R' in q else 'DiffCol'
A=np.clip(P(m0,dn),0,1);h,w=Z.shape;k=h/1000;G=np.array([.2126,.7152,.0722]);far=I==J['back'];Y=C@G;hx=lambda s:np.array([int(s[i:i+2],16)/255 for i in(1,3,5)])
srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,1e-9,None)**(1/2.4)-.055)
ay=A@G;ok=ss(.02,.07,ay)*(1-ss(.0,.3,EM@G))            # 有本色的地方
E=Y/np.maximum(ay,.03);ref=np.exp(np.mean(np.log(np.maximum(E[(ok>.5)&~far],1e-3))));L=np.log2(np.maximum(E/ref,1e-3))+ev;_b=gf(np.clip(L,-5,3),26*k);L=L*1.12+np.clip(L-_b,-2.2,0)*.45-.06   # 东西贴着地、贴着墙的地方，影子再清楚一点
# 光分四层，层和层之间软一点
def steps(L):
    b=[(-2.9,.55),(-1.35,.60),(.10,.55),(1.75,.35)];return b
K=[hx('#565a96'),hx('#8f93c6'),hx('#cccfec'),hx('#fffdf8'),hx('#fff7e0')*1.14];B=[(-2.9,1.0),(-1.25,.95),(-.05,.75),(1.55,.28)]
sh=np.broadcast_to(K[0],C.shape).copy()
for (c,s),col in zip(B,K[1:]):t=ss(c-s,c+s,L)[...,None];sh=sh*(1-t)+col*t
sm=np.clip((L+4)/7,0,1)[...,None];smo=hx('#6266a0')*(1-sm)+hx('#fffaf0')*sm;sh=sh*.84+smo*.16
tint=C/np.maximum(Y,1e-5)[...,None]/np.maximum(A/np.maximum(ay,.03)[...,None],.25);tint=np.clip(tint/np.maximum(tint@G,1e-3)[...,None],.6,1.6);tint=np.stack([gf(tint[...,i],3*k) for i in range(3)],-1)**.10
a=srgb(A);g=a.mean(-1,keepdims=True);a=np.clip(g+(a-g)*1.24,0,1);a=a**.86
o1=a*sh*tint
# 高光：釉、搪瓷上清楚的一小块亮
sp=Y/ref*2**ev-E/ref*2**ev*ay*1.0
# 金属、灯、玻璃：照算出来的颜色，再分层
key=.25/np.exp(np.mean(np.log(np.maximum(Y[~far],1e-3))))*2**ev;c=C*key;y=Y*key;cv=lambda v:(v*(2.51*v+.03))/(v*(2.43*v+.59)+.14);yo=cv(y);o2=srgb(np.clip(c/np.maximum(y,1e-5)[...,None]*yo[...,None],0,1));o2=o2*(.90+.10*np.array([.92,.95,1.15]))
o2=np.clip(o2.mean(-1,keepdims=True)+(o2-o2.mean(-1,keepdims=True))*1.15,0,1);o=o2*(1-ok[...,None])+o1*ok[...,None]
if far.any():
    b=srgb(np.clip(EM/3.2,0,1));o=np.where(far[...,None],np.clip(b*.97+.05,0,1),o)
lw=max(1,round(1.0*k));z=np.log(np.clip(Z,.05,200));ed=np.zeros((h,w))
for dy,dx in((0,lw),(lw,0)):
    p=lambda v:np.roll(v,(dy,dx),(0,1));m=lambda v:np.roll(v,(-dy,-dx),(0,1));d2=np.abs(p(z)+m(z)-2*z);nn=1-(N*p(N)).sum(-1);oi=I!=p(I);ed=np.maximum(ed,np.maximum(ss(.02,.07,d2),np.maximum(.45*ss(.35,.9,nn),.55*oi*ss(.05,.4,nn+d2*8))))
ed=ed*(1-.75*ss(.20,.45,gf(ed,5*k)));ed[:lw*2]=ed[-lw*2:]=0;ed[:,:lw*2]=ed[:,-lw*2:]=0;ed=gf(ed,.5*k)*(~far)*(1-.8*np.isin(I,J['noline']));em=np.clip((EM@G)*.3,0,1)*(~far);ed=(ed*(1-em))[...,None]
o=o*(1-.50*ed)+o*np.array([.48,.33,.46])*.50*ed
br=ss(1.3,2.2,L)*ok*.55*(~far)+em*.9+far*.16;br=np.clip(br,0,1)[...,None]*np.clip(o,0,1)
gl=sum(np.stack([gf(br[...,i],s_*k) for i in range(3)],-1)*a_ for s_,a_ in((7,.20),(30,.20),(95,.24)));o=1-(1-np.clip(o,0,1))*(1-np.clip(gl,0,1)*.42)
Image.fromarray((np.clip(o,0,1)*255+.5).astype('u1')).save(f+'.jpg',quality=94)
