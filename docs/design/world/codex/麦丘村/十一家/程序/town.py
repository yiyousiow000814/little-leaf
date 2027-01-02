# 任何一段街道：地面照 town_ground.py，房子按设计数字搭（四面都有窗、门、檐、石脚）
_h=open('/tmp/w/head.py').read()
from rload import *
exec(open('/tmp/w/scn.py').read().replace("exec(open('/tmp/w/head.py').read()","exec(open('/tmp/w/head.py').read().replace('tz=.985','tz=.985 if HH>1.4 else HH*.66')"))
from base import load
L,G,(CA,SA)=rload(TOWN,*DIR)
def RT(dx,dz):x,y=dx,-dz;return (x*CA+y*SA,-x*SA+y*CA)   # 东、南 -> 往前、往左
exec(open('/tmp/w/town_ground.py').read())
exec(open('/tmp/w/leaf_in.py').read().split('# ---- 864')[0])
OAK_=lin('a98c69');GUT=lin('8b9598')
HS={b['编号']:b for b in json.load(open(HOUSES))};NW=json.load(open(f'/mnt/project-files/story/窗户重做/新窗/{ZONE}.json'))
hexc=lambda t,d='efe5d0':(re_.search(r'#([0-9a-f]{6})',str(t)) or [0,d])[1]
import re as re_
# ---------- 房间：离灯近的地方亮 ----------
def gmat(name,k,tint):
    n=N_('glow');n.m.name='glow';q=n.n('ShaderNodeVectorMath',operation='MULTIPLY');n.link(n.col.outputs[0],q.inputs[0]);q.inputs[1].default_value=tint;n.link(q.outputs[0],n.b.inputs['Emission Color']);n.b.inputs['Emission Strength'].default_value=k;MT[name]=n.out((0,0,0),1.)
gmat('gl_room',1.,(1.,.82,.50));gmat('gl_cur',1.,(1.,.76,.44));gmat('gl_dim',.55,(.95,.72,.45))
def grid(P0,U_,V_,n,m,col,lamp_,k):
    P=[];C=[]
    for i in range(n+1):
        for j in range(m+1):
            p=np.array(P0)+np.array(U_)*i/n+np.array(V_)*j/m;P.append(p);d=np.linalg.norm(p-np.array(lamp_));C.append(np.array(col)*(.42+k*math.exp(-(d/1.15)**2)))
    F=[(i*(m+1)+j,(i+1)*(m+1)+j,(i+1)*(m+1)+j+1,i*(m+1)+j+1) for i in range(n) for j in range(m)];return P,F,C
def roomobs(w,h,lit,seed):
    r=np.random.default_rng(seed);x=w/2+.55;a,b=-.6,h+.5;d=2.1;y0=.34;lp=(r.uniform(-.25,.25),1.3,h*.80);wc=lin(('f3e3c0','e9dcc4','f0dcb8','e2d8c0')[seed%4]);k=.75 if lit else .16;mt='gl_room' if lit==1 else ('gl_dim' if lit==2 else 'plain');out=[];base_=1. if lit else 1.25
    for q in(((-x,d,a),(2*x,0,0),(0,0,b-a)),((-x,y0,a),(0,d-y0,0),(0,0,b-a)),((x,d,a),(0,y0-d,0),(0,0,b-a)),((-x,y0,b),(2*x,0,0),(0,d-y0,0))):
        P,F,C=grid(*q,6,6,np.array(wc)*base_,lp,k);out.append(tris('win_room',P,F,C,mt))
    def flat(x0,x1,z0,z1,y,c,s=1.):out.append(tris('win_room',[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],[(0,1,2,3)],np.array(lin(c))*s*(.9 if lit else .8),mt))
    q=seed%3
    if q==0:
        for z in(.5,.95,1.3):
            flat(-x*.8,x*.55,z,z+.03,d-.05,'8a6442')
            for t in np.arange(-x*.76,x*.5,.09):
                if r.random()<.8:flat(t,t+.06,z+.03,z+r.uniform(.16,.27),d-.06,('b5553f','587c86','d8c48e','7f8f5c','a87a4c')[int(r.integers(5))])
    elif q==1:flat(-.35,.30,h*.42,h*.78,d-.04,'7f5f40');flat(-.29,.24,h*.42+.06,h*.78-.06,d-.05,'a9bf9d')
    else:flat(-x*.9,-x*.2,-.2,h*.66,d-.05,'9c7450');flat(-x*.86,-x*.56,.0,h*.6,d-.06,'b58b60');flat(-x*.52,-x*.24,.0,h*.6,d-.06,'b58b60')
    if lit==1:
        kept=globals()['H'];globals()['H']=Part();lathe((lp[0],lp[1],lp[2]),[(.02,.16),(.06,.13),(.20,.0),(.19,-.01)],lin('fff0c8'),.1,18);tube([(lp[0],lp[1],lp[2]+.9),(lp[0],lp[1],lp[2]+.15)],.008,lin('6b5a44'),0.,6);out+=part('win_lamp',None,{q:'gl_room' for q in('metal','stone','plaster','paint','wood','boards')});globals()['H']=kept
    return out
def curt(w,h,cur,lit):
    k={0:.23,1:.40,2:.30,3:.52}[cur%4];cc=np.array(lin(('efe6d6','e6d6bb','f0e2c4','ead9b8')[cur%4]));out=[]
    for s in(-1,1):
        q=sorted((s*(w/2+.02),s*(w/2-w*k)));p,f=curtain(q[0],q[1],-.02,h+.02,.26,cc);out.append(tris('win_cur',p,f,cc*(1. if lit!=2 else .8),'gl_cur' if lit else 'cloth',smooth=True))
    return out
GLOWROOM[0]='plain';PC={}
def winA(w,h,lit,seed,shc=None,box_=False):
    """小叶镇的白框十字窗"""
    k=('A',w,h,lit,seed%12,shc,box_)
    if k not in PC and w<.72:
        global H
        kept=H;H=Part();wh=lin('eee9dd');sweep(w,h,[(-.10,.004),(-.09,-.010),(-.012,-.010),(0,.0),(0,.10),(0,.168)],(0,0,0),BAND,.25,va=.0);box((w+.20,.20,.06),(0,-.0,-.03),axis=0,col=STONE,bev=.012,kind=.3)
        for s in(-1,1):box((.05,.05,h),(s*(w/2-.025),.11,h/2),axis=2,col=wh,bev=.008,kind=.55)
        for z in(.025,h-.025):box((w,.05,.05),(0,.11,z),axis=0,col=wh,bev=.008,kind=.55)
        box((w,.036,.03),(0,.11,h*.62),axis=0,col=wh,bev=.006,kind=.55);box((.03,.036,h),(0,.11,h/2),axis=2,col=wh,bev=.006,kind=.55)
        o=part('win');H=kept;o.append(tris('win_glass',[(-w/2,.12,0),(w/2,.12,0),(w/2,.12,h),(-w/2,.12,h)],[(0,1,2,3)],(1,1,1),'glass'));o+=roomobs(w,h,lit,seed%12)+curt(w,h,1,lit);[setattr(q,'hide_render',True) for q in o];PC[k]=o
    if k not in PC:o=[q for q in win_proto(w,h,box_,bool(shc),0,0,shc) if not q.name.startswith(('win_room','win_cur'))]+roomobs(w,h,lit,seed%12)+curt(w,h,seed,lit);[setattr(q,'hide_render',True) for q in o];PC[k]=o
    return PC[k]
IRONW=lin('46505e');STN=lin('ddd6c8')
def winB(w,h,lit,seed,shc=None,box_=False):
    """灯河港的高窗：浅石边、铁框，两列三行"""
    global H
    k=('B',w,h,lit,seed%12)
    if k in PC:return PC[k]
    kept=H;H=Part();b=lambda *a,**q:box(*a,**q)
    for s in(-1,1):b((.13,.20,h+.0),(s*(w/2+.06),.055,h/2),axis=2,col=STN,bev=.010,kind=.2)
    b((w+.34,.22,.17),(0,.055,h+.08),axis=0,col=STN,bev=.012,kind=.2);b((w+.38,.32,.10),(0,.0,-.05),axis=0,col=STN,bev=.016,kind=.2)
    y=.11
    for s in(-1,1):b((.05,.055,h),(s*(w/2-.025),y,h/2),axis=2,col=IRONW,bev=.006,kind=.1)
    for z in(.025,h-.025):b((w,.055,.05),(0,y,z),axis=0,col=IRONW,bev=.006,kind=.1)
    b((.032,.045,h),(0,y,h/2),axis=2,col=IRONW,bev=.005,kind=.1);n=3 if h>1 else 2
    for j in range(1,n):b((w,.045,.030),(0,y,h*j/n),axis=0,col=IRONW,bev=.005,kind=.1)
    o=part('win');H=kept;o.append(tris('win_glass',[(-w/2,y+.01,0),(w/2,y+.01,0),(w/2,y+.01,h),(-w/2,y+.01,h)],[(0,1,2,3)],(1,1,1),'glass'));o+=roomobs(w,h,lit,seed%12)+curt(w,h,seed,lit)
    for q in o:q.hide_render=True
    PC[k]=o;return o
# ---------- 砖 ----------
def brickm(name,bw,bh,m,var,uvk=1.):
    n=N_(name);u=n.uv();t=n.n('ShaderNodeTexBrick');n.link(u,t.inputs['Vector']);t.inputs['Scale'].default_value=1.;t.inputs['Brick Width'].default_value=bw;t.inputs['Row Height'].default_value=bh;t.inputs['Mortar Size'].default_value=m;t.inputs['Mortar Smooth'].default_value=.3;t.inputs['Color1'].default_value=(1.-var,)*3+(1,);t.inputs['Color2'].default_value=(1.+var*.4,)*3+(1,);t.inputs['Mortar'].default_value=(1.35,1.38,1.42,1);q=n.n('ShaderNodeVectorMath',operation='MULTIPLY');n.link(n.col.outputs[0],q.inputs[0]);n.link(t.outputs['Color'],q.inputs[1]);MT[name]=n.out(q.outputs[0],.9)
brickm('brick',.24,.085,.010,.20)
def cutwall(name,W,z0,z1,ops,col,mat,tf,top=None,step=.35):
    X=sorted(set(np.round(np.r_[np.linspace(-W/2,W/2,max(2,int(W/step)+1)),[c+s*w/2 for c,b,w,h in ops for s in(-1,1)],[0.]],4)));Z=sorted(set(np.round(np.r_[np.linspace(z0,z1,max(2,int((z1-z0)/step)+1)),[b for c,b,w,h in ops],[b+h for c,b,w,h in ops]],4)));P=[];F=[];U=[];n=len(Z)
    for x in X:
        for z in Z:P.append((x,0,min(z,top(x)) if top else z))
    for i in range(len(X)-1):
        for j in range(n-1):
            cx,cz=(X[i]+X[i+1])/2,(Z[j]+Z[j+1])/2
            if any(abs(cx-c)<w/2 and b<cz<b+h for c,b,w,h in ops):continue
            if top and Z[j]>=max(top(X[i]),top(X[i+1])):continue
            f=(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1);F.append(f);U+=[(P[q][0],P[q][2]) for q in f]
    return tris(name,P,F,col,mat,U,parent=tf)
def clap(W,z0,z1,ops,col,tf,top=None,e=.17):
    """旧船木横板：一条压一条"""
    P=[];F=[];C=[];col=np.array(col);cutwall('clapb',W,z0,z1,ops,col*.7,'plain',tf@M.Translation((0,.02,0)),top,.6)
    for r in range(int((z1-z0)/e)+1):
        a=z0+r*e;b=a+e*1.06;h=W/2
        if top:
            t=(top(0)-b)/max(1e-6,(top(0)-top(W/2))/(W/2)) if top(W/2)<b else W/2;h=min(W/2,t)
        if h<.08:continue
        iv=[(-h,h)]
        for c,ob,w,oh in ops:
            if ob<b-.01 and ob+oh>a+.01:iv=[q for s in iv for q in((s[0],min(s[1],c-w/2)),(max(s[0],c+w/2),s[1])) if q[1]-q[0]>.01]
        for s,t in iv:
            x=s
            while x<t-.005:
                l=min(rng.uniform(1.6,3.4),t-x);l=t-x if t-x-l<.5 else l;x1=x+l-(.004 if x+l<t-.01 else 0);n=len(P);P+=[(x,-.017,a),(x1,-.017,a),(x1,-.007,b),(x,-.007,b),(x,.0,a),(x1,.0,a)];F+=[(n,n+1,n+2,n+3),(n+4,n+5,n+1,n)];c=col*rng.normal(1,.045)*(1+rng.normal(0,.012,3));C+=[c,c*.42];x+=l
    if F:tris('clap',P,F,C,'plaster',parent=tf)
def plinth(W,z0,z1,ops,cols,tf,out=.05,rh=.30,ln=(.38,.85)):
    n=max(1,round((z1-z0)/rh));hh=(z1-z0)/n
    for r in range(n):
        a=z0+r*hh;iv=[(-W/2-.02,W/2+.02)]
        for c,ob,w,oh in ops:
            if ob<a+hh-.03 and ob+oh>a+.03:iv=[q for s in iv for q in((s[0],min(s[1],c-w/2)),(max(s[0],c+w/2),s[1])) if q[1]-q[0]>.03]
        for s,t in iv:
            x=s
            while x<t-.01:
                l=min(rng.uniform(*ln),t-x);l=t-x if t-x-l<ln[0]*.6 else l;box((l-.010,.14,hh-.010),(x+l/2,.07-out+rng.normal(0,.004),a+hh/2),axis=0,col=pk(cols),bev=.018,kind=.2,va=.04);x+=l
# ---------- 瓦 ----------
def slate_tpl(w=.27,Lh=.40,t=.012):
    P=[(sx*w/2*.97,-y,t) for y in(0,Lh) for sx in(-1,1)]+[(sx*w/2*.97,-Lh,0) for sx in(-1,1)];return np.array(P),np.array([(0,2,3,1),(2,4,5,3)])
TILE=(TP,TF);SLATE=slate_tpl()
def rf(tf,x0,y0,x1,y1,ev,rd,axis,eo,go,tc,hip=0,slate=False,tr=None):
    global TP,TF
    TP,TF=SLATE if slate else TILE;sp,ex=(.275,.24) if slate else (.19,.21);w=lambda x,y,z:tuple(tf@V((x,y,z)));up_=.06
    if axis=='u':
        t2=tf@M(((0,1,0,0),(1,0,0,0),(0,0,1,0),(0,0,0,1)));q=(y0,x0,y1,x1);A=lambda x,y,z:w(y,x,z)
        x0,y0,x1,y1=q;fl=True
    else:A=w;fl=False
    m=(x0+x1)/2;hw=(x1-x0)/2;k=(rd-ev)/hw;z0=ev-eo*k+up_;ya,yb=y0-go,y1+go;ra,rb=(y0+hip,y1-hip) if hip else (ya,yb);zr=rd+up_;R_=lambda n,q:roof(n,q if not fl else [q[1],q[0],q[3],q[2]],tc,sp,ex)
    R_('rfa',[A(x0-eo,yb,z0),A(x0-eo,ya,z0),A(m,ra,zr),A(m,rb,zr)]);R_('rfb',[A(x1+eo,ya,z0),A(x1+eo,yb,z0),A(m,rb,zr),A(m,ra,zr)])
    if hip:
        R_('rfc',[A(x0-eo,ya,z0),A(x1+eo,ya,z0),A(m,ra,zr),A(m,ra,zr)]);R_('rfd',[A(x1+eo,yb,z0),A(x0-eo,yb,z0),A(m,rb,zr),A(m,rb,zr)])
        for x in(x0-eo,x1+eo):
            for y,r_ in((ya,ra),(yb,rb)):ridge(np.array(A(x,y,z0))+[0,0,.05],np.array(A(m,r_,zr))+[0,0,.05],tc)
    ridge(A(m,ra-.02,zr+.05),A(m,rb+.02,zr+.05),lin('5d7480') if slate else tc)
    # 檐口：椽头、水槽、落水管
    tc_=tr if tr is not None else lin('85705a')
    B=lambda s,at,ax,**q:box(s if not fl else (s[1],s[0],s[2]),at if not fl else (at[1],at[0],at[2]),axis=ax if not fl else {0:1,1:0,2:2}[ax],**q)
    for s in(-1,1):
        xe=(x0-eo) if s<0 else (x1+eo);xw=x0 if s<0 else x1;n=max(2,int((yb-ya)/.62))
        for i in range(n+1):
            y=ya+.12+(yb-ya-.24)*i/n;sl=math.atan(k);ln=(eo+.10)/math.cos(sl);c0=((xe+xw)/2+s*-.02,y,(ev+up_+z0)/2-.13);box((ln,.08,.10) if not fl else (.08,ln,.10),c0 if not fl else (c0[1],c0[0],c0[2]),rot=M.Rotation(s*sl,3,'Y') if not fl else M.Rotation(-s*sl,3,'X'),axis=0 if not fl else 1,col=tc_,bev=.008,kind=1.1)
        B((.03,yb-ya,.15),(xe-s*.0,(ya+yb)/2,z0-.08),1,col=tc_,bev=.006,kind=1.)
        P=[A(xe+s*.09,y,z0-.05) for y in(ya,yb)];tris_g=[]
        tube([V(p) for p in ((xe+s*.07,ya,z0-.075),(xe+s*.07,yb,z0-.075))] if not fl else [V(p) for p in((ya,xe+s*.07,z0-.075),(yb,xe+s*.07,z0-.075))],.058,GUT,.08,12)
    if not hip: # 山墙的边板和檩头
        th=math.atan2(rd-ev,hw);Ls=hw/math.cos(th)+eo/math.cos(th)
        for y,sg in((ya,-1),(yb,1)):
            for s in(-1,1):
                a=np.array((m,rd+up_-.03));e=np.array((m+s*(hw+eo),z0-.03));n=2;c=(a+e)/2;l=np.linalg.norm(a-e);rot=M.Rotation(s*th,3,'Y');ctr=(c[0],y-sg*.03,c[1]-.10)
                if fl:box((.035,l,.20),(ctr[1],ctr[0],ctr[2]),rot=M.Rotation(-s*th,3,'X'),axis=1,col=tc_,bev=.007,kind=1.1)
                else:box((l,.035,.20),ctr,rot=rot,axis=0,col=tc_,bev=.007,kind=1.1)
                for f in(.0,.5,.96):
                    p=a+(e-a)*f*.93;B((.13,go+.1,.14),(p[0],y-sg*(go/2-.02),p[1]-.24),1,col=tc_,bev=.01,kind=1.1)
    part('eave',tf);TP,TF=TILE
def chimn(tf,c,z0,brick='b98a70',cap_='c9bda6'):
    u,v,w,d=c['u'],c['v'],c.get('宽',.6),c.get('深',.6);z1=c['顶']+.3;n=int((z1-z0)/.085);bc=lin(brick)
    box((w-.03,d-.03,z1-z0),(u,v,(z0+z1)/2),axis=2,col=lin('d6c8b2'),bev=.003,kind=.2)
    for k in range(n):
        z=z0+.085*(k+.5)
        for ax,L_,off,sg in((0,w,d,-1),(0,w,d,1),(1,d,w,-1),(1,d,w,1)):
            m=max(2,round(L_/.24))
            for j in range(m):
                a=-L_/2+(j+.5)*L_/m+(.03 if k%2 else -.03)*(1 if 0<j<m-1 else 0);s=(L_/m-.012,.05,.072);p=(u+a,v+sg*(off/2-.012),z) if ax==0 else (u+sg*(off/2-.012),v+a,z);box(s if ax==0 else (s[1],s[0],s[2]),p,axis=ax,col=bc,bev=.005,kind=.2,va=.10)
    box((w+.14,d+.14,.09),(u,v,z1+.04),axis=0,col=lin(cap_),bev=.02,kind=.2)
    for j in range(c.get('陶管',1)):
        o=(j-(c.get('陶管',1)-1)/2)*.30;lathe((u+o,v,z1+.08),[(.11,0),(.10,.32),(.125,.34),(.125,.40),(.085,.40),(.08,.1)],lin('b06f52'),.2,18)
    part('chimn',tf)
# ---------- 门、灯 ----------
def doorA(x,w,h,col,glass=False,lit=False,stone=None):
    sc_=stone if stone is not None else lin('d6ccb4');c=lin(col)
    for s in(-1,1):box((.13,.22,h+.02),(x+s*(w/2+.055),.05,h/2),axis=2,col=sc_,bev=.012,kind=.2)
    box((w+.34,.24,.18),(x,.05,h+.09),axis=0,col=sc_,bev=.014,kind=.2)
    ht=h-.32;n=max(4,round(w/.15))
    for i in range(n):box((w/n-.004,.05,ht if not glass else .85),(x-w/2+(i+.5)*w/n,.14,(ht if not glass else .85)/2),axis=2,col=c,bev=.006,kind=1.1,va=.06)
    for z in((.30,ht-.28) if not glass else (.12,.80)):box((w-.05,.035,.12),(x,.105,z),axis=0,col=c,bev=.008,kind=1.1)
    box((w,.07,.06),(x,.13,ht+.03),axis=0,col=c,bev=.008,kind=1.1);box((w,.07,.05),(x,.13,h-.025),axis=0,col=c,bev=.008,kind=1.1);box((.04,.06,.24),(x,.13,ht+.175),axis=2,col=c,bev=.006,kind=1.1)
    if glass:
        for s in(-1,0,1):box((.05,.05,ht-.85),(x+s*(w/2-.03),.13,.85+(ht-.85)/2),axis=2,col=c,bev=.006,kind=1.1)
    dome((x+w/2-.13,.095,1.02),.03,(0,-1,0),lin('c39a4c'),h=.9);dome((x+w/2-.13,.11,1.02),.05,(0,-1,0),lin('c39a4c'),h=.2)
    return (x-w/2,x+w/2,ht if not glass else .85,h)
def lant(x,z,out,lit,hang=True):
    """铜盖的小玻璃灯"""
    cu=lin('5f8f84');ir=lin('3c4650')
    box((.05,.02,.16),(x,-.03,z+.32),col=ir,bev=.004,kind=.1);tube([(x,-.02,z+.34),(x,-out*.6,z+.40),(x,-out,z+.36)],.011,ir,0.,8);tube([(x,-out,z+.36),(x,-out,z+.24)],.008,ir,0.,8)
    lathe((x,-out,z),[(.012,.26),(.03,.235),(.095,.17),(.10,.155),(.085,.155)],cu,.05,20);lathe((x,-out,z),[(.07,-.02),(.075,-.035),(.05,-.05),(.01,-.055)],cu,.05,20)
    for a in np.linspace(0,2*pi,7)[:-1]:tube([(x+.072*math.cos(a),-out+.072*math.sin(a),z-.02),(x+.080*math.cos(a),-out+.080*math.sin(a),z+.155)],.005,ir,0.,6)
LANT=[]
def lantglow(tf,x,z,out,lit,e=16.):
    p=tf@V((x,-out,z+.06));global H;kept=H;H=Part();lathe((x,-out,z),[(.01,-.015),(.062,-.015),(.070,.15),(.01,.155)],lin('ffd890') if lit else lin('f3dfae'),.1,18);part('lantg',tf,{q:('glow' if lit else 'plain') for q in('metal','stone','plaster','paint','wood','boards')});H=kept
    if lit:ptl(p,e)
def ptl(p,e,r=.08):l=bpy.data.lights.new('lpo','POINT');l.energy=e;l.color=(1.,.80,.56);l.shadow_soft_size=r;o=bpy.data.objects.new('lpo',l);sc.collection.objects.link(o);o.location=p
def awn(x0,x1,z,out,low,cols,tf,sw=.6):
    n=max(2,round((x1-x0)/sw));P=[];F=[];C=[]
    for i in range(n):
        a,b=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n;c=np.array(lin(cols[i%len(cols)]))
        for q in range(6):
            t0,t1=q/6,(q+1)/6;f=lambda t:(-.02-out*t,z-(z-low)*(t*.8+.2*t*t));k=len(P);P+=[(a,*f(t0)),(b,*f(t0)),(b,*f(t1)),(a,*f(t1))];F.append((k,k+1,k+2,k+3));C.append(c)
        e=6
        for q in range(e):
            u0,u1=a+(b-a)*q/e,a+(b-a)*(q+1)/e;d=lambda u:.12+.09*math.sin(pi*(u-a)/(b-a));k=len(P);P+=[(u0,-.02-out,low),(u1,-.02-out,low),(u1,-.02-out,low-d(u1)),(u0,-.02-out,low-d(u0))];F.append((k,k+1,k+2,k+3));C.append(c*.96)
    tris('awn',P,F,C,'cloth',parent=tf)
    for x in(x0+.05,x1-.05):tube([(x,-.02,z-.45),(x,-out+.02,low+.0)],.012,IRON,0.,8)
def putx(obs,tf):
    for o in obs:o.hide_render=False;o.matrix_world=tf@o.matrix_world
def shopfront(W,E,ops,tf,lit,seed):
    """一楼整片刷漆木板"""
    c=lin(hexc(E['店面'].get('颜色'),'a08663'));top=E['店面'].get('高',3.1);z0=E.get('石脚',{}).get('高',.35);x=-W/2
    iv=[(-W/2,W/2)]
    for o in ops:iv=[q for s in iv for q in((s[0],min(s[1],o[0]-o[2]/2-.07)),(max(s[0],o[0]+o[2]/2+.07),s[1])) if q[1]-q[0]>.05]
    for s,t in iv:box((t-s,.07,top-z0-.35),((s+t)/2,-.01,(top-.35+z0)/2),axis=2,col=c,bev=.01,kind=1.42)
    for o in ops:
        if o[1]>z0+.02:box((o[2]+.14,.07,o[1]-z0),(o[0],-.01,(o[1]+z0)/2),axis=0,col=c,bev=.01,kind=1.05)
        box((o[2]+.14,.07,max(.05,top-.35-o[1]-o[3])),(o[0],-.01,(top-.35+o[1]+o[3])/2),axis=0,col=c,bev=.01,kind=1.05)
    box((W+.04,.12,.36),(0,-.03,top-.17),axis=0,col=c,bev=.012,kind=1.05);box((W+.12,.22,.07),(0,-.07,top+.03),axis=0,col=c,bev=.016,kind=1.05);box((W+.04,.14,.05),(0,-.04,top-.37),axis=0,col=c,bev=.010,kind=1.05)
def shopwinA(x,z,w,h,col,tf,lit,seed):
    c=lin(col);n=max(2,round(w/.7))
    for s in(-1,1):box((.07,.12,h),(x+s*(w/2-.035),.04,z+h/2),axis=2,col=c,bev=.008,kind=1.05)
    for q in(.035,h-.035):box((w,.12,.07),(x,.04,z+q),axis=0,col=c,bev=.008,kind=1.05)
    box((w+.12,.20,.06),(x,-.02,z-.03),axis=0,col=c,bev=.012,kind=1.05);box((w,.08,.045),(x,.05,z+h*.72),axis=0,col=c,bev=.006,kind=1.05)
    for i in range(1,n):box((.045,.08,h),(x-w/2+w*i/n,.05,z+h/2),axis=2,col=c,bev=.006,kind=1.05)
    tris('win_glass',[(x-w/2,.07,z),(x+w/2,.07,z),(x+w/2,.07,z+h),(x-w/2,.07,z+h)],[(0,1,2,3)],(1,1,1),'glass',parent=tf);putx(roomobs(w,h,lit,seed%12),tf@M.Translation((x,0,z)))
def bayl(x,z,w,h,out,on,tf,col='ffb648'):
    """灯窗：三面玻璃，铁框，铜顶，木头收成一个尖"""
    fw=w*.52;P2=[(-w/2,0),(-fw/2,-out),(fw/2,-out),(w/2,0)];ir=IRONW
    for (a,b) in zip(P2[:-1],P2[1:]):
        a,b=np.array(a),np.array(b);l=np.linalg.norm(b-a);an=math.atan2(b[1]-a[1],b[0]-a[0]);t=M.Translation((x+a[0],a[1],z))@M.Rotation(an,4,'Z')
        for q in(0,l):box((.055,.055,h),(q,0,h/2),axis=2,col=ir,bev=.006,kind=.1,tf=t)
        for q in(.03,h*.5,h-.03):box((l,.05,.05 if q!=h*.5 else .036),(l/2,0,q),axis=0,col=ir,bev=.006,kind=.1,tf=t)
        box((.034,.045,h),(l/2,0,h/2),axis=2,col=ir,bev=.005,kind=.1,tf=t);tris('win_glass',[(0,.01,0),(l,.01,0),(l,.01,h),(0,.01,h)],[(0,1,2,3)],(1,1,1),'glass',parent=tf@t)
    q=lambda s,zz,dy=0:[(x+a*s,b*s+dy,zz) for a,b in P2];cu=lin('6fa596');wd=lin('6a4f48')
    def ring(A,B,c,mt,nm):n=len(A);tris(nm,A+B,[(i,i+1,n+i+1,n+i) for i in range(n-1)],c,mt,parent=tf)
    ring(q(1.10,z+h-.02),q(1.10,z+h+.07),cu,'paint','bay');tris('bay',q(1.10,z+h-.02),[(3,2,1,0)],np.array(cu)*.7,'plain',parent=tf)
    prev=q(1.10,z+h+.07)
    for s,zz in((.86,.20),(.60,.42),(.32,.66),(.04,.95)):
        n_=q(s,z+h+.07+zz*.85*w/1.7);ring(prev,n_,cu,'paint','bay');prev=n_
    for a,b in zip(q(1.10,z+h+.07),q(.04,z+h+.07+.95*.85*w/1.7)):pass
    ring(q(1.06,z-.10),q(1.06,z+.0),wd,'wood','bay');tris('bay',q(1.06,z+.0),[(0,1,2,3)],wd,'wood',parent=tf);prev=q(1.06,z-.10)
    for s,zz in((.80,-.26),(.45,-.46),(.04,-.66)):n_=q(s,z+zz);ring(n_,prev,wd,'wood','bay');prev=n_
    putx(roomobs(w-.1,h,1 if on else 0,1),tf@M.Translation((x,0,z)))
def house(i,litw=(),seed=0,detail=True,sill=True,hide=()):
    """litw：开着灯的窗的比例或明确的名单 {(面,层,序):1/2}"""
    b=HS[i];E=b['外观'];q=b['位置'];o=RT(q['门面正中'][0]-EYE[0],q['门面正中'][1]-EYE[1]);r=RT(*q['往右']);tf=frame(o,r,q['一楼地板海拔']-G);Wd,De=b['宽'],b['深'];hw=Wd/2;R_=E['屋顶'];ev,rd=R_['檐口'],R_['脊高'];wn=NW.get(str(i),{}).get('窗') or E['窗'];lv=[l['底'] for l in E['层']]+[99];fog=ZONE=='灯河港'
    mats=[l['料'] for l in E['层']];wcol=lin(hexc(E.get('墙料') or mats[0]));tc=np.array(lin(hexc(R_.get('料') or R_['瓦'],'a06f5a')));tc=tc*.72+tc.mean()*.28 if not fog else tc
    wcol=np.array(wcol);g_=wcol@[.3,.59,.11];wcol=wcol*.72+g_*.28*np.array([1.06,1.,.9]) if (not fog and np.ptp(wcol)>.28) else wcol;brick='br' in str(mats);tr=lin(('85705a','7d674f','8f7a62')[i%3]) if not fog else lin('4c5660')
    blocks=[(-hw,0,hw,De,ev,rd,'v' if R_['脊']=='山墙朝街' else 'u',0,R_.get('屋脊两头缩进',0) if '四面' in R_['形'] else 0)]
    for k,c in enumerate(E.get('块屋顶',[])):x0,y0,x1,y1=c['范围'];blocks.append((x0,y0,x1,y1,c['檐口'],c['檐口']+c['升高'],c['脊'],k+1,0))
    inv=tf.inverted();cam=inv@V((0,0,1.65));cnt=0
    for (x0,y0,x1,y1,e_,r_,ax,bk,hip) in blocks:
        xm,ym=(x0+x1)/2,(y0+y1)/2;W_,D_=x1-x0,y1-y0
        FR={'S':(M.Translation((xm,y0,0)),W_,lambda c:c-xm,cam.y<y0),'N':(M.Translation((xm,y1,0))@M.Rotation(pi,4,'Z'),W_,lambda c:xm-c,cam.y>y1),'E':(M.Translation((x1,ym,0))@M.Rotation(pi/2,4,'Z'),D_,lambda c:c-ym,cam.x>x1),'W':(M.Translation((x0,ym,0))@M.Rotation(-pi/2,4,'Z'),D_,lambda c:ym-c,cam.x<x0)}
        for f,(ft,LW,cx,vis) in FR.items():
            t=tf@ft;gab=(f in'SN')==(ax=='v') and not hip;top=(lambda x,e_=e_,r_=r_,LW=LW:e_+(r_-e_)*(1-min(1,abs(x)/(LW/2)))) if gab else None;zt=r_ if gab else e_
            if not vis:cutwall('wallh',LW,-1.2,zt,[],wcol,'plain',t,top,1.);continue
            ws=[(cx(a['中']),lv[a['层']-1]+a['底'],a['宽'],a['高'],a) for a in wn if a['面']==f and (a.get('块') or 0)==bk];ds=[(cx(a['中']),0,a['宽'],a['高'],a) for a in E.get('门',[]) if a['面']==f] if bk==0 else []
            ls=[(cx(a['中']) if f=='S' else a['中'],lv[a['层']-1]*0+a['底'],a['宽'],a['高'],a) for a in E.get('灯窗',[]) if f=='S' and bk==0]
            ws=[a for a in ws if not any(abs(a[0]-l[0])<.3 and abs(a[1]-l[1])<.9 and a[2]>1.6 for l in ls)]
            ops=[a[:4] for a in ws+ds+ls];shop=f=='S' and bk==0 and E.get('店面',{}).get('颜色')
            # 墙面
            if fog and brick:
                g1=E['层'][0]['高'];cutwall('wall',LW,g1,zt,ops,lin('d08a74'),'brick',t,top);plinth(LW,-.9,g1,ops,[lin('bcb7b2'),lin('aeaaa8'),lin('c6c1ba')],t,.05,.34,(.45,1.0));cutwall('wallb',LW,-1.2,g1,ops,lin('8e8a88'),'plain',t@M.Translation((0,.06,0)))
                for s in(-1,1):
                    for k in range(int((e_-g1)/.33)):box((.42 if k%2 else .28,.09,.32),(s*(LW/2-(.21 if k%2 else .14)+.03),.015,g1+.165+.33*k),axis=0,col=STN,bev=.012,kind=.2)
                box((LW+.12,.16,.12),(0,-.03,g1+.02),axis=0,col=STN,bev=.02,kind=.2)
            elif fog:
                clap(LW,.86,zt,ops,wcol,t,top);plinth(LW,-.9,.86,ops,[lin('bcb7b2'),lin('aeaaa8'),lin('c6c1ba'),lin('b3aea6')],t,.06,.29,(.34,.80));cutwall('wallb',LW,-1.2,.9,ops,lin('8e8a88'),'plain',t@M.Translation((0,.06,0)))
                box((LW+.14,.17,.07),(0,-.0,.89),axis=0,col=STN,bev=.018,kind=.2)
                for s in(-1,1):box((.16,.075,e_-.90),(s*(LW/2-.05),-.018,.90+(e_-.90)/2),axis=2,col=np.clip(np.array(wcol)*1.12,0,1),bev=.008,kind=1.05)
            else:
                cutwall('wall',LW,-1.2,zt,ops,wcol,'plaster',t,top);plinth(LW,-.62,E.get('石脚',{}).get('高',.35),ops,[lin('d6ccb4'),lin('cdc2aa'),lin('dcd3be')],t,.045,.32,(.45,.95))
                for z in lv[1:-1]:
                    if z<e_-.5 and not(shop and z==lv[1]):box((LW+.02,.05,.13),(0,-.012,z-.09),axis=0,col=np.array(wcol)*.93,bev=.012,kind=.3)
                if gab and i%3!=1 and (r_-e_)>1.4: # 山墙上的木架
                    box((LW,.07,.17),(0,-.015,e_-.02),axis=0,col=tr,bev=.01,kind=1.1);hh=(r_-e_)
                    for x in(-LW/4,0,LW/4):
                        z1=top(x)-.16;
                        if not any(abs(x-a[0])<a[2]/2+.1 and a[1]+a[3]>e_ for a in ws+ls):box((.14,.06,z1-e_),(x,-.012,(z1+e_)/2),axis=2,col=tr,bev=.009,kind=1.1)
                    z=e_+hh*.47;box((LW*.53,.06,.13),(0,-.013,z),axis=0,col=tr,bev=.009,kind=1.1)
                    for s in(-1,1):l=math.hypot(LW/4,hh*.44);box((l-.1,.05,.12),(s*LW/8,-.010,e_+hh*.24),rot=M.Rotation(-s*math.atan2(hh*.44,LW/4)*-1,3,'Y'),axis=0,col=tr,bev=.009,kind=1.1)
            part('wallp',t)
            if shop:shopfront(LW,E,[a[:4] for a in ws+ds if a[4]['层']==1],t,1,seed);part('shop',t)
            for n,(c,z,w,h,a) in enumerate(ws):
                cnt+=1;key=(f,a['层'],n);sd=(i*7+cnt*5+seed);l=litw.get(key,litw.get('x',0)) if isinstance(litw,dict) else 0
                if '店面' in a['式']:shopwinA(c,z,w,h,hexc(E.get('店面',{}).get('颜色'),'5b6a70') if not fog else '46505e',t,l,sd);part('shopw',t);continue
                m=a.get('并') or (2 if w>1.45 else 1);ww=w/m if m==1 else (w-.10*(m-1))/m
                if m>1 and not fog:
                    for j in range(m-1):box((.10,.16,h),(c-w/2+ww*(j+1)+.10*j+.05,.06,z+h/2),axis=2,col=lin('d6ccb4'),bev=.01,kind=.3)
                    part('mull',t)
                sh=hexc(a['窗板']) if a.get('窗板') and abs(h-1.45)<.01 and m==1 else None
                for j in range(m):put((winB if fog else winA)(round(ww,3),h,l,sd,tuple(lin(sh)) if sh else None),t@M.Translation((c-w/2+ww/2+j*(ww+.10),0,z)))
                if l and detail:ptl(t@V((c,-.55,z+h*.45)),(5. if l==1 else 2.)*w,.35)
            for (c,z,w,h,a) in ds:
                gl='玻璃' in a['种'] and '店门' in a['种'];x0_,x1_,h0,h1=doorA(c,w,h,hexc(E.get('门颜色'),'8a6f4d'),gl,stone=STN if fog else None);l=litw.get('d',0) if isinstance(litw,dict) else 0
                tris('win_glass',[(x0_,.15,h0),(x1_,.15,h0),(x1_,.15,h1),(x0_,.15,h1)],[(0,1,2,3)],(1,1,1),'glass',parent=t);putx(roomobs(w,h,l,i+2),t@M.Translation((c,0,0)))
                gz=float(hwalk(tuple((t@V((c,-.5,0))).xy))[0])-t.translation.z;st=max(1,math.ceil(-gz/.17))
                for k in range(st):box((w+.55+.0*k,.36*(k+1),.17),(c,-.18*(k+1),-.085-.17*k),axis=0,col=STN if fog else lin('cfc6b4'),bev=.018,kind=.2)
                part('door',t)
            for (c,z,w,h,a) in ls:bayl(c,z,w,h,a['伸出'],litw.get('bay',0) if isinstance(litw,dict) else 0,t);part('bayf',t)
            if f=='S' and bk==0:
                on=litw.get('lamp',0) if isinstance(litw,dict) else 0
                if E.get('门灯'):g=E['门灯'];out=g.get('伸出',.34);lant(g['中'],g['高'],out,on);part('lant',t);lantglow(t,g['中'],g['高'],out,on)
                if E.get('门罩'):
                    g=E['门罩'];dc=ds[0][0];zc=g['高']
                    for s in(-1,1):box((.07,.07,.75),(dc+s*(g['宽']/2-.12),-.05,zc-.40),axis=2,col=tr,bev=.008,kind=1.1);box((.06,.95,.07),(dc+s*(g['宽']/2-.12),-.36,zc-.42),rot=M.Rotation(-.82,3,'X'),axis=1,col=tr,bev=.008,kind=1.1);box((.08,g['伸出']+.05,.08),(dc+s*(g['宽']/2-.12),-g['伸出']/2,zc-.02),axis=1,col=tr,bev=.008,kind=1.1)
                    part('hood',t);wq=lambda x,y,z:tuple(t@V((x,y,z)));gw=g['宽']/2+.08;yo=-g['伸出']-.12
                    roof('hd',[wq(dc-gw,yo,zc+.02),wq(dc+gw,yo,zc+.02),wq(dc+gw,.0,zc+.50),wq(dc-gw,.0,zc+.50)],tc)
                if E.get('布棚'):
                    g=E['布棚'];cs=g['颜色'] if isinstance(g['颜色'],list) else [g['颜色'],g['颜色']];awn(g['从'],g['到'],g.get('高',g.get('墙上高')),g['伸出'],g.get('低边',g.get('外边高')),[hexc(c) for c in cs],t,g.get('宽条',.6));part('awp',t)
                if E.get('招牌'):
                    g=E['招牌'];zz=g['铁杆高'];xx=g['中'];tube([(xx,0,zz),(xx,-g['伸出'],zz)],.014,IRON,0.,8);tube([(xx,-.02,zz-.35),(xx,-.35,zz-.03)],.010,IRON,0.,8)
                    if fog:
                        c0=V((xx,-g['伸出']*.62,zz-.36));P=[(xx,c0.y+.28*math.cos(a),c0.z+.28*math.sin(a)) for a in np.linspace(0,2*pi,33)];tube(P,.016,IRON,0.,8);tube([(xx,c0.y,zz),(xx,c0.y,c0.z+.28)],.007,IRON,0.,6);part('sign',t);cupsign(t,xx,c0)
                    else:
                        c=lin(hexc(g.get('颜色'),'e4d6b4'));y=-g['伸出']*.55;box((.045,.62,.50),(xx,y,zz-.36),axis=1,col=c,bev=.02,kind=1.1);[tube([(xx,y+s*.2,zz),(xx,y+s*.2,zz-.12)],.006,IRON,0.,6) for s in(-1,1)];part('sign',t)
        eo=R_.get('出檐',.35) if bk==0 else .3;go=R_.get('山墙出檐',.16) if bk==0 else .16
        if fog and brick and bk==0:eo,go=.16,.0
        rf(tf,x0,y0,x1,y1,e_,r_,ax,eo,max(go,.02),tc,hip,fog,tr)
        if fog and brick and bk==0:
            th=math.atan2(r_-e_,W_/2);l=(W_/2+.2)/math.cos(th)
            for y in(y0,y1):
                for s in(-1,1):box((l,.34,.16),(s*(W_/4+.05),y,(e_+r_)/2+.10),rot=M.Rotation(s*th,3,'Y'),axis=0,col=STN,bev=.02,kind=.2)
            part('cope',tf)
    for c in E.get('烟囱',[]):chimn(tf,c,ev-.4,'bb6e5e' if fog else 'c39a80')
    # 落水管
    for s in(-1,1):tube([(s*(hw+.30),.18,ev-.18),(s*(hw+.10),.14,ev-.5),(s*(hw+.07),.14,-.9)],.042,GUT,.08,12)
    part('pipe',tf);return tf
def cupsign(t,xx,c0):
    y0,z0=c0.y,c0.z;ci=[(.26*math.cos(a),.26*math.sin(a)) for a in np.linspace(0,2*pi,33)[:-1]]
    def pl(P,c,o):
        for s in(-1,1):F=[tuple(range(len(P)))];Q=[(xx+s*o,y0+a,z0+b) for a,b in P];T=[(0,i,i+1) for i in range(1,len(P)-1)];tris('cups',Q,T if s>0 else [q[::-1] for q in T],np.array(lin(c)),'plain',parent=t)
    pl(ci,'f3d998',.004);pl([(-.15,.07),(-.12,-.06),(-.06,-.12),(.06,-.12),(.12,-.06),(.15,.07)],'a8493c',.010);pl([(-.17,-.13),(.17,-.13),(.13,-.165),(-.13,-.165)],'8a6a48',.010)
    for s in(-1,1):tube([(xx+s*.0,y0+.13+.075*math.cos(a),z0-.01+.055*math.sin(a)) for a in np.linspace(-1.4,1.4,9)],.012,lin('a8493c'),.1,8)
    for k in(-.05,.05):tube([(xx,y0+k+.02*math.sin(u*5),z0+.10+u*.10) for u in np.linspace(0,1,7)],.008,lin('d98a3a'),.1,6)
    part('cupl',t)
def farhouses(skip,R0,pred=None):
    FA=[]
    for n_,A in L:
        if 'Building' not in n_ or any(f'Building_{k}/' in n_ for k in skip):continue
        c=A[:,:3].mean(0)
        if c[0]<R0 or abs(c[2])>c[0]*1.2 or c[1]-G>40:continue
        q=A.copy();c_=q[:,3:6]**2.2;q[:,3:6]=c_;FA.append(q)
    if FA:A=np.concatenate(FA);tris('farh',np.c_[A[:,0],-A[:,2],A[:,1]-G],np.arange(len(A)).reshape(-1,3),A[:,3:6],'plaster');print('远处',len(FA))
exec(open('/tmp/w/leaf.py').read().split('# ---------- 树 ----------')[1].split('# ---------- 路灯')[0].rsplit('tree(54.5',1)[0])
def grassland(gz,near=((0,24,260000),(24,45,180000),(45,80,120000))):
    n=N_('soilgrass');a=n.noise(.35,3.);b=n.noise(9.,4.);D3=n.mix(n.math('ADD',n.math('MULTIPLY',a,.7),n.math('MULTIPLY',b,.3)),lin('4f7f35'),lin('8fae57'));GRS=n.out(D3,.95)
    paved=unary_union([RP.buffer(.2),WP.buffer(.05)]);land=view.buffer(6).difference(paved.buffer(-.5))
    ground('land',land.buffer(.1),hland,.6,(1,1,1),GRS,-.06);ground('under',land.buffer(1.4),hland,.6,(1,1,1),GRS,-.20)
    ground('farland',Polygon([(100,-110),(100,110),(420,300),(420,-300)]),lambda p:hland(np.c_[np.clip(p[:,0],0,160),np.clip(p[:,1],-120,120)])-.4,6.,(1,1,1),GRS)
    g_=land.intersection(gz)
    for a_,b_,cnt in near:
        p=g_.intersection(Point(0,0).buffer(b_)).difference(Point(0,0).buffer(a_) if a_ else Point(-99,0))
        if not p.is_empty:grass('grass',p,hland,cnt,(.05,.13) if a_<24 else (.08,.18),.010+a_*.0005,(.35,.85))
    for g in(WP.geoms if WP.geom_type=='MultiPolygon' else[WP]):
        for rg in(g.exterior,*g.interiors):
            q=smooth_line(np.array(rg.coords),.3,.2);q=q[(np.abs(q)<110).all(1)]
            if len(q)<4:continue
            z=hwalk(q);m=len(q);J=np.linalg.norm(np.diff(q,axis=0),axis=1)<.8;tris('walk_side',np.r_[np.c_[q,z-.02],np.c_[q,z-.9]],[(i,i+1,m+i+1,m+i) for i in range(m-1) if J[i]],np.array(lin('b3aa98')),'plain')
    return g_
def daisies(gz,reg,n=110,seed=11):
    from shapely import contains_xy as cxy_
    rf_=np.random.default_rng(seed);cs=rf_.uniform(reg[0],reg[1],(n*3,2));cs=cs[cxy_(gz.buffer(-.4),cs[:,0],cs[:,1])]
    for i,c in enumerate(cs[:n]):
        m=int(rf_.choice([5,9,16,34],p=[.35,.3,.22,.13]));p=c+rf_.normal(0,.16+.012*m,(m,2));p=p[cxy_(gz,p[:,0],p[:,1])]
        if not len(p):continue
        z=hland(p)+rf_.uniform(.09,.17,len(p));col=np.array(lin(('f6f3e6','f6f3e6','f1dc82','c9b6dc')[i%4]));k=5
        leaves('daisy',np.repeat(np.c_[p,z],k,0),np.tile([0,0,1.],(len(p)*k,1))+rf_.normal(0,.12,(len(p)*k,3)),.050,np.tile(col,(len(p)*k,1))*rf_.uniform(.9,1.05,(len(p)*k,1)))
def lampglb(f,x,y,rot,night,cols,en=1.,emit=None):
    z=float(hwalk((x,y))[0]);N=glb(f,M.Translation((x,y,z))@M.Rotation(rot,4,'Z'));out=[]
    for o in N:
        if o.type!='MESH':
            if 'light' in o.name.lower():out.append(tuple(o.matrix_world.translation))
            continue
        for m in o.data.materials:
            b=m.node_tree.nodes.get('Principled BSDF')
            if not b:continue
            for l in list(m.node_tree.links):
                if l.to_node==b:m.node_tree.links.remove(l)
            b.inputs['Alpha'].default_value=1.;b.inputs['Metallic'].default_value=0.;b.inputs['Emission Strength'].default_value=0.
            if '玻璃' in m.name:b.inputs['Base Color'].default_value=(*lin('e6f3f1'),1);continue
            for k,(c,e) in cols.items():
                if k in m.name:
                    b.inputs['Base Color'].default_value=(*lin(c),1)
                    if night and e:b.inputs['Emission Color'].default_value=(*lin('ffe2a8'),1);b.inputs['Emission Strength'].default_value=e
    top=max((o.matrix_world@V(c)).z for o in N if o.type=='MESH' for c in o.bound_box);print('LAMP',x,y,out[:3],top-z,{m.name for o in N if o.type=='MESH' for m in o.data.materials})
    if night:
        p=out[0] if out else (x,y,top-.5);ptl(p,420*en,.25);l=bpy.data.lights.new('lp','SPOT');l.energy=1200*en;l.color=(1.,.84,.64);l.spot_size=math.radians(155);l.spot_blend=.95;l.shadow_soft_size=.22;ob=bpy.data.objects.new('lp',l);sc.collection.objects.link(ob);ob.location=(p[0],p[1],p[2])
def shot(ANF,at):
    global AT,W0,H0
    w=bpy.data.worlds.new('w');sc.world=w;W0,H0=1920,1200;base.sc=sc;AT=(math.hypot(DIR[0],DIR[1]),0.,at);base.camera(sc,(0,0,1.65),AT,62,1200,750);sc.render.engine='CYCLES';sc.cycles.use_denoising=True;sc.cycles.max_bounces=6;sc.cycles.diffuse_bounces=3;sc.cycles.transparent_max_bounces=12;sc.cycles.sample_clamp_indirect=4.;sc.cycles.use_light_tree=True;sc.view_settings.view_transform='Standard';sc.render.film_transparent=True
    print('三角',sum(len(o.data.polygons) for o in sc.objects if o.type=='MESH'))
