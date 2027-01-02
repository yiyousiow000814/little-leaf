# 透光分布.py 模型夹 出来的图.jpg : the clay sheet laid flat, with the light that comes through (reads COLOR.b)
import sys,json,struct,numpy as np;from PIL import Image,ImageDraw,ImageFont
F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',s)
D=sys.argv[1]+'/'
def prims(f):
    d=open(f,'rb').read();n=struct.unpack('<I',d[12:16])[0];j=json.loads(d[20:20+n]);B=d[28+n:];o=[]
    def acc(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];t={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]
        return np.frombuffer(B,t,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
    for p in j['meshes'][0]['primitives']:
        o.append((j['materials'][p['material']]['name'],acc(p['attributes']['POSITION']),acc(p['indices']).reshape(-1,3),acc(p['attributes']['COLOR_0']) if 'COLOR_0' in p['attributes'] else None,acc(p['attributes']['NORMAL']),j))
    return o

def grid(f,nu,nv,top):
    m,V,I,C,N,j=prims(D+f)[0] if prims(D+f)[0][0]=='陶' else [p for p in prims(D+f) if p[0]=='陶'][0]
    n=round(nv*top);M=(nu+1)*(n+1);return V[:M].reshape(n+1,nu+1,3),C[:M,2].reshape(n+1,nu+1)
def srgb(x):x=np.clip(x,0,1);return np.where(x<.0031,x*12.92,1.055*x**(1/2.4)-.055)
def ramp(x):
    s=lambda a,b:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1));m=lambda a,b,t:np.array(a)*(1-t[...,None])+np.array(b)*t[...,None]
    r=m((.46,.08,.016),(.84,.205,.042),s(.05,.5));t=s(.45,1.05)[...,None];r=r*(1-t)+np.array((1,.37,.095))*t;return r*np.maximum(x,0)[...,None]**.82
im=Image.new('RGB',(2200,1500),'#f6f1e6');d=ImageDraw.Draw(im);ink='#3b2a20'
d.text((40,24),'红岩村　透光分布：把陶片摊平看外面（颜色是 lit = 1 时加上去的光，不含陶土本身）',fill=ink,font=F(38))
def sheet(f,nu,nv,top,box,t,k,ht,wd):
    V,c=grid(f,nu,nv,top);x0,y0,W,H=box
    a=np.asarray(Image.fromarray(c.astype('f4')).resize((W,H),Image.BICUBIC))[::-1]
    # measured height of the top edge along the sheet
    im.paste(Image.fromarray((srgb(ramp(a*.95*k)+.012)*255).astype('u1')),(x0,y0));d.rectangle([x0,y0,x0+W,y0+H],outline=ink,width=3);d.text((x0,y0-50),t,fill=ink,font=F(32))
    for g in range(0,5):
        y=y0+H-H*g/4;d.line([x0-14,y,x0,y],fill=ink,width=3);d.text((x0-20,y),f'{g*25}%',fill=ink,font=F(26),anchor='rm')
    for q,lab in wd:x=x0+W*q;d.line([x,y0+H,x,y0+H+14],fill=ink,width=3);d.text((x,y0+H+20),lab,fill=ink,font=F(26),anchor='ma')
    return a
sheet('红岩村_路边_高.glb',90,65,.44,(140,160,1150,940),'街灯，through = 0.75',.75,0,[(0,'0'),(.25,'0.25'),(.5,'0.5'),(.57,''),(.76,''),(.9,'0.9'),(1,'1')])
sheet('红岩村_墙上.glb',48,60,.46,(1480,160,640,600),'挂墙，through = 0.45',.45,0,[(0,'0'),(.5,'0.5'),(1,'1')])
for i,l in enumerate(['横的是沿着卷的方向（0 是里面那头，1 是外面那头），竖的是占这一处高度的多少。','记号在 COLOR.b：离灯近、壁薄的地方大；脚、口沿、刀口边、两头是 0 到 0.2。','沿着卷 0.57 到 0.76 以后陶片叠两层，光要过两层壁，所以暗大约两成。']):d.text((140,1160+i*48),l,fill=ink,font=F(30))
for i,(n,x) in enumerate([('0.05',.05),('0.25',.25),('0.5',.5),('0.75',.75),('1.05',1.05)]):
    c=(srgb(ramp(np.array([x])))[0]*255).round().astype(int);h='#%02X%02X%02X'%tuple(c);d.rectangle([140+i*390,1330,500+i*390,1400],fill=h,outline=ink);d.text((140+i*390,1412),f'透 {n}：{h}',fill=ink,font=F(28));print(n,h)
im.save(sys.argv[2],quality=90)
