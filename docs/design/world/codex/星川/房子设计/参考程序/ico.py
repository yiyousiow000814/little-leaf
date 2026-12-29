# 招牌上的图：简单剪影，没有字
from PIL import Image,ImageDraw
import math,os,hashlib
def P(L,s):return [(x*s,y*s) for x,y in L]
def draw(nm,s,fg,bg):
    im=Image.new('RGB',(s,s),bg);d=ImageDraw.Draw(im);k=s/100;L=lambda pts,w=6:d.line(P(pts,k),fill=fg,width=max(1,int(w*k)),joint='curve');E=lambda a,b,c,e,f=fg:d.ellipse([a*k,b*k,c*k,e*k],fill=f);O=lambda a,b,c,e,w=6:d.ellipse([a*k,b*k,c*k,e*k],outline=fg,width=int(w*k));G=lambda pts,f=fg:d.polygon(P(pts,k),fill=f);B=lambda a,b,c,e,f=fg,r=4:d.rounded_rectangle([a*k,b*k,c*k,e*k],r*k,fill=f);A=lambda a,b,c,e,x,y,w=6:d.arc([a*k,b*k,c*k,e*k],x,y,fill=fg,width=int(w*k))
    if nm=='杯子':B(24,38,66,78,fg,10);O(58,44,82,68);[L([(x,28),(x+4,20),(x,12)],4) for x in(36,52)]
    elif nm=='冒热气的碗':d.pieslice([16*k,24*k,84*k,88*k],0,180,fill=fg);[L([(x,46),(x+5,36),(x-1,26),(x+4,14)],5) for x in(34,50,66)]
    elif nm=='三条横条和半个月亮':[B(14,y,56,y+10,fg,3) for y in(26,45,64)];E(50,24,90,76);E(62,18,98,68,bg)
    elif nm=='唱片':E(14,14,86,86);E(38,38,62,62,bg);E(47,47,53,53)
    elif nm=='红白蓝转筒':B(38,16,62,84);[G([(38,y+12),(62,y),(62,y+7),(38,y+19)],bg) for y in(22,40,58)]
    elif nm=='衣架':L([(50,38),(12,68),(88,68),(50,38),(50,30)],6);A(42,14,58,32,150,450,6)
    elif nm in('打开的书','一摞书'):
        if nm[0]=='打':G([(50,32),(14,24),(14,70),(50,78)]);G([(50,32),(86,24),(86,70),(50,78)]);L([(50,32),(50,78)],3);d.line(P([(50,30),(50,80)],k),fill=bg,width=int(3*k))
        else:[B(a,y,b,y+13,fg,2) for a,b,y in((18,78,70),(26,86,54),(20,74,38),(30,80,22))]
    elif nm=='叉子和盘子':O(34,24,88,78,6);O(46,36,76,66,3);[L([(x,18),(x,42)],3) for x in(12,18,24)];L([(18,42),(18,84)],6)
    elif nm=='小瓶子':B(34,38,66,86,fg,8);B(42,16,58,32);d.rectangle(P([(42,54),(58,72)],k)[0]+P([(42,54),(58,72)],k)[1],fill=bg)
    elif nm=='五瓣花':[E(50+22*math.cos(a)-15,50+22*math.sin(a)-15,50+22*math.cos(a)+15,50+22*math.sin(a)+15) for a in[i*1.2566-1.57 for i in range(5)]];E(40,40,60,60,bg)
    elif nm=='串在签子上的丸子':L([(22,86),(78,14)],4);[E(x-13,y-13,x+13,y+13) for x,y in((36,68),(51,49),(66,30))]
    elif nm=='灯泡':E(26,12,74,60);B(40,58,60,74);B(42,78,58,84)
    elif nm=='摇杆':E(36,12,64,40);L([(50,38),(50,66)],7);B(18,64,82,84)
    elif nm=='锤子':B(22,20,78,42);L([(50,40),(50,88)],10)
    elif nm=='衬衫':G([(34,18),(12,34),(20,50),(30,44),(30,84),(70,84),(70,44),(80,50),(88,34),(66,18),(50,30)])
    elif nm=='泡泡':O(16,34,56,74,5);O(54,16,82,44,5);O(60,58,78,76,4)
    elif nm=='空画框':d.rectangle([16*k,20*k,84*k,80*k],outline=fg,width=int(10*k))
    elif nm=='车轮':O(14,14,86,86,7);[L([(50,50),(50+34*math.cos(a),50+34*math.sin(a))],2.5) for a in[i*.785 for i in range(8)]];E(44,44,56,56)
    elif nm=='茶壶':E(26,34,72,80);O(10,40,36,68,5);L([(68,58),(84,44),(90,42)],8);B(42,26,56,34)
    elif nm=='三角饭团':G([(50,14),(88,80),(12,80)]);d.rectangle([38*k,58*k,62*k,80*k],fill=bg)
    elif nm=='箱子':B(16,30,84,80);d.line(P([(16,46),(84,46)],k),fill=bg,width=int(3*k));d.rectangle([44*k,30*k,56*k,56*k],fill=bg)
    elif nm=='剪刀':L([(28,14),(62,66)],6);L([(72,14),(38,66)],6);O(24,60,46,84,6);O(54,60,76,84,6)
    elif nm=='面包':E(12,28,50,64);E(50,28,88,64);E(28,22,72,60);B(20,44,80,80)
    elif nm=='钥匙和伞':d.pieslice([10*k,18*k,66*k,74*k],180,360,fill=fg);L([(38,46),(38,80)],4);A(26,72,38,88,0,180,4);O(68,20,88,40,5);L([(78,40),(78,82)],5);L([(78,70),(88,70)],5)
    elif nm=='方块豆腐':G([(20,40),(56,26),(84,38),(48,54)]);G([(20,46),(46,60),(46,84),(20,70)]);G([(52,60),(84,45),(84,68),(52,84)])
    elif nm=='相机':B(14,32,86,78);B(36,22,64,36);E(34,38,66,70,bg);E(41,45,59,63)
    elif nm=='三片叶子':[G([(50,84),(50+a-14,50-b),(50+a*1.7,20-b*.6+abs(a)*.5),(50+a+14,50-b)]) for a,b in((-20,0),(20,0),(0,10))]
    elif nm=='酒杯':G([(26,16),(74,16),(56,52),(44,52)]);L([(50,50),(50,80)],5);B(32,79,68,86)
    elif nm=='鞋子':G([(16,30),(42,30),(50,52),(84,62),(86,78),(16,78)])
    elif nm=='篮子':G([(14,46),(86,46),(74,84),(26,84)]);A(26,16,74,76,180,360,5)
    elif nm=='酱油瓶':B(32,40,68,88,fg,8);G([(42,42),(45,24),(55,24),(58,42)]);B(40,14,60,24);d.ellipse([40*k,54*k,60*k,74*k],fill=bg)
    elif nm=='木箱':B(14,22,86,82);[d.line(P([a,b],k),fill=bg,width=int(4*k)) for a,b in(((14,42),(86,42)),((14,62),(86,62)),((30,22),(30,82)),((70,22),(70,82)))]
    elif nm=='天平':L([(50,16),(50,82)],5);L([(16,28),(84,28)],5);B(32,80,68,88);[(L([(x-12,58),(x,28),(x+12,58)],2.5),d.pieslice([(x-14)*k,44*k,(x+14)*k,72*k],0,180,fill=fg)) for x in(18,82)]
    elif nm=='绳圈':O(14,18,78,82,7);O(26,30,66,70,7);L([(70,68),(88,88)],7)
    elif nm=='船锚':O(40,10,60,30,6);L([(50,30),(50,86)],7);L([(32,40),(68,40)],6);A(18,36,82,88,10,170,7);G([(12,54),(28,58),(14,70)]);G([(88,54),(72,58),(86,70)])
    elif nm=='插头':[B(x,12,x+8,36) for x in(34,58)];B(24,36,76,60,fg,6);L([(50,60),(50,76),(66,90)],7)
    elif nm=='齿轮':[L([(50,50),(50+40*math.cos(a),50+40*math.sin(a))],13) for a in[i*.785 for i in range(8)]];E(20,20,80,80);E(38,38,62,62,bg)
    elif nm=='发亮的灯泡':E(32,28,68,64);B(42,62,58,82);[L([(50+26*math.cos(a),46+26*math.sin(a)),(50+38*math.cos(a),46+38*math.sin(a))],5) for a in[math.pi+i*.785 for i in range(5)]]
    elif nm=='电扇':O(20,10,80,70,5);[E(50+13*math.cos(a)-11,40+13*math.sin(a)-11,50+13*math.cos(a)+11,40+13*math.sin(a)+11) for a in(-1.57,.52,2.62)];L([(50,70),(50,84)],6);B(30,82,70,90)
    elif nm=='收音机':B(12,36,88,84,fg,6);L([(26,36),(70,12)],4);E(20,46,48,74,bg);[B(56,y,80,y+5,bg) for y in(48,58,68)]
    elif nm=='半只发亮的鹤':G([(50,60),(20,20),(58,44)]);G([(40,56),(72,52),(60,70)]);L([(68,54),(76,30),(88,34)],5);[L([(x,74),(x-4,90)],3) for x in(54,62)];[L(q,3) for q in(((8,52),(18,54)),((10,68),(20,64)),((22,82),(28,74)))]
    elif nm=='火花':[L([(50+a*math.cos(t),56+a*math.sin(t)),(50+b*math.cos(t),56+b*math.sin(t))],5) for i,t in enumerate([j*.628 for j in range(10)]) for a,b in[((14,40) if i%2 else (14,28))]];E(42,48,58,64)
    elif nm=='冲浪板':G([(50+17*math.sin(t*math.pi/20),8+84*t/20) for t in range(21)]+[(50-17*math.sin(t*math.pi/20),8+84*t/20) for t in range(20,-1,-1)]);d.line(P([(50,14),(50,86)],k),fill=bg,width=int(4*k))
    elif nm=='吉他':E(18,52,58,90);E(32,40,64,70);L([(52,52),(84,16)],7);B(78,8,92,20);E(36,58,50,72,bg)
    elif nm=='鼓':E(16,30,84,50);B(16,40,84,74);E(16,64,84,84);d.arc([16*k,30*k,84*k,50*k],0,180,fill=bg,width=int(3*k));L([(30,30),(12,10)],4);L([(70,30),(88,10)],4)
    elif nm=='面具':G([(18,18),(82,18),(80,54),(50,88),(20,54)]);E(28,34,44,46,bg);E(56,34,72,46,bg);d.arc([36*k,50*k,64*k,72*k],20,160,fill=bg,width=int(4*k))
    elif nm=='画着海的板':d.rectangle([12*k,18*k,88*k,74*k],outline=fg,width=int(5*k));E(58,26,74,42);[A(x,46,x+24,64,180,360,4) for x in(16,38,60)];L([(26,74),(20,90)],4);L([(74,74),(80,90)],4)
    elif nm=='蝴蝶领结':G([(12,28),(50,46),(88,28),(88,72),(50,54),(12,72)]);B(43,40,57,60,bg);B(45,42,55,58)
    elif nm=='卷发':E(24,12,76,58);[E(x-11,y-11,x+11,y+11) for x,y in((24,44),(20,62),(26,80),(76,44),(80,62),(74,80))];E(34,34,66,78,bg)
    elif nm=='口红':B(34,56,66,90);B(40,40,60,56);G([(42,38),(42,22),(58,12),(58,38)])
    elif nm=='铅笔':G([(68,12),(86,30),(38,78),(20,60)]);G([(16,66),(32,82),(10,88)])
    elif nm=='叠起来的纸':[G([(50,y),(88,y+16),(50,y+32),(12,y+16)],c) for y,c in((48,fg),(43,bg),(36,fg),(31,bg),(18,fg))]
    elif nm=='盖碗':d.pieslice([18*k,24*k,82*k,80*k],0,180,fill=fg);d.pieslice([24*k,22*k,76*k,62*k],180,360,fill=fg);E(44,12,56,24);d.line(P([(18,49),(82,49)],k),fill=bg,width=int(3*k));B(26,84,74,89)
    elif nm=='煎蛋':[E(*q) for q in((14,24,66,74),(40,18,88,62),(34,40,82,84))];E(36,34,64,62,bg);E(40,38,60,58)
    elif nm=='月亮和碗':d.pieslice([16*k,34*k,84*k,92*k],0,180,fill=fg);E(36,8,66,38);E(46,4,74,32,bg)
    elif nm=='折起来的地图':G([(12,26),(37,16),(37,76),(12,86)]);G([(40,16),(61,26),(61,86),(40,76)]);G([(64,26),(88,16),(88,76),(64,86)]);d.line(P([(20,66),(30,46),(50,56),(74,36)],k),fill=bg,width=int(4*k))
    elif nm=='皮箱':B(12,32,88,82,fg,6);d.rectangle([36*k,18*k,64*k,34*k],outline=fg,width=int(6*k));[B(x,32,x+6,82,bg) for x in(26,68)]
    elif nm=='刷子':B(12,30,88,52,fg,8);[B(x,54,x+5,76) for x in range(16,82,9)]
    elif nm=='床':B(10,24,18,84);B(10,56,90,72);B(82,56,90,84);E(20,40,42,56);G([(44,56),(48,42),(86,46),(88,56)])
    elif nm=='小房子':G([(50,14),(90,50),(10,50)]);B(22,48,78,86);B(42,60,58,86,bg)
    elif nm=='八个圆点':[E(x-9,y-9,x+9,y+9) for x in(20,40,60,80) for y in(36,64)]
    elif nm=='哨子':E(12,36,58,82);B(34,36,90,56);E(26,50,44,68,bg);[L(q,4) for q in(((30,28),(26,14)),((44,28),(46,14)))]
    else:E(24,24,76,76)
    return im
def tex(nm,fg,bg,w,h,rep):   # 一块牌面：w×h 米
    p='/tmp/w/tx/s_%s.png'%hashlib.md5(f'{nm}{fg}{bg}{w}{h}{rep}'.encode()).hexdigest()[:12]
    if os.path.exists(p):return p
    k=170;W,H=int(w*k),int(h*k);im=Image.new('RGB',(W,H),bg);e=int(min(W,H)*.84)
    if h>w:
        n=max(1,int(h/w*.8)) if rep else 1;ic=draw(nm,e,fg,bg)
        for i in range(n):im.paste(ic,((W-e)//2,int(H*(i+.5)/n-e/2)))
    else:im.paste(draw(nm,e,fg,bg),((W-e)//2 if rep!=2 else int(H*.3),(H-e)//2))
    im.save(p);return p
def wall(kind,c):
    import numpy as np
    p='/tmp/w/tx/w_%s.png'%hashlib.md5(f'{kind}{c}'.encode()).hexdigest()[:12]
    if os.path.exists(p):return p
    S=512;r=np.random.default_rng(3);C=np.array([int(c[i:i+2],16) for i in(1,3,5)],float);a=np.ones((S,S))*1.0;M=S/4  # 4 米一张
    def grid(bw,bh,gap,var,off,gc):
        nonlocal a
        ny=round(4/bh);nx=round(4/bw)
        for j in range(ny):
            for i in range(nx+1):
                x0=int((i+(off if j%2 else 0)-off)*S/nx);x1=int((i+1+(off if j%2 else 0)-off)*S/nx);y0=int(j*S/ny);y1=int((j+1)*S/ny);v=1+r.uniform(-var,var);a[y0:y1,max(0,x0):max(0,x1)]=v;a[y0:y0+gap,max(0,x0):max(0,x1)]=gc;a[y0:y1,max(0,x0):max(0,x0+gap)]=gc
    if '小方瓷砖' in kind:grid(.125,.125,1,.05,0,.86)
    elif '长条瓷砖' in kind or '竖条瓷砖' in kind:grid(.25,.125,1,.05,.5,.86) if '长' in kind else grid(.125,.25,1,.05,0,.86)
    elif '砖' in kind:grid(.25,.08,1,.13,.5,1.25)
    elif '波纹' in kind:a*=1+.13*np.sin(np.arange(S)*2*np.pi*40/S)[None]
    elif '木板' in kind:grid(.16,4,2,.08,0,.62)
    elif '石材' in kind:grid(1.0,.5,1,.035,.5,.8)
    n=r.random((16,16));n=np.array(Image.fromarray((n*255).astype('uint8')).resize((S,S),3),float)/255;a*=.985+.03*n;a*=1+r.normal(0,.012,(S,S))
    Image.fromarray(np.clip(a[...,None]*C,0,255).astype('uint8')).save(p);return p
def wall2(kind,c):
    import numpy as np
    p='/tmp/w/tx/y_%s.png'%hashlib.md5(f'{kind}{c}'.encode()).hexdigest()[:12]
    if os.path.exists(p):return p
    S=512;r=np.random.default_rng(3);C=np.array([int(c[i:i+2],16) for i in(1,3,5)],float);a=np.ones((S,S))*1.0;M=S/4  # 4 米一张
    def grid(bw,bh,gap,var,off,gc):
        nonlocal a
        ny=round(4/bh);nx=round(4/bw)
        for j in range(ny):
            for i in range(nx+1):
                x0=int((i+(off if j%2 else 0)-off)*S/nx);x1=int((i+1+(off if j%2 else 0)-off)*S/nx);y0=int(j*S/ny);y1=int((j+1)*S/ny);v=1+r.uniform(-var,var);a[y0:y1,max(0,x0):max(0,x1)]=v;a[y0:y0+gap,max(0,x0):max(0,x1)]=gc;a[y0:y1,max(0,x0):max(0,x0+gap)]=gc
    if '小方瓷砖' in kind:grid(.125,.125,1,.018,0,.93)
    elif '长条瓷砖' in kind or '竖条瓷砖' in kind:grid(.25,.125,1,.018,.5,.93) if '长' in kind else grid(.125,.25,1,.018,0,.93)
    elif '砖' in kind:grid(.25,.08,1,.05,.5,1.12)
    elif '波纹' in kind:a*=1+.13*np.sin(np.arange(S)*2*np.pi*40/S)[None]
    elif '木板' in kind:grid(.16,4,2,.04,0,.78)
    elif '石材' in kind:grid(1.0,.5,1,.015,.5,.88)
    n=r.random((16,16));n=np.array(Image.fromarray((n*255).astype('uint8')).resize((S,S),3),float)/255;a*=.985+.03*n
    Image.fromarray(np.clip(a[...,None]*C,0,255).astype('uint8')).save(p);return p

if __name__=='__main__':
    import sys;sys.path[:0]=['/tmp/h/xc'];from sp import PIC
    im=Image.new('RGB',(1000,400),'#fff')
    for i,n in enumerate(dict.fromkeys(PIC.values())):im.paste(draw(n,96,'#3a2e24','#f3ead8'),(i%10*100,i//10*100))
    im.save('/tmp/w/tx/ico.png')

def roof(kind,c):   # 2 米一张
    import numpy as np,os
    f='/tmp/w/rf_'+kind+c[1:]+'.png'
    if os.path.exists(f):return f
    S=512;y,x=np.mgrid[0:S,0:S]/S;a=np.ones((S,S));R=np.random.RandomState(5)
    if '平板' in kind:r=(y*8).astype(int);cx=((x*6+(r%2)*.5)).astype(int)%6;a*=.9+.2*R.rand(8,6)[r%8,cx];a[(y*8%1)<.09]*=.6;a[((x*6+(r%2)*.5)%1)<.05]*=.75
    elif '小波' in kind:a*=.82+.26*np.abs(np.sin(x*np.pi*10));a[(y*8%1)<.1]*=.65
    else:a[(x*4.5%1)<.07]*=1.35;a[((x*4.5-.07)%1)<.05]*=.6
    C=np.array([int(c[i:i+2],16) for i in(1,3,5)]);Image.fromarray(np.clip(a[...,None]*C,0,255).astype('uint8')).save(f);return f
