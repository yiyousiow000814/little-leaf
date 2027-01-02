# 11082 外面的图纸：A3 横，毫米；底图是模型的正投影，尺寸从同一份数算
import json,math,os
import numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Polygon as PG,Rectangle as RC,Arc,Circle
from matplotlib.backends.backend_pdf import PdfPages
fm.fontManager.addfont('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc');plt.rcParams['font.family']='WenQuanYi Zen Hei';plt.rcParams['axes.unicode_minus']=False
X='/tmp/w/x/';OUT=os.environ.get('OUT','/tmp/w/sheets');os.makedirs(OUT,exist_ok=True)
DIM=json.load(open(X+'尺寸和位置.json'));PL=json.load(open(X+'放哪里.json'));BB=json.load(open(X+'bbox.json'));INF=json.load(open(X+'info0.json'));SH={q['name']:q for q in json.load(open('/tmp/w/ortho.json'))}
INK='#2b2f3a';BLUE='#2f6fb0';RED='#b8432f';GR='#8a8f99'
pages=[]
class S:
    def __init__(s,no,title,note=''):
        s.no=no;s.f=plt.figure(figsize=(420/25.4,297/25.4));s.a=s.f.add_axes([0,0,1,1]);s.a.set_xlim(0,420);s.a.set_ylim(0,297);s.a.axis('off');s.a.add_patch(RC((8,8),404,281,fc='none',ec=INK,lw=1.2))
        s.a.add_patch(RC((8,8),404,11,fc='#f2efe6',ec=INK,lw=.8));s.t(12,13.5,'Little Leaf　麦丘村 11082　住家（一个人和一只狗）',8,va='center');s.t(215,13.5,title,11,va='center',ha='center',w='bold');s.t(408,13.5,f'图号 {no}　单位毫米　第 1 版 2027-01-01',7.5,va='center',ha='right');s.t(12,23,note,7.5,c=GR) if note else None
        s.ti=title;pages.append(s)
    def t(s,x,y,tx,z=7.5,c=INK,ha='left',va='baseline',r=0,w='normal',bg=None):s.a.text(x,y,tx,fontsize=z,color=c,ha=ha,va=va,rotation=r,fontweight=w,rotation_mode='anchor',zorder=9,bbox=dict(fc=bg,ec='none',pad=.8) if bg else None,linespacing=1.5)
    def l(s,x,y,c=INK,lw=.6,ls='-',z=5):s.a.plot(x,y,color=c,lw=lw,ls=ls,zorder=z,solid_capstyle='butt')
    def head(s,x,y,tx,sub=''):s.t(x,y,tx,10,w='bold');s.t(x,y-4.6,sub,7,c=GR) if sub else None
    def table(s,x,y,cols,rows,ws,h=5.4,z=6.8,hd='#e7e2d3'):
        for r,row in enumerate([cols]+rows):
            xx=x
            for c,(v,w) in enumerate(zip(row,ws)):
                fc=hd if r==0 else ('#ffffff' if r%2 else '#faf8f2');sw=isinstance(v,str) and len(v)==7 and v[0]=='#'
                s.a.add_patch(RC((xx,y-h*(r+1)),w,h,fc=fc,ec='#b9b4a6',lw=.4,zorder=3))
                if sw:s.a.add_patch(RC((xx+1,y-h*(r+1)+1),5,h-2,fc=v,ec=INK,lw=.3,zorder=6));s.t(xx+7,y-h*(r+.5),v,z,va='center')
                else:s.t(xx+1.2,y-h*(r+.5),str(v),z,va='center',w='bold' if r==0 else 'normal')
                xx+=w
        return y-h*(len(rows)+1)
class V: # 一个按比例的视图：世界(米) → 图纸(毫米)
    def __init__(s,sh,x,y,sc,x0=0,y0=0,fx=1):s.s,s.x,s.y,s.k,s.x0,s.y0,s.fx=sh,x,y,1000/sc,x0,y0,fx
    def p(s,a,b):return s.x+(a*s.fx-s.x0)*s.k,s.y+(b-s.y0)*s.k
    def img(s,name,ca,cb,al=1.):
        q=SH[name];im=plt.imread(f'/tmp/w/ort/{name}.png');x,y=s.p(ca,cb);w,h=q['w']*s.k,q['h']*s.k;s.s.a.imshow(im,extent=(x-w/2,x+w/2,y-h/2,y+h/2),zorder=2,alpha=al,interpolation='antialiased',aspect='auto');s.s.a.set_xlim(0,420);s.s.a.set_ylim(0,297)
    def line(s,A,**k):P=[s.p(*a) for a in A];s.s.l([p[0] for p in P],[p[1] for p in P],**k)
    def poly(s,A,**k):s.s.a.add_patch(PG([s.p(*a) for a in A],closed=True,**k))
    def dim(s,a,b,off,ax='h',tx=None,c=BLUE,z=6.6):
        """ax h：量水平，off 是图纸上的 y（毫米，相对点）；v：量竖直"""
        xa,ya=s.p(*a);xb,yb=s.p(*b);S_=s.s;v=(abs(b[0]-a[0]) if ax=='h' else abs(b[1]-a[1]));tx=tx or f'{round(v*1000):d}'
        if ax=='h':
            y=off;S_.l([xa,xa],[ya,y-1 if y<ya else y+1],c=c,lw=.25);S_.l([xb,xb],[yb,y-1 if y<yb else y+1],c=c,lw=.25);S_.l([xa,xb],[y,y],c=c,lw=.45)
            for q in(xa,xb):S_.l([q-.9,q+.9],[y-.9,y+.9],c=c,lw=.8)
            S_.t((xa+xb)/2,y+.7,tx,z,c=c,ha='center',bg=None)
        else:
            x=off;S_.l([xa,x-1 if x<xa else x+1],[ya,ya],c=c,lw=.25);S_.l([xb,x-1 if x<xb else x+1],[yb,yb],c=c,lw=.25);S_.l([x,x],[ya,yb],c=c,lw=.45)
            for q in(ya,yb):S_.l([x-.9,x+.9],[q-.9,q+.9],c=c,lw=.8)
            S_.t(x-.7,(ya+yb)/2,tx,z,c=c,ha='center',r=90)
    def chain(s,P,off,ax='h',oth=0.,**k):
        for a,b in zip(P[:-1],P[1:]):s.dim((a,oth) if ax=='h' else (oth,a),(b,oth) if ax=='h' else (oth,b),off,ax,**k)
    def lev(s,x,h,tx=None,ln=0,c=RED): # 标高
        X_,Y_=s.p(0,h);S_=s.s;S_.l([x,x+2,x+1,x],[Y_+1.8,Y_+1.8,Y_,Y_+1.8],c=c,lw=.6);S_.l([x-1,x+9+ln],[Y_,Y_],c=c,lw=.4);S_.t(x+3,Y_+.6,tx or f'{h:+.3f}'.replace('+0.000','±0.000'),6.6,c=c)
    def tag(s,a,b,tx,c=RED,r=3.2,z=6.2):x,y=s.p(a,b);s.s.a.add_patch(Circle((x,y),r,fc='white',ec=c,lw=.8,zorder=8));s.s.t(x,y,tx,z,c=c,ha='center',va='center',w='bold')
    def note(s,a,b,dx,dy,tx,c=INK,z=6.8,ha=None):x,y=s.p(a,b);s.s.l([x,x+dx],[y,y+dy],c=c,lw=.5,z=8);s.s.a.add_patch(Circle((x,y),.5,fc=c,ec=c,zorder=8));s.s.t(x+dx+(1 if dx>=0 else -1),y+dy,tx,z,c=c,ha=ha or ('left' if dx>=0 else 'right'),va='center',bg='white')
exec(open('/tmp/w/sheets2.py').read())
with PdfPages(OUT+'/11082_外面_图纸.pdf') as pdf:
    only=os.environ.get('ONLY','').split()
    for s in pages:
        if only and s.no not in only:continue
        s.f.savefig(f'{OUT}/{s.no}_{s.ti.split('（')[0].split(' 1:')[0].replace(' ','')}.png',dpi=200);pdf.savefig(s.f,dpi=250);plt.close(s.f)
print([s.no+' '+s.ti for s in pages])
