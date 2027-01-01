import numpy as np;from PIL import Image
HEX=["ede0c4","c4b591","e06a3c","9dbd6c","7ea65a","2f6b52","b98f63","5a4636","c9d6e0","8a8f98","f3ead6","3a3a40"]
h=lambda x:np.array([int(x[i:i+2],16) for i in(0,2,4)])/255
H=lambda c:''.join('%02x'%int(round(v*255)) for v in np.clip(c,0,1))
s_=h('b3b2d6')*.87;b_=h('d8c2b4')*.87;wall=b_*.325+s_*.675;L=h('fff8ea')*1.04
def lab(c):
    l=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4);X=np.array([[.4124,.3576,.1805],[.2126,.7152,.0722],[.0193,.1192,.9505]])@l/np.array([.9505,1,1.089]);f=np.where(X>.008856,np.cbrt(X),7.787*X+16/116);return np.array([116*f[1]-16,500*(f[0]-f[1]),200*(f[1]-f[2])])
import sys
for m in sys.argv[1:] or['game14','ours']:
    I=np.array(Image.open(m+'.png').convert('RGB'))/255;print(m);T=[]
    for r,n,k in((0,'地面受光',L),(1,'墙受光',L),(2,'墙背光',wall)):
        row=[]
        for i,x in enumerate(HEX):
            g=I[100+200*r,i*100+50];w=np.clip(h(x)*k,0,1);d=np.linalg.norm(lab(g)-lab(w));T.append(d);row.append(f'{x}>{H(w)}/{H(g)}:{d:.0f}')
        print(n,' '.join(row))
    print('mean dE',np.mean(T),'max',max(T))
