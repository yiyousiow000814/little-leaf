# 给正投影图加上剖切的墙、尺寸和字：python3 ann.py
import json,struct,os,sys,glob,numpy as np
from PIL import Image,ImageDraw,ImageFont
from shapely.geometry import LineString
from shapely.ops import polygonize,unary_union
FP=['/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc']
F=lambda s:ImageFont.truetype(FP[0],s)
def tris(f):
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[28+n:];R=[]
    def acc(i):
        a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];t={5126:'f4',5125:'u4',5123:'u2',5121:'u1'}[a['componentType']];c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride',0)
        if st and st!=np.dtype(t).itemsize*c:return np.lib.stride_tricks.as_strided(np.frombuffer(B,t,offset=o)[:1],(a['count'],c),(st,np.dtype(t).itemsize)).copy()
        return np.frombuffer(B,t,a['count']*c,o).reshape(-1,c)
    for m in J['meshes']:
        for p in m['primitives']:
            v=acc(p['attributes']['POSITION']);R.append(v[acc(p['indices'])[:,0].astype(int)] if 'indices' in p else v)
    return np.concatenate(R).reshape(-1,3,3).astype(float)
_c={};ID=os.environ['ST']
def cut(files,ax,val):          # 一个平面切过去，得到线段（另外两个坐标）
    S=[]
    for f in files:
        if f not in _c:_c[f]=tris('src_'+ID+'/'+f+'.glb')
        t=_c[f];d=t[:,:,ax]-val-1.3e-4;k=(d.min(1)<0)&(d.max(1)>0);t,d=t[k],d[k]
        if not len(t):continue
        o=[i for i in range(3) if i!=ax];P=[]
        for i in range(3):
            j=(i+1)%3;c=(d[:,i]*d[:,j])<0;w=np.where(c,d[:,i]/np.where(c,d[:,i]-d[:,j],1),0)[:,None];P.append((c,(t[:,i]+(t[:,j]-t[:,i])*w)[:,o]))
        for r in range(len(t)):
            q=[p[r] for c,p in P if c[r]]
            if len(q)==2:S.append(q)
    return np.array(S)
class Sheet:
    def __init__(s,name,title,pad=(150,110,60,150)):
        v=next(x for x in json.load(open('plans_'+ID+'.json')) if x[0]==name);s.v=v;im=Image.open('图_'+ID+'_'+name+'.png').convert('RGB');s.w,s.h=im.size;s.L,s.T,R,B=pad
        s.im=Image.new('RGB',(s.w+s.L+R,s.h+s.T+B),'#f6f2e8');s.im.paste(im,(s.L,s.T));s.d=ImageDraw.Draw(s.im,'RGBA');s.px=v[5];s.e=v[1];s.dir=v[2];s.k=max(26,min(38,int(max(s.im.size)/75)));s.d.text((s.L,18),title,font=F(int(s.k*1.45)),fill='#3a3230')
    def p(s,a,b):          # 平面 (X,Z)；朝 ±Z (X,高)；朝 ±X (Z,高)
        ex,ey,ez=s.e;u,w={'下':(a-ex,b-ez),'+X':(a-ez,-(b-ey)),'-X':(ez-a,-(b-ey)),'-Z':(a-ex,-(b-ey)),'+Z':(ex-a,-(b-ey))}[s.dir];return s.L+s.w/2+u*s.px,s.T+s.h/2+w*s.px
    def solid(s,files,ax,val,lim=None,col=(74,58,50,255)):
        B0=s.im.copy();S=cut(files,ax,val)
        if lim is not None:S=S[((S[:,:,0]>lim[0])&(S[:,:,0]<lim[1])&(S[:,:,1]>lim[2])&(S[:,:,1]<lim[3])).all(1)]
        flip=(lambda q:(q[0],q[1])) if ax!=0 else (lambda q:(q[1],q[0]))
        G=unary_union([LineString(np.round(q,3)) for q in S if np.hypot(*(np.round(q[0],3)-np.round(q[1],3)))>0]);x0,x1=S[:,0],S[:,1]
        for g in polygonize(G):
            if g.area<2e-4:continue
            c=g.representative_point();a=(x0[:,1]>c.y)!=(x1[:,1]>c.y);dx=np.where(a,x1[:,1]-x0[:,1],1);X=x0[:,0]+(c.y-x0[:,1])*(x1[:,0]-x0[:,0])/dx
            if (a&(X>c.x)).sum()%2:s.d.polygon([s.p(*flip(q)) for q in g.exterior.coords],fill=col)
        for q in S:s.d.line([s.p(*flip(q[0])),s.p(*flip(q[1]))],fill=(52,42,38,255),width=2)
        s.clip(B0)
    def band(s,files,ax,val,x0,x1,z0,z1,t=.3,col=(74,58,50,255)):          # 只有外皮的墙：沿着外皮往里补出厚度，门窗的洞留着
        B0=s.im.copy();S=cut(files,ax,val)
        for a,b in S:
            for i,w,d in((0,x0,1),(0,x1,-1),(1,z0,1),(1,z1,-1)):
                if abs(a[i]-w)<.05 and abs(b[i]-w)<.05:
                    o=1-i;lo,hi=(z0,z1) if o else (x0,x1)
                    if max(a[o],b[o])<lo-.05 or min(a[o],b[o])>hi+.05:continue
                    c=w+d*t;q=lambda u,v:s.p(*((u,v) if i==0 else (v,u)));A,B=min(a[o],b[o])-.004,max(a[o],b[o])+.004;s.d.polygon([q(w,A),q(w,B),q(c,B),q(c,A)],fill=col)
        s.clip(B0)
    def clip(s,B0):          # 切出来的墙不画到图框外面
        r=(s.L,s.T,s.L+s.w,s.T+s.h);B0.paste(s.im.crop(r),r[:2]);s.im=B0;s.d=ImageDraw.Draw(s.im,'RGBA')
    def txt(s,x,y,t,sz=None,anc='mm',col='#2c2624',bg=(250,246,236,225)):
        f=F(int(sz or s.k));b=s.d.multiline_textbbox((x,y),t,font=f,anchor=anc,align='center')
        if bg:s.d.rounded_rectangle((b[0]-5,b[1]-3,b[2]+5,b[3]+3),5,fill=bg)
        s.d.multiline_text((x,y),t,font=f,fill=col,anchor=anc,align='center')
    def dim(s,a,b,off=0,t=None,col='#a33c2a'):          # 两点之间的尺寸；off 像素，往旁边挪
        A,B=np.array(s.p(*a)),np.array(s.p(*b));n=np.hypot(*(B-A));e=(B-A)/max(n,1);q=np.array([-e[1],e[0]]);A2,B2=A+q*off,B+q*off
        if off:
            for u,v in((A,A2),(B,B2)):s.d.line([tuple(u),tuple(v+(v-u)/max(abs(off),1)*6)],fill=(163,60,42,130),width=1)
        s.d.line([tuple(A2),tuple(B2)],fill=col,width=2)
        for c in(A2,B2):s.d.line([tuple(c-(e+q)*8),tuple(c+(e+q)*8)],fill=col,width=3)
        t=t or ('%.2f'%(n/s.px));m=(A2+B2)/2;f=F(int(s.k*.86));tw=s.d.textlength(t,font=f)
        if abs(e[0])>.7:
            s.txt(m[0],m[1]-s.k*.75,t,s.k*.86,col=col)
        else:s.txt(m[0]+8,m[1],t,s.k*.86,'lm',col=col)
    def note(s,at,to,t):          # at 站内坐标，to 图上偏移像素
        x,y=s.p(*at);X,Y=x+to[0],y+to[1];s.d.line([(x,y),(X,Y)],fill='#2f6f78',width=2);s.d.ellipse((x-5,y-5,x+5,y+5),fill='#2f6f78');s.txt(X,Y,t,s.k*.9,'rm' if to[0]<0 else 'lm',col='#1f545c')
    def lab(s,at,t,sz=None):s.txt(*s.p(*at),t,sz)
    def level(s,a,y,t):X,Y=s.p(a,y);s.d.polygon([(X,Y),(X-9,Y-14),(X+9,Y-14)],fill='#a33c2a');s.txt(X+14,Y-16,t,s.k*.82,'lm',col='#a33c2a')
    def foot(s,t):s.d.multiline_text((s.L,s.im.size[1]-s.k*3.4),t,font=F(int(s.k*.82)),fill='#4a403b',spacing=6)
    def save(s,f):os.makedirs('图纸_'+ID,exist_ok=True);s.im.save('图纸_'+ID+'/'+f);print(f,s.im.size)
