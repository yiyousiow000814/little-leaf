import numpy as np,wild,sys
from PIL import Image,ImageDraw
Image.MAX_IMAGE_PIXELS=None
A=np.asarray(Image.open('veg.png').convert('RGB'))[...,0];N=np.asarray(Image.open('veg_new.png').convert('RGB'));G=np.asarray(Image.open('veg.png').convert('RGB'))[...,1];N=N[...,0]
def tr(v,b,P0):
    wild.veg=v;wild.Pp=np.array([P0,.1,.26,.5]);return wild.trees(*b)
if __name__=='__main__':
    L=[('麦丘',7403,8556),('旧城北',10100,8900),('南麦',5745,8903),('东岔口',10728,7300),('鹿鸣原',26000,9500),('风渡',21264,8102),('北',9000,2200),('盐湾',15637,8467)];S=Image.new('RGB',(8*500,1000))
    for i,(n,x,y) in enumerate(L):
        for j,(v,p) in enumerate(((A,0),(N,.85))):
            H=1000;im=Image.new('RGB',(500,500),'#efe9da');d=ImageDraw.Draw(im);i0,j0=int((x-H)/6),int((y-H)/6);g=G[j0:j0+333,i0:i0+333];im.paste('#d9d5c4',(0,0),Image.fromarray(g==0).resize((500,500)))
            for a,b,r,t in tr(v,(x-H,y-H,x+H,y+H),p):
                X,Y=(a-x+H)/4,(b-y+H)/4;q=r/4;d.ellipse([X-q,Y-q,X+q,Y+q],fill='#4d7f48')
            d.text((4,4),n if n.isascii() else str(i),fill='red');S.paste(im,(i*500,j*500))
    S.resize((2400,600),Image.LANCZOS).save('look7.png') if 0 else S.save('look7.png')
