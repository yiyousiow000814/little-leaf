# leafst_0.py（第 4 版）-> leafst.py（新画面）：换哪几处都写在这里
s=open('/tmp/t/leafst_0.py').read()
def rp(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
rp("from lkit import *\n","from lkit import *\nimport lkit\nexec(open('/tmp/t/calm.py').read());CALM['块差']=.75;lkit.LIFT['gap']=2.6;lkit.LSM.update(STEEL=col('#c3cfd0'),MIR2=1)\n_f=open('/tmp/t/forin.py').read();exec(_f[_f.index('class Loc'):_f.index('def ring(')]);from soft import puff\nSIGN3=[];RB=BOARD*.985;WC_=col('#f6efdf');MT_=col('#c3cfd0');SC_=col('#1f2f2b')          # RB：屋架跟天花木板同一个颜色；WC_：候车厅天花和梁同一个白\n")
# 一 横梁跟天花同色
i=s.index("li.quad([(-7.7,F1+4.06,z1_)");j=s.index("GP=mesh('glow','paper')\n",i);k=s[i:j];assert k.count('POST')>=8;s=s[:i]+k.replace('POST','RB')+s[j:]
rp("li.beam((x_,F1+3.96,z0_),(x_,F1+3.96,z1_),.16,.18,POST,1.,.014)","li.beam((x_,F1+3.96,z0_),(x_,F1+3.96,z1_),.16,.18,WC_,0.,.014)")
rp("(x0,F1+4.05,q1)],col('#f3ead4'),0.,(0,-1,0))","(x0,F1+4.05,q1)],WC_,0.,(0,-1,0))")
i=s.index("for z in np.linspace(EZ0+1.6,EZ1-1.6,4):");j=s.index("for x_ in(EC-3.8,EC+3.8)",i);s=s[:i]+s[i:j].replace('POST','RB')+s[j:]
# 二 电子屏时刻表
i=s.index("# 翻牌时刻表");j=s.index("TB=(-4.7,F1+2.45,z1_)",i)
s=s[:i]+'''# 电子屏时刻表：薄薄的深色屏，绿色细边，字是场景里的字（SIGN3）
TTB=('10:20 10:45 11:05 11:30 12:10 12:35'.split(),'海边小镇 旧城区 麦丘村 森林小镇 旧城区 海边小镇'.split(),list('121312'),['准点']*6)
def board(m,x,y,z,o,w=3.3,h=1.72,wall=True,rows=5,seed=2):
    f=Loc((x,y,z+(0 if wall else o*.0)),0 if o>0 else 180,m);D0=.0 if wall else -.13
    f.bx(-w/2,w/2,-h/2,h/2,D0,.13,IR2,0.,.022);f.bx(-w/2+.05,w/2-.05,-h/2+.05,h/2-.05,.09,.138,SC_,0.,.006);f.bx(-w/2+.055,w/2-.055,h/2-.29*min(1,h/1.5)-.05,h/2-.055,.13,.1405,col('#3f8068'),0.,0.)
    hh=.29*min(1,h/1.5);top=h/2-.055-hh;rh=(h-.11-hh)/rows;C_=((-.36,'时间','#ffd58a',0),(-.06,'开往','#f6f1e4',1),(.20,'站台','#a9dfc4',2),(.38,'状态','#b9e39c',3));a=f.a
    for i in range(1,rows):f.bx(-w/2+.12,w/2-.12,top-rh*i-.003,top-rh*i+.003,.13,.1395,col('#3c5850'),0.,0.)
    for u,hd,c,q in C_:
        SIGN3.append([hd,*[float(v) for v in f.p(u*w,top+hh/2-.005,.1435)],a,hh*.40,'#f6f1e4'])
        for i in range(rows):SIGN3.append([TTB[q][i],*[float(v) for v in f.p(u*w,top-rh*(i+.5),.1420)],a,min(rh*.52,.15),c])
'''+s[j:]
rp("board(hf,*TB,-1)","board(hf,*TB,-1,3.3,1.72)");rp("2.9,.92,False,4,5)","2.9,1.10,False,4,5)")
# 三 售票窗：整块玻璃、细钢边、小话筒、刷卡器，里面是电脑和新台灯
i=s.index("    for x_ in(a+.02,m_,b-.02):hf.beam(");j=s.index("    pend(G2,li,(m_,F1+2.55",i)
s=s[:i]+'''    for x_ in(a+.015,b-.015):hf.beam((x_,F1+c+.03,zt+.05),(x_,F1+d,zt+.05),.03,.04,MT_,0.,.006,up=(0,0,1))
    for h_ in(F1+c+.165,F1+d-.015):hf.beam((a,h_,zt+.05),(b,h_,zt+.05),.035,.028,MT_,0.,.006)
    for x_ in((a+m_)/2,(b+m_)/2):
        hf.tube([(x_+.22,F1+c+.036,zt-.03),(x_+.22,F1+c+.045,zt-.03)],.055,MT_,0.,20);hf.tube([(x_+.22,F1+c+.045,zt-.03),(x_+.22,F1+c+.20,zt-.03),(x_+.22,F1+c+.235,zt-.05)],.008,col('#3b474d'),0.,8)
        hf.box((.14,.016,.15),(x_-.10,F1+c+.044,zt-.19),SC_,0.,.006);hf.box((.11,.002,.08),(x_-.10,F1+c+.0535,zt-.21),col('#8fd0b4'),0.,0.)
        hf.box((.02,.13,.10),(x_,F1+1.00,zt+.44),MT_,0.,.004);hf.box((.46,.28,.018),(x_,F1+1.20,zt+.43),col('#22323b'),0.,.008);hf.box((.43,.25,.004),(x_,F1+1.20,zt+.4405),col('#8fc8b8'),0.,0.)
'''+s[j:]
rp("for k_ in range(9):Rr=np.random.RandomState(k_+i_*9);hf.box(","for k_ in(0,1,4,8):Rr=np.random.RandomState(k_+i_*9);hf.box(")
# 四 检票台换成现代的感应闸机：白色圆角机身、绿色侧板、上面一块感应屏、两片玻璃门开着
i=s.index("# 检票台：三个木台");j=s.index("# 长椅、花、伞",i)
s=s[:i]+'''# 感应闸机：三台，四条路，玻璃门收在机身旁边（开着）
GT_=col('#f1efe6')
for i_ in range(3):
    x_=BO[0]+(BO[1]-BO[0])*(i_+1)/4;zz=23.15;hf.box((.24,.90,1.36),(x_,F1+.47,zz),GT_,0.,.045,None,1);hf.box((.28,.05,1.40),(x_,F1+.03,zz),MT_*.9,0.,.012);hf.box((.25,.028,1.37),(x_,F1+.934,zz),IR2,0.,.012)
    for e in(-1,1):
        hf.box((.008,.50,.94),(x_+e*.121,F1+.45,zz),IR,0.,.004);hf.box((.012,.02,.94),(x_+e*.122,F1+.74,zz),col('#a9dfc4'),0.,.003)
        f=Loc((x_,F1+.948,zz+e*.44),0 if e>0 else 180,hf);f.bx(-.085,.085,.0,.014,-.10,.10,SC_,0.,.005);f.bx(-.07,.07,.014,.0155,-.085,.03,col('#8fd0b4'),0.,0.)
        for r_ in(.018,.032,.046):f.tb([(r_*math.cos(t),.0165,-.028+r_*math.sin(t)) for t in np.linspace(PI*.2,PI*.8,7)],.0028,col('#f6f1e4'),0.,4)
        hf.box((.10,.10,.012),(x_,F1+.66,zz+e*.685),SC_,0.,.004);f2=Loc((x_,F1+.66,zz+e*.692),0 if e>0 else 180,hf);f2.flat([(-.030,.006,.001),(.006,.006,.001),(.006,.028,.001),(.036,0,.001),(.006,-.028,.001),(.006,-.006,.001),(-.030,-.006,.001)],col('#a6e08f')) if 0 else [f2.flat(P_,col('#a6e08f')) for P_ in([(-.030,-.007,.001),(.006,-.007,.001),(.006,.007,.001),(-.030,.007,.001)],[(.004,-.028,.001),(.036,0,.001),(.004,.028,.001)])]
        hc.quad([(x_+e*.16,F1+.24,zz-.21),(x_+e*.16,F1+.24,zz+.21),(x_+e*.16,F1+.86,zz+.21),(x_+e*.16,F1+.86,zz-.21)],LGLASS,0.,(e,0,0));hf.box((.05,.64,.035),(x_+e*.14,F1+.55,zz-.215),MT_,0.,.008)
'''+s[j:]
# 五 候车厅长椅加鼓的坐垫
i=s.index("for u in(6.8,10.4,14.,17.6):");j=s.index("for x_,z_ in((-.75,22.75)",i)
s=s[:i]+'''CU_=[col(c) for c in('#8fb89f','#e6d3a8','#d99a78','#a9c6b4')]
def cbench(u,v,o):
    bench(hf,(u,34.9-v),F1,face=o);f=Loc((u,F1,34.9-v),0 if o>0 else 180,hf)
    for q in range(3):puff(f,-1.14+.76*q+.012,-.38+.76*q-.012,.420,.492,.155,.575,CU_[(q*0+int(abs(u)))%2],5)
for u in(6.8,10.4,14.,17.6):
    for v in(4.6,7.6):cbench(u,v,1 if v<6 else -1)
for u in(-23.9,-20.5):
    for v in(5.3,8.3):cbench(u,v,1 if v<6 else -1)
'''+s[j:]
exec(open('/tmp/t/mkleaf2.py').read())
open('/tmp/t/leafst.py','w').write(s);print('换好')
