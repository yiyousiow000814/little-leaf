# 最后 14 个小村的房子：每村一种盖法。house(E,q) 按 c_<村>.py 的 DRAW 选
import math,random,numpy as np
import wk as anime
COL={}
def clamp(x,a,b):return max(a,min(b,x)) if a<=b else (a+b)/2
def R2(x):return round(float(x)+0.,2)
def FC(side,hw,hd):return {'f':lambda t,o:(t,hd+o),'b':lambda t,o:(-t,-hd-o),'r':lambda t,o:(hw+o,-t),'l':lambda t,o:(-hw-o,t)}[side]
def B(f,P,m,t0,o0,z0,t1,o1,z1):
    a=P(t0,o0);b=P(t1,o1);f.box(m,min(a[0],b[0]),min(a[1],b[1]),min(z0,z1),max(a[0],b[0]),max(a[1],b[1]),max(z0,z1))
class Ct:pass
def poly(f,P,m,L,o):f.quad(m,[(*P(t,o),z) for t,z in L])
def shp(t,z,w,h,k,g=0):
    w2=w/2+g
    if k=='round':r=w2;return [(t+r*math.cos(a),z+h/2+r*math.sin(a)) for a in np.linspace(0,math.tau,17)[:-1]]
    if k=='arch':r=w2;zc=z+h-w/2;return [(t-w2,z-g),(t+w2,z-g)]+[(t+r*math.cos(a),zc+r*math.sin(a)) for a in np.linspace(0,math.pi,9)]
    if k=='ogive':zc=z+h*.5;return [(t-w2,z-g),(t+w2,z-g)]+[(t+w2*x,zc+(h*.5+g)*math.sqrt(max(0,1-x**2))*(1-.0*x)) for x in np.linspace(1,-1,11)]
    return [(t-w2,z-g),(t+w2,z-g),(t+w2,z+h+g),(t-w2,z+h+g)]
def note(f,P,t,z,w,h,c,k,kind,m=None):
    if not c.ask(f,P,t,z,w,h,kind):return False
    c.put(f,P,t,z,w,h,kind,k,m);return True
def win(f,P,t,z,w,h,c,k='rect',fr='wh',mul=True,sill=None,sh=None,p=.7):
    if not note(f,P,t,z,w,h,c,k,'窗',sh):return False
    G='gls0'
    if c.lit(p) and c.NI:G='gloP'
    if c.ruin:G='dark'
    poly(f,P,fr,shp(t,z,w,h,k,.09),.05);poly(f,P,G,shp(t,z,w,h,k),.07)
    if c.mid:
        q=shp(t,z,w,h,k,.09)
        for a,b in zip(q,q[1:]+q[:1]):f.quad(fr,[(*P(a[0],0),a[1]),(*P(b[0],0),b[1]),(*P(b[0],.05),b[1]),(*P(a[0],.05),a[1])])
    if c.ruin:
        for i in(.25,.6):B(f,P,'wood',t-w*.62,.07,z+h*i,t+w*.62,.12,z+h*i+.2)
        return
    if mul and c.near:B(f,P,fr,t-.03,.07,z,t+.03,.1,z+h-.02);B(f,P,fr,t-w/2,.07,z+h*.55,t+w/2,.1,z+h*.55+.05)
    if sill and c.mid:B(f,P,sill,t-w/2-.15,0,z-.18,t+w/2+.15,.16,z-.08)
    if sh and c.mid:
        for e in(-1,1):B(f,P,sh,t+e*(w/2+.12),.02,z-.03,t+e*(w/2+.12+w*.46),.08,z+h+.03)
def door(f,P,t,c,m,w=1.0,h=2.15,fr='wh',k='rect'):
    if c.part:return       # 旁边的块不另外开门
    y=0
    if c.sunk and not c.doorc:y=-c.sunk;c.add('门里台阶',级数=round(c.sunk/.17),每级高=.17,踏面=.28,说明='门开在路面高度，进门以后往上走到一楼')
    note(f,P,t,y,w,h,c,k,'门',m);c.doorc.append(P(t,0)[0] if f.a==c.fa else (f.x-c.fx)*math.cos(c.fa)+(f.y-c.fy)*math.sin(c.fa)+t)
    poly(f,P,fr,shp(t,y,w,h,k,.12),.05);poly(f,P,m if not c.ruin else 'wood',shp(t,y,w,h,k),.08)
    if c.near:
        for i in(1,2):B(f,P,fr,t-w/2+w*i/3-.012,.08,y+.05,t-w/2+w*i/3+.012,.095,y+(h-.15 if k=='rect' else h*.7))
        B(f,P,'brs',t+w*.32,.08,y+1,t+w*.32+.07,.15,y+1.07)
    if not y:B(f,P,'bal',t-w/2-.3,0,-1.3,t+w/2+.3,.6 if c.free>.7 or f.a!=c.fa else .12,.0)
def front(E,f,w,d,h,q,c,m,ws=(1,1.25),k='rect',fr='wh',dk='rect',sill=None,sh=None,fl=1,h2=2.6,sides=True,o=0,back=True,dt=None):    # 门窗
    hw,hd=w/2,d/2;P=FC('f',hw,hd)
    if not c.mid2:return 0
    dt=clamp(q['dt'],-hw+.72,hw-.72) if q.get('dt') is not None else ((-1 if q['r']<.5 else 1)*w*.16 if dt is None else dt)
    c.lev=[0]+[h-(fl-j)*h2 for j in range(1,fl)]+[h]
    if c.role=='ware':
        W=min(3.4,w*.4);dt=clamp(dt,-hw+W/2+.25,hw-W/2-.25);dt=0 if abs(dt)<.4 else dt;door(f,P,dt,c,m,W,min(2.8,h-.2),fr);n=int((w/2-W/2-.6)/2.4)
        for e in(-1,1):[win(f,P,dt+e*(W/2+1.3+i*2.4),1.1,*ws,c,k,fr,sill=sill) for i in range(n+2) if abs(dt+e*(W/2+1.3+i*2.4))<hw-ws[0]/2-.25]
    elif q['main']:
        door(f,P,dt,c,m,1.0,2.15,fr,dk);n=max(2,round(w/2.5))
        for i in range(n):
            t=(i-(n-1)/2)*w/n
            if abs(t-dt)<ws[0]/2+.75 or abs(t)>hw-ws[0]/2-.25:continue
            if c.role=='shop' and c.mid and t>dt:shop(E,f,P,t,min(w/n*.9,2.0,(abs(t-dt)-.75)*2,(hw-abs(t)-.15)*2),c,fr);continue
            win(f,P,t,.95,*ws,c,k,fr,sill=sill,sh=sh)
    elif w>2.4:win(f,P,0,.95,*ws,c,k,fr,sill=sill)
    for j in range(1,fl):
        n=max(1,round(w/2.7))
        for i in range(n):win(f,P,(i-(n-1)/2)*w/n,h-(fl-j)*h2+.75,ws[0],ws[1]*.95,c,k,fr,sill=sill,sh=sh)
    if sides:
        for s,l in(('l',d),('r',d))+((('b',w),) if back else ()):
            P=FC(s,hw,hd);n=max(1,round(l/3.2))
            for j in range(fl):
                for i in range(n):win(f,P,(i-(n-1)/2)*l/n,.95 if j==0 else h-(fl-j)*h2+.75,*ws,c,k,fr,sill=sill)
    return dt
GD=['red','org_','th3','gn','bl','pot','noW']
def shop(E,f,P,t,w,c,fr):       # 打开的窗口，里面摆着东西
    if not note(f,P,t,.95,w,1.3,c,'rect','铺面'):return
    B(f,P,fr,t-w/2-.1,0,.8,t+w/2+.1,.05,2.35);B(f,P,'gloP' if c.NI else 'inn_',t-w/2,.02,.95,t+w/2,.07,2.25);B(f,P,'wood',t-w/2-.15,0,.8,t+w/2+.15,.5,.92)
    if c.near:
        for i in range(int(w/.3)):
            if c.R.random()<.85:p=P(t-w/2+.15+i*.3,.28);f.cyl(c.R.choice(GD),(*p,.92),(*p,.92+c.R.uniform(.15,.34)),.1,8)
def sec(ru):return (lambda s,l,z:(l,s,z)) if ru else (lambda s,l,z:(s,l,z))
def prism(f,rm,wm,pr,Bb,ru,c,oe=.35,th=.14,rim='rim',sm=False,fill=None,cells=None,A=None,zb=None,ends=True,two_=True):
    # pr: 截面 (s,z) 从一边檐到另一边；Bb 半长；墙只补到 |s|<=A
    R=sec(ru);y=Bb+oe;hole=set();c.roof.append(dict(截面=[[R2(a),R2(b)] for a,b in pr],屋脊='左右' if ru else '前后',半长=R2(Bb),两头伸出=oe,厚=th,料=rm,中=[R2(x) for x in f(0,0,0)]))
    n=1 if not c.ruin else max(5,int(Bb*2))
    acc=0
    for i,((s0,z0),(s1,z1)) in enumerate(zip(pr,pr[1:])):
        L=math.hypot(s1-s0,z1-z0)
        for j in range(n):
            a,b=-y+2*y*j/n,-y+2*y*(j+1)/n
            if c.ruin and .25<j/n<.8 and c.R.random()<.5 and len(pr)<6 or (c.ruin and len(pr)>=6 and .3<j/n<.6 and i>len(pr)*.55):
                f.cyl('woodd',R(s0,a,z0-.05),R(s1,a,z1-.05),.06,5);continue
            Q=[R(s0,a,z0+th),R(s0,b,z0+th),R(s1,b,z1+th),R(s1,a,z1+th)];uv=[(a,acc),(b,acc),(b,acc+L),(a,acc+L)];face(f,rm,Q,uv,sm)
        f.quad('sof',[R(s0,-y,z0),R(s1,-y,z1),R(s1,y,z1),R(s0,y,z0)]);acc+=L
        for e in(-1,1):f.quad(rim,[R(s0,e*y,z0-.04),R(s1,e*y,z1-.04),R(s1,e*y,z1+th+.02),R(s0,e*y,z0+th+.02)])
    for s,z in(pr[0],pr[-1]):f.quad(rim,[R(s,-y,z-.04),R(s,y,z-.04),R(s,y,z+th+.02),R(s,-y,z+th+.02)])
    if ends:
        ss=[p[0] for p in pr];zz=[p[1] for p in pr];S=sorted(set([-A,A]+[s for s in ss if -A<s<A]));zi=lambda s:float(np.interp(s,ss,zz))
        for e in(-1,1):
            for a,b in zip(S,S[1:]):f.quad(wm,[R(a,e*Bb,zb),R(b,e*Bb,zb),R(b,e*Bb,zi(b)),R(a,e*Bb,zi(a))])
from wk import face as _face
def face(f,m,Q,uv=None,sm=False):_face(m,[f(*p) for p in Q],uv,sm)
def chim(f,m,u,v,z0,z1,r=.36,c=None):
    CH.append((f(u,v,0),R2(z1),R2(2*r),m))
    f.box(m,u-r,v-r,z0,u+r,v+r,z1);f.box('rim',u-r-.06,v-r-.06,z1-.02,u+r+.06,v+r+.06,z1+.1)
CH=[]
def smoke(E,f,p,c,k=.8):
    if c.lit(.45) and c.D<220 and not c.ruin:
        q=f(*p);R=random.Random(c.sd)
        for i in range(16):t=i/16;anime.puff(q[0]+(.1+.9*t)*t*2.2+.15*math.sin(i*.7+c.sd),q[1]-t*.5,q[2]+.2+i*.32,(.2+.8*t)*k,.42*(1-t),E['C'].__dict__.get('SMK','#f4f6fa'))
def pick(L,r):return L[int(r*997)%len(L)]
def wall(f,m,w,d,h,base='bal',zb=.3):f.box(m,-w/2,-d/2,zb,w/2,d/2,h);f.box(base,-w/2-.06,-d/2-.06,-4,w/2+.06,d/2+.06,zb)
def ship(f,m,A,h,p,ru):pass
# ——— 1 潮见村：长长的前坡就是晒海苔的架子
def tide(E,f,w,d,q,c):
    h=2.45;hb=h+min(3.2,d*.30);zr=h+min(4.0,d*.40);s_r=-d*.18;P_=[(-d/2-.4,hb-.35),(s_r,zr),(d/2+.7,h-.28)];wm=pick(['wa0','wa0','wa1','wa2'],q['r']);rm=pick(['ro0','ro0','ro1'],q['r2'])
    wall(f,wm,w,d,h,'bal',.35);f.box(wm,-w/2,-d/2,h,w/2,-d/2+.3,hb);prism(f,rm,wm,P_,w/2,True,c,.25,.12,A=d/2,zb=h-.05);front(E,f,w,d,h,q,c,pick(['dr0','dr1','dr2'],q['r2']),(1.0,1.1),fr='wh',sill='wh')
    if c.role in('shed','wing') or c.ruin or not c.mid2:return
    k=(h-.28-zr)/(d/2+.7-s_r);z=lambda s:zr+(s-s_r)*k+.5;s0,s1=s_r+.7,d/2+.2;n=max(1,int((w-.6)/2.0));m=int((s1-s0)/.62)
    for i in range(n+1):
        u=-w/2+.4+(w-.8)*i/n;f.cyl('wood',(u,s0-.2,z(s0-.2)),(u,s1+.2,z(s1+.2)),.05,5)
        if c.near:[f.cyl('wood',(u,s,z(s)-.45),(u,s,z(s)),.04,4) for s in(s0,(s0+s1)/2,s1)]
    full=c.lit(.78);W=(w-.8)/n;c.add('晒海苔的木架',架子根数=n+1,横条=m,左右=[-w/2+.4,w/2-.4],前后=[s0,s1],离瓦=.5,排满=int(full))
    for j in range(m):
        s=s0+(j+.5)*(s1-s0)/m;f.cyl('wood',(-w/2+.3,s-.28,z(s-.28)+.05),(w/2-.3,s-.28,z(s-.28)+.05),.025,4)
        for i in range(n):
            if not full and c.R.random()<.75:continue
            for g in range(3):
                if c.R.random()<.06:continue
                a=-w/2+.4+W*i+.12+(W-.2)*g/3;b=a+(W-.2)/3-.08;s2=s+.24;f.quad('no%d'%c.R.choice([0,0,1,2]),[(a,s-.24,z(s-.24)+.09),(b,s-.24,z(s-.24)+.09),(b,s2,z(s2)+.09),(a,s2,z(s2)+.09)])
# ——— 2 染井村：屋顶往中间折，雨水从正中落进门前的水缸；墙上一层一层刷蓝
def dye(E,f,w,d,q,c):
    hl=2.75 if c.role!='shed' else 2.0;rise=min(2.3,w*.21);A=w/2;P_=[(-A-.55,hl+rise+.1),(0,hl),(A+.55,hl+rise+.1)];k=int(q['r']*997)%4;top=hl+rise
    f.box('bal',-A-.06,-d/2-.06,-4,A+.06,d/2+.06,.3);zs=[.3,.95,1.7,2.4,hl]
    for i in range(4 if c.role!='shed' else 3):f.box('bu%d'%min(6,k+i),-A,-d/2,zs[i],A,d/2,min(hl,zs[i+1]))
    wm='bu%d'%min(6,k+3);prism(f,pick(['ro0','ro0','ro1'],q['r2']),wm,P_,d/2,False,c,.5,.13,A=A,zb=hl-.02)
    for e in(-1,1):f.box(wm,min(e*A,e*(A-.25)),-d/2,hl-.02,max(e*A,e*(A-.25)),d/2,top-.0)
    if c.role=='shed':return
    dt=(-1 if q['r']<.5 else 1)*max(1.3,w*.2) if q.get('dt') is None else clamp(q['dt'],-A+.72,A-.72);front(E,f,w,d,hl,q,c,pick(['dr0','dr1','dr2'],q['r2']),(1.0,1.2),dk='arch',sill='wh',dt=dt)
    if not c.mid2:return
    P=FC('f',A,d/2)
    if w>6:[win(f,P,e*A*.66,hl+.0+rise*.1,.8,.8,c,'round',mul=False) for e in(-1,1)]
    if q['main'] and c.role!='ware':       # 水落下来的铜链和水缸
        X=0 if abs(dt)>=1.25 else (dt-1.3 if dt>0 or (dt==0 and q['r']<.5) else dt+1.3);X=clamp(X,-A+.35,A-.35);yy=.75 if c.free>1.6 else .55
        f.box('cop',-.16,d/2+.3,hl-.12,.16,d/2+yy+.1,hl+.05)
        if X:f.box('cop',min(0,X)-.12,d/2+yy-.11,hl-.16,max(0,X)+.12,d/2+yy+.11,hl-.02)
        f.cyl('cop',(X,d/2+yy,.95),(X,d/2+yy,hl-.1),.045,6);f.cyl('bal',(X,d/2+yy,-.3),(X,d/2+yy,.8),.42,14,.52);f.cyl('wtr',(X,d/2+yy,.72),(X,d/2+yy,.76),.46,14);c.add('铜槽、铜链和石缸',中=X,离墙=yy,缸高=.8,缸口宽=1.04,铜槽长=abs(X))
        if c.near:
            for i in range(5):f.ball('cop',(X,d/2+yy,1.1+i*.33),.09,.8,8)
        if q['r2']<.42 and c.mid and c.free>2.2 and w>6.4:       # 门边晾一条布
            u=clamp((dt+(2.0 if X<dt else -2.0)) if abs(dt)<1.25 else -dt,-A+1.2,A-1.2);c.add('晾布架',中=u,离墙=1.6,宽=2.2,高=2.45);a,b=u-1.1,u+1.1;y=d/2+1.6
            for t in(a,b):f.cyl('wood',(t,y,-.3),(t,y,2.5),.05,6)
            f.cyl('wood',(a-.2,y,2.45),(b+.2,y,2.45),.04,5)
            for i in range(3):t=a+.12+i*.7;m='bu%d'%c.R.choice([0,1,3,5]);z=c.R.uniform(.4,.9);[f.quad(m,[(t+.62*g/4,y+.05*math.sin(g*2.2),z),(t+.62*(g+1)/4,y+.05*math.sin(g*2.2+2.2),z),(t+.62*(g+1)/4,y,2.42),(t+.62*g/4,y,2.42)]) for g in range(4)]
# ——— 3 杉下村：箍桶匠的房子，竖木板围成圆角，铜箍一道一道收紧
def outline(w,d,r,st=.34):
    P=[];r=min(r,w/2-.01,d/2-.01)
    for cx,cy,a0 in((w/2-r,d/2-r,0),(-w/2+r,d/2-r,90),(-w/2+r,-d/2+r,180),(w/2-r,-d/2+r,270)):
        n=max(4,int(r*1.57/st));P+=[(cx+r*math.cos(math.radians(a0+90*i/n)),cy+r*math.sin(math.radians(a0+90*i/n))) for i in range(n+1)]
    O=[]
    for a,b in zip(P,P[1:]+P[:1]):
        L=math.hypot(b[0]-a[0],b[1]-a[1])
        if L<1e-3:continue
        n=max(1,round(L/st));O+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n)]
    return O
def stave(E,f,w,d,q,c):
    h=3.05 if c.role!='shed' else 2.0;fl=1 if c.role in('shed','wing') else q['fl'];h+=(fl-1)*2.5;r=min(w,d)*.42;D0=q.get('dt') or 0;r=min(r,max(1.1,w/2-abs(D0)-.55)) if q['main'] else r;D0=clamp(D0,-w/2+r+.1,w/2-r-.1);c.lev=[0]+[h-(fl-j)*2.5 for j in range(1,fl)]+[h];st=.34 if c.near else .7 if c.mid else 1.5;O=outline(w,d,r,st);k=pick([0,0,1,2],q['r'])
    for i,(a,b) in enumerate(zip(O,O[1:]+O[:1])):f.quad('sv%d'%(k*2+(c.R.random()<.38)),[(*a,.2),(*b,.2),(*b,h),(*a,h)])
    f_=lambda s,z0,z1,m:[face(f,m,[(a[0]*s,a[1]*s,z0),(b[0]*s,b[1]*s,z0),(b[0]*s,b[1]*s,z1),(a[0]*s,a[1]*s,z1)]) for a,b in zip(O,O[1:]+O[:1])]
    f_(1.02,-3,.22,'bal');[face(f,'bal',[(a[0]*1.02,a[1]*1.02,.22),(b[0]*1.02,b[1]*1.02,.22),(b[0],b[1],.22),(a[0],a[1],.22)]) for a,b in zip(O,O[1:]+O[:1])]
    if c.mid2:
        for z in(.55,h-.45)+((h*.5,) if fl>1 else ()):f_(1+.14/min(w,d)*2,z,z+.2,'cop')
    A=min(w,d)/2;rl=max(w,d)/2-A;ph=A*(.74 if c.role!='shed' else .7);C_=[(1.0+.42/A,-.10),(.78,.30),(.52,.60),(.26,.83),(.0,1.0)];lng=w>=d
    def pt(p,s,z):
        cx=(max(-rl,min(rl,p[0])),0) if lng else (0,max(-rl,min(rl,p[1])));return(cx[0]+(p[0]-cx[0])*s,cx[1]+(p[1]-cx[1])*s,h+ph*z)
    rm=pick(['ro0','ro0','ro1'],q['r2']);o_=0;c.roof.append(dict(形='圆角四面斜',檐口=R2(h),升高=R2(ph),截面=[[a,b] for a,b in C_],屋脊='左右' if lng else '前后',脊半长=R2(rl),墙圆角=R2(r),料=rm));c.add('铜箍',离地=[.55,h-.45]+([h*.5] if fl>1 else []),宽=.2,凸出=.07)
    for j,((s0,z0),(s1,z1)) in enumerate(zip(C_,C_[1:])):
        x=0
        for a,b in zip(O,O[1:]+O[:1]):L=math.hypot(b[0]-a[0],b[1]-a[1]);face(f,rm,[pt(a,s0,z0),pt(b,s0,z0),pt(b,s1,z1),pt(a,s1,z1)],[(x,o_),(x+L,o_),(x+L,o_+1.5),(x,o_+1.5)],True);x+=L
        o_+=1.5
    for a,b in zip(O,O[1:]+O[:1]):p,s=pt(a,C_[0][0],C_[0][1]),pt(b,C_[0][0],C_[0][1]);f.quad('rim',[(*p[:2],p[2]-.2),(*s[:2],s[2]-.2),s,p]);f.quad('sof',[(*p[:2],p[2]-.2),(*s[:2],s[2]-.2),(*b,h-.05),(*a,h-.05)])
    R=(lambda l,z:(l,0,z)) if lng else (lambda l,z:(0,l,z));f.cyl('cop',R(-rl-.25,h+ph+.02),R(rl+.25,h+ph+.02),.16,8)
    if c.role=='shed':
        P=FC('f',w/2,d/2);door(f,P,0,c,'dr0',.9,1.8);return
    if w<2*r+.8 and c.mid2:P=FC('f',w/2,d/2)
    fw=max(1.2,w-2*r*.55);P=FC('f',w/2,d/2);ws=(.95,1.15)
    if not c.mid2:return
    if c.role=='ware':door(f,P,clamp(q.get('dt') or 0,-w/2+1.7,w/2-1.7),c,'dr1',min(2.6,w-2*r+.6),2.4)
    elif q['main']:
        door(f,P,D0,c,pick(['dr0','dr1','dr2'],q['r2']),1.0,2.15)
        t=1.45
        while t<w-r*1.4:
            for e in(-1,1):abs(D0+e*t)<w/2-r-.1 and (win(f,P,D0+e*t,.95,*ws,c,sill='wh') if not(c.role=='shop' and e>0) else shop(E,f,P,D0+t+.1,1.4,c,'wh'))
            t+=2.1
    if q['main'] and c.mid:        # 门上一片铜皮小檐
        f.quad('cop',[(D0-.95,d/2,2.75),(D0+.95,d/2,2.75),(D0+.95,d/2+.9,2.5),(D0-.95,d/2+.9,2.5)]);f.quad('sof',[(D0-.95,d/2,2.7),(D0+.95,d/2,2.7),(D0+.95,d/2+.9,2.45),(D0-.95,d/2+.9,2.45)]);c.add('门上铜檐',中=D0,宽=1.9,伸出=.9,高=2.75)
    # 圆角上的窗：贴着圆角
    from wk import Fr
    for sx in(-1,1):
        for sy in(1,-1):
            a=math.radians(45);cx,cy=sx*(w/2-r+r*math.cos(a)),sy*(d/2-r+r*math.sin(a));g=Fr(*f(cx,cy,0)[:2],f.a+math.atan2(sy*math.sin(a),sx*math.cos(a))-math.pi/2,f.z);[win(g,lambda t,o:(t,o+.03),0,.95+j*2.5,.8,1.15,c,sill='wh') for j in range(fl)]
    for s,l,o in(('l',d,w/2),('r',d,w/2),('b',w,d/2)):
        P=FC(s,w/2,d/2)
        if l-2*r>1:win(f,P,0,.95,*ws,c,sill='wh')
    if q['main'] and c.lit(.5):u,v=(rl*.5,0) if lng else (0,-rl*.5);f.cyl('bal',(u,v,h+ph*.7),(u,v,h+ph+1.0),.34,10);f.cyl('cop',(u,v,h+ph+.72),(u,v,h+ph+.84),.37,10);smoke(E,f,(u,v,h+ph+1),c)
    if q['main'] and c.near:[(c.add('木桶',中=D0+e,离墙=.55,高=.5,宽=.5),f.cyl('sv0',(D0+e,d/2+.55,0),(D0+e,d/2+.55,.5),.22,12,.26),f.cyl('cop',(D0+e,d/2+.55,.32),(D0+e,d/2+.55,.37),.265,12)) for e in((-1.15,1.2) if c.lit(.5) else (1.2,))]
# ——— 4 麦笛村：金黄的厚泥墙，屋檐往外撇，屋脊上一排长短不同的陶管，有风就响
def flute(E,f,w,d,q,c):
    sh=c.role=='shed';h=2.6 if not sh else 1.9;fl=1 if c.role in('shed','wing') else q['fl'];h+=(fl-1)*2.5;ru=q['ru'];A,Bb=(d/2,w/2) if ru else (w/2,d/2);ph=min(4.6,A*1.12);o=1.0 if not sh else .4
    half=[(1+o/A,-.10),(1.0-.0,.02),(.72,.24),(.45,.55),(.2,.85),(0,1)];pr=[(-a*A,h+b*ph) for a,b in half]+[(a*A,h+b*ph) for a,b in half[::-1][1:]];wm=pick(['wa0','wa0','wa1','wa2'],q['r']);rm=pick(['ro0','ro0','ro1'],q['r2'])
    wall(f,wm,w,d,h,'bal',.25);prism(f,rm,wm,pr,Bb,ru,c,.55 if not sh else .2,.16,sm=True,A=A,zb=h-.02);R=sec(ru)
    if sh:door(f,FC('f',w/2,d/2),0,c,'dr0',.9,1.8);return
    dt=front(E,f,w,d,h,q,c,pick(['dr0','dr1','dr2'],q['r2']),(1.0,1.3),'arch','wh','arch',sill='bal',fl=fl)
    if c.mid2 and ph>2.6:[win(f,FC(s,w/2,d/2),0,h+.5,.9,1.1,c,'arch') for s in(('l','r') if ru else ('f','b'))]
    zt=h+ph+.16;f.cyl('pot',R(0,-Bb-.5,zt),R(0,Bb+.5,zt),.17,7)
    if q['main'] and c.mid2 and not c.ruin:          # 屋脊上的陶笛管
        n=pick([5,6,7,7],q['r2']);c.add('屋脊陶管',根数=n,长=[1.7-.2*i for i in range(n)],间隔=.52,粗=.26,离屋中=(-1 if q['r']<.5 else 1)*Bb*.45);l0=(-1 if q['r']<.5 else 1)*Bb*.45;s=1 if q['r']<.5 else -1
        for i in range(n):L=1.7-.2*i;l=l0+s*(i-(n-1)/2)*.52;f.cyl('pot' if i%3 else 'pot2',R(0,l,zt),R(0,l,zt+L),.13,8);f.cyl('dark',R(0,l,zt+L),R(0,l,zt+L+.01),.09,8);
        f.cyl('woodd',R(.14,l0-s*(n/2)*.52,zt+.45),R(.14,l0+s*(n/2)*.52,zt+.45),.05,5)
    if q['main'] and c.mid and c.role!='ware' and c.lit(.7):        # 檐下挂着的麦束
        P=FC('f',w/2,d/2);c.add('檐下麦束',间隔=1.05,高=[h-1.0,h-.18])
        for i in range(max(2,int(w/1.1))):
            t=-w/2+.5+i*1.05
            if abs(t-dt)<.8 or t>w/2-.3:continue
            p=P(t,.32);f.cyl('wh0',(*p,h-.18),(*p,h-.5),.05,6,.07);f.cyl('wh1',(*p,h-.5),(*p,h-1.0),.08,7,.2)
    if c.role=='home' and q['main'] and c.lit(.4):v=-A*.4;p=R(v,Bb*.5*(1 if q['r']>.5 else -1),0);chim(f,'wa1',p[0],p[1],h+ph*.3,h+ph+.5);smoke(E,f,(p[0],p[1],h+ph+.6),c)
# ——— 5 竹里村：矮石墙上，弯竹子搭成尖拱，剖开的竹筒当瓦
def bamboo(E,f,w,d,q,c):
    rc=q.get('rc',.45);sh=c.role=='shed';n=max(1,round(w/5.6)) if not sh else 1;ZI,D0=0,0
    if q['main'] and not sh and c.role!='ware':
        D1=q.get('dt') or 0;best=None
        for k in range(1,9):
            if not (3.1<=w/k<=8.6 or k==n):continue
            for i in range(k):o=D1-(i-(k-1)/2)*w/k;o2=clamp(o,-w/k/2+1.05,w/k/2-1.05);e=abs(o-o2)*2+abs(k-n)*.5;best=min(best or (99,),(e,k,i,o2))
        _,n,ZI,D0=best
    W=w/n;A=W/2;z0=1.1 if not sh else .8;H=min(5.4,A*1.45) if not sh else A*1.3;m=9 if c.mid else 5;fl=q['fl'] if q['main'] else 1
    if fl>1:z0+=1.6
    X=[math.cos(math.pi/2*(i/m)**.92) for i in range(m+1)];cr=lambda t:(A*(1-t**1.75),z0+H*(.80*math.sin(t*math.pi/2)+.20*t**3));half=[cr(i/m) for i in range(m+1)];pr=[(-a,b) for a,b in half]+half[::-1][1:];pr=[(-A-.12,z0-.2)]+pr+[(A+.12,z0-.2)]
    f.box('st0',-w/2-.08,-d/2-.08,-4,w/2+.08,d/2+.08,z0);c.lev=[0]+([2.6] if fl>1 else [])+[z0+H];not sh and c.add('竹拱',几拱=n,每拱宽=W,石墙高=z0,拱顶高=z0+H)
    from wk import Fr
    for i in range(n):
        g=Fr(*f((i-(n-1)/2)*W,0,0)[:2],f.a,f.z);rm=pick(['ro0','ro0','ro1','ro2'],q['r2']+i*.013);prism(g,rm,'wa0',pr,d/2-rc,False,c,.5+rc,.12,rim='bm1',sm=True,A=A*.985,zb=z0-.02)
        for e in((1,-1) if c.mid else (1,)):      # 两头的竹弓
            y=e*(d/2+.5)
            for a,b in zip(pr,pr[1:]):g.cyl('bm0',(a[0],y,a[1]+.05),(b[0],y,b[1]+.05),.11,6)
            for x,z,x2,z2 in((-.45,H*.0,.45,.0),):g.cyl('bm0',(-.35,y,z0+H*1.03),(.0,y,z0+H*.96),.07,5);g.cyl('bm0',(.35,y,z0+H*1.03),(.0,y,z0+H*.96),.07,5)
        if not c.mid2 or sh:continue
        for e in(1,-1):
            P=(lambda t,o:(t,d/2-rc+o)) if e>0 else (lambda t,o:(-t,-d/2+rc-o));zz=z0+.55;ww=A*1.05;hh=H*.56;isd=e>0 and i==ZI and q['main'] and c.role!='ware'
            if e<0 and not c.mid:continue
            wo=win(g,P,0,(2.35 if isd else z0+.35),ww*(.8 if isd else 1),(hh*.62 if isd else hh),c,'ogive','bm1',mul=False,p=.8) if not(e>0 and c.role=='ware') else 0
            if c.near and wo is not False and wo!=0:      # 斜编的竹格
                k=6;w0=ww*(.8 if isd else 1)/2;a0=(2.35 if isd else z0+.35);h0=(hh*.62 if isd else hh)
                for j in range(-k,k+1):
                    for s in(-1,1):
                        L=[]
                        for u in np.linspace(-w0,w0,13):
                            zc=a0+h0*.5+s*u*1.1+j*h0/k*.9;lim=h0*.5*math.sqrt(max(0,1-(u/w0)**2))
                            if a0<zc<a0+h0*.5+lim:L.append((u,zc))
                        if len(L)>1:g.cyl('bm0',(*P(L[0][0],.1),L[0][1]),(*P(L[-1][0],.1),L[-1][1]),.022,4)
            if isd:
                door(g,P,D0,c,pick(['dr0','dr1','dr2'],q['r2']),1.05,2.1,'bm1');g.box('st0',D0-.62,d/2-rc-.01,0,D0+.62,d/2+.1,.02)
                if c.role=='shop':shop(E,g,P,(D0+1.45) if D0<=0 else D0-1.45,1.3,c,'bm1')
            elif e>0 and c.role=='ware':i==n//2 and door(g,P,0,c,'dr1',2.2,2.3,'bm1')
    if c.mid2 and not sh and d>5.5 and fl==1 and not c.ruin:
        g=[(x,z) for x,z in pr if x>0];xa=lambda z:float(np.interp(z,[p[1] for p in g][::-1],[p[0] for p in g][::-1]));za,zb=z0+.45,min(z0+1.45,z0+H*.5);xw=(w-W)/2;ns=max(1,round((d-2)/3.4))
        for e in(-1,1):
            for j in range(ns):
                v0=(j-(ns-1)/2)*(d-1.8)/ns;P=lambda t,o,e=e,v0=v0:(e*(xw+xa(za)+o),v0-e*t)
                if note(f,P,0,za,1.1,zb-za,c,'rect','撑起来的竹窗'):
                    X=lambda z,o=0:e*(xw+xa(z)+o)
                    f.quad('gls0',[(X(za,.17),v0-.55,za),(X(za,.17),v0+.55,za),(X(zb,.17),v0+.55,zb),(X(zb,.17),v0-.55,zb)])
                    for a,b in(((za,-.55),(za,.55)),((zb,-.55),(zb,.55)),((za,-.55),(zb,-.55)),((za,.55),(zb,.55)),((za,0),(zb,0))):f.cyl('bm0',(X(a[0],.19),v0+a[1],a[0]),(X(b[0],.19),v0+b[1],b[0]),.045,5)
                    k=zb-za;f.quad(rm_:=pick(['ro0','ro0','ro1','ro2'],q['r2']),[(X(zb,.2),v0-.62,zb+.05),(X(zb,.2),v0+.62,zb+.05),(X(zb,.2+k*.85),v0+.62,zb-k*.35),(X(zb,.2+k*.85),v0-.62,zb-k*.35)]);f.cyl('bm0',(X(za,.19),v0+.4,za),(X(zb,.15+k*.85),v0+.4,zb-k*.35),.03,5)
    if q['main'] and c.near and not sh:[(f.cyl('bm1',(u,d/2+.35,0),(u,d/2+.35,.42),.2,10,.26),) for u in(-w*.42,)]
# ——— 6 风渡村：旧帆布绷成的拱屋顶，门前一片还能用的帆遮太阳
def sail(E,f,w,d,q,c):
    sh=c.role=='shed';h=2.7 if not sh else 1.95;fl=1 if c.role in('shed','wing') else q['fl'];h+=(fl-1)*2.5;ru=w>=d;A,Bb=(d/2,w/2) if ru else (w/2,d/2);ph=min(2.1,A*.42);N=8;pr=[(-A-.45,h-.12)]+[(A*math.sin(t),h+ph*(math.cos(t)-0)) for t in np.linspace(-math.pi/2,math.pi/2,N+1)]+[(A+.45,h-.12)];wm=pick(['wa0','wa0','wa1','wa2'],q['r']);rm=pick(['cv0','cv0','cv1','cv2','cv0'],q['r2'])
    wall(f,wm,w,d,h,'bal',.35);prism(f,rm,wm,pr,Bb,ru,c,.4,.08,rim='rp',sm=True,A=A,zb=h-.02);R=sec(ru)
    if c.mid2:       # 压着帆布的绳子和补丁
        for l in np.linspace(-Bb+.5,Bb-.5,max(2,int(Bb*2/2.4)+1)):
            if c.mid:[f.cyl('rp',R(a[0],l,a[1]+.11),R(b[0],l,b[1]+.11),.035,4) for a,b in zip(pr,pr[1:])]
        for _ in range(pick([0,1,1,2],q['r'])):
            c.add('帆布补丁',大小=1.3);            l=c.R.uniform(-Bb*.7,Bb*.5);i=c.R.randrange(2,N-1);a,b=pr[i],pr[i+1];face(f,c.R.choice(['cv1','cv2','cv3']),[R(a[0],l,a[1]+.10),R(a[0],l+1.3,a[1]+.10),R(b[0],l+1.3,b[1]+.10),R(b[0],l,b[1]+.10)],None,True)
    if sh:door(f,FC('f',w/2,d/2),0,c,'dr0',.9,1.8);return
    front(E,f,w,d,h,q,c,pick(['dr0','dr1','dr2'],q['r2']),(1.05,1.2),fl=fl,sill='wh',sh='dr1' if q['r2']<.3 else None)
    if q['main'] and c.role!='ware' and c.mid2 and q['r']<.86 and w>5 and not c.ruin and c.free>3.0:
        e=-1 if q['r']<.5 else 1;y=d/2;u=e*(w/2-.3);c.add('桅杆和遮阳帆',桅杆=[u,2.5],桅杆高=5.0,矮柱=[-e*w*.30,2.6],矮柱高=2.45);T=(u,y+2.5,4.6);f.cyl('wood',(u,y+2.5,-.4),(u,y+2.5,5.0),.09,7,.06);b1=(u,y+.15,h-.1);b2=(-e*w*.18,y+.15,h-.1);lo=(-e*w*.30,y+2.6,2.35);f.cyl('wood',(lo[0],lo[1],-.4),(lo[0],lo[1],2.45),.07,6)
        K=5;m=pick(['cv0','cv1','cv2','cv0','cv3'],q['r2']*.7+.1);g=lambda a,b:tuple((b1[i]*(1-a)+b2[i]*a)*(1-b)+((T[i] if i<2 else 3.5)*(1-a)+lo[i]*a)*b-(.42*math.sin(math.pi*a)*math.sin(math.pi*b) if i==2 else 0) for i in range(3))
        for i in range(K):
            for j in range(K):face(f,m if (i+j)%7 or 1 else 'cv1',[g(i/K,j/K),g((i+1)/K,j/K),g((i+1)/K,(j+1)/K),g(i/K,(j+1)/K)],None,True)
        for a,b in((T,g(0,1)),(T,(u,y+.1,h+.1))):f.cyl('rp',a,b,.025,4)
        if c.near:[f.cyl('rp',g(i/K,1),g((i+1)/K,1),.035,4) for i in range(K)]
# ——— 7 东角村：朝东的一头是圆的，一排高窗，最早的太阳先进屋
def east(E,f,w,d,q,c):
    sh=c.role=='shed';h=2.8 if not sh else 2.0;fl=1 if c.role in('shed','wing') else q['fl'];h+=(fl-1)*2.5;wm=pick(['wa0','wa0','wa1','wa2'],q['r']);rm=pick(['ro0','ro0','ro1'],q['r2'])
    D0=q.get('dt');rr=0
    if c.e and D0 is not None and q['main']:rr=w/2-max(D0*c.e+.75,-w/2+1.9)
    if sh or w<4.6 or c.role=='ware' or not c.e or (rr and rr<1.5):
        ru=q['ru'];A,Bb=(d/2,w/2) if ru else (w/2,d/2);ph=A*.75;wall(f,wm,w,d,h,'st0',.4);prism(f,rm,wm,[(-A-.35,h-.26),(0,h+ph),(A+.35,h-.26)],Bb,ru,c,.3,.13,A=A,zb=h-.02);front(E,f,w,d,h,q,c,'dr0',(1,1.2),'arch') if not sh else door(f,FC('f',w/2,d/2),0,c,'dr0',.9,1.8);return
    e=c.e;r=min(d/2,w*.45,rr or 99);hd=r if d/2>w*.45 else d/2;hd=d/2;k=hd/r;x1=e*(w/2-r);x0=-e*w/2;ph=min(3.6,hd*.8);lo,hi=min(x0,x1),max(x0,x1)
    f.box('st0',lo-.05,-hd-.06,-4,hi+.05,hd+.06,.4);f.box(wm,lo,-hd,.4,hi,hd,h);N=11;T=np.linspace(-math.pi/2,math.pi/2,N+1);p=lambda t,g=0:(x1+e*(r+g)*math.cos(t),(hd+g)*math.sin(t))
    for a,b in zip(T,T[1:]):
        A_,B_=p(a),p(b);f.quad('st0',[(*p(a,.06),-4),(*p(b,.06),-4),(*p(b,.06),.55),(*p(a,.06),.55)]);f.quad('st0',[(*p(a,.06),.55),(*p(b,.06),.55),(*B_,.55),(*A_,.55)]);G='gloP' if c.NI and c.lit(.9) else 'gls0'
        g=lambda k_:(A_[0]+(B_[0]-A_[0])*k_,A_[1]+(B_[1]-A_[1])*k_)
        f.quad(wm,[(*A_,.5),(*B_,.5),(*B_,.95),(*A_,.95)]);f.quad(wm,[(*A_,h-.3),(*B_,h-.3),(*B_,h),(*A_,h)]);f.quad(G,[(*g(.1),.95),(*g(.9),.95),(*g(.9),h-.3),(*g(.1),h-.3)])
        for k0,k1 in((0,.1),(.9,1)):f.quad('wh',[(*g(k0),.95),(*g(k1),.95),(*g(k1),h-.3),(*g(k0),h-.3)])
        if c.near:f.cyl('wh',(*g(0),.95),(*g(0),h-.3),.07,6);f.cyl('wh',(*g(0),1.9),(*g(1),1.9),.035,4);f.cyl('wh',(*g(0),.95),(*g(1),.95),.06,5)
    # 屋顶：两坡接一个半圆锥
    zr=h+ph;ze=h-.26;o=.4;yy=hd+o
    for s in(-1,1):Q=[(x0-e*.3,s*yy,ze+.13),(x1,s*yy,ze+.13),(x1,0,zr+.13),(x0-e*.3,0,zr+.13)];L=math.hypot(yy,ph);face(f,rm,Q,[(Q[0][0],0),(Q[1][0],0),(Q[1][0],L),(Q[0][0],L)]);f.quad('rim',[(x0-e*.3,s*yy,ze-.02),(x1,s*yy,ze-.02),(x1,s*yy,ze+.14),(x0-e*.3,s*yy,ze+.14)]);f.quad('rim',[(x0-e*.3,s*yy,ze-.05),(x0-e*.3,0,zr-.05),(x0-e*.3,0,zr+.15),(x0-e*.3,s*yy,ze+.15)]);f.quad('sof',[(x0-e*.3,s*yy,ze-.02),(x1,s*yy,ze-.02),(x1,s*hd,h),(x0-e*.3,s*hd,h)])
    for i,(a,b) in enumerate(zip(T,T[1:])):P,S=p(a,o),p(b,o);L=math.hypot(r+o,ph);u=i*.8;face(f,rm,[(*P,ze+.13),(*S,ze+.13),(x1,0,zr+.13)],[(u,0),(u+.8,0),(u+.4,L)]);f.quad('rim',[(*P,ze-.02),(*S,ze-.02),(*S,ze+.14),(*P,ze+.14)]);f.quad('sof',[(*P,ze-.02),(*S,ze-.02),(*p(b),h),(*p(a),h)])
    f.quad(wm,[(x0,-hd,h-.02),(x0,hd,h-.02),(x0,0,zr-.1)]);f.ball('brs',(x1,0,zr+.25),.16,1.2,8);f.cyl('rim',(x0-e*.3,0,zr+.14),(x1,0,zr+.14),.12,6)
    if not c.mid2:return
    c.lev=[0]+[h-(fl-j)*2.5 for j in range(1,fl)]+[h];c.roof.append(dict(形='两面斜接半圆锥',檐口=R2(ze),脊高=R2(zr),直的一段=[R2(lo),R2(hi)],圆头在='右' if e>0 else '左',圆头深=R2(r),伸出=o,料=rm));c.add('东头一排高窗',扇数=N,底=.95,顶=h-.3)
    P=FC('f',w/2,hd);c0=(lo+hi)/2;L=hi-lo;dt=(c0-e*L*.18 if L>3.4 else c0) if D0 is None else clamp(D0,lo+.72,hi-.6)
    if q['main']:
        door(f,P,dt,c,pick(['dr0','dr1','dr2'],q['r2']),1.0,2.15,'wh','arch')
        for t in np.arange(lo+.9,hi-.3,1.95):
            if abs(t-dt)>1.25:win(f,P,t,.95,.95,1.35,c,'arch',sill='st0') if c.role!='shop' else shop(E,f,P,t,1.5,c,'wh')
    for j in range(1,fl):[win(f,P,t,h-(fl-j)*2.5+.7,.9,1.2,c,'arch') for t in np.arange(lo+1,hi-.3,2.3)]
    [win(f,FC('b',w/2,hd),-t,.95,.95,1.35,c,'arch') for t in np.arange(lo+1.2,hi-.3,2.6)];win(f,FC('l' if e>0 else 'r',w/2,hd),0,.95,.95,1.3,c,'arch')
    if q['main'] and c.lit(.5):chim(f,wm,c0-e*L*.25,-hd*.4,h,zr+.6);smoke(E,f,(c0-e*L*.25,-hd*.4,zr+.7),c)
# ——— 8 枫脚村：从墙到屋顶都是枫木片，新的红、旧的金；前面一道长檐挂柿子
def maple(E,f,w,d,q,c):
    sh=c.role=='shed';h=2.9 if not sh else 2.0;fl=1 if c.role in('shed','wing') else q['fl'];h+=(fl-1)*2.5;ru=False if q['main'] and w<13 else q['ru'];A,Bb=(d/2,w/2) if ru else (w/2,d/2);ph=min(5.6,A*1.02);k=pick([0,0,1,2],q['r']);wm='sk%d'%k;rm='rs%d'%pick([0,0,1,2],q['r2']);R=sec(ru)
    f.box('st0',-w/2-.06,-d/2-.06,-4,w/2+.06,d/2+.06,.9 if not sh else .3);f.box(wm,-w/2,-d/2,.3,w/2,d/2,h);prism(f,rm,wm,[(-A-.12,h-.12),(0,h+ph),(A+.12,h-.12)],Bb,ru,c,.1,.12,rim=wm,A=A,zb=h-.02);f.cyl(rm,R(0,-Bb-.1,h+ph+.1),R(0,Bb+.1,h+ph+.1),.13,6)
    if sh:door(f,FC('f',w/2,d/2),0,c,'dr0',.9,1.8);return
    dt=front(E,f,w,d,h,q,c,pick(['dr0','dr1','dr2'],q['r2']),(1.05,1.2),fl=fl,sill='wh')
    if c.mid2 and ph>2.4 and not ru:P=FC('f',w/2,d/2);win(f,P,0,h+.75,1.5,1.5,c,p=.9);ph>4.2 and win(f,P,0,h+2.9,.7,.8,c,'round',mul=False)
    if q['main'] and c.role!='ware' and not c.ruin and c.free>1.6:         # 前面的长檐
        y=d/2;a,b=2.95,2.45;D=min(1.9,c.free-.5);c.add('长檐',深=D,高=[b,a],柱子=max(2,round(w/2.8))+1,挂柿子='一串 3 到 5 个，隔 0.42 米');Q=[(-w/2-.3,y,a),(w/2+.3,y,a),(w/2+.3,y+D,b),(-w/2-.3,y+D,b)];face(f,rm,[(x,v,z+.1) for x,v,z in Q],[(0,2),(w,2),(w,0),(0,0)]);f.quad('sof',Q);f.box('woodd',-w/2-.3,y+D-.08,b-.08,w/2+.3,y+D,b+.11);n=max(2,round(w/2.8))
        for i in range(n+1):u=-w/2+w*i/n;f.cyl('woodd',(u,y+D-.25,-.4),(u,y+D-.25,b),.08,6)
        f.box('wood',-w/2,y,-1.2,w/2,y+D-.15,.04)
        if c.mid2 and c.lit(.96):
            for t in np.arange(-w/2+.35,w/2-.2,.42 if c.near else .6):
                if abs(t-dt)<.75:continue
                L=c.R.choice([3,4,4,5]) if t<w/2 else 3;f.cyl('rp',(t,y+D-.3,b),(t,y+D-.3,b-.2-.2*L),.012,3)
                for j in range(L):f.ball('ps%d'%c.R.choice([0,0,1]),(t,y+D-.3,b-.22-.2*j),.085 if c.near else .1,.85,7 if c.near else 5)
    if q['main'] and c.lit(.7):p=R(-A*.45,-Bb*.4,0);chim(f,'st0',p[0],p[1],h,h+ph+.3);smoke(E,f,(p[0],p[1],h+ph+.4),c)
# ——— 9 东望港：蚝壳墙，剪开的旧油桶拼成屋顶；后半边高一截，一排小窗朝着灯塔
def tin(E,f,w,d,q,c):
    sh=c.role=='shed';h=2.5 if not sh else 1.9;fl=1 if c.role in('shed','wing') else q['fl'];h+=(fl-1)*2.4;wm=pick(['wa0','wa0','wa1'],q['r']);D=d/2;kk=.30;sm=d*.02;zf=h;zm=h+(D-sm)*kk;up=.95 if not sh and d>5 else 0;zb_=zm+up;zbk=zb_-(D+sm)*kk
    wall(f,wm,w,d,h,'st0',.35);f.box(wm,-w/2,-D,h-.02,w/2,-D+.25,zbk)
    A=[(D+.4,zf-.12),(sm,zm)];U=[(sm+.35,zb_+.1),(-D-.35,zbk-.10)]
    def tl(pr):
        (s0,z0),(s1,z1)=pr;L=math.hypot(s1-s0,z1-z0);cu,cv=(.95,.8) if c.near else (1.3,1.1) if c.mid else (2.6,2.2);nu=max(1,round((w+.6)/cu));nv=max(1,round(L/cv));x0=-w/2-.3
        for i in range(nu):
            for j in range(nv):
                a,b=x0+(w+.6)*i/nu,x0+(w+.6)*(i+1)/nu;g=lambda t:(s0+(s1-s0)*t,z0+(z1-z0)*t+.1);p,r=g(j/nv),g((j+1)/nv);e=c.R.uniform(0,.03) if c.near else 0
                if c.ruin and c.R.random()<.3:continue
                f.quad('tn%d'%c.R.choice(c.TN),[(a,p[0],p[1]+e),(b,p[0],p[1]+e),(b,r[0],r[1]+e),(a,r[0],r[1]+e)])
        f.quad('sof',[(x0,s0,z0),(-x0,s0,z0),(-x0,s1,z1),(x0,s1,z1)]);f.box('woodd',x0,min(s0,s0+.06),z0-.08,-x0,max(s0,s0+.06),z0+.1)
        for e in(-1,1):f.quad('woodd',[(e*x0,s0,z0-.08),(e*x0,s1,z1-.08),(e*x0,s1,z1+.11),(e*x0,s0,z0+.11)])
    M=pick([0,1,2,3],q['r2']);c.lev=[0,h];c.roof.append(dict(形='前低后高两片',前坡=[[R2(a),R2(b)] for a,b in A],后坡=[[R2(a),R2(b)] for a,b in U],料='tn%d'%M,每块=[.95,.8]));up and c.add('高窗一排',扇数=max(2,round(w/1.25)),底=zm+.17,顶=zb_-.1,离屋中=sm);c.TN=[M,M,M,M+4,4,5,6,7][:7]+[c.R.randrange(8)]
    tl(A);tl(U)
    for e in(-1,1):f.quad(wm,[(e*w/2,D,h-.02),(e*w/2,sm,zm),(e*w/2,sm,h-.02)]);f.quad(wm,[(e*w/2,sm,h-.02),(e*w/2,sm,zb_),(e*w/2,-D,zbk),(e*w/2,-D,h-.02)])
    if up:
        f.box('woodd',-w/2,sm-.1,zm-.1,w/2,sm,zb_);n=max(2,round(w/1.25))
        if c.mid2:
            for i in range(n):t=(i+.5)*w/n-w/2;f.box('gloP' if c.NI and c.lit(.8) else 'gls0',t-w/n*.42,sm-.02,zm+.17,t+w/n*.42,sm+.03,zb_-.1)
    if sh:door(f,FC('f',w/2,D),0,c,'dr0',.9,1.75);return
    front(E,f,w,d,h,q,c,pick(['dr0','dr1','dr2'],q['r2']),(1.0,1.05),fl=fl,sill='wh',sh=pick(['dr0','dr1','dr2'],q['r2']) if q['r']<.6 else None,h2=2.4)
    if q['main'] and c.near and c.free>1.0 and not(q.get('dt') and q['dt']>w/2-1.4):c.add('接雨水的桶',中=w/2-.5,离墙=.4,高=.85,宽=.58);f.cyl('tn%d'%M,(w/2-.5,D+.4,0),(w/2-.5,D+.4,.85),.29,12);f.cyl('wtr',(w/2-.5,D+.4,.8),(w/2-.5,D+.4,.86),.25,12)
# ——— 10 极光湾：很陡的屋顶，朝北的一面有一大片玻璃，躺在床上就看得到天
def aurora(E,f,w,d,q,c):
    sh=c.role=='shed';h=2.5 if not sh else 1.9;fl=1 if c.role in('shed','wing') else q['fl'];h+=(fl-1)*2.5;ru=q['ru'];A,Bb=(d/2,w/2) if ru else (w/2,d/2);ph=min(6.2,A*1.55) if not sh else A*1.1;R=sec(ru);wm=pick(['wa0','wa0','wa1','wa2'],q['r']);rm=pick(['ro0','ro0','ro1'],q['r2'])
    # 世界的北是 -y：截面 s 的正方向在世界里的 y
    a=f(*R(1,0,0));b=f(*R(0,0,0));N=-1 if a[1]-b[1]>0 else 1
    wall(f,wm,w,d,h,'st0',.45);sr=-N*A*.22;pr=[(-A-.4,h-.3),(sr,h+ph),(A+.4,h-.3)];prism(f,rm,wm,pr,Bb,ru,c,.35,.16,A=A,zb=h-.02);f.cyl('rim',R(sr,-Bb-.35,h+ph+.12),R(sr,Bb+.35,h+ph+.12),.11,6)
    if sh:door(f,FC('f',w/2,d/2),0,c,'dr0',.9,1.75);return
    dt=front(E,f,w,d,h,q,c,pick(['dr0','dr1','dr2'],q['r2']),(.95,1.05),fl=fl,sill='wh')
    if c.mid2 and ph>2.8:[win(f,FC(s,w/2,d/2),0 if ru and 0 else (sr*.6*(1 if s in('f',) else -1) if not ru else sr*.6*(1 if s=='l' else -1)),h+.5,.9,1.15,c,p=.85) for s in(('l','r') if ru else ('f','b'))]
    if q['main'] and c.role!='ware':       # 看天的玻璃
        se=N*(A+.4);L=lambda t:(sr+(se-sr)*t,h+ph+(h-.3-h-ph)*t+.2);l0=-Bb*.62 if Bb<4 else c.R.choice([-1,1])*Bb*.3-1.7;l1=l0+min(3.4,Bb*1.24);a,b=L(.14),L(.66);c.add('看天的玻璃',沿屋脊=[l0,l1],上边=list(a),下边=list(b),格=[3,2]);G='gloP' if c.NI and c.lit(.72) else 'gls0';f.quad(G,[R(a[0],l0,a[1]+.05),R(a[0],l1,a[1]+.05),R(b[0],l1,b[1]+.05),R(b[0],l0,b[1]+.05)])
        for t in(.14,.40,.66):p=L(t);f.cyl('wh',R(p[0],l0,p[1]+.06),R(p[0],l1,p[1]+.06),.06,5)
        for i in range(4):l=l0+(l1-l0)*i/3;f.cyl('wh',R(a[0],l,a[1]+.06),R(b[0],l,b[1]+.06),.05 if i%3 else .08,5)
    if q['main'] and c.mid and c.role!='ware':       # 门边挂的毛毯
        P=FC('f',w/2,d/2);t=dt+(.95 if (dt<0 or (abs(dt)<.2 and q['r']<.5)) else -.95);B(f,P,'wood',t-.36,.05,2.1,t+.36,.12,2.17);c.add('门边毛毯',中=t,宽=.6,高=[.55,2.07])
        if c.lit(.85):[B(f,P,'bk%d'%((i+int(q['r']*90))%5),t-.3,.06,.55+i*.19,t+.3,.1,.55+(i+1)*.19) for i in range(8)]
    if q['main'] and c.lit(.7):p=R(sr-N*A*.3,Bb*.55,0);chim(f,'st0',p[0],p[1],h,h+ph+.45);smoke(E,f,(p[0],p[1],h+ph+.6),c)
# ——— 11 松林牧场：屋顶从后面的草地一直升上来，背对着风；前面高，上层放干草
def wedge(E,f,w,d,q,c):
    sh=c.role in('shed','wing');hf=5.2 if not sh else 2.6;hf=max(hf,2.6*q['fl']+1) if not sh else hf;hf=min(hf,d*.62+1.4) if not sh else hf;zb_=.5 if not sh else 1.2;D=d/2;pr=[(-D-.25,zb_-.1),(-D*.45,zb_+(hf-zb_)*.33),(D*.15,zb_+(hf-zb_)*.66),(D+1.25,hf+.75)];wm='ko0';W2='wa0';rm=pick(['ro0','ro0','ro1'],q['r2'])
    f.box('st0',-w/2-.06,-D-.06,-4,w/2+.06,D+.06,.35);f.box(W2,-w/2,D-.3,.3,w/2,D,2.75);ze=float(np.interp(D,[p[0] for p in pr],[p[1] for p in pr]));prism(f,rm,'bd0',pr,w/2,True,c,.35,.2,sm=True,A=D,zb=.3)
    if not sh:
        k=pick(['ko0','ko0','ko1'],q['r']);n=int((ze-2.75)/.3)
        for i in range(n+1):z=2.9+i*.3;(z<ze-.05) and f.cyl(k if i%2 else 'ko2',(-w/2-.18,D-.05,z),(w/2+.18,D-.05,z),.165,7)
    if not c.mid2:return
    P=FC('f',w/2,D)
    if sh:door(f,P,0,c,'dr0',.95,1.9);return
    front(E,f,w,d,2.75,q,c,pick(['dr0','dr1','dr2'],q['r2']),(1.05,1.15),sill='wood',sides=False);c.lev=[0,2.75,ze] if ze>5 else [0,ze]
    zz=3.15;door_=lambda t,ww,hh:(B(f,P,'wh',t-ww/2-.1,.1,zz-.1,t+ww/2+.1,.17,zz+hh+.1),B(f,P,'hayd',t-ww/2,.17,zz,t+ww/2,.2,zz+hh))
    if ze>5:
        t0=-w*.2 if q['r']<.5 else w*.2;hh=min(1.5,ze-3.6);door_(t0,1.7,hh)
        c.add('放干草的门',中=t0,底=zz,宽=1.7,高=hh)
        for i in range(12):t=t0+c.R.uniform(-.75,.75);p=P(t,.22);f.ball('hy%d'%(i%2),(*p,zz+c.R.uniform(.1,hh*.55)),c.R.uniform(.2,.34),.8,7)
        B(f,P,'woodd',t0-.07,0,ze-.35,t0+.07,1.2,ze-.2);p=P(t0,1.05);f.cyl('rp',(*p,ze-.3),(*p,zz+.6),.02,4)
        for t in np.arange(-w/2+1.1,w/2-.6,2.1):
            if abs(t-t0)>1.6:win(f,FC('f',w/2,D+.13),t,zz+.1,.95,1.05,c,sill='wood')
    for s in('l','r'):PP=FC(s,w/2,D);e=1 if s=='l' else -1;win(f,PP,e*D*.45,1.0,1,1.1,c);ze>5 and win(f,PP,e*D*.68,3.3,.8,.9,c)
    if q['main'] and c.lit(.75):chim(f,'st0',w*.3,-D*.05,2,hf+.55);smoke(E,f,(w*.3,-D*.05,hf+.7),c)
# ——— 12 北角渔港：弧形的铁皮屋顶，风从上面滑过去；旧渔网压着，门口一桶水
def arc(E,f,w,d,q,c):
    sh=c.role=='shed';h=1.95 if not sh else 1.5;fl=1 if c.role in('shed','wing') else q['fl'];h+=(fl-1)*2.4;ru=w>=d*1.02;A,Bb=(d/2,w/2) if ru else (w/2,d/2);ph=min(4.2,A*.92);N=12 if c.mid else 8;pr=[((A+.1)*math.sin(t),h+ph*math.cos(t)) for t in np.linspace(-math.pi/2,math.pi/2,N+1)];R=sec(ru);k=pick([0,1,2,3,0,4],q['r']);wm='pt%d'%k;rm=pick(['ro0','ro0','ro1','ro2'],q['r2'])
    f.box('bal',-w/2-.06,-d/2-.06,-4,w/2+.06,d/2+.06,.4);f.box(wm,-w/2,-d/2,.4,w/2,d/2,h);prism(f,rm,wm,pr,Bb,ru,c,.22,.09,rim='wh',sm=True,A=A,zb=h-.02)
    P=FC('f',w/2,d/2)
    if sh:door(f,P,0,c,'dr0',.85,1.45);return
    dc='dr%d'%int(q['r2']*3);dt=(-1 if q['r']<.5 else 1)*w*.16 if q.get('dt') is None else clamp(q['dt'],-w/2+1.0,w/2-1.0);c.lev=[0]+[h-(fl-j)*2.4 for j in range(1,fl)]+[h+ph]
    if ru and q['main'] and c.role!='ware':         # 门从弧形里伸出来，自己有个小弧顶
        from wk import Fr
        g=Fr(*f(dt,d/2-1.2,0)[:2],f.a,f.z);g.box(wm,-.95,0,-1,.95,1.75,1.95);p2=[(1.05*math.sin(t),1.95+.85*math.cos(t)) for t in np.linspace(-math.pi/2,math.pi/2,9)];m=Ct();m.__dict__.update(c.__dict__);m.ruin=0;g2=Fr(*g(0,.55,0)[:2],g.a,g.z);prism(g2,rm,wm,p2,1.2,False,m,.15,.08,rim='wh',sm=True,A=1.0,zb=1.9);door(g,lambda t,o:(t,1.75+o),0,c,dc,1.0,2.1)
        if c.mid2:
            for t in np.arange(-w/2+1.0,w/2-.5,2.0):
                if abs(t-dt)>1.65:win(f,P,t,.85,1.05,.95,c,sill='wh')
    else:
        front(E,f,w,d,h,q,c,dc,(1.05,1.15),sides=False,dt=0 if c.role!='ware' else None);c.lev=[0]+[h-(fl-j)*2.4 for j in range(1,fl)]+[h+ph];c.mid2 and ph>2 and win(f,P,0,h+.75,1.3,1.1,c,'round' if 0 else 'rect',p=.9)
    if c.mid2:
        for s in(('l','r') if ru else ('b',)):win(f,FC(s,w/2,d/2),0,.95,1.05,1.1,c);ph>2.4 and win(f,FC(s,w/2,d/2),0,h+.7,1.2,1.0,c)
    if c.mid2 and not ru and d>5:         # 长屋子两边的小窗
        for s_ in('l','r'):[win(f,FC(s_,w/2,d/2),t,.8,.9,.9,c,sill='wh') for t in np.arange(-d/2+1.5,d/2-.8,3.0)]
    if q['main'] and c.mid and q['r2']<.62 and not c.ruin:         # 渔网和浮球
        m='nt%d'%(c.sd%2);c.add('旧渔网和浮球',网眼=.55,浮球=14);T=np.linspace(-1.38,1.38,15);W=min(Bb*.85,4.2);l0=-W/2+(.0 if Bb<3 else c.R.uniform(-1,1)*(Bb-W/2)*.6);u=lambda t,l:R((A+.17)*math.sin(t),l,h+(ph+.15)*math.cos(t));n=int(W/.55);st=.028 if c.near else .045
        for i in range(n+1):
            for a,b in zip(T,T[1:]):f.cyl(m,u(a,l0+W*i/n),u(b,l0+W*i/n),st,3,None,False)
        for t in T:f.cyl(m,u(t,l0),u(t,l0+W),st,3,None,False)
        for t in(T[0],T[-1]):[f.ball('fb%d'%((i+c.sd)%3),u(t,l0+W*i/6),.17,1,8) for i in range(7)]
    if q['main'] and c.near:x=dt+(.95 if ru else 1.1);y=d/2+(.95 if ru else .5);x=x if x<w/2-.2 else 2*dt-x;c.add('水桶',中=x,离墙=y-d/2,高=.42);f.cyl('fb1',(x,y,0),(x,y,.42),.17,12,.22);f.cyl('wtr',(x,y,.36),(x,y,.4),.19,12)
    if q['main'] and c.lit(.6):p=R(-A*.35,Bb*.5,0);f.cyl('dark',(p[0],p[1],h),(p[0],p[1],h+ph+.8),.13,8);f.cyl('dark',(p[0],p[1],h+ph+.85),(p[0],p[1],h+ph+1.05),.26,8,.02);smoke(E,f,(p[0],p[1],h+ph+1),c)
# ——— 13 雪口驿：两扇门，雪少走下面，雪深走楼上那一扇
def snowdoor(E,f,w,d,q,c):
    sh=c.role=='shed';h1=2.35;h=h1+2.6 if not sh else 2.0
    if c.role=='wing':h=h1+.35;c.lev=[0,h]
    ru=False if q['main'] and w<12 else q['ru'];A,Bb=(d/2,w/2) if ru else (w/2,d/2);ph=min(6.0,A*1.3);R=sec(ru);wm=pick(['wa0','wa0','wa1','wa2'],q['r']);rm=pick(['ro0','ro0','ro1'],q['r2'])
    f.box('st0',-w/2,-d/2,-4,w/2,d/2,h1 if not sh else .5);f.box(wm,-w/2-.1,-d/2-.1,(.5 if sh or c.role=='wing' else h1),w/2+.1,d/2+.1,h);prism(f,rm,wm,[(-A-.55,h-.65),(0,h+ph),(A+.55,h-.65)],Bb+.1,ru,c,.7,.12,A=A+.1,zb=h-.02);f.cyl('rim',R(0,-Bb-.8,h+ph+.1),R(0,Bb+.8,h+ph+.1),.1,6)
    P=FC('f',w/2,d/2)
    if sh or not c.mid2:
        if sh:door(f,P,0,c,'dr0',.9,1.75)
        return
    if c.role=='ware':c.lev=[0,h1,h];door(f,P,clamp(q.get('dt') or 0,-w/2+1.9,w/2-1.9),c,'dr0',min(3.2,w*.6),2.2);[win(f,P,t,h1+.7,1,1.1,c) for t in np.arange(-w/2+1.2,w/2-.6,2.3)];return
    if q['main']:
        D0=q.get('dt');e=-1 if (q['r']<.5 if D0 is None or abs(D0)<.4 else D0>0) else 1;D0=-e*w*.2 if D0 is None else clamp(D0,-w/2+.7,w/2-.7);out=c.free>4.4;nar=c.free<1.0;pd=.8 if nar else 1.5 if c.free>1.9 else max(1.0,c.free-.35);xs=w/2-2.75       # 从 e 那一头数
        if not out and not nar:D0=e*min(D0*e,xs-.55) if xs-.55>-w/2+.7 else D0
        ud=e*w*.18 if out or nar else -e*min(w*.2,w/2-.8);c.lev=[0,h1,h]
        door(f,P,D0,c,'wood',1.0,2.0);[win(f,P,t,1.0,.8,.75,c,mul=False) for t in np.arange(-w/2+.9,w/2-.5,1.9) if abs(t-D0)>1.1 and (out or nar or t*e<xs-.4)] if c.role!='shop' else shop(E,f,P,D0+(e if w/2-abs(D0+e*1.6)>.9 else -e)*1.6,1.7,c,'wh')
        Q=lambda t,o:(t,d/2+.1+o);y=d/2+.1;a0,a1=(-w/2-.1,w/2+.1) if out else (ud-1.0,ud+1.0) if nar else sorted((-e*(w/2+.1),e*xs));f.box('wood',a0,y,h1-.14,a1,y+pd,h1+.02)       # 楼上的门和平台
        for t in(a0+.15,(a0+a1)/2,a1-.15):f.cyl('woodd',(t,y+pd-.1,h1-.1 if nar else -.5),(t,y+pd-.1,h1+1.0),.07,6)
        g0,g1=(a0,a1) if not out else ((a0,a1-1.2) if e>0 else (a0+1.2,a1))
        for z in(h1+.5,h1+.98):
            f.cyl('woodd',(g0,y+pd-.1,z),(g1,y+pd-.1,z),.045,5);[f.cyl('woodd',(x,y,z),(x,y+pd-.1,z),.045,5) for x in((a0,a1) if out or nar else (-e*(w/2+.1),))]
        c.add('楼上的门前平台',左右=[a0,a1],伸出=pd,高=h1)
        if nar:[f.cyl('woodd',(x,y,h1-.75),(x,y+pd-.15,h1-.1),.05,5) for x in(a0+.2,a1-.2)]
        elif out:
            c.add('木楼梯',往='街',中=e*(w/2-.45),宽=1.0,级数=11,每级高=h1/11,踏面=.24,从离墙=pd)
            for i in range(10):x=e*(w/2-.45);zz=h1-(i+1)*h1/11;f.box('wood',x-.5,y+pd+i*.24,zz-.06,x+.5,y+pd+i*.24+.27,zz)
            for s in(-.5,.5):X=e*(w/2-.45)+s;f.cyl('woodd',(X,y+pd,h1-.05),(X,y+pd+2.4,0),.07,5);f.cyl('woodd',(X,y+pd-.05,h1+.95),(X,y+pd+2.4,.95),.04,5);f.cyl('woodd',(X,y+pd+2.4,-.3),(X,y+pd+2.4,1.0),.05,5)
        else:
            c.add('木楼梯',往='右' if e>0 else '左',贴着墙=1,从=e*xs,到=e*(xs+2.4),宽=pd-.1,级数=11,每级高=h1/11,踏面=.24)
            for i in range(10):x=e*(xs+i*.24);zz=h1-(i+1)*h1/11;f.box('wood',min(x,x+e*.27),y+.05,zz-.06,max(x,x+e*.27),y+pd-.05,zz)
            for s in(.08,pd-.08):f.cyl('woodd',(e*xs,y+s,h1-.05),(e*(xs+2.4),y+s,0),.07,5)
            f.cyl('woodd',(e*xs,y+pd-.08,h1+.95),(e*(xs+2.4),y+pd-.08,.95),.04,5);f.cyl('woodd',(e*(xs+2.4),y+pd-.08,-.3),(e*(xs+2.4),y+pd-.08,1.0),.05,5)
        if note(f,Q,ud,h1,1.0,2.1,c,'rect','门','dr0'):B(f,Q,'wh',ud-.6,0,h1,ud+.6,.05,h1+2.2);B(f,Q,'dr0',ud-.5,.04,h1+.02,ud+.5,.1,h1+2.1)
        [win(f,Q,t,h1+.75,1.0,1.2,c,sill='wh') for t in np.arange(-w/2+.95,w/2-.5,1.95) if abs(t-ud)>1.15];ph>3 and win(f,Q,0,h+.7,1.1,1.3,c,p=.9)
        # 插在门边的雪尺：红白一段一段
        x=-e*(w/2+.55);c.add('红白雪尺',中=x,离墙=.5,高=4.5);[f.cyl('dr0' if i%2==0 else 'noW',(x,y+.5,i*.45),(x,y+.5,(i+1)*.45),.055,6) for i in range(10)]
    for s,l in(('l',d),('r',d),('b',w)):[win(f,FC(s,w/2+.1,d/2+.1),t,h1+.75 if c.role!='wing' else .95,.95,1.15,c) for t in np.arange(-l/2+1.3,l/2-.8,2.7)]
    if q['main'] and c.lit(.8):p=R(-A*.35,-Bb*.35,0);chim(f,'st0',p[0],p[1],h,h+ph+.5,.42);smoke(E,f,(p[0],p[1],h+ph+.6),c)
# ——— 14 雾松哨：短木头横着码进白灰里，墙上全是年轮；琥珀色的窗，门前高杆挂松脂灯
def cord(E,f,w,d,q,c):
    sh=c.role=='shed';h=2.75 if not sh else 1.95;fl=1 if c.role in('shed','wing') else q['fl'];h+=(min(fl,3)-1)*2.5;A=min(w,d)/2;rl=max(w,d)/2-A;ph=A*1.08 if not sh else A*.8;o=.6 if not sh else .3;lng=w>=d;R=sec(lng);rm=pick(['ro0','ro0','ro1'],q['r2'])
    wall(f,'lime',w,d,h,'st0',.3);k=ph/A;zl=h-o*k*.55;T1,T2=R(0,-rl-.05,h+ph),R(0,rl+.05,h+ph);a,b=(w/2+o,d/2+o);C_=[(-a,-b,zl),(a,-b,zl),(a,b,zl),(-a,b,zl)]
    F=[[C_[0],C_[1],T2,T1],[C_[1],C_[2],T2],[C_[2],C_[3],T1,T2],[C_[3],C_[0],T1]] if lng else [[C_[0],C_[1],T1],[C_[1],C_[2],T2,T1],[C_[2],C_[3],T2],[C_[3],C_[0],T1,T2]]
    c.lev=[0]+[h-(min(fl,3)-j)*2.6 for j in range(1,min(fl,3))]+[h];c.roof.append(dict(形='四面斜',檐口=R2(zl),脊高=R2(h+ph),屋脊='左右' if lng else '前后',脊半长=R2(rl),伸出=o,料=rm))
    for Q in F:f.quad(rm,Q)
    for p,s in zip(C_,C_[1:]+C_[:1]):f.quad('rim',[(*p[:2],p[2]-.18),(*s[:2],s[2]-.18),s,p])
    f.quad('sof',[(x,y,z-.15) for x,y,z in C_]);f.cyl('rim',T1,T2 if rl>.05 else (T2[0]+.05,T2[1],T2[2]),.13,6)
    for x in(-1,1):
        for y in(-1,1):f.box('woodd',x*w/2-.17,y*d/2-.17,.2,x*w/2+.17,y*d/2+.17,h)
    if c.mid2:         # 一头一头的木头
        for s,l in(('f',w),('l',d),('r',d),('b',w)):
            if s=='b' and not c.near:continue
            P=FC(s,w/2,d/2);r0=.165 if c.near else .24;nz=int((h-.45)/(r0*1.86));nn=int((l-.5)/(r0*2.06))
            for j in range(nz):
                for i in range(nn):
                    t=-l/2+.38+(i+.5*(j%2))*r0*2.06;z=.45+r0+j*r0*1.86;r=r0*c.R.uniform(.78,1.0)
                    if t>l/2-.35:continue
                    g=[(t+r*math.cos(x),z+r*math.sin(x)) for x in np.linspace(0,math.tau,9 if c.near else 7)[:-1]];poly(f,P,'ce%d'%c.R.choice([0,0,1,2]),g,.03)
                    if c.near:poly(f,P,'ce3',[(t+r*.55*math.cos(x),z+r*.55*math.sin(x)) for x in np.linspace(0,math.tau,8)[:-1]],.036);poly(f,P,'ce0',[(t+r*.38*math.cos(x),z+r*.38*math.sin(x)) for x in np.linspace(0,math.tau,8)[:-1]],.04)
    if sh:door(f,FC('f',w/2,d/2),0,c,'dr0',.9,1.75,'woodd');return
    front(E,f,w,d,h,q,c,pick(['dr0','dr1','dr2'],q['r2']),(1.1,1.2),fr='woodd',sill='woodd',fl=min(fl,3))
    if q['main'] and c.lit(.8):chim(f,'st0',0,-A*.25,h,h+ph+.7,.45);smoke(E,f,(0,-A*.25,h+ph+.8),c)
    if q['main'] and c.role!='ware':         # 松脂灯
        x=w/2+.7 if q['r']<.5 else -w/2-.7;y=d/2+clamp(c.free-.4,.4,1.6);H=5.6;c.add('松脂灯高杆',中=x,离墙=y-d/2,高=H,灯高=H-.75);f.cyl('woodd',(x,y,-.4),(x,y,H),.1,7,.07);s=-1 if x>0 else 1;f.cyl('woodd',(x,y,H-.25),(x+s*.95,y,H-.05),.05,5);f.cyl('rp',(x+s*.8,y,H-.1),(x+s*.8,y,H-.45),.015,3);f.cyl('gloA',(x+s*.8,y,H-1.0),(x+s*.8,y,H-.5),.19,8);f.cyl('woodd',(x+s*.8,y,H-.5),(x+s*.8,y,H-.36),.28,8,.05);f.cyl('woodd',(x+s*.8,y,H-1.06),(x+s*.8,y,H-1.0),.22,8)
        if c.D<260:p=f(x+s*.8,y,H-.75);anime.puff(*p,2.6,.55,'#ffb04a',True);c.NI and c.near and E['lamp'](p,60,'#ffb35c',.3)
# ——— 特别的东西和总入口
def lighthouse(E,f,q,H=17):
    r=2.6
    for i in range(6):a,b=i/6,(i+1)/6;f.cyl('noW' if i%2==0 else 'dr0',(0,0,H*a-(1 if i==0 else 0)),(0,0,H*b),r*(1-.38*a),24,r*(1-.38*b))
    f.cyl('bal',(0,0,H),(0,0,H+.25),2.3,24);f.cyl('gloP' if E['NIGHT'] or E['C'].__dict__.get('LAMPON') else 'gls0',(0,0,H+.25),(0,0,H+2.3),1.25,16);[f.cyl('woodd',(1.28*math.cos(t),1.28*math.sin(t),H+.25),(1.28*math.cos(t),1.28*math.sin(t),H+2.3),.05,5) for t in np.linspace(0,math.tau,9)[:-1]];[f.cyl('woodd',(2.15*math.cos(t),2.15*math.sin(t),H+.25),(2.15*math.cos(t),2.15*math.sin(t),H+1.2),.04,4) for t in np.linspace(0,math.tau,17)[:-1]];f.cyl('dr0',(0,0,H+2.3),(0,0,H+3.7),1.7,16,.1)
def house(E,q):
    k=q['kind']
    if k=='footbridge' or q.get('skip'):return
    w,d=q['w'],q['d'];f=E['Fr'](q['x'],q['y'],q['a'],q['zf'] if q.get('zf') is not None else q['z']+.03);c=Ct();c.fa,c.fx,c.fy=f.a,f.x,f.y;c.D=E['dc'](q['x'],q['y']);c.near=c.D<52;c.mid=c.D<120;c.mid2=c.D<300;c.lev=[0];c.part=not q['main'];c.doorc=[];c.sunk=q['step']*.17 if q.get('step') and q['main'] and q.get('free',8.)<.6 else 0;c.roof=[];c.adds=[];c.free=q.get('free',8.);c.ask=q.get('ask') or (lambda *a:True);c.put=q.get('put') or (lambda *a:None);c.add=lambda n,**k:c.adds.append(dict(名=n,**{a:(R2(b) if isinstance(b,(float,int)) else [R2(x) for x in b] if isinstance(b,(list,tuple)) else b) for a,b in k.items()}));q['c']=c;c.sd=int(abs(q['x0']*31+q['y0']*17))%99991;c.R=random.Random(c.sd);c.lit=lambda p:c.R.random()<p;c.NI=E['NIGHT'];c.role=q['role'];c.ruin=q['id'] in getattr(E['C'],'RUIN',());C=E['C']
    if c.role=='shed' and min(w,d)>5.2:c.role='ware'
    if w*d<3:return
    if k=='silo':r=min(w,d)/2;f.cyl('bal',(0,0,-2),(0,0,6.5),r,20);f.cyl('rim',(0,0,6.5),(0,0,6.5+r*.7),r*1.06,20,.1);return
    if k=='lighthouse':return lighthouse(E,f,q)
    if k=='kiln':f.ball('st0',(0,0,0),min(w,d)/2,.95,16);f.box('dark',-.5,d/2-.7,0,.5,d/2+.02,1.1);return
    if k=='greenhouse':f.box('st0',-w/2,-d/2,-1,w/2,d/2,.4);A=min(w,d)/2;ru=w>=d;prism(f,'gls0','gls0',[(-A,1.9),(0,1.9+A*.6),(A,1.9)],max(w,d)/2,ru,c,.02,.04,rim='wh',A=A,zb=1.9);f.box('gls0',-w/2,-d/2,.4,w/2,d/2,1.92);return
    if k=='pdeck' and q['id'] in(17277,17297):import che;(che.deck if q['id']==17277 else che.tower)(E,f,w,d,q,c,**E['C'].__dict__.get('CHE',{}));return
    if k=='pdeck':
        for i in range(3):f.box('bal',-w/2,-d/2,i*3.0-.1 if i else -1,w/2,d/2,i*3.0+.2);[f.box('st0',a*(w/2-.4)-.25,b*(d/2-.4)-.25,i*3,a*(w/2-.4)+.25,b*(d/2-.4)+.25,i*3+3) for a in(-1,1) for b in(-1,1) if i<2]
        return
    if c.role=='canopy':
        for a in np.linspace(-w/2+.2,w/2-.2,max(2,int(w/3.5)+1)):
            for b in(-1,1):f.cyl('woodd',(a,b*(d/2-.2),-.5),(a,b*(d/2-.2),2.9),.1,6)
        g=[(-w/2-.4,d/2+.4,2.8),(w/2+.4,d/2+.4,2.8),(w/2+.4,-d/2-.4,3.5),(-w/2-.4,-d/2-.4,3.5)];f.quad(C.__dict__.get('CAN','ro0'),[(x,y,z+.12) for x,y,z in g]);f.quad('sof',g);return
    if k=='tower' and q['role']!='x':
        z=12 if (q['fl'] or 1)>=5 else 7;W=min(w,d)/2
        for a in(-1,1):
            for b in(-1,1):f.cyl('woodd',(a*W,b*W,-.5),(a*W*.72,b*W*.72,z),.16,6)
        for i in range(4):
            z0,z1=z*i/4,z*(i+1)/4;s0,s1=W*(1-.28*i/4),W*(1-.28*(i+1)/4)
            for a in(-1,1):f.cyl('wood',(-s0,a*s0,z0),(s1,a*s1,z1),.08,5);f.cyl('wood',(a*s0,-s0,z0),(a*s1,s1,z1),.08,5)
        g=E['Fr'](q['x'],q['y'],q['a'],(q['zf'] if q.get('zf') is not None else q['z'])+z);q2=dict(q,w=W*2.0,d=W*2.0,fl=1,kind='house',role='shed');c.role='shed';return C.DRAW(E,g,W*2,W*2,q2,c)
    c.e=0
    if C.DRAW is east:
        c.e=1 if math.cos(f.a)>=0 else -1
        for o in E['HS']:
            if o['id']==q['id'] and o is not q and ((o['x']-q['x'])*f.c+(o['y']-q['y'])*f.s)*c.e>w*.3:c.e=0
    if c.ruin and c.role in('shed','ware','canopy'):return ruined(E,f,w,d,q,c)
    C.DRAW(E,f,w,d,q,c)
    if q.get('step') and q['main'] and not c.sunk:
        t=q['step_at'];n=q['step'];vd=c.__dict__.get('vd',0)
        for dd in(q.get('c').doorc or [t])[:1]:t=dd
        if c.free>=n*.28+.45 or vd:
            for i in range(n):f.box('bal',t-.9,d/2-.1+vd,-(i+1)*.17-.6,t+.9,d/2+(.45 if not vd else .28)+vd+i*.28,-(i+1)*.17)
            c.add('门前台阶',往='街',中=t,级数=n,每级高=.17,踏面=.28,宽=1.8,从离墙=vd)
        else:
            e=1 if t<=0 else -1;y=max(.35,min(1.1,c.free-.1));f.box('bal',t-.8,d/2-.1,-n*.17-.6,t+.8,d/2+y,-.03)
            for i in range(n):x=t+e*(.8+i*.28);f.box('bal',min(x,x+e*.28),d/2-.1,-n*.17-.6,max(x,x+e*.28),d/2+y,-(i+1)*.17)
            c.add('门前台阶',往='右' if e>0 else '左',贴着墙=1,平台=[t-.8,t+.8],级数=n,每级高=.17,踏面=.28,宽=y)
def ruined(E,f,w,d,q,c):        # 没人用的小棚：屋顶塌了一半，草从里面长出来
    ru=w>=d;A,Bb=(d/2,w/2) if ru else (w/2,d/2);R=sec(ru);h=2.0
    f.box('wood',-w/2,-d/2,-1,w/2,-d/2+.12,h);f.box('wood',-w/2,-d/2,-1,-w/2+.12,d/2,h);f.box('wood',w/2-.12,-d/2,-1,w/2,d/2*.2,h*.7);f.box('wood',-w/2,d/2-.12,-1,-w*.1,d/2,h)
    n=max(4,int(Bb*2/.6))
    for i in range(n+1):
        l=-Bb+2*Bb*i/n;[f.cyl('woodd',R(e*(A+.2),l,h-.1),R(0,l,h+A*.8),.05,5) for e in(-1,1) if not(e>0 and i>n*.6)]
        if i<n and (i<n*.55):f.quad('ro0',[R(-A-.2,l,h),R(-A-.2,l+2*Bb/n,h),R(0,l+2*Bb/n,h+A*.8+.08),R(0,l,h+A*.8+.08)])
        if i<n*.3:f.quad('ro0',[R(A+.2,l,h),R(A+.2,l+2*Bb/n,h),R(0,l+2*Bb/n,h+A*.8+.08),R(0,l,h+A*.8+.08)])
    for i in range(9):f.ball(c.R.choice(['lfgd','lfhd']),(c.R.uniform(-w/2,w/2),c.R.uniform(-d/2,d/2+.8),.2),c.R.uniform(.3,.6),.9,7)
def fence(kind):        # 院子边上的矮东西
    def F(E,f,L,z0,z1,ht):
        z=lambda u:z0+(z1-z0)*u/L
        if kind=='pole':        # 横杆
            n=max(1,int(L/1.9))
            for i in range(n+1):u=L*i/n;f.cyl('wood',(u,0,z(u)-.2),(u,0,z(u)+.95),.055,5)
            for h in(.4,.78):f.cyl('wood',(0,0,z0+h),(L,0,z1+h),.04,5)
        elif kind=='bam':
            n=max(1,int(L/.16))
            for i in range(n+1):u=L*i/n;f.cyl('bm%d'%(i%2),(u,0,z(u)-.1),(u,0,z(u)+.85+.06*math.sin(i*1.7)),.05,5)
            f.cyl('bm0',(0,.06,z0+.55),(L,.06,z1+.55),.04,5)
        elif kind=='rope':
            n=max(1,int(L/2.2));[f.cyl('wood',(L*i/n,0,z(L*i/n)-.2),(L*i/n,0,z(L*i/n)+.9),.07,6) for i in range(n+1)]
            for i in range(n):
                P=[(L*(i+t)/n,0,z(L*(i+t)/n)+.8-.9*t*(1-t)) for t in(0,.25,.5,.75,1)];[f.cyl('rp',a,b,.035,4) for a,b in zip(P,P[1:])]
        else:              # 矮墙
            m={'wall':'fw','stone':'st0'}[kind];t=.16;h=min(1.0,ht)
            for s in(-1,1):f.quad(m,[(0,s*t,z0-.4),(L,s*t,z1-.4),(L,s*t,z1+h),(0,s*t,z0+h)])
            f.quad('rim',[(0,-t-.05,z0+h),(L,-t-.05,z1+h),(L,t+.05,z1+h),(0,t+.05,z0+h)]);[f.quad(m,[(u,-t,zz-.4),(u,t,zz-.4),(u,t,zz+h),(u,-t,zz+h)]) for u,zz in((0,z0),(L,z1))];[f.quad('rim',[(0,s*(t+.05),z0+h-.08),(L,s*(t+.05),z1+h-.08),(L,s*(t+.05),z1+h),(0,s*(t+.05),z0+h)]) for s in(-1,1)]
    return F
def hedge(E,f,L,z0,z1,ht):
    n=max(1,round(L/.42));R=random.Random(int(L*100))
    for i in range(n+1):u=L*i/n;E['ball'](R.choice(['lfgd','lfhd','lfgd']),f(u,R.uniform(-.06,.06),z0+(z1-z0)*i/n+.36),R.uniform(.38,.46),1.05,9,.1)

def pine(E,x,y,z,s):          # 杉树、松树：一层一层的尖塔
    R=random.Random(int(x*7+y*3));D=E['dc'](x,y);h=s*R.uniform(8,12.5);n=6 if D<120 else 4;N=9 if D<60 else 7;E['cyl']('woodd',(x,y,z-.3),(x,y,z+h*.3),.2*s,6)
    for i in range(n):
        t=i/n;a=z+h*(.12+.80*t);b=a+h*(.36-.14*t);r=h*.22*(1-t)**.85+.25;ph=R.uniform(0,6);T=[ph+math.tau*k/N for k in range(N+1)];g=lambda t_,rr,zz:(x+math.cos(t_)*rr,y+math.sin(t_)*rr,zz)
        for k in range(N):
            j=.82 if k%2 else 1.08;l=.82 if (k+1)%2 else 1.08;E['face']('pn%d'%(i%2),[g(T[k],r*j,a-.12*r*j),(x,y,b),g(T[k+1],r*l,a-.12*r*l)],None,True);E['face']('pnd',[g(T[k+1],r*l,a-.12*r*l),(x,y,a+.1*r),g(T[k],r*j,a-.12*r*j)],None,True)

import lao
for _k in dir(lao):
    if _k[:2]=='h_':globals()[_k]=getattr(lao,_k)
