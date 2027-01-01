# 零件：窗、棚、箱子、花盆、桌、船
from tk import *
import tk
from town_ctx import *
P_=dict(leaf1='#7fae4e',leaf2='#93bd5c',leaf3='#5f9445',hyd='#8fa9d6',hyd2='#b9a0d2',trunk='#7a5f48',white='#f6f2e6',iron='#3f4a4e',rope='#c9b483',wood='#a9835a',woodd='#6f4f36',boat1='#f4f0e4',boat2='#4f86a3',boat3='#c8604a',boat4='#e2b454',cloud='#ffffff',canv='#efe8d6',canvb='#6f9fb4',canvr='#d47a5e',canvy='#e6c477',canvg='#8fb3a0',red='#c8503f',org='#e98a4a',teal='#3f8f94',brs='#c99a4a',rust='#a5694a',black='#2e3134',blackw='#3c4044',net='#4f8088',net2='#b5704f',fish='#a9c0c8',ice='#e4f1f4',pc1='#c8604a',pc2='#e9c25a',pc3='#4f86a3',pc4='#4a5560',pc5='#efe6d0',pc6='#6f9a6a',sk1='#c08a5f',sk2='#8a6a52',sk3='#e8d9c4',sk4='#a9a6a2',lem='#efd24a',geo='#dc5a4e',pot='#c0714e',cat='#d9a066')
for k,c in P_.items():mat(k,c,var=.04)
for k in('wood','canv','canvb','canvr','canvy','canvg'):DEF[k]['var']=.09
[mat('canv'+k+'L',DEF['canv'+k]['c'],var=0,em=.22 if not NIGHT else .02) for k in('','b','r','y','g')];mat('glass','#5f7f8c' if not NIGHT else '#ffd48a',rough=.15,var=0,em=.0 if not NIGHT else 1.6);mat('lit','#ffe2a8',em=.35 if not NIGHT else 5);mat('inn','#d8b88a' if not NIGHT else '#ffcf8a',em=.12 if not NIGHT else 1.6);mat('wall','#cfc3a8','stone',shade('#cfc3a8',.88),bw=1.1,rh=.5,mt=.03);mat('wet','#7f8f7a','stone','#6f8070',bw=1.1,rh=.5,mt=.03);mat('step','#ddd2ba','brick','#cfc3a9',bw=1.4,rh=4,mt=.012);mat('deck','#b8936a','brick','#a9835a',bw=6,rh=.16,mt=.012)
for i,(c,e) in enumerate((('#7fd0c4',2.2),('#ffc48a',2.4),('#a9dcef',2),('#ffe6b4',2.4),('#7fb4e2',2))):mat(f'fl{i}',c,rough=.08,var=0,em=.08 if not NIGHT else e*1.5)
def wm(c,k):
    n=f'w{k}{c}'
    if n not in DEF:
        if k=='pk':mat(n,c,'brick',shade(c,.965),bw=7,rh=.2,mt=.012,mc=shade(c,.74))
        elif k=='bk':mat(n,c,'brick',shade(c,.8),bw=6,rh=.19,mt=.014,mc='#1c1f21')
        else:mat(n,c,var=.05,rough=.9)
    return n
def rm(c):
    n='r'+c
    if n not in DEF:mat(n,c,'tile',shade(c,.86),bw=.32,rh=.26,mt=.018,mc=shade(c,.62))
    return n
FC=['#3f7f96','#c8604a','#e2b454','#5f9a86','#f0ead8','#2f5f7a','#d98a6a']
def win(f,u,z,v,w=.95,h=1.25,sh=None,box_=None,s=1):
    f.box('white',u-w/2-.1,v,z-.1,u+w/2+.1,v+.06*s,z+h+.1);f.box('glass',u-w/2,v+.04*s,z,u+w/2,v+.075*s,z+h);f.box('white',u-.03,v+.05*s,z,u+.03,v+.1*s,z+h);f.box('white',u-w/2,v+.05*s,z+h*.55,u+w/2,v+.1*s,z+h*.55+.05)
    if sh:
        for e in(-1,1):f.box(sh,u+e*(w/2+.31)-.22,v,z-.08,u+e*(w/2+.31)+.22,v+.09*s,z+h+.08)
    if box_:
        f.box('wood',u-w/2-.05,v,z-.36,u+w/2+.05,v+.32*s,z-.12)
        for i in range(6):f.ball(random.choice(['geo','lem','hyd','leaf1']),(u-w/2+w*(i+.5)/6,v+.18*s,z-.03),.13,1,6)
def awning(f,u0,u1,v,z,m,d=1.3,m2='canv'):
    n=max(3,round((u1-u0)/.5))
    for i in range(n):
        a,b=u0+(u1-u0)*i/n,u0+(u1-u0)*(i+1)/n;mm=m if i%2==0 else m2;f.quad(mm,[(a,v,z),(b,v,z),(b,v+d,z-.45),(a,v+d,z-.45)]);f.quad(mm,[(a,v+d,z-.45),(b,v+d,z-.45),(b,v+d,z-.68),((a+b)/2,v+d,z-.78),(a,v+d,z-.68)])
def crate(f,u,v,z,s,fill):
    f.box('wood',u-.35*s,v-.25*s,z,u+.35*s,v+.25*s,z+.3*s)
    for i in range(7):f.ball(fill,(u+random.uniform(-.26,.26)*s,v+random.uniform(-.17,.17)*s,z+.32*s),.09*s,1,6)
def pot(x,y,z,s=.5,fl='geo'):
    cyl('pot',(x,y,z),(x,y,z+.45*s),.22*s,9,.3*s);bush(x,y,z+.4*s,.42*s,'leaf1',fl)
def table(x,y,z,um=None):
    cyl('woodd',(x,y,z),(x,y,z+.72),.05,6);cyl('wood',(x,y,z+.72),(x,y,z+.77),.42,14)
    for a in(0,2.1,4.2):cyl('wood',(x+.75*math.cos(a),y+.75*math.sin(a),z+.4),(x+.75*math.cos(a),y+.75*math.sin(a),z+.46),.2,10);cyl('woodd',(x+.75*math.cos(a),y+.75*math.sin(a),z),(x+.75*math.cos(a),y+.75*math.sin(a),z+.4),.03,5)
    if um:
        cyl('wood',(x,y,z+.7),(x,y,z+2.5),.035,6)
        for i in range(8):a,b=i*.785,(i+1)*.785;face(um if i%2 else 'canv',[(x+1.35*math.cos(a),y+1.35*math.sin(a),z+2.05),(x+1.35*math.cos(b),y+1.35*math.sin(b),z+2.05),(x,y,z+2.6)])
def boat(x,y,z,a,s=1,c='boat1',c2='boat2',cabin=0,tilt=0,mast=0):
    f=Fr(x,y,a,z);S=[(-2.6,.75,.0),(-1.6,1,-.0),(.3,1.02,0),(1.7,.7,.12),(2.7,.03,.35)]
    for e in(-1,1):
        for i in range(4):
            (u0,w0,h0),(u1,w1,h1)=S[i],S[i+1];q=[(u0*s,e*w0*s,(.62+h0)*s),(u1*s,e*w1*s,(.62+h1)*s),(u1*s*.96,e*w1*.55*s,(-.1+h1*.4)*s),(u0*s*.96,e*w0*.6*s,-.1*s)];q=q if e<0 else q[::-1];f.quad(c,q);b=[(u0*s,e*(w0+.03)*s,(.62+h0)*s),(u1*s,e*(w1+.03)*s,(.62+h1)*s),(u1*s,e*(w1+.03)*s,(.47+h1)*s),(u0*s,e*(w0+.03)*s,(.47+h0)*s)];f.quad(c2,b)
    f.quad(c,[(-2.6*s,-.75*s,.62*s),(-2.5*s,-.45*s,-.1*s),(-2.5*s,.45*s,-.1*s),(-2.6*s,.75*s,.62*s)]);f.quad('wood',[(-2.55*s,-.7*s,.3*s),(1.6*s,-.55*s,.3*s),(1.6*s,.55*s,.3*s),(-2.55*s,.7*s,.3*s)])
    for u in(-1.3,.3):f.box('wood',u*s-.14*s,-.95*s,.42*s,u*s+.14*s,.95*s,.5*s)
    if cabin:f.box('white',-.5*s,-.5*s,.4*s,.8*s,.5*s,1.5*s);f.box(c2,-.65*s,-.62*s,1.5*s,.98*s,.62*s,1.62*s);f.box('glass',.2*s,-.52*s,.95*s,.82*s,.52*s,1.35*s)
    if mast:f.cyl('wood',(.6*s,0,.3*s),(.6*s,0,4.6*s),.05*s,6);f.quad(random.choice(['canv','canvb','canvr']),[(.55*s,.02,1.1*s),(-1.7*s,.02,1.25*s),(.55*s,.02,4.3*s)]);f.quad('canv',[(.65*s,.02,1.2*s),(2.4*s,.02,1.1*s),(.65*s,.02,3.7*s)])
def nm(L,t):a,b=L.interpolate(t),L.interpolate(min(L.length,t+.7));l=math.hypot(b.x-a.x,b.y-a.y) or 1;return a.x,a.y,(b.x-a.x)/l,(b.y-a.y)/l
