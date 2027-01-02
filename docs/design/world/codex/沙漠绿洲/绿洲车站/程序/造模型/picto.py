# 图案牌，各车站共用：不写字，全用大家认得的图案。f 是 Loc（z 朝外），icon(f,'名',x,y,s,z,颜色,底色)：x,y 是中心，s 是整个图案的高
import math,numpy as np
from lkit import col,UP
PI=math.pi
def _circ(x,y,r,n=24,a0=0,a1=2*PI):return [(x+r*math.cos(t),y+r*math.sin(t)) for t in np.linspace(a0,a1,n+1)[:-1 if a1-a0>6.28 else None]]
def _rr(x0,x1,y0,y1,r,n=5):return [(cx+r*math.cos(t),cy+r*math.sin(t)) for cx,cy,t0 in((x1-r,y1-r,0),(x0+r,y1-r,PI/2),(x0+r,y0+r,PI),(x1-r,y0+r,1.5*PI)) for t in np.linspace(t0,t0+PI/2,n)]
def _seg(a,b,w):a,b=np.array(a,float),np.array(b,float);d=(b-a)/np.linalg.norm(b-a);s=np.array([-d[1],d[0]])*w/2;return [tuple(a-s),tuple(b-s),tuple(b+s),tuple(a+s)]
def icon(f,k,x,y,s,z,c,bg=None):
    bg=col('#f8efdc') if bg is None else bg;lv=[0]
    def po(P,cc=None,up=0):f.flat([(x+a*s,y+b*s,z+.0006*up) for a,b in P],c if cc is None else cc)
    def ln(P,w,cc=None,up=0,close=False):
        P=list(P)+([P[0]] if close else [])
        for a,b in zip(P,P[1:]):po(_seg(a,b,w),cc,up)
        for p in P:po(_circ(*p,w/2,10),cc,up)
    def arr(a,b,w,h):a,b=np.array(a,float),np.array(b,float);d=(b-a)/np.linalg.norm(b-a);n=np.array([-d[1],d[0]]);ln([a,b-d*h*.6],w);po([tuple(b),tuple(b-d*h+n*h*.62),tuple(b-d*h-n*h*.62)])
    if k in('man','woman'):
        po(_circ(0,.395,.088))
        if k=='woman':
            po([(-.10,.285),(-.135,.25),(-.235,-.19),(.235,-.19),(.135,.25),(.10,.285)])
            for e in(-1,1):po(_rr(*sorted((e*.025,e*.115)),-.5,-.17,.035));po([(e*.125,.27),(e*.165,.235),(e*.295,-.06),(e*.235,-.085),(e*.12,.17)])
        else:
            po(_rr(-.155,.155,-.06,.285,.05))
            for e in(-1,1):po(_rr(*sorted((e*.018,e*.125)),-.5,-.02,.04));po(_rr(*sorted((e*.175,e*.24)),-.10,.265,.032));po([(e*.10,.20),(e*.215,.20),(e*.215,.285),(e*.10,.285)])
    elif k=='wheel':
        po(_circ(-.07,.40,.085));[ln(L,.062) for L in([(-.07,.26),(-.05,-.06),(.18,-.06),(.28,-.36),(.38,-.33)],[(-.06,.11),(.14,.11)],[(-.03+.27*math.cos(a),-.19+.27*math.sin(a)) for a in np.linspace(2.2,5.85,18)])]
    elif k=='baby':
        po(_circ(0,.30,.13));po(_rr(-.14,.14,-.16,.15,.07));[ln([(e*.12,.08),(e*.30,.20)],.075) for e in(-1,1)];[ln([(e*.08,-.14),(e*.20,-.24),(e*.10,-.36)],.085) for e in(-1,1)]
    elif k=='ticket':
        R=lambda p:(p[0]*.94-p[1]*.34,p[0]*.34+p[1]*.94);po([R(p) for p in _rr(-.46,.46,-.25,.25,.05)]);[po([R(p) for p in _circ(e*.46,0,.075)],bg,1) for e in(-1,1)];[po([R(p) for p in _rr(.19,.215,h-.03,h+.03,.008)],bg,1) for h in(-.16,-.055,.055,.16)];[po([R(p) for p in _rr(-.34,w,h-.025,h+.025,.02)],bg,1) for h,w in((.10,.08),(0,.02),(-.10,.08))]
    elif k=='info':po(_circ(0,0,.48,36));po(_circ(0,.24,.072),bg,1);po(_rr(-.062,.062,-.28,.11,.03),bg,1)
    elif k=='bag':          # 行李加钥匙
        po(_rr(-.40,.40,-.36,.20,.07));ln([(-.15,.20),(-.15,.34),(.15,.34),(.15,.20)],.065);po(_circ(-.13,-.06,.105),bg,1);po(_circ(-.13,-.06,.048),c,2);ln([(-.03,-.06),(.24,-.06)],.05,bg,1);[ln([(u,-.07),(u,-.15)],.045,bg,1) for u in(.13,.22)]
    elif k=='drop':          # 喝水：杯子和水滴
        po([(-.24,-.48),(.24,-.48),(.31,.06),(-.31,.06)]);po([(-.215,-.02),(.215,-.02),(.205,-.10),(-.205,-.10)],bg,1);po([(0,.50)]+_circ(0,.24,.115,16,-.35,PI+.35))
    elif k=='cup':
        po([(-.36,.12),(-.33,-.16),(-.22,-.30),(.14,-.30),(.25,-.16),(.28,.12)]);ln([(.26,.04),(.40,.04),(.42,-.07),(.34,-.16),(.23,-.15)],.055);po(_rr(-.42,.34,-.42,-.36,.025));[ln([(u+.035*math.sin(t*6),.20+t*.26) for t in np.linspace(0,1,8)],.045) for u in(-.18,-.02,.14)]
    elif k=='recycle':
        for i in range(3):
            a=PI/2+i*2*PI/3;R=lambda u,v:(u*math.cos(a)-v*math.sin(a),u*math.sin(a)+v*math.cos(a));A=[R(.33*math.cos(t),.33*math.sin(t)) for t in np.linspace(.32,1.75,9)];ln(A,.12);t=1.80;p=np.array([.33*math.cos(t),.33*math.sin(t)]);d=np.array([-math.sin(t),math.cos(t)]);n=np.array([math.cos(t),math.sin(t)]);po([R(*(p+d*.20)),R(*(p+n*.15)),R(*(p-n*.15))])
    elif k=='bin':po([(-.25,-.48),(.25,-.48),(.31,.18),(-.31,.18)]);po(_rr(-.36,.36,.22,.31,.03));po(_rr(-.10,.10,.31,.38,.02));[po(_rr(u-.02,u+.02,-.38,.09,.018),bg,1) for u in(-.13,0,.13)]
    elif k=='plug':po([(.10,.50),(-.26,-.06),(-.03,-.06),(-.10,-.50),(.28,.10),(.04,.10)])
    elif k=='clock':po(_circ(0,0,.48,36));po(_circ(0,0,.39,36),bg,1);ln([(0,.24),(0,0),(.17,-.10)],.07,c,2)
    elif k=='train':
        po(_rr(-.32,.32,-.28,.46,.13));po(_rr(-.23,.23,.06,.32,.05),bg,1);[po(_circ(e*.17,-.13,.06),bg,1) for e in(-1,1)];[ln([(e*.17,-.32),(e*.30,-.48)],.06) for e in(-1,1)];ln([(-.22,-.42),(.22,-.42)],.045)
    elif k=='seat':po(_circ(-.13,.40,.085));ln([(-.15,.22),(-.12,-.08),(.14,-.08),(.16,-.44)],.11);ln([(-.30,.20),(-.27,-.20),(.02,-.20)],.05);ln([(-.24,-.20),(-.24,-.46)],.05)
    elif k=='exit':ln([(.02,.44),(-.36,.44),(-.36,-.44),(.02,-.44)],.085);arr((-.14,0),(.46,0),.10,.26)
    elif k=='arrow':arr((-.44,0),(.46,0),.13,.34)
    elif k=='up':po([(0,.34),(-.34,-.24),(.34,-.24)])
    elif k=='down':po([(0,-.34),(-.34,.24),(.34,.24)])
    elif k=='ok':ln([(-.26,0),(-.07,-.20),(.30,.24)],.13)
    # 地方的小图案：线路图上代替地名
    elif k=='wave':[ln([(-.44+.88*t,h+.07*math.sin(t*4*PI)) for t in np.linspace(0,1,22)],.075) for h in(-.22,0.,.22)]
    elif k=='leaf':po([(-.40,-.34)]+[(-.40+.80*t-.20*math.sin(PI*t)*.9,-.34+.74*t+.24*math.sin(PI*t)) for t in np.linspace(.08,.95,9)]+[(.44,.42)]+[(-.40+.80*t+.20*math.sin(PI*t)*.9,-.34+.74*t-.24*math.sin(PI*t)) for t in np.linspace(.95,.08,9)]);ln([(-.42,-.36),(.26,.24)],.035,bg,1)
    elif k=='tower':po([(-.20,-.46),(.20,-.46),(.17,.16),(-.17,.16)]);po([(-.25,.16),(.25,.16),(0,.50)]);po(_circ(0,.02,.095),bg,1);po(_rr(-.07,.07,-.46,-.24,.06),bg,1)
    elif k=='pine':[po([(-w,h),(w,h),(0,t)]) for w,h,t in((.36,-.30,.06),(.29,-.08,.26),(.21,.14,.50))];po(_rr(-.05,.05,-.48,-.28,.01))
    elif k=='blossom':
        for i in range(5):a=PI/2+i*2*PI/5;C=(.25*math.cos(a),.25*math.sin(a));po(_circ(*C,.185,18))
        po(_circ(0,0,.10),bg,1)
    elif k=='palm':
        ln([(-.06,-.46),(-.02,-.10),(.05,.18)],.085)
        for a in(-.25,.55,1.35,2.1,2.9,3.6):po([(.05,.20),(.05+.22*math.cos(a+.28),.20+.22*math.sin(a+.28)+.05),(.05+.42*math.cos(a),.20+.34*math.sin(a)-.05),(.05+.20*math.cos(a-.25),.20+.18*math.sin(a-.25))])
    elif k=='wheat':
        ln([(0,-.48),(0,.30)],.05);po([(0,.50),(-.07,.38),(0,.26),(.07,.38)])
        for h in(.14,-.02,-.18):[po([(e*.03,h),(e*.13,h+.03),(e*.24,h+.20),(e*.07,h+.15)]) for e in(-1,1)]
def plate(f,w,h,ks,frame,bg='#f8efdc',ink='#2f6f7c',k=.66,t=.030,gap=None,r=None):          # 一块牌：细边、浅底、一排图案，中间细线隔开
    bg=col(bg) if isinstance(bg,str) else bg;ink=col(ink) if isinstance(ink,str) else ink;b=min(.022,h*.06);f.bx(-w/2,w/2,-h/2,h/2,0,t,frame,0.,.010,0);f.bx(-w/2+b,w/2-b,-h/2+b,h/2-b,t*.3,t+.004,bg,0.,.006,0)
    s=h*k;n=len(ks);g=gap or (w-2*b)/n
    for i,q in enumerate(ks):icon(f,q,(i-(n-1)/2)*g,0,s,t+.006,ink,bg)
    for i in range(n-1):x=(i+1-n/2)*g;f.bx(x-.002,x+.002,-s*.42,s*.42,t+.003,t+.0055,ink*1.25,0.,0.)
def roundel(f,r,k,frame,bg,ink,ks=.60,t=.028):          # 圆牌
    bg=col(bg) if isinstance(bg,str) else bg;ink=col(ink) if isinstance(ink,str) else ink;A=np.linspace(0,2*PI,37);f.tb([(r*math.cos(a),r*math.sin(a),t*.6) for a in A],t*.6,frame,0.,8,False);f.flat([(r*math.cos(a),r*math.sin(a),t) for a in A[:-1]],bg);icon(f,k,0,0,2*r*ks,t+.0015,ink,bg)
