# 七款现代小灯，直接做成家具里的一块。底座半径不超过 0.055，灯罩从 0.13 往上才宽，旁边的杯子书本碰不到
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import sys as _s
_a=_s.argv;_s.argv=['x','/tmp','/tmp']
from 换色件进家具 import G,pal,hx,s2l,np,io,Image
_s.argv=_a
def part(P,N,I,c,ro=.55,lit=None,U=None):
    m={'名':'漆','色':s2l(hx(c)).tolist() if c else [1,1,1],'糙':ro,'透':False}
    if lit is not None: m={'名':'灯罩_发光','图':lit,'糙':.9,'亮图':1}
    return (np.array(P,float),np.array(N,float),np.zeros((len(P),2)) if U is None else np.array(U,float),np.array(I,int).reshape(-1,3),m)
def lathe(pr,c,seg=20,at=(0,0,0),wave=0,nw=0,lit=None,v=None,ro=.55,tilt=None,sharp=40):
    "pr: [(r,y)] 从下往上；每段折角大就分开法线"
    pr=np.array(pr,float);P=[];N=[];I=[];U=[];a=np.arange(seg+1)/seg*2*np.pi;d=np.diff(pr,axis=0);nn=np.stack([d[:,1],-d[:,0]],1);nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9);y0,y1=pr[:,1].min(),pr[:,1].max()
    def vn(i,s):
        o=i-1 if s==0 else i+1
        if 0<=o<len(nn) and nn[i]@nn[o]>np.cos(np.radians(sharp)): q=nn[i]+nn[o];return q/np.linalg.norm(q)
        return nn[i]
    for i in range(len(d)):
        b=len(P)
        for s in(0,1):
            r,y=pr[i+s];n=vn(i,s)
            for t in a:
                k=1+wave*np.cos(nw*t) if wave else 1;P.append((r*k*np.sin(t),y,r*k*np.cos(t)));N.append((n[0]*np.sin(t),n[1],n[0]*np.cos(t)));U.append((.5,1-((y-y0)/(y1-y0+1e-9)) if v is None else v[i+s]))
        for j in range(seg):
            p,q,r_,s_=b+j,b+j+1,b+seg+1+j,b+seg+2+j
            if pr[i][0]>1e-6: I.append((p,q,s_))
            if pr[i+1][0]>1e-6: I.append((p,s_,r_))
    P=np.array(P);N=np.array(N)
    if tilt is not None: P=P@tilt.T;N=N@tilt.T
    return part(P+np.array(at),N,I,c,ro,lit,U)
def tube(pts,r,c,seg=8,ro=.55):
    pts=np.array(pts,float);P=[];N=[];I=[]
    for i,p in enumerate(pts):
        t=pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)];t/=np.linalg.norm(t);u=np.cross(t,(1,0,0) if abs(t[0])<.9 else (0,0,1));u/=np.linalg.norm(u);w=np.cross(t,u)
        for j in range(seg): a=j/seg*2*np.pi;n=u*np.cos(a)+w*np.sin(a);P.append(p+n*r);N.append(n)
    for i in range(len(pts)-1):
        for j in range(seg): a,b=i*seg+j,i*seg+(j+1)%seg;I+=[(a,b,b+seg),(a,b+seg,a+seg)]
    for e,s in((0,-1),(len(pts)-1,1)):
        b=len(P);P.append(pts[e]);N.append((pts[e]-pts[e-s if e else 1]));
        for j in range(seg): I.append((b,e*seg+j,e*seg+(j+1)%seg)[::1 if s>0 else -1])
    N=np.array(N,float);N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);return part(P,N,I,c,ro)
def glow(c,top=.80,mid=1.,bot=.90,warm='#ffe2b0',pos=.45,stripe=0):
    "灯罩的图：上下暗一点、中间透亮，没有一个亮点，不像眼睛"
    n=64;y=np.linspace(0,1,n);k=np.where(y<pos,top+(mid-top)*np.sin(y/pos*np.pi/2),bot+(mid-bot)*np.cos((y-pos)/(1-pos)*np.pi/2));c0=hx(c);w=hx(warm);f=np.clip((k-.72)/.28,0,1)[:,None]*.55;A=(c0[None]*(1-f)+w[None]*f)*k[:,None]
    if stripe: A*=np.where((np.arange(n)//stripe)%2,.90,1.)[:,None]
    b=io.BytesIO();Image.fromarray((np.clip(np.repeat(A[:,None],4,1),0,1)*255).round().astype('u1')).save(b,'PNG');return b.getvalue()
def R(ax,d):
    a=np.radians(d);c,s=np.cos(a),np.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]]) if ax=='x' else np.array([[c,0,s],[0,1,0],[-s,0,c]])
def arc(c0,r,a0,a1,n,y): return [(r*np.cos(t),y+r*np.sin(t)) for t in np.radians(np.linspace(a0,a1,n))]
def cap(r,y,h,e=.006): return [(0,y),(r-e,y),(r,y+e),(r,y+h-e),(r-e,y+h),(0,y+h)]
def 布罩(a,s,b='#8c6444'):      # 圆木座、细杆、布罩
    return [lathe(cap(.052,0,.018),b),lathe([(.007,.018),(.007,.16)],b,8),lathe([(.052,.145),(.086,.140),(.066,.262),(.012,.268)],None,28,lit=glow(s),sharp=50,v=[1,.97,.06,0]),lathe([(.0855,.1395),(.0872,.1395),(.0866,.147),(.0845,.147)],a,28),lathe([(.0665,.256),(.0682,.256),(.0672,.263),(.065,.263)],a,28)]
def 玻璃球(a,s,b='#a97c50'):      # 矮圆座托一颗磨砂玻璃
    Rr=.072;return [lathe([(0,0),(.050,0),(.054,.006),(.050,.040),(.040,.050),(0,.050)],a,24),lathe([(.0405,.046),(.046,.046),(.046,.056),(.0405,.056)],b,24),lathe([(x,y) for x,y in arc(0,Rr,-52,90,13,.110)],None,24,lit=glow(s,.92,1,.86,pos=.6),sharp=80)]
def 可调台灯(a,s,b='#3a3c40'):      # 圆座、两节杆、圆顶灯头，朝前照
    hd=R('x',-24);h=np.array([0,.262,.120]);return [lathe(cap(.054,0,.016),a,24),tube([(0,.014,-.012),(0,.185,-.040)],.0062,a),tube([(0,.185,-.040),(0,.268,.098)],.0055,a),lathe([(0,-.010),(.010,-.010),(.010,.010),(0,.010)],b,12,at=(0,.185,-.040)),lathe([(.055,-.030),(.050,-.004),(.036,.020),(.016,.032),(.012,.040),(0,.040)],a,24,at=h,tilt=hd,sharp=60),lathe([(0,-.0245),(.040,-.0255),(.0525,-.0245),(.054,-.030),(.0558,-.030)][::-1],None,24,at=h,tilt=hd,lit=glow(s,1,1,.95),v=[.5]*5)]
def 蘑菇(a,s,b='#efe6d4'):      # 圆头灯罩，粗短的座
    return [lathe([(0,0),(.050,0),(.052,.006),(.030,.060),(.024,.130),(0,.130)],a,24,sharp=60),lathe([(.024,.136),(.070,.130),(.083,.142),(.080,.165),(.064,.192),(.038,.210),(0,.217)],None,28,lit=glow(s,.88,1,.9,pos=.55),sharp=75)]
def 褶纸(a,s,b='#8c6444'):      # 打褶的纸罩，木座
    return [lathe(cap(.050,0,.022),b),lathe([(.010,.022),(.010,.060)],b,10),lathe([(.046,.052),(.064,.058),(.070,.120),(.064,.196),(.040,.204),(.012,.205)],None,48,wave=.035,nw=16,lit=glow(s,.86,1,.88),sharp=60),lathe([(.0125,.204),(.016,.204),(.016,.212),(0,.212)],a,12)]
def 彩玻璃(a,s,b='#b88a55'):      # 竖纹彩玻璃圆筒，金色细边
    return [lathe(cap(.053,0,.020),b,24),lathe([(.048,.020),(.056,.034),(.060,.100),(.055,.165),(.036,.190),(0,.198)],None,40,wave=.03,nw=10,lit=glow(s,.78,1,.84,warm='#fff0c8'),sharp=75),lathe([(.0485,.018),(.054,.018),(.054,.026),(.0485,.026)],a,24),lathe([(0,.197),(.008,.197),(.009,.206),(0,.212)],b,10)]
def 藤罩(a,s,b='#b98d5a'):      # 陶座、藤编一样的横纹罩
    return [lathe([(0,0),(.040,0),(.053,.022),(.050,.060),(.024,.092),(.012,.100),(0,.100)],a,24,sharp=70),lathe([(.006,.100),(.006,.150)],b,8),lathe([(.060,.132),(.084,.136),(.078,.180),(.058,.226),(.030,.244),(.010,.246)],None,28,lit=glow(s,.80,1,.86,stripe=4),sharp=70),lathe([(.0835,.1335),(.0865,.1335),(.0865,.141),(.0825,.141)],b,28),lathe([(.0100,.2445),(.030,.243),(.031,.249),(0,.252)],b,16)]
def 随身灯(a,s,b='#efe6d4'):      # 充电的饭桌小灯：细杆，扁圆灯罩，罩底下一圈柔光
    return [lathe([(0,0),(.042,0),(.045,.004),(.045,.014),(.040,.019),(.010,.022),(0,.022)],a,24),lathe([(.0065,.020),(.0065,.196)],a,10),lathe([(.0,.158),(.030,.158),(.036,.164),(.036,.196)],None,24,lit=glow(s,.95,1,.95),sharp=70),lathe([(.0,.195),(.064,.190),(.067,.195),(.060,.208),(.034,.220),(0,.224)],a,28,sharp=50)]
