# 二次元画法：Cycles 只出底色、受光、法线、位置，光影、天空、水面在这里画上去
import bpy,math,struct,random,numpy as np
from mathutils import Vector
from scipy.ndimage import gaussian_filter as gf,map_coordinates as mc,zoom
from PIL import Image
import tk
SUN=dict(az=200,el=30);TREES=[]
GRP={}                                        # 材质名开头 -> 组
def grp(n):
    if n in('sea','deep') or n.startswith('wt'):return 2
    if n.startswith('lf'):return 1
    if n.startswith('lg'):return 8
    if n.startswith(('gls','glass')):return 3
    if n.startswith('glo') or n=='lit':return 4
    if n in('loc','far','hor') or n.startswith('grf'):return 5
    if n.startswith('ch'):return 6
    return 7
def hx(c):return np.array([int(c[i:i+2],16)/255 for i in(1,3,5)])
def lin(c):c=np.asarray(c,float);return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def srgb(c):c=np.clip(c,0,None);return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def mix(a,b,t):t=t[...,None] if np.ndim(t)==2 else t;return a*(1-t)+b*t
RN=np.random.RandomState(3)
def tile(n,s,seed=0):q=gf(np.random.RandomState(seed).normal(size=(n,n)),s,mode='wrap');return q/q.std()
T1=tile(512,6,1)*.6+tile(512,2.4,2)*.3+tile(512,1.1,3)*.15;T2=tile(512,14,4)*.8+tile(512,5,5)*.35
def samp(T,u,v):n=T.shape[0];return mc(T,[np.mod(v,1)*n,np.mod(u,1)*n],order=1,mode='wrap')
def fbm(h,w,s,seed,o=4):
    r=np.random.RandomState(seed);z=0;a=1
    for i in range(o):
        k=max(1,s/2**i);g=r.normal(size=(int(h/k)+4,int(w/k)+4));z=z+a*zoom(g,(h/k+1)*k/ (g.shape[0]-3)/1,order=1)[:h,:w] if 0 else z+a*mc(g,np.meshgrid(np.arange(h)/k+1,np.arange(w)/k+1,indexing='ij'),order=3);a*=.5
    return z
# —— 天空和云
def clouds(W,Hh,yh,L,spec,pal,seed=1):
    # spec: (中心x, 底y, 宽, 高) 以画面宽为 1；返回 rgb, alpha
    R=random.Random(seed);S=2;w,h=W//S,Hh//S;C=np.zeros((h,w,3))+pal[0]*.5+pal[3]*.5;Al=np.zeros((h,w));Y,X=np.mgrid[0:h,0:w].astype(float)
    for cx,by,cw,ch in spec:
        cx*=w;by*=w;cw*=w;ch*=w;Z=np.full((h,w),-1e9);N=np.zeros((h,w,3));P=[]
        nb=max(6,int(cw/ch*7))
        pk=[(R.uniform(-.55,.5),R.uniform(.55,1),R.uniform(.16,.3)) for _ in range(max(2,int(cw/ch*1.3)))]+[(0,.55,.5)]
        prof=lambda u:max(a*math.exp(-((u-m)/s)**2) for m,a,s in pk)*max(0,1-abs(u)**5)
        for i in range(nb*5):
            u=R.uniform(-1,1);t=prof(u);v=R.random()**.7*t;r=ch*(.10+.19*t)*R.uniform(.6,1.15)*(1-.35*v);P.append((cx+u*cw/2,by-v*ch*.86-r*.2,r,R.uniform(-.5,.5)*ch*.4*(1-v)))
        for x,y,r,z in list(P):
            for _ in range(5):
                a=R.uniform(-.25,math.pi+.25);q=r*R.uniform(.22,.48);P.append((x+math.cos(a)*r*.86,y-math.sin(a)*r*.86,q,z+r*.25))
        for x,y,r,z in P:
            x0,x1,y0,y1=int(max(0,x-r)),int(min(w,x+r+2)),int(max(0,y-r)),int(min(h,y+r+2))
            if x1<=x0 or y1<=y0:continue
            dx=(X[y0:y1,x0:x1]-x)/r;dy=(Y[y0:y1,x0:x1]-y)/r;d=dx*dx+dy*dy;m=d<1;k=np.sqrt(np.clip(1-d,0,1));zz=np.where(m,z+k*r,-1e9);sl=(slice(y0,y1),slice(x0,x1));g=zz>Z[sl];Z[sl]=np.where(g,zz,Z[sl]);N[sl]=np.where(g[...,None],np.stack([dx,-dy,k],-1),N[sl])
        a=(Z>-1e8).astype(float);d1=fbm(h,w,ch*.09,seed+7)*ch*.018;d2=fbm(h,w,ch*.09,seed+8)*ch*.018;rm=lambda q:mc(q,[Y+d1,X+d2],order=1,mode='nearest')
        a=rm(gf(a,.8));N=np.stack([rm(gf(N[...,i],ch*.007+.3)) for i in range(3)],-1);t=N@np.array(L);hgt=np.clip((by-Y)/ch,0,1)
        t=t*1.0-.16+.42*(hgt-.45)+.08*fbm(h,w,ch*.16,seed+9)
        c=mix(mix(pal[2],pal[1],ss(-.25,.2,t)),pal[0],ss(.22,.5,t));c=mix(pal[3],c,ss(-.02,.42,hgt+.06*d1/ch*20))
        a=a*ss(-.01,.10,(by-Y)/ch+.02*d2/ch*20);C=mix(C,c*1.0,a);Al=Al+a*(1-Al);seed+=11
        C=np.where(Al[...,None]>1e-4,C,c)
    up=lambda q:mc(q,[np.arange(Hh)[:,None]*np.ones(W)/S,np.arange(W)[None]*np.ones((Hh,1))/S],order=1,mode='nearest')
    return np.stack([up(C[...,i]) for i in range(3)],-1),up(Al)
def ridge(W,yh,amp,s,seed,off=0):
    x=np.arange(W);r=np.random.RandomState(seed);z=np.zeros(W);a=1
    for i in range(6):k=s*W/2**i;g=r.uniform(-1,1,int(W/k)+4);q=np.interp(x/k+1,np.arange(len(g)),g);z+=a*(q if i<2 else q);a*=.52
    return yh-(np.clip(z*.5+.55+off,0,None))*amp*W
def exr(p):
    b=open(p,'rb').read();mp=bool(struct.unpack('<I',b[4:8])[0]&0x1000);i=8;HS=[]
    while 1:
        H={}
        while b[i]:
            j=b.index(0,i);n=b[i:j].decode();k=b.index(0,j+1);s=struct.unpack('<i',b[k+1:k+5])[0];H[n]=b[k+5:k+5+s];i=k+5+s
        i+=1
        if not H:break
        HS.append(H)
        if not mp:break
    out={};T=[]
    for H in HS:
        assert H['compression'][0]==0;ch=[];c=H['channels'];k=0
        while c[k]:j=c.index(0,k);ch.append((c[k:j].decode(),struct.unpack('<i',c[j+1:j+5])[0]));k=j+17
        x0,y0,x1,y1=struct.unpack('<4i',H['dataWindow']);w,h=x1-x0+1,y1-y0+1;T.append((ch,w,h,np.frombuffer(b,'<u8',h,i)));i+=8*h
    for ch,w,h,off in T:
        for n,t in ch:out[n]=np.empty((h,w),'f4')
        for y in range(h):
            o=int(off[y])+8+(4 if mp else 0)
            for n,t in ch:q='<f2' if t==1 else('<f4' if t==2 else '<u4');out[n][y]=np.frombuffer(b,q,w,o);o+=w*(2 if t==1 else 4)
    return out
# —— 树：叶片贴着一团一团的圆球长，法线用圆球的，光影才干净
def leaftree(x,y,z,s=1,h=3.2,r=2.6,kind='lf',seed=None,trunk='tkb',n=6,D=80):TREES.append((x,y,z,s,h,r,kind,seed,trunk,n,D))
_t=np.linspace(0,math.pi,6);_p=np.linspace(0,math.tau,9);_S=lambda t,p:[math.sin(t)*math.cos(p),math.sin(t)*math.sin(p),math.cos(t)*.85]
BV=np.array([[_S(_t[i],_p[j]),_S(_t[i+1],_p[j]),_S(_t[i+1],_p[j+1]),_S(_t[i],_p[j+1])] for i in range(5) for j in range(8)])
def _flush():
    _bl()
    B={}
    for x,y,z,s,h,r,kind,seed,trunk,n,D in TREES:
        R=np.random.RandomState((seed if seed is not None else int(abs(x*13+y*7)))%99991);h*=s;r*=s;cl=[]
        if trunk:tk.cyl(trunk,(x,y,z-.4),(x+.1*s,y,z+h*.75),.17*s,8,.11*s)
        for i in range(n):
            a=i*math.tau/max(1,n-1)+R.uniform(-.4,.4);k=0 if i==0 else R.uniform(.45,.80);c=np.array([x+math.cos(a)*k*r,y+math.sin(a)*k*r,z+h+(r*.5 if i==0 else R.uniform(-.18,.34)*r)]);q=r*(.60 if i==0 else R.uniform(.34,.58));cl.append((c,q));trunk and i and tk.cyl(trunk,(x,y,z+h*.6),tuple(c),.07*s,5,.03*s)
        fi=kind in('lfs','lft','lfu');SB=[];C0=np.mean([c for c,_ in cl],0)          # 一团里再分大小不一的小团，底下平一点
        for c,q in cl:
            tk.ball(kind+'d',tuple(c),q*.48,.80,10,.06);ns=22 if D<70 else 12 if D<160 else 7
            a0_=R.uniform(0,6)
            for _ in range(ns):
                u=-.95+1.93*(_+R.uniform(.2,.8))/ns;a=a0_+_*2.39996+R.uniform(-.3,.3);k=math.sqrt(1-u*u);d=np.array([k*math.cos(a),k*math.sin(a),u*.85]);e=q*R.uniform(.50,.90);z_=q*R.uniform(.22,.46);SB.append((c+d*e,z_,c,q))
        for c,z_,c1,q1 in SB:
            D<75 and B.setdefault(kind+'d',[]).append(((c+BV*z_*.70).reshape(-1,4,3),BV.reshape(-1,3)))
            m=int((900 if D<30 else 360 if D<75 else 110 if D<160 else 28)*(1.35 if fi else 1)*min(2.4,max(.3,(z_/.8)**1.6)));u=R.uniform(-.8,1,m);a=R.uniform(0,math.tau,m);k=np.sqrt(1-u*u);nr=np.stack([k*np.cos(a),k*np.sin(a),u],-1);rr=z_*(.72+.42*R.random_sample(m)**1.4);p=c+nr*np.array([1,1,.86])*rr[:,None]
            f=nr+R.normal(0,.45,(m,3));f/=np.linalg.norm(f,axis=1)[:,None];t=np.cross(f,R.normal(size=(m,3)));t/=np.linalg.norm(t,axis=1)[:,None];b=np.cross(f,t);sz=((.10 if D<30 else .15 if D<75 else .26 if D<160 else .55)*(.8 if fi else 1)*(1.35-.45*(rr/z_-.72)/.42)*R.uniform(.7,1.3,m))[:,None];V=np.stack([p-t*sz,p-b*sz*.6,p+t*sz,p+b*sz*.6],1);g=(p-c1)/q1;g/=np.maximum(np.linalg.norm(g,axis=1),1e-3)[:,None];g0=(p-C0);g0/=np.maximum(np.linalg.norm(g0,axis=1),1e-3)[:,None];n0=nr*.55+g*.35+g0*.35;n0/=np.linalg.norm(n0,axis=1)[:,None]
            B.setdefault(kind,[]).append((V,np.repeat(n0,4,0)))
    for kind,L in B.items():
        V=np.concatenate([v.reshape(-1,3) for v,_ in L]);N=np.concatenate([n for _,n in L]);V=V*[1,-1,1];N=N*[1,-1,1];F=np.arange(len(V)).reshape(-1,4)[:,::-1];me=bpy.data.meshes.new(kind+'T');me.vertices.add(len(V));me.vertices.foreach_set('co',V.astype('f').ravel());me.loops.add(len(V));me.loops.foreach_set('vertex_index',F.ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,len(V),4));me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));me.update();me.normals_split_custom_set_from_vertices(N.tolist());me.materials.append(tk.mkmat(kind));o=bpy.data.objects.new(kind+'T',me);bpy.context.scene.collection.objects.link(o);o.visible_shadow=not kind.startswith('lfx')
BL={}
def blades(kind,P,h=.35,w=.035,lean=.35,seed=1):       # 一根一根的草：P 是根的位置，法线朝上，光才干净
    if len(P):BL.setdefault(kind,[]).append((np.asarray(P,float),h,w,lean,seed))
def _bl():
    for kind,L in BL.items():
        VV=[];NN=[]
        for P,h,w,lean,seed in L:
            R=np.random.RandomState(seed);m=len(P);a=R.uniform(0,math.tau,m);H=(h*R.uniform(.55,1.25,m))[:,None];t=np.stack([np.cos(a),np.sin(a),0*a],-1)*w;b=np.stack([-np.sin(a),np.cos(a),0*a],-1)*(R.uniform(-1,1,m)*lean)[:,None]*H+np.array([.12,.05,0])*H;z=np.array([0,0,1.])
            VV.append(np.stack([P-t,P+t,P+t*.7+b*.35+z*H*.55,P+b+z*H],1));NN.append(np.repeat(np.array([[0,0,1.]])+t*3,4,0))
        V=np.concatenate([v.reshape(-1,3) for v in VV])*[1,-1,1];N=np.concatenate(NN)*[1,-1,1];N/=np.linalg.norm(N,axis=1)[:,None];F=np.arange(len(V)).reshape(-1,4)[:,::-1];me=bpy.data.meshes.new(kind+'B');me.vertices.add(len(V));me.vertices.foreach_set('co',V.astype('f').ravel());me.loops.add(len(V));me.loops.foreach_set('vertex_index',F.ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,len(V),4));me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));me.update();me.normals_split_custom_set_from_vertices(N.tolist());me.materials.append(tk.mkmat(kind));o=bpy.data.objects.new(kind+'B',me);bpy.context.scene.collection.objects.link(o);o.visible_shadow=False
SHAFT=[]      # 从树叶缝里照下来的光：(上面的点,下面的点,上宽,下宽,浓淡,颜色)
def shafts(c,Zd,cam,F,Rr,U,fl,w,h):
    k=3;hh,ww=h//k,w//k;yy,xx=np.mgrid[0:hh,0:ww].astype(float)*k;Z=Zd[::k,::k][:hh,:ww];S=np.zeros((hh,ww,3))
    for p,q,r0,r1,a,col in SHAFT:
        P=[]
        for v in(p,q):
            e=np.array(v,float)-cam;d=e@F
            if d<2:break
            P.append((w/2+fl*(e@Rr)/d,h/2-fl*(e@U)/d,d))
        if len(P)<2:continue
        (x0,y0,d0),(x1,y1,d1)=P;dx,dy=x1-x0,y1-y0;L=dx*dx+dy*dy+1e-6;t=((xx-x0)*dx+(yy-y0)*dy)/L;D=np.abs((xx-x0)*dy-(yy-y0)*dx)/math.sqrt(L);tc=np.clip(t,0,1);dd=d0+(d1-d0)*tc;W=(r0+(r1-r0)*tc)*fl/dd
        A=a*np.exp(-(D/np.maximum(W,1))**2*2.2)*ss(-.05,.25,t)*ss(1.05,.55,t)*ss(-4,4,Z-dd);S+=A[...,None]*hx(col)
    S=np.stack([np.asarray(Image.fromarray(gf(S[...,i],1.2).astype('f')).resize((w,h),Image.BILINEAR)) for i in range(3)],-1);return 1-(1-np.clip(c,0,1))*(1-np.clip(S,0,1))
PUFF=[]       # 软的东西：炊烟、蒸汽、雾、光点。(x,y,z,半径,浓淡,颜色,是不是光,往上拉长)
def puff(x,y,z,r,a,c,glow=False,st=1.):PUFF.append((x,y,z,r,a,c,glow,st))
def puffs(c,Zd,cam,F,Rr,U,fl,w,h):
    Q=[]
    for i,(x,y,z,r,a,col,gl,st) in enumerate(PUFF):
        q=np.array([x,y,z])-cam;d=q@F
        if d>r*.35+.3:Q.append((d,i,w/2+fl*(q@Rr)/d,h/2-fl*(q@U)/d,r*fl/d,r,a,col,gl,st))
    for d,i,sx,sy,R,r,a,col,gl,st in sorted(Q,reverse=True):
        if R<.35:continue
        Rm=R*1.25;x0,x1=int(max(0,sx-Rm)),int(min(w,sx+Rm+1));y0,y1=int(max(0,sy-Rm*st)),int(min(h,sy+Rm*st+1))
        if x1<=x0 or y1<=y0:continue
        k=max(1,int((x1-x0)/160)) if not gl else 1;yy,xx=np.mgrid[y0:y1:k,x0:x1:k].astype(float);u,v=(xx-sx)/R,(yy-sy)/(R*st);e=u*u+v*v
        if gl:A=a*np.exp(-e*4.5)
        else:n=samp(T2,u*.13+i*.37,v*.13+i*.21);A=a*ss(1.25,.15,np.sqrt(e)+.16*n)
        A=A*ss(-r*.25,r*.6,Zd[y0:y1:k,x0:x1:k]-d+(r*.1 if gl else 0))
        if k>1:A=np.asarray(Image.fromarray(A.astype('f')).resize((x1-x0,y1-y0),Image.BILINEAR))
        P_=c[y0:y1,x0:x1];cc=hx(col);A=A[...,None];c[y0:y1,x0:x1]=P_+A*cc*(1.15-np.clip(P_,0,1)*.6) if gl else P_*(1-A)+cc*A
    return c
_mk=tk.mkmat
def mkmat(n):m=_mk(n);m.pass_index=grp(n);return m
tk.mkmat=mkmat
def proj(cam,tgt,lens,w,h):
    f=np.array(tgt,float)-cam;f/=np.linalg.norm(f);r=np.cross(f,[0,0,1]);r/=np.linalg.norm(r);r=-r if 0 else r;u=np.cross(r,f);return f,-r,u,lens/36*w
def render(out,cam,tgt,lens,w,h,spp,exp,G):
    C=G['C'];P=C.A;S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=spp;S.cycles.use_adaptive_sampling=False;S.cycles.use_denoising=False;S.cycles.max_bounces=1;S.cycles.diffuse_bounces=0;S.cycles.glossy_bounces=0;S.cycles.transparent_max_bounces=P.get("tmb",4);S.cycles.film_exposure=1
    S.render.film_transparent=True;S.render.resolution_x,S.render.resolution_y=w,h;S.view_settings.view_transform='Raw';wd=bpy.data.worlds.new('w');S.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[1].default_value=0;wd.light_settings.distance=P.get('aod',3)
    for l in[l for l in bpy.data.lights if l.type=='SUN']:l.energy=0
    az,el=[math.radians(v) for v in P['sun']];l=bpy.data.lights.new('s','SUN');l.energy=math.pi;l.angle=.004;o=bpy.data.objects.new('s',l);SD=Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el)));o.rotation_euler=(-SD).to_track_quat('-Z','Y').to_euler();S.collection.objects.link(o)
    c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);S.collection.objects.link(o);o.location=(cam[0],-cam[1],cam[2]);o.rotation_euler=(Vector((tgt[0],-tgt[1],tgt[2]))-o.location).to_track_quat('-Z','Y').to_euler();c.lens=lens;c.clip_end=20000;S.camera=o
    v=S.view_layers[0]
    for a in('use_pass_z','use_pass_normal','use_pass_position','use_pass_diffuse_color','use_pass_diffuse_direct','use_pass_emit','use_pass_ambient_occlusion','use_pass_material_index'):setattr(v,a,True)
    im=S.render.image_settings
    try:im.media_type='MULTI_LAYER_IMAGE'
    except Exception:pass
    im.file_format='OPEN_EXR_MULTILAYER';im.color_depth='32';im.exr_codec='NONE';f=out[:-4]+'_pass.exr';S.render.filepath=f;bpy.ops.render.render(write_still=True);E=exr(f)
    import os;os.remove(f);q={k.split('.',1)[1] if k.count('.')>1 else k:v for k,v in E.items()};np.savez(out[:-4]+'.npz',**q);comp(q,out,cam,tgt,lens,w,h,(SD.x,-SD.y,SD.z),G)
def lampblur(L,d,h):
    if L.max()<=0:return L
    z=np.log(np.clip(d,.5,2000));o=np.zeros_like(L);W=np.zeros_like(L);k=max(2,int(round(5*h/900)))
    from scipy.ndimage import shift
    for i in range(-4,5):
        for j in range(-4,5):
            a,b=i*k,j*k;L2=np.roll(L,(a,b),(0,1));z2=np.roll(z,(a,b),(0,1));w=np.exp(-(i*i+j*j)/9)*(np.abs(z-z2)<.06);o+=L2*w;W+=w
    return gf(o/W,1.0)
def aoblur(a,d,N,h):          # 只在同一面、同样远近的地方抹平颗粒
    z=np.log(np.clip(d,.5,2000)).astype('f4');k=max(1,int(round(1.7*h/900)));a=a.astype('f4');N=N.astype('f4');o=np.zeros_like(a);W=np.zeros_like(a)
    for i in range(-4,5):
        for j in range(-4,5):
            s=(i*k,j*k);r=lambda q:np.roll(q,s,(0,1));w=math.exp(-(i*i+j*j)/10)*(np.abs(z-r(z))<.05)*((N*r(N)).sum(-1)>.9);o+=r(a)*w;W+=w
    return np.where(W>.5,o/np.maximum(W,1e-6),a)
def comp(q,out,cam,tgt,lens,w,h,SD,G):
    C=G['C'];P=C.A;K=lambda n:next(v for k,v in q.items() if k.lower()==n.lower() or k.lower().endswith('.'+n.lower()));get3=lambda n,s='RGB':np.stack([K(f'{n}.{c}') for c in s],-1).astype(float)
    if any('DiffCol' in k for k in q):nD,nL,nE,nA,nN,nP,nI='DiffCol','DiffDir','Emit','AO','Normal','Position','IndexMA'
    else:nD,nL,nE,nA,nN,nP,nI='Diffuse Color','Diffuse Direct','Emission','Ambient Occlusion','Normal','Position','Material Index'
    A=get3(nD);D=get3(nL);Em=get3(nE);ao=get3(nA).mean(-1);N=get3(nN,'XYZ');Po=get3(nP,'XYZ');N[...,1]*=-1;Po[...,1]*=-1;I=np.round(K(nI+'.X') if any(k.endswith(nI+'.X') for k in q) else K(nI+'.V') if any(k.endswith(nI+'.V') for k in q) else K(nI)).astype(int);al=K('Combined.A') if any('Combined.A' in k for k in q) else (np.abs(Po).sum(-1)>0).astype(float)
    ao=aoblur(ao,np.linalg.norm(Po-np.array(cam),axis=-1),N,h)
    F,Rr,U,fl=proj(np.array(cam),tgt,lens,w,h);Y,X=np.mgrid[0:h,0:w].astype(float);xc=(X-w/2+.5)/fl;yc=-(Y-h/2+.5)/fl;V=F+xc[...,None]*Rr+yc[...,None]*U;V/=np.linalg.norm(V,axis=-1)[...,None];yh=h/2+fl*F[2]/math.hypot(F[0],F[1])
    dist=np.linalg.norm(Po-np.array(cam),axis=-1);dist=np.where(al>.01,dist,1e5)
    if P.get('seaq'):I=np.where((dist>400)&(Po[...,2]<.6)&(al>.2),2,I)
    # 天
    t=np.clip((yh-Y)/(yh+1),0,1);cs=[hx(c) for c in P['sky']];ks=P['skyk'];sky=np.zeros((h,w,3))
    for i in range(3):sky[...,i]=np.interp(t,ks,[c[i] for c in cs])
    sx=SD[0]*Rr[0]+SD[1]*Rr[1]+SD[2]*Rr[2];sf=float(np.dot(SD,F));sy=float(np.dot(SD,U))
    gl=P.get('glow')
    if gl:gx,gy,gr,gc,gs=gl;g=np.exp(-(((X/w-gx)/gr)**2+((Y/w-gy)/(gr*.62))**2));sky=mix(sky,hx(gc),g*gs)
    ci=ss(.2,2.4,mc(T2,[np.mod((Y/w*1.7+X/w*.25)*512*1.3,512),np.mod((X/w*.33-Y/w*.1)*512*1.2,512)],order=1,mode='wrap'))*ss(.25,.6,t)*.38;sky=mix(sky,hx(P['cirrus']),ci)
    Lc=np.array(P['cl']);Lc=Lc/np.linalg.norm(Lc)
    for k,sp in enumerate(P['clouds']):
        c,a=clouds(w,h,yh,Lc,[(x,yh/w+b,cw,ch) for x,b,cw,ch in sp[1]],[hx(v) for v in P['cpal']],sp[0]);sky=mix(sky,mix(c,hx(P['fog']),np.full((h,w),sp[2])),np.clip(a,0,1)*sp[3])
    for amp,s,sd,off,col in P.get('ridges',()):
        r=ridge(w,yh+2,amp,s,sd,off);m=np.clip((Y-r[None])+.5,0,1);sh=ridge(w,yh+2,amp,s,sd,off);k=np.clip((Y-r[None])/(amp*w*.9),0,1);sl=np.gradient(gf(r,3))[None]*np.ones((h,1));cc=mix(np.broadcast_to(hx(col),(h,w,3)),hx(P['fog']),ss(0,1,k)*.75);cc=cc*(1+.05*np.sign(sl)*ss(0,.12,np.abs(sl))[...,None] if 0 else 1);sky=mix(sky,cc,m)
    # 底色：更干净，带一点手绘的深浅
    a_=srgb(A);lu=a_.mean(-1,keepdims=True);a_=np.clip(lu+(a_-lu)*P.get('sat',1.18),0,1);wn=samp(T2,(Po[...,0]+Po[...,2]*.6)*.021,(Po[...,1]+Po[...,2]*.8)*.021);a_=a_*(1+.035*wn[...,None]);hu=np.stack([.02*wn,.0*wn,-.025*wn],-1);a_=np.clip(a_+hu,0,1)
    g5=I==5;up=N[...,2]
    green=(a_[...,1]>a_[...,0]*1.05)&(a_[...,1]>a_[...,2]*1.25)&g5
    gn=samp(T2,Po[...,0]*.012,Po[...,1]*.012);gm=samp(T1,Po[...,0]*.05,Po[...,1]*.05);gk=ss(.2,.5,gn+.35*gm);a_=np.where(green[...,None],mix(a_*hx(P['grass'][0])/a_.max(-1,keepdims=True).clip(.3),a_*0+hx(P['grass'][1]),gk*.55),a_);lg=(a_[...,1]>a_[...,0]*1.12)&(a_[...,1]>a_[...,2]*1.5)&g5;a_=np.where(lg[...,None]&bool(P.get('river')),mix(a_,hx(P['grass'][0])*np.ones(3),np.full(lg.shape,.6)),a_)
    if P.get('plain'):kk=ss(500,900,dist)*(up>.8)*g5;pn=samp(T2,Po[...,0]*.0011,Po[...,1]*.0011)+.5*samp(T1,Po[...,0]*.004,Po[...,1]*.004);a_=mix(a_,np.where((pn>.35)[...,None],hx('#6f7a52'),np.where((pn<-.5)[...,None],hx('#d8b65a'),hx('#a9a558'))),kk)
    if P.get('wmap'):a_=P['wmap'](a_,I,Po,N)
    # 受光：两层的影子
    B=D[...,2];lamp=np.clip(D[...,0]-D[...,2],0,None);lamp=aoblur(lampblur(np.minimum(lamp,P.get('lampclip',6)),dist,h),dist,N,h);B=np.where(I==1,gf(B,1.0),gf(B,.7));s=ss(.10,.24,B);s2=ss(.45,.8,B)
    cs_=samp(T2,Po[...,0]*.0016+.2,Po[...,1]*.0016+.1);cm=1-P.get('cshad',.0)*ss(.35,.8,cs_)*ss(120,260,dist);s=s*cm
    if (I==8).any():        # 草叶的光照跟着脚下的地
        kg=((I==5)|(I==7)).astype(float);s=np.where(I==8,np.clip(gf(s*kg,5*h/900+1)/np.maximum(gf(kg,5*h/900+1),1e-3)+(gf(kg,5*h/900+1)<1e-3),0,1),s);ao=np.where(I==8,.8+.2*ao,ao)
    sun=hx(P['sunc'])*P['sunk'];shd=hx(P['shc'])*P['shk'];lit=a_*sun*(1+.07*(s2-.5))[...,None];sk=np.where(I==8,1.,np.clip(N[...,2]*.5+.5,0,1));shc=a_*mix(np.broadcast_to(hx(P['bounce'])*P['shk'],a_.shape),shd,.35+.65*sk)
    if P.get('lsh'):lf_=(I==1)[...,None]&(a_[...,:1]>a_[...,1:2]*1.08);shc=np.where(lf_,a_*mix(hx(P['lsh'][0]),hx(P['lsh'][1]),.25+.75*sk),shc);ao=np.where(lf_[...,0],.55+.45*ao,ao)
    c=mix(shc,lit,s);term=np.exp(-((np.where(I==8,1.,B)-.16)/.07)**2)*(1-ss(.0,.02,.02-B))*np.where(I==1,.25,.5);c=c+term[...,None]*a_*(hx(P['term'])-.4)*.35
    c=c*mix(hx(P['aoc']),np.ones(3),ss(.1,.95,gf(ao,.6)))
    c=c+a_*np.minimum(lamp,2.2)[...,None]*hx(P.get('lampc','#ffb35c'))*P.get('lampk',.8)
    c=np.where((I==1)[...,None],c+(ss(.55,.95,B)*.10)[...,None]*hx('#fff2a0')*P['sunk'],c)
    # 边上亮一线
    Ng=np.stack([gf(N[...,i],1.1) for i in range(3)],-1);ed=np.clip(1-np.linalg.norm(Ng,axis=-1),0,1);dz=np.log(dist+1);lp=dz-gf(dz,1.5);ed=ed*(np.abs(lp)<.02)*(I==7)*ss(130,15,dist);c=c+(ed*.55*(.35+.65*s))[...,None]*sun*.6
    # 人物描边
    ch=(I==6).astype(float)
    if ch.any():
        e=np.clip(gf(ch,1.0)-ch,0,1)*(1-ch);c=mix(c,hx('#3a2c3f')*np.ones(3),np.clip(e*2.6,0,.85));zz=np.where(I==6,dz,0);eg=np.hypot(*np.gradient(zz))*(gf(ch,1)>.98);ne=sum(np.hypot(*np.gradient(N[...,i])) for i in range(3))*(gf(ch,1.2)>.97);c=mix(c,c*.45,np.clip(eg*60,0,.7));c=c
    em=np.isin(I,(3,4));e_=srgb(Em)
    c=np.where((I==4)[...,None],e_*1.15,c)
    gls=I==3;gy_=np.mod(Po[...,2]*.9+(Po[...,0]+Po[...,1])*.7,1.9)/1.9;gc=mix(np.broadcast_to(hx(P['glass'][0]),c.shape),hx(P['glass'][1]),ss(.2,.95,np.clip(V[...,2]*2+.5+0*gy_,0,1)*.0+np.mod(Po[...,2],2.6)/2.6));gc=gc+((np.abs(gy_-.45)<.10)|(np.abs(gy_-.62)<.03))[...,None]*.14;hot=e_.max(-1)>.05;c=np.where(gls[...,None],np.where(hot[...,None],e_*P.get('winl',1.1),gc*(.72+.28*s)[...,None]),c)
    if P.get('glmed'):
        from scipy.ndimage import median_filter as mf,binary_closing as bc
        gm=bc(gls&(dist>14),iterations=2);c=np.where(gm[...,None],np.stack([mf(c[...,i],7) for i in range(3)],-1),c)
    # 空气
    fo=1-np.exp(-np.clip(dist-P.get('fog0',35),0,None)/P['fogd']);hh=np.exp(-np.clip(Po[...,2],0,None)/P.get('fogh',60));c=mix(c,hx(P['fog']),np.clip(fo*(.45+.55*hh),0,.93)*(~hot|((I!=3)&(I!=4))))
    if P.get('bandc'):c=mix(c,hx(P['bandc']),ss(P.get('band0',1000),3200,dist)*(al>.01)*(Po[...,2]<120)*.9)
    base=mix(sky,c,np.clip(al,0,1))
    # 河和池塘：水面有自己的高度，倒影一步一步找
    if P.get('river') and (I==2).any():
        wa=I==2;yy,xx=np.nonzero(wa);p0=Po[yy,xx];wx,wy=p0[:,0],p0[:,1];t0=dist[yy,xx];Gs,hx_,hy_,OX,OY=[G[k] for k in('Gs','hx','hy','OX','OY')];dp=np.clip(p0[:,2]-mc(Gs,[(wy+OY)/6-.5-hy_,(wx+OX)/6-.5-hx_],order=1,mode='nearest'),0,9)*P.get('dpk',2.2);v=V[yy,xx]
        r1=samp(T1,wx*.03,wy*.03);r2=samp(T1,wx*.09+.3,wy*.09);r3=samp(T1,wx*.3,wy*.3);k=P.get('rip',.03);nx=k*(r1*.6+r2*.5*np.exp(-t0/60)+r3*.35*np.exp(-t0/18));ny=k*(samp(T1,wx*.031+.5,wy*.03)*.6+samp(T1,wx*.1,wy*.09+.6)*.5*np.exp(-t0/60));n=np.stack([nx,ny,np.ones_like(nx)],-1);n/=np.linalg.norm(n,axis=1)[:,None];r=v-2*(v*n).sum(1)[:,None]*n;r[:,2]=np.maximum(r[:,2],.01)
        zb=np.where((al>.5)&~wa,((Po-np.array(cam))@F),1e9);got=np.zeros(len(yy),bool);col=np.zeros((len(yy),3));t=.25;pr_=None;act=np.arange(len(yy))
        def pj(q):
            dd=np.maximum(q@F,.05);return w/2+fl*(q@Rr)/dd,h/2-fl*(q@U)/dd,dd
        for i in range(70):
            st=t*.105+.12;t+=st;q=p0[act]+r[act]*t-np.array(cam);sx_,sy_,dd=pj(q);ix=np.round(sx_).astype(int);iy=np.round(sy_).astype(int);ins=(ix>=0)&(ix<w)&(iy>=0)&(iy<h);z=np.where(ins,zb[np.clip(iy,0,h-1),np.clip(ix,0,w-1)],1e9);hit=ins&(dd>z)&(dd-z<st*1.5+.8)
            if hit.any():          # 再细细找一遍，免得远处的倒影沾到近处的船
                hi=np.nonzero(hit)[0];fine=np.zeros(len(hi),bool)
                for kk in range(1,9):sf,tf,df=pj(p0[act[hi]]+r[act[hi]]*(t-st+st*kk/8)-np.array(cam));jx=np.clip(np.round(sf).astype(int),0,w-1);jy=np.clip(np.round(tf).astype(int),0,h-1);zf=zb[jy,jx];fine|=(df>zf-.02*st)&(df-zf<st*.22+.35)
                hit[hi]=fine
            col[act[hit]]=base[iy[hit],ix[hit]];got[act[hit]]=True;act=act[~hit]
            if not len(act):break
        sx_,sy_,_=pj(r);sc=np.stack([mc(sky[...,i],[np.clip(sy_,0,min(h-1,yh-1)),np.clip(sx_,0,w-1)],order=1,mode='nearest') for i in range(3)],-1);col=np.where(got[:,None],col,sc)
        rf=np.zeros((h,w,3));rf[yy,xx]=col;wt_=np.zeros((h,w));wt_[yy,xx]=1;g=lambda q:gf(q,[1.6*h/900,.7]);den=np.maximum(g(wt_),1e-3);rf=np.stack([g(rf[...,i])/den for i in range(3)],-1)[yy,xx]
        pr=[hx(c_) for c_ in P['water']];wc=np.stack([np.interp(dp,[0,.7,2.2,4,7],[p[i] for p in pr]) for i in range(3)],-1);fr=np.clip(.14+.86*(1-np.clip(-v[:,2],0,1))**3.2,0,P.get('refl',.6))[:,None];sh_=s[yy,xx][:,None];W_=(wc*(.93+.07*np.sign(r1*.6+r2))[:,None]*(.76+.24*sh_)*hx(P.get('wsun','#ffffff')))*P.get('wk',1)*(1-fr)+rf*fr
        f1=ss(.30,.10,np.abs(dp-.35+.25*r1))*.55*np.exp(-t0/200);W_=W_*(1-f1[:,None])+f1[:,None]*hx(P.get('foam','#ffffff'))*(.5+.5*P['sunk']);sp=ss(1.5,2.1,samp(T1,wx*.12,wy*.12)+.7*r3+P.get('spk',0));W_=W_+(sp*.7)[:,None]*hx(P.get('spc','#fffbe8'));
        if P.get('seaq'):          # 远海：安静的颜色，越远越淡，只留很淡的横纹
            q=ss(200,3500,t0);q=hx('#5fb1c4')*(1-q[:,None])+hx('#a6d0da')*q[:,None];q=q*(1+.035*np.sign(samp(T1,wx*.004,wy*.004))*np.exp(-t0/2500))[:,None];k_=(ss(150,480,t0)*.92)[:,None];W_=W_*(1-k_)+q*k_
        base[yy,xx]=W_
    # 水
    wa=(I==2)|((al>.5)&(dist>5000))
    if wa.any() and not P.get('river'):
        t0=np.clip(-cam[2]/np.minimum(V[...,2],-1e-4),0,30000);wx,wy=cam[0]+V[...,0]*t0,cam[1]+V[...,1]*t0;Gs,hx_,hy_,OX,OY=[G[k] for k in('Gs','hx','hy','OX','OY')];dp=-mc(Gs,[(wy+OY)/6-.5-hy_,(wx+OX)/6-.5-hx_],order=1,mode='nearest');dp=dp+.25*samp(T2,wx*.02,wy*.02)
        pr=[hx(v) for v in P['water']];wc=np.zeros((h,w,3))
        for i in range(3):wc[...,i]=np.interp(dp,[0,.7,2.2,6,14],[p[i] for p in pr])
        r1=samp(T1,wx*.045,wy*.045);r2=samp(T1,wx*.16+.3,wy*.16);r3=samp(T1,wx*.5,wy*.5);nf=np.exp(-t0/160);rp=(r1*.6+r2*.55*np.exp(-t0/60)+r3*.3*np.exp(-t0/22))
        by=2*yh-Y;bk=np.where((I==2)[...,None],np.nan,base);rb=base.copy();ny=np.clip(by-(2+rp*(7+18*nf))*h/900*1.0,0,yh-1);nx=np.clip(X+rp*(5+10*nf)*h/900,0,w-1)
        nw=~wa;low=np.where(nw[...,None],base,sky);rf=np.stack([mc(low[...,i],[ny,nx],order=1) for i in range(3)],-1);rf=np.stack([gf(rf[...,i],[2.2,.8]) for i in range(3)],-1)
        fr=np.clip(.16+.78*(1-np.clip(-V[...,2],0,1))**5,0,P.get('refl',.62));wc=wc*(.93+.07*np.sign(rp))[...,None];
        ca=np.abs(samp(T1,wx*.09+.1*r1*.1,wy*.09+.07*r2*.1));ca2=np.abs(samp(T1,wx*.075+.5,wy*.082+.2));cu=ss(.16,.0,np.minimum(ca,ca2*1.2))*np.exp(-np.clip(dp,0,9)/2.0)*np.exp(-t0/55);wc=wc+cu[...,None]*.16
        wt=mix(wc*(.80+.20*s)[...,None]*hx(P.get('wsun','#ffffff')),rf,fr);
        f1=ss(.34,.18,np.abs(dp-.10+.12*r1))+.7*ss(.10,.03,np.abs(dp-.62+.2*r1+.05*r2));wt=mix(wt,hx(P.get('foam','#ffffff')),np.clip(f1,0,1)*.8*np.exp(-t0/420))
        sp=ss(1.55,2.2,samp(T1,wx*.11,wy*.35)+.8*r3*np.exp(-t0/60)+P.get('spk',0)+P.get('spd',0)*np.exp(-((X/w-P.get('spx',.2))/.13)**2));wt=wt+sp[...,None]*hx(P.get('spc','#fffbe8'))*(.8*ss(.0,.04,(Y-yh)/h))[...,None]
        wt=mix(wt,hx(P['fog']),np.clip(1-np.exp(-np.clip(t0-90,0,None)/900),0,.9));base=np.where(wa[...,None],wt,base)
    if SHAFT:base=shafts(base,np.where(al>.3,((Po-np.array(cam))@F),1e6),np.array(cam,float),F,Rr,U,fl,w,h)
    if PUFF:base=puffs(base,np.where(al>.3,((Po-np.array(cam))@F),1e6),np.array(cam,float),F,Rr,U,fl,w,h)
    if P.get('seaq'):          # 海天相接的一线：去掉渲染留下的黑点
        q=max(3,int(5*h/900));lo_,hi_=max(q,int(yh)-2*q),min(h-q,int(yh)+2*q)
        up_,dn_=base[lo_-q:hi_-q],base[lo_+q:hi_+q];cu=base[lo_:hi_];fa=(np.maximum(np.where(al>.99,dist,1e5),0)[lo_:hi_]>1200);bd=(cu.mean(-1)<np.minimum(up_.mean(-1),dn_.mean(-1))-.03)&fa;base[lo_:hi_]=np.where(bd[...,None],(up_+dn_)/2,cu)
    # 近处的光：泛光
    lm=np.clip(base-P.get('bt',.86),0,None);bl=sum(np.stack([gf(lm[...,i],s_*h/900) for i in range(3)],-1)*k for s_,k in((4,.55),(14,.5),(45,.55)));c=base+bl*P.get('bk',.9)
    if P.get('haze'):gx,gy,gr,gc,gs=P['haze'];g=np.exp(-(((X/w-gx)/gr)**2+((Y/w-gy)/gr)**2));c=1-(1-np.clip(c,0,1))*(1-(g*gs)[...,None]*hx(gc))
    c=np.clip(c,0,1);c=c+(.10*(c-.5)*(1-np.abs(2*c-1)));Image.fromarray((np.clip(c,0,1)*255+.5).astype('uint8')).resize(P.get('size',(1600,900)),Image.LANCZOS).save(out,quality=94)
