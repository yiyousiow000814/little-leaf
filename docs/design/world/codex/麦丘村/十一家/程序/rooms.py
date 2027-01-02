# 窗后和门后的假房间：墙有深浅，地板一条条，后墙有家具。室内模型装上以后会收起来
# 侧墙的窗离门近的时候，两个假房间会穿在一起：门厅做浅，那扇窗的房间做窄
MARG={};DD_=2.2;_dx=[q['中'] for q in E0['门'] if q['面']=='S'][0]
for q in E0['窗']:
    if q['面'] in 'WE' and not q.get('块') and q['中']-q['宽']/2-.55<DD_ and abs((hw if q['面']=='E' else -hw)-_dx)<3.3:MARG[round(q['宽'],2)]=.10;DD_=max(.75,min(DD_,q['中']-q['宽']/2-.16))
_mk=lambda w_,g_:MARG.__setitem__(round(w_,2),max(.02,min(MARG.get(round(w_,2),.55),g_)))
for q in E0['窗']: # 并排的窗、挨得近的窗和门：假房间不要互相穿过去
    m_=q.get('并') or (2 if q['宽']>1.45 else 1);ww_=q['宽'] if m_==1 else (q['宽']-.10*(m_-1))/m_
    if m_>1:_mk(ww_,.03)
    for o_ in E0['窗']+E0['门']:
        if o_ is not q and o_['面']==q['面'] and (o_.get('块') or 0)==(q.get('块') or 0):g_=abs(o_['中']-q['中'])-(o_['宽']+q['宽'])/2;_mk(ww_,g_-.47 if o_ in E0['门'] else g_/2-.02)
DEP={}
for q in E0['窗']: # 转角两边的窗也一样：正面那扇做浅，侧面那扇做窄
    if q['面'] not in 'SN' or q.get('块'):continue
    for o_ in E0['窗']:
        if o_['面'] not in 'WE' or o_.get('块'):continue
        e_=(hw if o_['面']=='E' else -hw)*(1 if q['面']=='S' else 1);near_=o_['中'] if q['面']=='S' else De-o_['中']
        if abs(e_-q['中'])-q['宽']/2<2.75 and near_-o_['宽']/2-.55<2.2:
            m_=q.get('并') or (2 if q['宽']>1.45 else 1);ww_=round(q['宽'] if m_==1 else (q['宽']-.10*(m_-1))/m_,2);_mk(o_['宽'],.08);DEP[ww_]=max(.95,min(DEP.get(ww_,2.1),near_-o_['宽']/2-.14))
print('窗后深',DEP);print('门厅深',DD_,MARG)
def roomobs(w,h,lit,seed):
    r=np.random.default_rng(seed+int(HID)%97);door=h>2;x=w/2+(.45 if door else MARG.get(round(w,2),.55));a,b=(0.,h+.55) if door else (-.60,h+.50);d=DD_ if door else DEP.get(round(w,2),2.1);y0=.28 if door else .34;out=[]
    wc=np.array(lin(CFG.get('屋里墙') or ('f2e2c2','eadcc0','f0dab4','e6dcc6')[seed%4]));wn=np.array(lin(CFG.get('护墙') or 'c9ae84'))
    PP=[];FF=[];CC=[]
    def quad(P0,U_,V_,n,m,col,sh): # 一面墙切成格子，sh 是深浅
        b_=len(PP)
        for i in range(n+1):
            for j in range(m+1):p=np.array(P0,float)+np.array(U_,float)*i/n+np.array(V_,float)*j/m;PP.append(tuple(p));CC.append(tuple(np.clip((col(p) if callable(col) else np.array(col))*sh(p),0,1)))
        for i in range(n):
            for j in range(m):FF.append((b_+i*(m+1)+j,b_+(i+1)*(m+1)+j,b_+(i+1)*(m+1)+j+1,b_+i*(m+1)+j+1))
    ao=lambda p:(1-.34*math.exp(-((abs(abs(p[0])-x))/.16)**2))*(1-.34*math.exp(-((d-p[1])/.20)**2))
    top=lambda p:1-.40*max(0,(p[2]-(a+(b-a)*.55))/((b-a)*.45))
    near=lambda p:1.02+.42*math.exp(-((p[1]-.5)/1.0)**2)
    zw=a+1.0+(0 if door else .05)
    mur=lambda p:wn if p[2]<zw else wc
    back=lambda p:1.06*(1-.30*math.exp(-((abs(abs(p[0])-x))/.18)**2))*top(p)*(1-.25*math.exp(-((p[2]-a)/.16)**2))
    side=lambda p:near(p)*(1-.30*math.exp(-((d-p[1])/.20)**2))*top(p)*(1-.25*math.exp(-((p[2]-a)/.16)**2))
    for z0,z1,c_ in((a,zw,wn),(zw,b,wc)):
        quad((-x,d,z0),(2*x,0,0),(0,0,z1-z0),12,8,c_,back);quad((-x,y0,z0),(0,d-y0,0),(0,0,z1-z0),10,8,c_,side);quad((x,d,z0),(0,y0-d,0),(0,0,z1-z0),10,8,c_,side)
    quad((-x,y0,b),(2*x,0,0),(0,d-y0,0),6,6,np.array(lin('e6d8bc')),lambda p:.78*ao(p))
    nb=max(5,round(2*x/.16));fl=np.array(lin('b98c5c')) # 地板
    quad((-x,y0,a-.006),(2*x,0,0),(0,d-y0,0),1,1,fl*.45,lambda p:1.)   # 板缝底下是暗的
    for i in range(nb):k_=r.uniform(.88,1.10);quad((-x+i*2*x/nb,y0,a+.001),(2*x/nb-.008,0,0),(0,d-y0,0),1,8,fl*k_,lambda p:near(p)*ao(p))
    B=lambda x0,x1,z0,z1,y,c,t=.0:bx(x0,x1,z0,z1,y,c,t)
    def bx(x0,x1,z0,z1,y,c,t): # 正面加上、左、右三面的小盒子
        c=np.array(lin(c)) if isinstance(c,str) else np.array(c);g=lambda p:1.0+.10*(p[2]-z0)/max(z1-z0,.01)-.10;quad((x0,y,z0),(x1-x0,0,0),(0,0,z1-z0),2,3,c,g)
        if t:quad((x0,y,z1),(x1-x0,0,0),(0,t,0),1,1,c*1.22,lambda p:1.);quad((x0,y+t,z0),(0,-t,0),(0,0,z1-z0),1,1,c*.74,lambda p:1.);quad((x1,y,z0),(0,t,0),(0,0,z1-z0),1,1,c*.74,lambda p:1.)
        sh=.055;quad((x0-sh,d-.008,z0-sh),(x1-x0+2*sh,0,0),(0,0,z1-z0+sh),1,1,wc*.66 if z0>zw else wn*.66,lambda p:1.)
    def frame(cx,cz,w_,h_,c):B(cx-w_/2,cx+w_/2,cz-h_/2,cz+h_/2,d-.045,'7c5a3c',.035);B(cx-w_/2+.035,cx+w_/2-.035,cz-h_/2+.035,cz+h_/2-.035,d-.05,'efe4cc');B(cx-w_/2+.07,cx+w_/2-.07,cz-h_/2+.07,cz,d-.055,c);B(cx-w_/2+.07,cx+w_/2-.07,cz,cz+h_/2-.07,d-.055,'b9d2d6')
    def shelf(x0,x1,zs,things_):
        for z in zs:
            B(x0,x1,z,z+.035,d-.24,'8a6442',.22);t=x0+.05
            while t<x1-.10:
                k=r.random()
                if things_=='书' or k<.45:ww=r.uniform(.035,.06);B(t,t+ww,z+.035,z+r.uniform(.19,.27),d-.20,('a8503c','587c86','d8c48e','7f8f5c','9c6a44','c98a4a')[int(r.integers(6))],.13);t+=ww+.004
                elif k<.80:ww=r.uniform(.08,.12);B(t,t+ww,z+.035,z+r.uniform(.12,.18),d-.20,('e9e0cc','c9744c','8fa9a6','d9b25e')[int(r.integers(4))],.10);t+=ww+.03
                else:t+=.09
    def chest(x0,x1,z1,c):
        B(x0,x1,a+.05,z1,d-.42,c,.40);n=3;c_=np.array(lin(c))
        for i in range(n):z_=a+.10+i*(z1-a-.12)/n;B(x0+.03,x1-.03,z_,z_+(z1-a-.12)/n-.025,d-.428,c_*1.16);B((x0+x1)/2-.05,(x0+x1)/2+.05,z_+.09,z_+.115,d-.436,'d2a552')
    def vase(cx,z,y=None):
        y=y or d-.26;B(cx-.05,cx+.05,z,z+.15,y,'7fa3a0',.08)
        for i in range(9):X_=cx+r.uniform(-.13,.13);Z_=z+r.uniform(.19,.36);B(X_-.022,X_+.022,Z_-.022,Z_+.022,y-.01,('e7c45c','e58f7c','f3e6da','7fa558','6f9a4d')[int(r.integers(5))])
    def turn(cx,cy,z,prof,n=14): # 圆的东西：prof 是 (半径, 高, 颜色)，只做朝外的大半圈
        A=np.linspace(-pi*1.08,pi*.08,n)
        for (r0,h0,c0),(r1,h1,c1) in zip(prof[:-1],prof[1:]):
            b_=len(PP);c=np.array(lin(c1)) if isinstance(c1,str) else np.array(c1)
            for r_,h_ in((r0,h0),(r1,h1)):
                for a_ in A:PP.append((cx+r_*math.cos(a_),cy+r_*math.sin(a_),z+h_));lt=.80+.34*max(0,math.cos(a_+pi*.62))+(.16 if abs(a_+pi*.62)<.16 else 0);CC.append(tuple(np.clip(c*lt*(1.12 if abs(h1-h0)<.004 else 1),0,1)))
            for i in range(n-1):FF.append((b_+i,b_+i+1,b_+n+i+1,b_+n+i))
    def sack(cx,cy,z,w_,h_,c,lab): # 纸包、布袋：鼓肚子，口上折起来
        b_=len(PP);c=np.array(lin(c));U=np.linspace(-1,1,7);W_=[(0,.86,.050),(.25,1.,.068),(.60,.97,.060),(.82,.80,.034),(.90,.84,.016),(1.,.88,.014)]
        for k_,ww,dd in W_:
            for u_ in U:PP.append((cx+u_*w_/2*ww,cy-dd*(1-u_*u_)**.5,z+h_*k_));CC.append(tuple(np.clip(c*(.84+.22*(1-abs(u_+.25)))*(.86 if .8<k_<.88 else 1.04 if k_>.9 else 1),0,1)))
        for j in range(5):
            for i in range(6):FF.append((b_+j*7+i,b_+j*7+i+1,b_+j*7+i+8,b_+j*7+i+7))
        y_=cy-.071;quad((cx-w_*.27,y_,z+h_*.22),(w_*.54,0,0),(0,0,h_*.30),1,1,np.array(lin(lab)),lambda p:1.02);quad((cx-w_*.17,y_-.002,z+h_*.39),(w_*.34,0,0),(0,0,h_*.03),1,1,np.array(lin('5a4634')),lambda p:1.);quad((cx-w_*.11,y_-.002,z+h_*.29),(w_*.22,0,0),(0,0,h_*.03),1,1,np.array(lin('5a4634')),lambda p:1.)
    PAL=('b5523f','4f7f86','6f8c52','d6a040','8c5a78','c9744c','3f6a8a')
    def item(t,z,cy,k=None): # 在 t 处放一件，返回它占的宽
        k=int(r.integers(7)) if k is None else k;c=PAL[int(r.integers(7))];cr='f0e5cb'
        if k==0: # 罐头：锡边、彩色标签、一道浅色带
            R_=r.uniform(.036,.046);h_=r.uniform(.095,.13);tin='b9bdbb';turn(t+R_,cy+R_,z,[(R_,0,tin),(R_,.008,tin),(R_*.97,.010,c),(R_*.97,h_*.34,c),(R_*.975,h_*.34,cr),(R_*.975,h_*.66,cr),(R_*.97,h_*.66,c),(R_*.97,h_-.010,c),(R_,h_-.008,tin),(R_,h_,tin),(R_*.5,h_,'d3d6d2')])
            if r.random()<.35:turn(t+R_+.004,cy+R_,z+h_,[(R_,0,tin),(R_*.97,.008,c),(R_*.97,h_*.34,c),(R_*.975,h_*.34,cr),(R_*.975,h_*.66,cr),(R_*.97,h_*.66,c),(R_,h_-.008,tin),(R_,h_,tin),(R_*.5,h_,'d3d6d2')])
            return 2*R_
        if k==1: # 玻璃瓶：深色瓶身、细颈、软木塞
            R_=r.uniform(.030,.037);h_=r.uniform(.22,.28);b=('4f7a5a','7a5232','5f8f9a')[int(r.integers(3))];turn(t+R_,cy+R_,z,[(R_*.9,0,b),(R_,.010,b),(R_,h_*.18,b),(R_*1.01,h_*.18,cr),(R_*1.01,h_*.46,cr),(R_,h_*.46,b),(R_,h_*.56,b),(R_*.80,h_*.66,b),(R_*.38,h_*.76,b),(R_*.34,h_*.92,b),(R_*.44,h_*.925,b),(R_*.44,h_*.95,b),(R_*.30,h_*.95,'c9a473'),(R_*.28,h_,'c9a473'),(.002,h_,'d8b88a')]);return 2*R_
        if k==2: # 果酱罐：里面看得到果酱，布盖子扎一道绳
            R_=r.uniform(.036,.044);h_=r.uniform(.10,.13);j=('b0402f','d98a2f','8a3f5a','c9a13a')[int(r.integers(4))];turn(t+R_,cy+R_,z,[(R_*.92,0,j),(R_,.010,j),(R_,h_*.26,j),(R_*1.01,h_*.26,cr),(R_*1.01,h_*.58,cr),(R_,h_*.58,j),(R_,h_*.80,j),(R_*.84,h_*.88,'dfe6e0'),(R_*.86,h_*.88,'8a6a3f'),(R_*.86,h_*.92,'8a6a3f'),(R_*1.10,h_*.86,c),(R_*.98,h_,c),(R_*.4,h_*1.04,c),(.002,h_*1.05,c)]);return 2*R_*1.05
        if k==3:w_=r.uniform(.11,.14);sack(t+w_/2,cy+.07,z,w_,r.uniform(.17,.22),('d2b184','e6dcc4','c9a06a')[int(r.integers(3))],('f3ead6','b5523f','6f8c52')[int(r.integers(3))]);return w_
        if k==4: # 茶盒：方铁盒，圆角盖，正面一块椭圆标签
            w_=r.uniform(.075,.095);h_=r.uniform(.12,.16);B(t,t+w_,z,z+h_*.80,cy,c,.08);B(t-.003,t+w_+.003,z+h_*.80,z+h_,cy-.003,tuple(np.array(lin(c))*.80),.086);quad((t+.003,cy-.004,z+h_*.785),(w_-.006,0,0),(0,0,.006),1,1,np.array(lin('e2b85a')),lambda p:1.)
            b_=len(PP);cx_=t+w_/2;cz_=z+h_*.42;PP.append((cx_,cy-.003,cz_));CC.append(tuple(lin(cr)));A=np.linspace(0,2*pi,13)[:-1]
            for a_ in A:PP.append((cx_+w_*.34*math.cos(a_),cy-.003,cz_+h_*.24*math.sin(a_)));CC.append(tuple(lin(cr)))
            for i in range(0,12,2):FF.append((b_,b_+1+i,b_+1+(i+1)%12,b_+1+(i+2)%12))
            quad((cx_-w_*.16,cy-.005,cz_-h_*.03),(w_*.32,0,0),(0,0,h_*.06),1,1,np.array(lin(c)),lambda p:1.);return w_
        if k==5: # 陶罐，木塞
            R_=r.uniform(.045,.055);h_=r.uniform(.14,.18);b=('c98a5a','8fa9a6','e3d3b0')[int(r.integers(3))];turn(t+R_,cy+R_,z,[(R_*.72,0,b),(R_*.95,h_*.20,b),(R_,h_*.42,b),(R_,h_*.48,'8a5a3c'),(R_*.97,h_*.54,'8a5a3c'),(R_*.95,h_*.60,b),(R_*.66,h_*.80,b),(R_*.70,h_*.86,b),(R_*.52,h_*.86,'b98f62'),(R_*.52,h_,'b98f62'),(.002,h_,'caa276')]);return 2*R_
        w_=r.uniform(.15,.18);B(t,t+w_,z,z+.10,cy,'a97c4e',.15);B(t,t+w_,z+.045,z+.052,cy-.002,'7c5a3c') # 木格子，装萝卜、土豆、苹果
        f_=('cf6a34','b98a52','b5443a','7fa04a')[int(r.integers(4))];n_=4
        for i in range(n_):R_=.024;turn(t+.022+R_*.8+i*(w_-.05)/(n_-1)*.92,cy+.03+.012*(i%2),z+.085,[(R_*.6,0,f_),(R_,.014,f_),(R_*.8,.032,f_),(.002,.042,f_)],9)
        return w_
    def goods(x0,x1,z,cy,top_=.34):
        t=x0;last=-1
        while t<x1-.15:
            k=int(r.integers(7))
            if k==last:continue
            last=k
            for _ in range(int(r.integers(2,5)) if k in(0,1,2,4) else int(r.integers(1,3))):
                if t>x1-.15:break
                t+=item(t,z,cy+r.uniform(0,.03),k)+r.uniform(.006,.014)
            t+=r.uniform(.015,.05)
    q=seed%3
    if door and CFG.get('门厅')=='杂货': # 店里：顶到门楣的货架，立柱、层板看得清楚，前面一张柜台
        for X_ in(-x+.05,-.03,x-.09):B(X_,X_+.05,a,a+2.34,d-.34,'7c5a3c',.32)
        zs=[a+.16+.42*i for i in range(6)]
        for z in zs:B(-x+.05,x-.04,z,z+.040,d-.36,'94683f',.34)
        for z in zs[:-1]:
            for x0,x1 in((-x+.12,-.06),(.04,x-.10)):goods(x0,x1,z+.041,d-.31)
    elif door: # 门厅：地毯、矮柜、画、挂着衣服的钩子
        B(-.34,.34,a+.006,a+.012,y0+.35,'a8583f');quad((-.42,y0+.25,a+.010),(.84,0,0),(0,1.2,0),6,8,lambda p:np.array(lin('e4cfa0')) if abs(p[0])>.34 or abs(p[1]-y0-.85)>.52 else np.array(lin('b0553f' if CFG.get('两截门') else '5f8f78')),lambda p:near(p))
        chest(-.02,x-.10,a+.84,'8d6644') if d>1.2 else B(-.02,x-.10,a+.80,a+.84,d-.24,'8d6644',.22);vase(x-.38,a+.84);frame(x-.45,a+1.62,.52,.42,'8fb06a');B(-x+.06,.02-.14,a+1.66,a+1.74,d-.04,'7c5a3c',.03)
        for i,c_ in enumerate(('6f8a86','b98046','8a4f3e')):
            X_=-x+.20+i*.20
            if X_<-.20:quad((X_-.085,d-.10,a+.95),(.17,0,0),(0,0,.72),3,5,np.array(lin(c_)),lambda p,X_=X_:(.86 if abs(p[0]-X_)>.05 else 1.08)*(1.-.15*(a+1.67-p[2])))
    elif CFG.get('门厅')=='杂货' and w>.7 and h>1.2: # 橱窗：窗台里一条木架，摆南瓜、罐子、面粉袋；后墙是货架
        for z in (.10,.52,.94):B(-x+.03,x-.03,z,z+.040,d-.36,'94683f',.34)
        for z in(.141,.561,.981):goods(-x+.07,x-.05,z,d-.31)
        B(-w/2,w/2,-.02,.03,.42,'a97c4e',.30);goods(-w/2+.09,w/2-.05,.031,.47)
    elif q==0:shelf(-x*.80,x*.45,(.42,.86,1.30) if h>1.2 else (.30,.74),'书');frame(x*.72,h*.72,.30,.38,'c9925a')
    elif q==1:chest(-.62,.40,.30,'94704c');vase(-.30,.30);frame(.12,h*.72,.62,.46,'86a862');B(.14,.26,.30,.46,d-.30,'e9e0cc',.08)
    else:
        B(-x*.95,-.10,a+.05,h*.92,d-.45,'a17a52',.44)
        for s0,s1 in((-x*.95+.05,-x*.5-.06),(-x*.5-.02,-.15)):B(s0,s1,a+.14,h*.92-.07,d-.458,'b98f62');B(s0+.07,s1-.07,a+.24,h*.92-.17,d-.464,'ab8156')
        B(-x*.5-.075,-x*.5-.055,h*.38,h*.50,d-.47,'d2a552');frame(x*.50,h*.66,.44,.52,'7fa7a8')
    out.append(tris('win_room',PP,FF,np.array(CC),'plain'));return out
def curt(w,h,cur,lit): # 白天窗帘都拉开，只在两边各留一道
    k={0:.20,1:.25,2:.29,3:.22}[cur%4]*(.55 if CFG.get('门厅')=='杂货' else 1);cc=np.array(lin(('f3ead8','ecdcc0','f4e6c6','f0e0c0')[cur%4]))*1.08;out=[]
    for s in(-1,1):q=sorted((s*(w/2+.02),s*(w/2-w*k)));p,f=curtain(q[0],q[1],-.02,h+.02,.26,cc);out.append(tris('win_cur',p,f,cc,'cloth',smooth=True))
    return out
