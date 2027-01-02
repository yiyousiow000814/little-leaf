# 洗手间的牌子，各车站共用：上面男、女、轮椅三个图案，下面一行小字。
# wcsign(f, w, h, 字, SIGN3, 框色)；f 是 Loc，z 朝外，原点在牌子正中、贴着墙
import math,numpy as np
from lkit import col,UP
def _man(f,x,y,s,z,c,woman):
    A=np.linspace(0,2*math.pi,25)[:-1];po=lambda P:f.flat([(x+a*s,y+b*s,z) for a,b in P],c);po([(.088*math.cos(t),.395+.088*math.sin(t)) for t in A])
    rr=lambda x0,x1,y0,y1,r:[(cx+r*math.cos(t),cy+r*math.sin(t)) for cx,cy,t0 in((x1-r,y1-r,0),(x0+r,y1-r,math.pi/2),(x0+r,y0+r,math.pi),(x1-r,y0+r,1.5*math.pi)) for t in np.linspace(t0,t0+math.pi/2,6)]
    if woman:
        po([(-.10,.285),(-.135,.25),(-.235,-.19),(.235,-.19),(.135,.25),(.10,.285)][::-1])
        for e in(-1,1):po(rr(*sorted((e*.025,e*.115)),-.5,-.17,.035))
        for e in(-1,1):P=[(e*.125,.27),(e*.165,.235),(e*.295,-.06),(e*.235,-.085),(e*.12,.17)];po(P if e<0 else P[::-1])
    else:
        po(rr(-.155,.155,-.06,.285,.05))
        for e in(-1,1):po(rr(*sorted((e*.018,e*.125)),-.5,-.02,.04));po(rr(*sorted((e*.175,e*.24)),-.10,.265,.032));po([(e*.10,.20),(e*.215,.20),(e*.215,.285),(e*.10,.285)][::e])
def _wheel(f,x,y,s,z,c):
    p=lambda a,b:(x+a*s,y+b*s,z);f.flat([(x-.07*s+.085*s*math.cos(t),y+.40*s+.085*s*math.sin(t),z+.002) for t in np.linspace(0,2*math.pi,25)[:-1]],c)
    for L in([(-.07,.26),(-.05,-.06),(.18,-.06),(.28,-.36),(.38,-.33)],[(-.06,.11),(.14,.11)],[(-.03+.27*math.cos(a),-.19+.27*math.sin(a)) for a in np.linspace(2.2,5.85,22)]):f.tb([p(*v) for v in L],.034*s,c,0.,8)
def wcsign(f,w,h,text,SIGN3,frame,bg='#f8efdc',ink='#2f6f7c',ic=.50,th=.15):
    k=col(ink);b=min(.035,h*.07);f.bx(-w/2,w/2,-h/2,h/2,0,.030,frame,0.,.010,0);f.bx(-w/2+b,w/2-b,-h/2+b,h/2-b,.01,.034,col(bg),0.,.006,0)
    s=h*ic;y=h*.115;g=s*.80;z=.036;_man(f,-g,y,s,z,k,False);_man(f,0,y,s,z,k,True);_wheel(f,g+s*.02,y,s,z,k)
    for e in(-1,1):f.bx(e*g/2-.003,e*g/2+.003,y-s*.48,y+s*.48,.033,.0355,k*1.35,0.,0.)
    SIGN3.append([text,*[float(v) for v in f.p(0,-h*.335,.038)],f.a,h*th,'#4a3526'])
