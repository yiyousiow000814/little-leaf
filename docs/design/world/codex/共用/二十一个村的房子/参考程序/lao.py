# 另外 21 个小村的房子：一个做法，按每村的 S 变样子（屋顶形状、墙脚、门廊、木架、阁楼……）
import math,random
from zaoxing import FC,B,face,win,door,front,prism,wall,chim,smoke,pick,sec,note,shop,clamp,R2
ONE1={11238,11300,12502,12503,12538,11478,11487,11489,11153}      # 太窄，放不下楼梯又放不下客厅：一层
S0=dict(shape='gable',h=2.8,k=.84,eave=.45,rake=.3,th=.14,fr='wh',sill='wh',sh=None,ws=(.95,1.15),base='st0',zb=.35,rim='rim',walls=['wa0','wa0','wa1','wa2'],roofs=['ro0','ro0','ro1'],chimp=.6,chim='st0',fl2=0)
def quadroof(f,m,Q,th,rim):
    f.quad(m,Q);lo=[(a,b,c-th) for a,b,c in Q];f.quad('sof',lo[::-1])
    for a,b,c,e in zip(Q,Q[1:]+Q[:1],lo,lo[1:]+lo[:1]):f.quad(rim,[c,e,b,a])
def hipR(f,S,m,w,d,z,c,step=0):
    ru=w>=d;A,Bb=(d/2,w/2) if ru else (w/2,d/2);R=sec(ru);o,th,k=S['eave'],S['th'],S['k'];ph=A*k;x,y=A+o,Bb+o;zl=z-o*k+th;rr=max(.05,y-x);top=z+ph+th
    c.roof.append(dict(形='四面斜',檐口=R2(zl-th if step else zl),脊高=R2(top),屋脊='左右' if ru else '前后',脊半长=R2(rr),伸出=o,厚=th,料=m,**(dict(台阶=step) if step else {})))
    if step:
        zt=z-.05
        for i in range(step):
            t=i/step;a=x*(1-t)+.12;b=max(.2,y-x*t+.12);p,q=R(-a,-b,0),R(a,b,0);f.box(m,min(p[0],q[0]),min(p[1],q[1]),zt+ph*t,max(p[0],q[0]),max(p[1],q[1]),zt+ph*(t+1/step)+.02)
        return zt+ph
    T1,T2=R(0,-rr,top),R(0,rr,top)
    for e in(-1,1):quadroof(f,m,[R(e*x,-y,zl),R(e*x,y,zl),T2,T1],th,S['rim']);quadroof(f,m,[R(-x,e*y,zl),R(x,e*y,zl),T2 if e>0 else T1],th,S['rim'])
    return top
def halfR(f,S,m,wm,w,d,z,ru,c):
    A,Bb=(d/2,w/2) if ru else (w/2,d/2);R=sec(ru);o,th,k=S['eave'],S['th'],S['k'];cut=.42;ph=A*k;y=Bb+S['rake'];x=A*cut;zc=z+ph*(1-cut);zt=z+ph+th
    c.roof.append(dict(形='两头切角的两面斜',截面=[[R2(-A-o),R2(z-o*k)],[0,R2(z+ph)],[R2(A+o),R2(z-o*k)]],屋脊='左右' if ru else '前后',半长=R2(Bb),两头伸出=S['rake'],切角从=R2(zc),切角往里=R2(x*1.1),厚=th,料=m))
    for e in(-1,1):
        f.quad(wm,[R(-A,e*Bb,z-.02),R(A,e*Bb,z-.02),R(x,e*Bb,zc),R(-x,e*Bb,zc)]);quadroof(f,m,[R(e*(A+o),-y,z-o*k+th),R(e*(A+o),y,z-o*k+th),R(e*x,y,zc+th),R(0,y-x*1.1,zt),R(0,-y+x*1.1,zt),R(e*x,-y,zc+th)],th,S['rim']);quadroof(f,m,[R(-x,e*y,zc+th),R(x,e*y,zc+th),R(0,e*(y-x*1.1),zt)],th,S['rim'])
    return zt
def roof(f,S,m,wm,w,d,z,ru,c,shape):
    A,Bb=(d/2,w/2) if ru else (w/2,d/2);o,k,th=S['eave'],S['k'],S['th']
    if shape in('gable','front'):
        pr=[(-A-o,z-o*k),(0,z+A*k),(A+o,z-o*k)];prism(f,m,wm,pr,Bb,ru,c,S['rake'],th,rim=S['rim'],A=A,zb=z-.02);return z+A*k+th
    if shape=='gambrel':
        x1=A*.62;z1=z+A*.62;z2=z1+x1*.42;pr=[(-A-o,z-o*1.5),(-x1,z1),(0,z2),(x1,z1),(A+o,z-o*1.5)];prism(f,m,wm,pr,Bb,ru,c,S['rake'],th,rim=S['rim'],A=A,zb=z-.02);return z2+th
    if shape=='shed':
        hi=z+d*k;prism(f,m,wm,[(-d/2-o*.6,hi+o*.6*k),(d/2+o,z-o*k)],w/2,True,c,S['rake'],th,rim=S['rim'],A=d/2,zb=z-.02);f.box(wm,-w/2,-d/2,z-.02,w/2,-d/2+.05,hi);return hi+th
    if shape=='hip':return hipR(f,S,m,w,d,z,c)
    if shape=='step':return hipR(f,S,m,w,d,z,c,7)
    if shape=='half':return halfR(f,S,m,wm,w,d,z,ru,c)
    if shape=='flat':
        hw,hd=w/2,d/2;c.roof.append(dict(截面=[[R2(-hd),R2(z+.12)],[R2(hd),R2(z+.12)]],屋脊='左右',半长=R2(hw),两头伸出=0,厚=.12,料=wm));f.box(wm,-hw,-hd,z,hw,hd,z+.12);t=.3;c.add('屋顶矮墙',高=.75,厚=t,离屋顶=0)
        for a in((-hw,-hd,hw,-hd+t),(-hw,hd-t,hw,hd),(-hw,-hd,-hw+t,hd),(hw-t,-hd,hw,hd)):f.box(wm,a[0]-.02,a[1]-.02,z,a[2]+.02,a[3]+.02,z+.75);f.box('wh',a[0]-.06,a[1]-.06,z+.75,a[2]+.06,a[3]+.06,z+.83)
        return z+.8
def tuft(f,S,A,Bb,ru,zf,c,n):
    R=sec(ru)
    for i in range(n):s=c.R.uniform(-1,1)*A;l=c.R.uniform(-1,1)*Bb;f.ball(c.R.choice(['ro0','ro1','ro2']),R(s,l,zf(s)+S['th']-.06),c.R.uniform(.2,.5),.24,8)
def old(E,f,w,d,q,c,S):
    S=dict(S0,**S);hw,hd=w/2,d/2;main=q['main'];role=c.role;wm=pick(S['walls'],q['r']);rm=pick(S['roofs'],q['r2']);dm=pick(['dr0','dr1','dr2'],q['r2']*.77+.1);sh=S['sh'] if role!='ware' else None;base=pick(S['bases'],q['r2']) if S.get('bases') else S['base'];ru=q['ru'];shape=S['shape']
    if role=='shed':
        S2=dict(S,k=min(S['k'],.7),eave=.2,rake=.15,th=min(S['th'],.2));sm=S.get('shedw','wood');f.box(sm,-hw,-hd,-1.2,hw,hd,2.0);roof(f,S2,rm if shape not in('flat','dome') else 'wood',sm,w,d,2.0,w>=d,c,'gable' if shape not in('flat','dome') else 'shed') if shape not in('flat','dome') else f.box('woodd',-hw-.15,-hd-.15,2.0,hw+.15,hd+.15,2.12);door(f,FC('f',hw,hd),0,c,'dr0',.9,1.8);return
    if role=='canopy':return
    fl=q['fl'] if role!='wing' else 1
    if role=='home' and main and w>5.6 and q['id'] not in ONE1 and q['kind'] in('house','machiya','cabin','adobe','hut','chalet') and shape not in('dome','aframe'):fl=max(fl,2 if q['r']<S['fl2'] else 1)
    if shape in('dome','aframe') and role!='ware':fl=min(fl,1)
    if shape=='dome':return dome(E,f,w,d,q,c,S,wm,dm,base)
    if shape=='aframe':return aframe(E,f,w,d,q,c,S,wm,rm,dm,base)
    fronted=S.get('front') and main and role!='ware';ru=False if fronted else ru
    if role=='ware' and S.get('warew'):wm=S['warew']
    h=S['h']+(.4 if role in('ware','shop') else 0)-(.15 if role=='wing' and S['h']>2.5 else 0);H=h+(fl-1)*2.6;zb=S['zb']
    if S.get('raise_') and base=='woodd' and role in('home','wing'):       # 架在木柱上
        zb=0;f.box(wm,-hw,-hd,0,hw,hd,H);f.box('wood',-hw-.06,-hd-.06,-.2,hw+.06,hd+.06,.04);f.box('dark',-hw+.5,-hd+.5,-3,hw-.5,hd-.5,-.2);n=max(1,round(w/2.2));m=max(1,round(d/2.6));c.add('架在木柱上',柱距=[w/n,d/m],柱粗=.3)
        for i in range(n+1):
            for j in range(m+1):
                if 0<i<n and 0<j<m:continue
                u=-hw+.17+(w-.34)*i/n;y=-hd+.17+(d-.34)*j/m;f.box('woodd',u-.15,y-.15,-3,u+.15,y+.15,-.2)
    else:wall(f,wm,w,d,H,base,zb)
    if S.get('upper') and fl>1:f.box(S['upper'],-hw-.1,-hd-.1,h,hw+.1,hd+.1,H)
    gm=S['upper'] if S.get('upper') and main else wm
    if S.get('corner'):
        for a in(-1,1):
            for b in(-1,1):
                for i in range(int(H/.42)):
                    l=.34 if i%2 else .2;z=zb+i*.42;z+.4<H and f.box(S['corner'],min(a*(hw+.03),a*(hw-l)),min(b*(hd+.03),b*(hd-l)),z,max(a*(hw+.03),a*(hw-l)),max(b*(hd+.03),b*(hd-l)),z+.38)
    if S.get('frame') and c.mid2:
        m=S['frame'];c.add('外墙木架',间隔=1.6,木宽=.16)
        for s,l in(('f',hw),('b',hw),('l',hd),('r',hd)):
            P=FC(s,hw,hd);n=max(2,round(2*l/1.6))
            for i in range(n+1):t=-l+2*l*i/n;B(f,P,m,t-.08,-.01,zb,t+.08,.035,H)
            for z in[zb+.08,H-.1]+[h+j*2.6 for j in range(fl-1)]:B(f,P,m,-l,-.01,z-.09,l,.045,z+.09)
            if n>=3:
                for e in(-1,1):a=e*l;b=e*(l-2*l/n);f.cyl(m,(*P(a,.02),H-.2),(*P(b,.02),zb+.2),.06,4)
    zr0=H
    if S.get('loft') and main and role=='home' and w>5:
        zr0=H+.95;c.add('晾茶的矮阁楼',底=H,高=.95,木条间隔=.2,木条宽=.09);f.box('dark',-hw+.12,-hd+.12,H,hw-.12,hd-.12,zr0);f.box('woodd',-hw-.04,-hd-.04,H-.08,hw+.04,hd+.04,H+.06);f.box('woodd',-hw-.04,-hd-.04,zr0-.12,hw+.04,hd+.04,zr0)
        if c.mid2:
            for s,l in(('f',hw),('b',hw),('l',hd),('r',hd)):
                P=FC(s,hw,hd);n=int(2*l/(.2 if c.mid else .45))
                for i in range(n+1):t=-l+2*l*i/n;B(f,P,'wood',t-.045,-.06,H,t+.045,0,zr0)
    sp=S.get('wareshape',shape) if role=='ware' else shape;jw=.2 if S.get('upper') and fl>1 else 0;zr=roof(f,S,rm,gm,w+jw,d+jw,zr0,ru,c,sp)
    A,Bb=(hd,hw) if ru else (hw,hd);R=sec(ru);zs=lambda s:zr0+(A-abs(s))*S['k']
    if S.get('sod') and c.mid and sp=='gable':c.add('屋顶长草',厚=S['th']);tuft(f,S,A,Bb,ru,zs,c,int(w*d*S['sod']))
    if S.get('para') and sp=='gable' and role!='ware':
        c.add('山墙高出屋顶',高=S['para'],厚=.28)
        for y in(-1,1):
            for e in(-1,1):
                a=[R(e*(A+.12),y*(Bb-.12),zr0-.1),R(e*(A+.12),y*(Bb+.16),zr0-.1),R(0,y*(Bb+.16),zr0+A*S['k']),R(0,y*(Bb-.12),zr0+A*S['k'])];t=[(x,yy,z+S['para']) for x,yy,z in a];f.quad('wh',t)
                for i in range(4):j=(i+1)%4;f.quad(gm,[a[i],a[j],t[j],t[i]])
    if S.get('stones') and c.mid2 and sp=='gable':
        c.add('屋檐压石头',间隔=.9,大小=[.24,.4])
        for e in(-1,1):
            for i in range(int(Bb*2/.9)):s=e*(A+S['eave']*.4)*c.R.choice([1,1,.55]);f.ball('peb',R(s,-Bb+.5+i*.9+c.R.uniform(-.2,.2),zs(s)+S['th']+.05),c.R.uniform(.12,.2),.65,7)
    if S['chim'] and main and role!='ware' and q['r']<S['chimp'] and sp!='flat' and not c.ruin:
        u,v=((hw-.55)*(1 if q['r2']<.5 else -1),-hd*.35 if ru else 0) if ru else (hw*.4,-hd+.8);chim(f,S['chim'],u,v,H-.2,max(zr-(0 if abs(v if ru else u)<.5 else .3),zs(v if ru else u)+.9)+.45,.36,c);smoke(E,f,(u,v,zr+.6),c)
    # 门窗
    old_put=c.put;N=[]
    def put(ff,P,t,z,ww,hh,kind,k,m):N.append((ff,P,t,z,ww,hh,kind));old_put(ff,P,t,z,ww,hh,kind,k,m)
    c.put=put;g=f;w1,d1=w,d
    dt=front(E,f,w,d,H,q,c,dm if role!='ware' else S.get('wared',dm),S['ws'],fr=S['fr'],sill=S['sill'],sh=sh,fl=fl,h2=2.6)
    c.put=old_put
    if S.get('lintel') and c.mid:
        for ff,P,t,z,ww,hh,kind in N:B(ff,P,S['lintel'],t-ww/2-.24,0,z+hh+.1,t+ww/2+.24,.07,z+hh+.36)
    if S.get('attic') and c.mid2 and role!='ware' and zr-zr0>1.9 and sp in('gable','half','gambrel'):
        hs=2 if sp=='gambrel' and zr-zr0>4.4 else 1
        for s in(('l','r') if ru else ('f','b')):
            for i in range(hs):win(f,FC(s,hw+jw/2,hd+jw/2),0,zr0+.35+i*2.2,.75,min(1.0,(zr-zr0)*.36),c,'rect',S['fr'],sill=S['sill'])
    vd=0
    if S.get('ver') and main and role=='home' and not c.ruin:       # 前面的门廊，前面不够就变窄或不做
        n=q.get('step',0);vd=min(S['ver'],c.free-n*.28-.35)
        if vd<1.1 or c.sunk:vd=0
        else:
            c.vd=vd;zt=S['h']-.25;c.add('门廊',深=vd,檐高=[zt-.22,zt+.32],栏高=.8,柱数=max(2,int(w/2.6))+1);f.box('wood',-hw,hd,-.14,hw,hd+vd,.0);n=max(2,int(w/2.6))
            for a in range(n+1):
                u=-hw+.12+(w-.24)*a/n
                if abs(u-dt)<.75:continue
                f.box(S['fr'],u-.07,hd+vd-.17,0,u+.07,hd+vd-.03,zt-.25)
            f.box(base,-hw-.03,hd-.1,-2,hw+.03,hd+vd-.04,-.14)
            quadroof(f,rm,[(-hw-.2,hd-.02,zt+.32),(hw+.2,hd-.02,zt+.32),(hw+.2,hd+vd+.3,zt-.22),(-hw-.2,hd+vd+.3,zt-.22)],.07,S['fr'])
            for e in(-1,1):
                a,b=(-hw+.1,dt-.8) if e<0 else (dt+.8,hw-.1)
                if b-a<.4:continue
                f.box(S['fr'],a,hd+vd-.14,.78,b,hd+vd-.06,.86)
                if c.mid:[f.box(S['fr'],a+i*.35,hd+vd-.12,0,a+i*.35+.04,hd+vd-.08,.8) for i in range(int((b-a)/.35)+1)]
    if S.get('balc') and main and fl>1 and c.free>1.75 and role=='home':
        c.add('楼上阳台',左右=[-w*.42,w*.42],伸出=1.35,高=h,栏高=.95)
        for t in(-w*.36,w*.36):abs(t-dt)>.7 and f.cyl('woodd',(t,hd+1.25,-.5),(t,hd+1.25,h-.05),.08,6)
        f.box('wood',-w*.42,hd,h-.1,w*.42,hd+1.35,h+.02);f.box('woodd',-w*.42,hd+1.28,h+.9,w*.42,hd+1.35,h+.98)
        for e in(-1,1):f.box('woodd',e*w*.42-.04,hd,h+.9,e*w*.42+.04,hd+1.35,h+.98)
        if c.mid:
            for i in range(int(w*.84/.22)+1):u=-w*.42+i*.22;f.box('woodd',u-.025,hd+1.29,h,u+.025,hd+1.34,h+.92)
        c.balc=1
    if S.get('perg') and main and q['r']<.6 and role=='home' and c.free>2.6 and not c.ruin:
        z=2.5;D=2.2;c.add('葡萄架',中=dt,宽=4.4,深=D,高=z);a0,a1=clamp(dt-2.2,-hw,hw-2),clamp(dt+2.2,-hw+2,hw)
        for u in(a0+.2,a1-.2):f.cyl('woodd',(u,hd+D,-.5),(u,hd+D,z),.08,6)
        for v in(.15,1.1,D):f.cyl('woodd',(a0,hd+v,z),(a1,hd+v,z+.02),.05,6)
        for i in range(8):u=a0+.1+i*(a1-a0-.2)/7;f.cyl('wood',(u,hd,z+.08),(u,hd+D+.3,z+.08),.035,5)
        if c.mid:[f.ball(c.R.choice(['lfgd','lfhd']),(c.R.uniform(a0,a1),hd+c.R.uniform(.1,D+.2),z+c.R.uniform(.05,.25)),c.R.uniform(.14,.27),.55,7) for _ in range(60)]
    if S.get('stair') and main and role=='home' and w>6 and q['r']<.7 and fl==1:
        n=math.ceil((H+.12)/.2);e=1 if dt<0 else -1;x0=e*hw;P=FC('r' if e>0 else 'l',hw,hd);L=n*.26
        if d>L+.6 and all(c.ask(f,P,t,.2,.9,1.8,'梯') for t in(-hd+.6,0,hd-.6)) and not any(k[6]=='窗' and k[1](0,0)[0]*e>hw-.05 and abs(k[1](0,0)[1])<.1 for k in N[:0]):
            c.add('上屋顶的外楼梯',在='右' if e>0 else '左',宽=.95,级数=n,每级高=(H+.12)/n,踏面=.26,从离门面=.3)
            for i in range(n):y=hd-.3-(i+1)*.26;f.box(wm,min(x0,x0+e*.95),y,-1,max(x0,x0+e*.95),y+.27,(i+1)*(H+.12)/n)
            c.stair=1
    if S.get('shade') and main and q['r2']<.5 and w>6 and fl==1:
        a,b=-hw*.6,hw*.1;c.add('屋顶凉棚',左右=[a,b],前后=[-hd*.7,hd*.45],高=2.3)
        for u in(a,b):
            for v in(-hd*.6,hd*.35):f.cyl('woodd',(u,v,H),(u,v,H+2.3),.06,6)
        for i in range(14):v=-hd*.7+i*(hd*1.15)/13;f.box('wood',a-.3,v-.05,H+2.3,b+.3,v+.06,H+2.36)
    if S.get('hoist') and main and not ru and sp=='gable' and role!='ware':
        c.add('吊货的横木',高=zr-1.1,伸出=1.0);f.box('woodd',-.08,hd,zr-1.1,.08,hd+1.0,zr-.95);f.cyl('rp',(0,hd+.85,zr-1.1),(0,hd+.85,zr-2.2),.025,5);f.box('brs',-.07,hd+.78,zr-2.35,.07,hd+.92,zr-2.2)
    if S.get('extra'):S['extra'](E,f,w,d,q,c,S,dt,vd,H,zr)
def panes(f,P,t,z,c,k=.8,m='wa0'):
    if not win(f,P,t,z,k,k,c,'rect',m,mul=False):return
    if c.mid:
        for i,(x,y) in enumerate(((-1,-1),(1,-1),(-1,1),(1,1))):a=t+x*k*.24;b=z+k/2+y*k*.24;B(f,P,c.R.choice(['g1','g1','g2','g3','g4']),a-k*.2,.05,b-k*.2,a+k*.2,.1,b+k*.2)
def dome(E,f,w,d,q,c,S,wm,dm,base):       # 土圆顶
    hw,hd=w/2,d/2;main=q['main'];ware=c.role=='ware';h=3.2 if ware or min(w,d)>9 else S['h'];wall(f,wm,w,d,h,base,.4);f.box(wm,-hw-.07,-hd-.07,h-.16,hw+.07,hd+.07,h+.03);ru=w>=d;a,b=(w,d) if ru else (d,w);m=max(1,round(b/6.5));n=max(1,round(a/(b/m)));r=min(a/n,b/m)/2*.95;kk=[]
    k=.72 if r>2.6 else .95;c.lev=[0,h];c.roof.append(dict(形='圆顶',个数=[n,m],屋脊='左右' if ru else '前后',半径=R2(r),压扁=k,从=h,料=wm,厚=.22))
    for i in range(n):
        for j in range(m):
            u=-a/2+(i+.5)*a/n;v=-b/2+(j+.5)*b/m;x,y=(u,v) if ru else (v,u);f.ball(wm,(x,y,h-.05),r,k,22);f.cyl(base,(x,y,h-.1+r*k-.06),(x,y,h+r*k+.14),.17,8,.1)
    if not c.mid2:return
    P=FC('f',hw,hd);dt=clamp(q['dt'],-hw+.8,hw-.8) if q.get('dt') is not None else 0
    if ware:
        W=min(2.6,w*.4);dt=clamp(dt,-hw+W/2+.3,hw-W/2-.3);door(f,P,dt,c,dm,W,2.6,'woodd','arch');[panes(f,P,dt+e*(W/2+1.2+i*2.6),1.4,c,.8,wm) for i in range(6) for e in(-1,1) if abs(dt+e*(W/2+1.2+i*2.6))<hw-.7]
    elif main:
        door(f,P,dt,c,dm,1.05,2.15,'woodd','arch');ns=max(2,round(w/2.8))
        for i in range(ns):
            t=(i-(ns-1)/2)*w/ns
            if abs(t-dt)<1.2 or abs(t)>hw-.6:continue
            if c.role=='shop' and t>dt:shop(E,f,P,t,min(1.9,(abs(t-dt)-.8)*2,(hw-abs(t)-.15)*2),c,'woodd')
            else:panes(f,P,t,1.05,c,.9,wm)
        f.box(base,dt-.75,hd-.05,2.4,dt+.75,hd+.12,2.52)
    elif w>2.4:panes(f,P,0,1.05,c,.9,wm)
    for s,l in(('b',w),('l',d),('r',d)):
        ns=max(1,round(l/3.4));[panes(f,FC(s,hw,hd),(i-(ns-1)/2)*l/ns,1.05,c,.9,wm) for i in range(ns)]
def aframe(E,f,w,d,q,c,S,wm,rm,dm,base):       # 尖顶屋：屋顶落到膝盖高，旁边开老虎窗
    main=q['main'];ware=c.role=='ware';fr=(main and w<13) or d>=w;ru=not fr;A,Bb=(w/2,d/2) if fr else (d/2,w/2);R=sec(ru);hw,hd=w/2,d/2;h0=.7;k=min(1.75,8.4/A/1.);k=min(1.75,max(1.15,7.6/A));top=h0+A*k;o=.3
    f.box(base,-hw-.1,-hd-.1,-3,hw+.1,hd+.1,.12);f.box(wm,-hw,-hd,.0,hw,hd,h0);pr=[(-A-o,h0-o*k),(0,top),(A+o,h0-o*k)];prism(f,rm,wm,pr,Bb,ru,c,.5,S['th'],rim=S['rim'],A=A,zb=h0-.02);c.lev=[0,top];c.add('屋顶长青苔',厚=S['th'])
    zs=lambda s:h0+(A-abs(s))*k;half=lambda z:A-(z-h0)/k
    if c.mid:tuft(f,S,A,Bb,ru,zs,c,int(w*d*.35))
    if main and not ware and q['r']<S['chimp']:u,v=R(A*.4,-Bb*.45,0)[:2];chim(f,S['chim'],u,v,1.5,top+.35,.34,c);smoke(E,f,(u,v,top+.5),c)
    if not c.mid2:return
    for s in(('f','b') if fr else ('l','r')):
        P=FC(s,hw,hd);T=min(half(2.45)-.62,99);dt=0
        if s=='f' and main:
            dt=clamp(q.get('dt') or 0,-T,T)
            if ware:door(f,P,0 if abs(q.get('dt') or 0)<T else dt,c,dm,min(3,A*.9),2.4,S['fr'])
            else:
                door(f,P,dt,c,dm,1.0,2.15,S['fr'])
                for e in(-1,1):
                    a=dt+e*.72;b=e*(half(2.15)-.16);ww=min(1.6,abs(b-a)-.15) if (b-a)*e>0 else 0
                    if ww>.6:
                        t=(a+b)/2
                        if c.role=='shop' and ww>1.1:shop(E,f,P,t,min(ww,1.7),c,S['fr'])
                        else:win(f,P,t,.8,ww,1.25,c,'rect',S['fr'],sill=S['sill'])
        elif not c.part or s!='f':win(f,P,0,.8,min(1.6,A*.7),1.25,c,'rect',S['fr'],sill=S['sill'])
        z=3.0
        if half(z+1.35)>.5:win(f,P,0,z,min(1.7,half(z+1.35)*1.7),1.3,c,'rect',S['fr'],sill=S['sill'])
    if not fr and main:       # 门在屋檐这一边：门口也做一个老虎窗
        dt=clamp(q.get('dt') or 0,-hw+.8,hw-.8)
        if ware:dorm(f,'f',hw,hd,dt,2.6,2.75,h0,k,rm,wm,S);door(f,FC('f',hw,hd),dt,c,dm,2.4,2.4,S['fr'])
        else:dorm(f,'f',hw,hd,dt,1.5,2.5,h0,k,rm,wm,S);door(f,FC('f',hw,hd),dt,c,dm,1.0,2.15,S['fr'])
        c.add('门上的老虎窗',中=dt,宽=1.5 if not ware else 2.6,檐高=2.5 if not ware else 2.75)
    for s in(('l','r') if fr else ('f','b')):
        P=FC(s,hw,hd);l=d if fr else w;n=max(1,round((l-1)/3.3))
        for i in range(n):
            t=(i-(n-1)/2)*(l-.6)/n
            if s=='f' and main and abs(t-dt)<(1.75 if not ware else 2.6):continue
            if win(f,P,t,.95,1.1,1.15,c,'rect',S['fr']):dorm(f,s,hw,hd,t,1.5,2.4,h0,k,rm,wm,S);win(f,P,t,.95,1.1,1.15,NC(c),'rect',S['fr']);c.add('老虎窗',面={'f':'S','b':'N','l':'W','r':'E'}[s],中=t,宽=1.5,檐高=2.4)
class NC:       # 只画，不再记
    def __init__(s,c):s.__dict__.update(c.__dict__);s.ask=lambda *a:True;s.put=lambda *a:None;s.lit=c.lit
def dorm(f,s,hw,hd,t,ww,z1,h0,k,rm,wm,S):
    P=FC(s,hw,hd);dp=(z1-h0)/k;B(f,P,wm,t-ww/2,-.02,h0-.1,t+ww/2,.02,z1)
    for e in(-1,1):
        u=t+e*ww/2;f.quad(wm,[(*P(u,.0),h0-.05),(*P(u,-dp),z1),(*P(u,.0),z1)])
    dd=dp+.25*k/k+.3;Q=[(*P(t-ww/2-.2,.35),z1-.02),(*P(t+ww/2+.2,.35),z1-.02),(*P(t+ww/2+.2,-dd),z1+.42),(*P(t-ww/2-.2,-dd),z1+.42)];quadroof(f,rm,Q,.12,S['rim'])
    for e in(-1,1):u=t+e*ww/2;f.quad(wm,[(*P(u,0),z1-.05),(*P(u,-dd),z1-.05),(*P(u,-dd),z1+.36),(*P(u,0),z1+.02)])
    f.quad(wm,[(*P(t-ww/2,0),z1-.05),(*P(t+ww/2,0),z1-.05),(*P(t+ww/2,0),z1+.05),(*P(t-ww/2,0),z1+.05)])
# ——— 每村
SV=dict(
 渡口村=dict(k=1.0,eave=.7,rake=.45,frame='fr',fr='fr',sill='fr',rim='fr',ws=(.95,1.1),zb=.12,h=2.75,fl2=.3,attic=1,chimp=.8,raise_=.85),
 落羽村=dict(shape='half',k=1.25,h=2.55,eave=.5,rake=.3,sh='bls',rim='wh',attic=1,ws=(.95,1.1)),
 桥头村=dict(k=.95,eave=.15,rake=.05,lintel='cr',corner='cr',rim='cr',fr='wh',sill='cr',fl2=.35,ws=(.85,1.15),chim='wa1',chimp=1.1,attic=1),
 东岔口=dict(shape='hip',k=.55,eave=.75,h=3.0,ver=1.9,fr='woodd',sill='woodd',rim='woodd',sh='dr0',ws=(.95,1.3),fl2=.4,chimp=.4),
 湖尾村=dict(k=1.0,eave=.8,rake=.7,h=2.65,ver=1.7,fr='woodd',sill='woodd',rim='woodd',base='st0',raise_=.51,attic=1,ws=(1.0,1.1),chimp=.7),
 南麦村=dict(shape='gambrel',h=2.6,eave=.25,rake=.35,warew='bn',wared='wh',shedw='bn',rim='wh',ws=(.95,1.15),attic=1,chim='wa1'),
 盐湾=dict(shape='flat',h=2.95,ws=(.75,.95),fr='woodd',sill=None,base='st0',zb=.6,stair=1,shade=1,fl2=.1,chim=None,shedw='wa3'),
 石滩=dict(k=.72,eave=.5,rake=.3,stones=1,h=2.55,ws=(.85,.95),rim='woodd',base='wa1',chim='wa1',chimp=.95,attic=1),
 茶坡=dict(k=.62,eave=1.05,rake=.7,loft=1,h=2.7,fr='woodd',sill='woodd',rim='woodd',zb=.5,chimp=.3),
 青榄村=dict(shape='shed',k=.24,eave=.35,rake=.2,h=2.7,perg=1,fl2=.16,sh='dr0',fr='woodd',sill='wa2',rim='woodd',chim='wa1',chimp=.5,ws=(.85,1.15),base='wa1'),
 海门村=dict(k=.84,eave=.2,rake=.1,lintel='cr',rim='wh',fl2=.45,chim='wa2',chimp=1.1,ws=(.95,1.3),attic=1),
 西湾村=dict(k=1.24,eave=.2,rake=.15,front=1,hoist=1,rim='wh',fl2=.4,chim='bk',chimp=.7,attic=1,ws=(.9,1.15),zb=.45),
 长滩村=dict(shape='hip',k=.6,eave=.5,h=2.9,ver=2.0,raise_=.51,base='woodd',rim='wh',chim=None,ws=(1.0,1.35)),
 盐田村=dict(shape='step',k=.7,eave=.3,h=2.95,sh='gns',corner=None,ws=(.9,1.3),fl2=.22,chim='wh',chimp=.55,base='wh'),
 鹭湾村=dict(shape='half',k=1.05,eave=.75,rake=.45,th=.38,h=2.6,rim='ro1',ws=(1.0,1.0),chimp=.8,attic=1),
 半山驿=dict(k=.66,eave=.8,rake=.75,front=1,upper='bd0',balc=1,fl2=.55,h=2.7,fr='woodd',sill='woodd',rim='woodd',ws=(.9,1.05),chim='wa1',chimp=.85,zb=.2),
 南灯村=dict(k=.68,eave=.3,rake=.02,para=.34,zb=.95,bases=['b0','b0','b1','b2','b3'],rim='wh',fl2=.08,chim='wa1',chimp=.9,ws=(.9,1.1)),
 风草村=dict(k=.72,eave=.35,rake=.15,th=.36,sod=.4,rim='ro2',h=2.5,zb=.1,ws=(.85,.9),chim='wa1',chimp=1.1,shedw='wa1',attic=1),
 风沙驿=dict(shape='dome',h=2.55,base='b0',shedw='wa1',chim=None),
 苔径口=dict(shape='aframe',th=.3,rim='woodd',fr='wood',sill='wood',chimp=.8),
 椰影岛=dict(shape='hip',k=1.2,eave=.9,th=.26,h=2.55,ver=1.8,raise_=1.02,base='woodd',fr='woodd',sill='woodd',rim='ro1',sh='wood',chim=None,ws=(1.1,1.05)))
PY=dict(渡口村='dukou',落羽村='luoyu',桥头村='qiaotou',东岔口='dongcha',湖尾村='huwei',南麦村='nanmai',盐湾='yanwan',石滩='shitan',茶坡='chapo',青榄村='qinglan',海门村='haimen',西湾村='xiwan',长滩村='changtan',盐田村='yantian',鹭湾村='luwan',半山驿='banshan',南灯村='nandeng',风草村='fengcao',风沙驿='fengsha',苔径口='taijing',椰影岛='yeying')
for _v,_n in PY.items():globals()['h_'+_n]=(lambda S:lambda E,f,w,d,q,c:old(E,f,w,d,q,c,S))(SV[_v])
