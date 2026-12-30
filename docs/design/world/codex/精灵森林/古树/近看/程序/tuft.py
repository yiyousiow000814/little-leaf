"""一簇叶子(4 种,近和简单两种精细程度)、远处用的叶片、叶簇的图"""
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt
g=np.random.default_rng(21);UP=np.array([0,0,1.]);unit=lambda v:v/max(np.linalg.norm(v),1e-9)
s=open('zhijin5.py').read() if __import__('os').path.exists('zhijin5.py') else open(__file__.replace('tuft.py','zhijin5.py')).read()
a=s.index("def leafmesh(");exec(s[a:s.index("TQ=np.array",a)])
sw=lambda a:np.asarray(a,'f4')[:,[0,2,1]]
out={}
def fix(v,n,f):
    fl=(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])*n[f].mean(1)).sum(1)<0;f=f.copy();f[fl]=f[fl][:,::-1];return f
for k in range(4):
    x=np.linspace(0,.8,5);c=np.stack([x,.03*np.sin(x*4+k),-.05*x**2+.02*np.sin(x*7+k)],1);r=np.linspace(.015,.006,5);p=np.linspace(0,2*np.pi,5);e=np.stack([0*p,np.cos(p),np.sin(p)],1);V=c[:,None]+e[None]*r[:,None,None];I=np.arange(25).reshape(5,5);f=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[:-1,:-1],I[1:,1:],I[1:,:-1]],-1).reshape(-1,3);v=V.reshape(-1,3);n=np.tile(e,(5,1));f=fix(v,n,f)
    out.update({f'tw{k}_v':sw(v),f'tw{k}_n':sw(n),f'tw{k}_f':f.astype('i4'),f'tw{k}_c':np.tile(np.array([112/255,84/255,60/255,0],'f4'),(25,1)),f'tw{k}_u':np.stack([np.tile(p/6.28,5),np.repeat(x*5,5)],1).astype('f4')})
    m=5+k%3;Q=[];A=[];N=[];S=[];a0=g.uniform(0,7);tip=c[-1];d=unit(c[-1]-c[-2]);w=unit(np.cross(d,UP));v_=np.cross(w,d)
    for a in range(m):
        an=a0+a*2.4;op=np.radians(g.uniform(28,70));al=unit(d*np.cos(op)+(w*np.cos(an)+v_*np.sin(an)*.55)*np.sin(op)-UP*g.uniform(.12,.42));Q.append(tip-d*.02*a);A.append(al);S.append(float(np.clip(g.normal(.31,.04),.22,.4)))
    Q.append(c[2]);A.append(unit(d*.5+w*(1 if k%2 else -1)*.8-UP*.25));S.append(.22);Q,A=np.array(Q),np.array(A);n0=UP+g.normal(0,.28,(len(Q),3));n0=n0*.45+UP*.35+A*.55;n0=n0-A*(n0*A).sum(1)[:,None]*.6;n0/=np.linalg.norm(n0,axis=1)[:,None]
    st=g.bit_generator.state
    for nm,det in(('hi',True),('lo',False)):
        g.bit_generator.state=st;v,n,f,C=leafmesh(Q,A,n0,np.array(S)[:,None],0,det);f=fix(v,n,f);out.update({f'{nm}{k}_v':sw(v),f'{nm}{k}_n':sw(n),f'{nm}{k}_f':f.astype('i4'),f'{nm}{k}_c':C.astype('f4')});print(nm,k,len(f))
    # 片:一横一竖
    V=[np.zeros((4*k,3))];N=[np.tile(UP,(4*k,1))]
    for ax,no in((np.array([0,1,0.]),np.array([-.25,0,1.])),(np.array([-.12,.35,1.]),np.array([0,1,.4]))):
        ax=unit(ax);a_=np.array([.45,0,0]);b_=np.array([1.22,0,-.08]);q=np.array([a_-ax*.39,a_+ax*.39,b_+ax*.39,b_-ax*.39]);V.append(q);nn=no*.55+(q-q.mean(0))/.7*.85;N.append(nn/np.linalg.norm(nn,axis=1)[:,None])
    f=np.vstack([4*(k+j)+np.array([[0,1,2],[0,2,3]]) for j in(0,1)]);v=np.vstack(V);n=np.vstack(N);out.update({f'card{k}_v':sw(v),f'card{k}_n':sw(n),f'card{k}_f':f.astype('i4'),f'card{k}_c':np.tile(np.array([.60,.82,.46,.85],'f4'),(len(v),1))})
    V=[np.zeros((4*k,3))];N=[np.tile(UP,(4*k,1))]
    for ax,ay in((np.array([1,0,.2]),np.array([0,1,.25])),(np.array([1,.3,0]),np.array([0,-.3,1.]))):
        ax,ay=unit(ax),unit(ay);q=np.array([-ax-ay,ax-ay,ax+ay,-ax+ay])*.85;V.append(q);nn=UP*.45+q/1.6*.9;N.append(nn/np.linalg.norm(nn,axis=1)[:,None])
    v=np.vstack(V);n=np.vstack(N);out.update({f'bush{k}_v':sw(v),f'bush{k}_n':sw(n),f'bush{k}_f':f.astype('i4'),f'bush{k}_c':np.tile(np.array([.50,.74,.40,.64],'f4'),(len(v),1))})
np.savez_compressed('tuft.npz',**out)
SZ=2048;W=Image.new('L',(SZ,SZ),0);Al=Image.new('L',(SZ,SZ),0);d=ImageDraw.Draw(W);e=ImageDraw.Draw(Al)
def leaf(x,y,an,L,tone):
    t=np.linspace(0,1,14);w=.25*np.sin(np.pi*t**.82)**.9*L;b=.12*L*np.sin(np.pi*t)*g.normal(0,.6);c,s=np.cos(an),np.sin(an);f=lambda u,v:(x+u*c-v*s,y+u*s+v*c);up=[f(a*L,p+q) for a,p,q in zip(t,w,b)];dn=[f(a*L,-p+q) for a,p,q in zip(t,w,b)];md=[f(a*L,q) for a,q in zip(t,b)];d.polygon(up+md[::-1],fill=int(tone));d.polygon(dn+md[::-1],fill=int(tone*.86));e.polygon(up+dn[::-1],fill=255)
for k in range(4):
    cx,cy=(k%2+.5)*1024,(k//2)*1024+930;an=np.linspace(-1.25,1.25,6+k%2)+g.normal(0,.09,6+k%2)
    for j in np.argsort(-np.abs(an)):leaf(cx+np.sin(an[j])*30,cy-330+np.abs(an[j])*60,an[j]-np.pi/2,g.uniform(400,520)*(1-.10*abs(an[j])),[105,130,152][int(np.clip(2.4-abs(an[j])*1.5+g.normal(0,.4),0,2))])
    d.line([(cx,cy+60),(cx,cy-330)],fill=70,width=16);e.line([(cx,cy+60),(cx,cy-330)],fill=255,width=16)
w=np.array(W);a=np.array(Al)>127;m=np.arange(SZ)%1024;a&=((m>10)&(m<1013))[None]&((m>10)&(m<1013))[:,None];i=distance_transform_edt(~a,return_distances=False,return_indices=True);w=w[i[0],i[1]];im=Image.fromarray(np.stack([np.full_like(w,128),w,0*w,(a*255).astype('u1')],-1)).resize((1024,1024),Image.BOX);im.save('elder_tuft.png');z=np.array(im);Image.fromarray(np.where(z[...,3:]>127,z[...,1:2]*np.array([[[.65,1.15,.4]]]),235).clip(0,255).astype('u1')).resize((600,600)).save('fo.jpg')
