# 雪笠村的屋顶：给底宽 w、底深 d、檐口 zb、高 h、种子、门上掀起 lift，算出屋顶外面任何一点
# t 是绕着屋子的角度（弧度）：0 右边，pi/2 门面，pi 左边，-pi/2 后面。s 从 0（檐边）到 1（笠尖）。o 是往外推多少米（雪 0.42，里面 -0.30）
# 返回 (右, 前, 高)：右 = u，前 = 房子深/2 - v，高 = z。种子要用同一个 Python random，歪的方向才会一样；别的语言请先用这份算好写成网格
import math,random,numpy as np
PR=[(0,1.0,0),(.10,.90,.55),(.24,.74,1.75),(.42,.545,3.9),(.60,.365,6.5),(.76,.225,8.9),(.88,.135,10.8),(1.0,.05,12.9)]
def prof(s):a=[p[0] for p in PR];return np.interp(s,a,[p[1] for p in PR]),np.interp(s,a,[p[2] for p in PR])
def hat(w,d,zb,h,sd,lift=1.):          # 跟画外观的 xue.hat 同一条公式
    R=random.Random(sd);hw,hd=w/2,d/2;lx,ly=R.uniform(-.5,.5),R.uniform(-.45,.45);k=h/12.9;ph=R.uniform(0,6)
    def P(t,s,o=0):
        r,z=prof(s);c,q=math.cos(t),math.sin(t);e=.62+.38*min(1,s*1.6);x=abs(c)**e*math.copysign(1,c)*hw;y=abs(q)**e*math.copysign(1,q)*hd
        m=min(hw,hd)*.95;g=min(1,s*1.25);x,y=x*(1-g)+m*c*g,y*(1-g)+m*q*g;zz=zb+z*k;fr=math.exp(-((t-math.pi/2)/.42)**2)*lift*(1-s)**5
        n=(1+o/max(1.2,m*r))*r;b=s**2;return (x*n+lx*b*1.5+.10*math.sin(3*t+ph)*(1-s),y*n+ly*b*1.5,zz+fr*1.35+o*.75+.10*math.sin(2*t+ph)*(1-s))
    return P
