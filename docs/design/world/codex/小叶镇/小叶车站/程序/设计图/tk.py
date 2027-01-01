# 共用零件：用 Blender 画地方的样子。坐标 x 向右，y 向下（和地图一样），z 向上；画的时候 y 反过来
import bpy,math,random,numpy as np
from mathutils import Vector
M={};DEF={};GRAIN=False;VIEW='Standard'
def _lin(c):
    if isinstance(c,str):c=[int(c[i:i+2],16)/255 for i in(1,3,5)]
    return tuple((v/12.92 if v<=.04045 else((v+.055)/1.055)**2.4) for v in c[:3])+(1,)
def mat(n,c,kind='plain',c2=None,rough=.8,em=0,bw=.3,rh=.25,mt=.02,metal=0,var=.06,mc=None,alpha=1):DEF[n]=dict(c=c,kind=kind,c2=c2,rough=rough,em=em,bw=bw,rh=rh,mt=mt,metal=metal,var=var,mc=mc,alpha=alpha);return n
def shade(c,k):
    r=[int(c[i:i+2],16) for i in(1,3,5)];return '#'+''.join('%02x'%max(0,min(255,int(v*k))) for v in r)
def mkmat(n):
    d=DEF[n];m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;N=t.nodes;L=t.links;b=N['Principled BSDF'];b.inputs['Roughness'].default_value=d['rough'];b.inputs['Metallic'].default_value=d['metal']
    c=_lin(d['c'])
    if d['kind']=='img':
        i=N.new('ShaderNodeTexImage');i.image=bpy.data.images.load(d['c2']);u=N.new('ShaderNodeUVMap');L.new(u.outputs[0],i.inputs[0]);L.new(i.outputs[0],b.inputs['Base Color'])
        if d.get('grain') or GRAIN:
            g=N.new('ShaderNodeNewGeometry');q=N.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=.5;q.inputs['Detail'].default_value=6;L.new(g.outputs['Position'],q.inputs[0]);mr=N.new('ShaderNodeMapRange');mr.inputs['From Min'].default_value=.3;mr.inputs['From Max'].default_value=.7;mr.inputs['To Min'].default_value=.88;mr.inputs['To Max'].default_value=1.08;L.new(q.outputs[0],mr.inputs[0]);h=N.new('ShaderNodeHueSaturation');L.new(i.outputs[0],h.inputs['Color']);L.new(mr.outputs[0],h.inputs['Value']);L.new(h.outputs[0],b.inputs['Base Color'])
            q2=N.new('ShaderNodeTexNoise');q2.inputs['Scale'].default_value=3;q2.inputs['Detail'].default_value=5;L.new(g.outputs['Position'],q2.inputs[0]);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.4;bp.inputs['Distance'].default_value=.05;L.new(q2.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
        return m
    b.inputs['Base Color'].default_value=c
    if d['kind'] in('brick','tile','plank','stone'):
        k=N.new('ShaderNodeTexBrick');k.inputs['Color1'].default_value=c;k.inputs['Color2'].default_value=_lin(d['c2'] or shade(d['c'],.9));k.inputs['Mortar'].default_value=_lin(d['mc'] or shade(d['c'],.62));k.inputs['Scale'].default_value=1;k.inputs['Mortar Size'].default_value=d['mt'];k.inputs['Brick Width'].default_value=d['bw'];k.inputs['Row Height'].default_value=d['rh'];k.inputs['Mortar Smooth'].default_value=.3
        u=N.new('ShaderNodeUVMap');src=u.outputs[0]
        if d['kind']=='stone':
            ns=N.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=1.7;mx=N.new('ShaderNodeVectorMath');mx.operation='MULTIPLY_ADD';L.new(u.outputs[0],ns.inputs[0]);L.new(ns.outputs['Color'],mx.inputs[0]);mx.inputs[1].default_value=(.16,.16,0);L.new(u.outputs[0],mx.inputs[2]);src=mx.outputs[0]
        L.new(src,k.inputs[0]);L.new(k.outputs[0],b.inputs['Base Color']);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.35;bp.inputs['Distance'].default_value=.02;bp.invert=True;L.new(k.outputs[1],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    elif d['kind']=='earth':   # 抹泥墙：大块深浅、往下流的雨痕、细颗粒和手抹的起伏
        g=N.new('ShaderNodeNewGeometry')
        def nz(sc,dt=3,vz=1):
            mp=N.new('ShaderNodeVectorMath');mp.operation='MULTIPLY';mp.inputs[1].default_value=(sc,sc,sc*vz);L.new(g.outputs['Position'],mp.inputs[0]);q=N.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=1;q.inputs['Detail'].default_value=dt;L.new(mp.outputs[0],q.inputs[0]);return q.outputs[0]
        def rg(o,a,b_):
            q=N.new('ShaderNodeMapRange');q.inputs['From Min'].default_value=.3;q.inputs['From Max'].default_value=.7;q.inputs['To Min'].default_value=a;q.inputs['To Max'].default_value=b_;L.new(o,q.inputs[0]);return q.outputs[0]
        def mu(a,b_):q=N.new('ShaderNodeMath');q.operation='MULTIPLY';L.new(a,q.inputs[0]);L.new(b_,q.inputs[1]);return q.outputs[0]
        v=d['var'];k=mu(mu(rg(nz(.35),1-v,1+v*.7),rg(nz(1.6,4,.18),1-v*.8,1+v*.5)),rg(nz(9,2),1-v*.35,1+v*.35));hs_=N.new('ShaderNodeHueSaturation');hs_.inputs['Color'].default_value=c;L.new(k,hs_.inputs['Value']);L.new(hs_.outputs[0],b.inputs['Base Color'])
        ad=N.new('ShaderNodeMath');ad.operation='ADD';L.new(nz(2.2,2),ad.inputs[0]);q=N.new('ShaderNodeMath');q.operation='MULTIPLY';q.inputs[1].default_value=.3;L.new(nz(14,3),q.inputs[0]);L.new(q.outputs[0],ad.inputs[1]);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.55;bp.inputs['Distance'].default_value=.09;L.new(ad.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    elif d['kind']=='wat':   # 小水面
        g=N.new('ShaderNodeNewGeometry');n_=N.new('ShaderNodeTexNoise');n_.inputs['Scale'].default_value=d['bw'];n_.inputs['Detail'].default_value=2;L.new(g.outputs['Position'],n_.inputs[0]);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=d['rh'];bp.inputs['Distance'].default_value=.03;L.new(n_.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);b.inputs['Specular IOR Level'].default_value=.9
    elif d['kind']=='plain' and d['var'] and not d['em']:
        g=N.new('ShaderNodeNewGeometry');ns=N.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=.7;ns.inputs['Detail'].default_value=3;L.new(g.outputs['Position'],ns.inputs[0]);r=N.new('ShaderNodeMapRange');r.inputs['From Min'].default_value=.3;r.inputs['From Max'].default_value=.7;r.inputs['To Min'].default_value=1-d['var']*1.6;r.inputs['To Max'].default_value=1+d['var'];L.new(ns.outputs[0],r.inputs[0]);h=N.new('ShaderNodeHueSaturation');h.inputs['Color'].default_value=c;L.new(r.outputs[0],h.inputs['Value']);L.new(h.outputs[0],b.inputs['Base Color'])
    if d['em']:b.inputs['Emission Color'].default_value=c;b.inputs['Emission Strength'].default_value=d['em']
    if d['alpha']<1:b.inputs['Alpha'].default_value=d['alpha']
    return m
def face(m,P,uv=None,sm=False):
    if m not in M:M[m]=([],[],[],[])
    V,F,U,S=M[m];i=len(V);V.extend((p[0],-p[1],p[2]) for p in P);F.append(tuple(range(i,i+len(P))));S.append(sm)
    if uv is None:
        a,b=Vector(P[0]),Vector(P[1]);u=(b-a);u=u.normalized() if u.length>1e-6 else Vector((1,0,0));n=u.cross(Vector(P[-1])-a);v=n.cross(u);v=v.normalized() if v.length>1e-6 else Vector((0,0,1));uv=[((Vector(p)-a).dot(u),(Vector(p)-a).dot(v)) for p in P]
        if abs(u.z)<.01 and abs(n.normalized().z)<.3:uv=[(q[0],p[2]) for q,p in zip(uv,P)]
    U.extend(uv)
class Fr: # 局部坐标：原点、角度。u 沿正面，v 往外（街的方向），z 往上
    def __init__(s,x,y,a,z=0):s.x,s.y,s.a,s.z=x,y,a,z;s.c,s.s=math.cos(a),math.sin(a)
    def __call__(s,u,v,z):return(s.x+u*s.c-v*s.s,s.y+u*s.s+v*s.c,s.z+z)
    def box(s,m,u0,v0,z0,u1,v1,z1,skip=''):
        q=lambda a,b,c:s(a,b,c)
        if 'f' not in skip:face(m,[q(u1,v1,z0),q(u0,v1,z0),q(u0,v1,z1),q(u1,v1,z1)])
        if 'b' not in skip:face(m,[q(u0,v0,z0),q(u1,v0,z0),q(u1,v0,z1),q(u0,v0,z1)])
        if 'l' not in skip:face(m,[q(u0,v1,z0),q(u0,v0,z0),q(u0,v0,z1),q(u0,v1,z1)])
        if 'r' not in skip:face(m,[q(u1,v0,z0),q(u1,v1,z0),q(u1,v1,z1),q(u1,v0,z1)])
        if 't' not in skip:face(m,[q(u0,v0,z1),q(u1,v0,z1),q(u1,v1,z1),q(u0,v1,z1)])
        if 'd' in skip:face(m,[q(u0,v1,z0),q(u1,v1,z0),q(u1,v0,z0),q(u0,v0,z0)])
    def quad(s,m,P,uv=None):face(m,[s(*p) for p in P],uv)
    def cyl(s,m,p,q,r,n=10,r2=None,cap=True):cyl(m,s(*p),s(*q),r,n,r2,cap)
    def ball(s,m,p,r,sq=1,n=10):ball(m,s(*p),r,sq,n)
def cyl(m,a,b,r,n=10,r2=None,cap=True):
    a,b=Vector(a),Vector(b);d=(b-a).normalized();u=d.orthogonal().normalized();w=d.cross(u);r2=r if r2 is None else r2
    A=[a+(u*math.cos(6.2832*i/n)+w*math.sin(6.2832*i/n))*r for i in range(n)];B=[b+(u*math.cos(6.2832*i/n)+w*math.sin(6.2832*i/n))*r2 for i in range(n)]
    for i in range(n):face(m,[A[i],A[(i+1)%n],B[(i+1)%n],B[i]],None,True)
    if cap:face(m,B);face(m,A[::-1])
def ball(m,c,r,sq=1,n=10,jit=0):
    k=max(4,n//2+1);R=[]
    for j in range(k+1):
        t=math.pi*j/k;R.append([(c[0]+r*math.sin(t)*math.cos(6.2832*i/n)*(1+random.uniform(-jit,jit)),c[1]+r*math.sin(t)*math.sin(6.2832*i/n)*(1+random.uniform(-jit,jit)),c[2]+r*sq*math.cos(t)) for i in range(n)])
    for j in range(k):
        for i in range(n):
            q=[R[j][i],R[j+1][i],R[j+1][(i+1)%n],R[j][(i+1)%n]]
            if j==0:q=q[:3]
            elif j==k-1:q=[q[0],q[1],q[3]]
            face(m,q,None,True)
def rope(m,a,b,sag=.6,r=.02,n=10,every=None):
    P=[];a,b=Vector(a),Vector(b)
    for i in range(n+1):t=i/n;p=a.lerp(b,t);p.z-=sag*4*t*(1-t);P.append(p)
    for i in range(n):cyl(m,P[i],P[i+1],r,5,cap=False)
    return P
def tree(x,y,z,s=1,ms=('leaf1','leaf2'),h=1.8,n=5,trunk='trunk'):
    cyl(trunk,(x,y,z-.3),(x,y,z+h*s*1.2),.16*s,7,.1*s,False);o=random.random()*6
    for i in range(n):a=o+i*6.283/max(1,n-1);k=0 if i==0 else .85;ball(random.choice(ms),(x+math.cos(a)*k*s,y+math.sin(a)*k*s,z+(h+.9+(0.9 if i==0 else random.uniform(0,.5)))*s),random.uniform(.85,1.15)*s,.88,10,.05)
def bush(x,y,z,s=.6,m='leaf1',fl=None):
    for i in range(3):ball(m,(x+random.uniform(-.5,.5)*s,y+random.uniform(-.5,.5)*s,z+.35*s),s*random.uniform(.6,.85),.8,8,.06)
    if fl:
        for i in range(9):ball(fl,(x+random.uniform(-1,1)*s,y+random.uniform(-1,1)*s,z+random.uniform(.5,1.05)*s),.13*s+.03,1,6)
def person(x,y,z,a=0,top='pc1',leg='pc4',skin='sk1',ear=1,h=1):
    f=Fr(x,y,a,z);k=h
    for e in(-.1,.1):f.cyl(leg,(e*k,0,0),(e*k,0,.62*k),.08*k,7)
    f.cyl(top,(0,0,.55*k),(0,0,1.12*k),.25*k,10,.15*k);f.ball(skin,(0,0,1.36*k),.23*k,1.02,12)
    for e in(-1,1):
        f.cyl(top,(e*.18*k,0,1.05*k),(e*.3*k,.12*k,.68*k),.06*k,6)
        if ear==1:f.cyl(skin,(e*.13*k,0,1.5*k),(e*.17*k,0,1.72*k),.08*k,5,.01)
        elif ear==2:f.cyl(skin,(e*.09*k,0,1.5*k),(e*.12*k,0,1.9*k),.05*k,6,.04*k)
        elif ear==3:f.ball(skin,(e*.2*k,0,1.52*k),.08*k,1,7)
DEDUP=False
def dedup(F,U,S):          # 两面都画的面只留一面，不然自己挡自己的光
    s=set();k=[]
    for i,f in enumerate(F):
        q=tuple(sorted(f))
        if q in s:continue
        s.add(q);k.append(i)
    if len(k)==len(F):return F,U,S
    o=[0]
    for f in F:o.append(o[-1]+len(f))
    S=list(S);return [F[i] for i in k],[u for i in k for u in U[o[i]:o[i+1]]],[S[i] for i in k]
def build():
    for n,(V,F,U,S) in M.items():
        _,ix,iv=np.unique(np.round(np.array(V,dtype='d')*2000).astype('int64'),axis=0,return_index=True,return_inverse=True);iv=iv.ravel();VV=np.array(V)[ix];FF=[tuple(int(iv[j]) for j in f[::-1]) for f in F]
        if DEDUP:FF,U,S=dedup(FF,U,S);F=FF
        me=bpy.data.meshes.new(n);me.from_pydata(VV.tolist(),[],FF);uv=me.uv_layers.new(name='UVMap');
        W=[];i=0
        for f in F:k=len(f);W.extend(U[i:i+k][::-1]);i+=k
        uv.data.foreach_set('uv',np.array(W,dtype='f').ravel());me.polygons.foreach_set('use_smooth',S);me.materials.append(mkmat(n));o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o);o.visible_shadow=not n.startswith(('lfx','bgx'))
def grid(name,X,Y,Z,img=None,uvb=None,mtl=None):
    ny,nx=Z.shape;V=np.stack([np.broadcast_to(X,(ny,nx)),-np.broadcast_to(Y[:,None],(ny,nx)),Z],-1).reshape(-1,3);i=np.arange(ny*nx).reshape(ny,nx);F=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
    me=bpy.data.meshes.new(name);me.vertices.add(len(V));me.vertices.foreach_set('co',V.astype('f').ravel());me.loops.add(F.size);me.loops.foreach_set('vertex_index',F.ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,F.size,4));me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));me.update()
    if img:
        x0,y0,x1,y1=uvb;uv=me.uv_layers.new(name='UVMap');q=V[F.ravel()];uv.data.foreach_set('uv',np.stack([(q[:,0]-x0)/(x1-x0),1-(-q[:,1]-y0)/(y1-y0)],-1).astype('f').ravel());mat(name,'#ffffff','img',img,rough=.9);me.materials.append(mkmat(name))
    else:me.materials.append(mkmat(mtl))
    o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);return o
def water(name,x0,y0,x1,y1,img,uvb):
    o=grid(name,np.linspace(x0,x1,2),np.linspace(y0,y1,2),np.zeros((2,2)),img,uvb);m=o.data.materials[0];N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF'];b.inputs['Roughness'].default_value=.12;g=N.new('ShaderNodeNewGeometry');n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=.35;n.inputs['Detail'].default_value=4;L.new(g.outputs['Position'],n.inputs[0]);p=N.new('ShaderNodeBump');p.inputs['Strength'].default_value=.25;p.inputs['Distance'].default_value=.5;L.new(n.outputs[0],p.inputs['Height']);L.new(p.outputs[0],b.inputs['Normal'])
def sky(top,hor,sun=(-50,35),es=3.6,amb=1.25,col='#fff1d6',sz=.02):
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;t=w.node_tree;N=t.nodes;L=t.links;b=N['Background'];g=N.new('ShaderNodeNewGeometry');s=N.new('ShaderNodeSeparateXYZ');r=N.new('ShaderNodeValToRGB');tc=N.new('ShaderNodeTexCoord');L.new(tc.outputs['Generated'],s.inputs[0]);L.new(s.outputs[2],r.inputs[0]);e=r.color_ramp.elements;e[0].color=_lin(hor);e[1].color=_lin(top);e[1].position=.45;L.new(r.outputs[0],b.inputs[0]);b.inputs[1].default_value=amb
    l=bpy.data.lights.new('sun','SUN');l.energy=es;l.color=_lin(col)[:3];l.angle=sz;o=bpy.data.objects.new('sun',l);az,el=math.radians(sun[0]),math.radians(sun[1]);o.rotation_euler=(-Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el)))).to_track_quat('-Z','Y').to_euler();bpy.context.scene.collection.objects.link(o)
def cloud(x,y,z,s):
    random.seed(int(x*7+y));n=random.choice([5,6,8]);d=math.atan2(y,x)+1.5708
    for i in range(n):
        u=(i-(n-1)/2)*.95;h=1-abs(u)/(n*.55)
        for j in range(2 if h<.55 else 3):ball('cloud',(x+math.cos(d)*(u+random.uniform(-.2,.2))*s,y+math.sin(d)*(u)*s,z+(j*.75*h+random.uniform(0,.15))*s),(.62+.42*h-.12*j)*s,.9,22)
def lamp(p,e,c='#ffc98a',r=.3):
    l=bpy.data.lights.new('p','POINT');l.energy=e;l.color=_lin(c)[:3];l.shadow_soft_size=r;o=bpy.data.objects.new('p',l);o.location=(p[0],-p[1],p[2]);bpy.context.scene.collection.objects.link(o)
def render(out,cam,tgt,lens=28,w=1600,h=900,spp=24,exp=.35,ortho=None):
    S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=spp;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.06;S.cycles.use_denoising=True;S.cycles.max_bounces=4;S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=2;S.cycles.transparent_max_bounces=6;S.render.resolution_x,S.render.resolution_y=w,h;S.view_settings.view_transform=VIEW
    if VIEW=='AgX':S.view_settings.look='AgX - Medium High Contrast'
    S.view_settings.gamma=1;S.view_settings.exposure=exp;S.render.use_persistent_data=True
    c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);S.collection.objects.link(o);o.location=(cam[0],-cam[1],cam[2]);o.rotation_euler=(Vector((tgt[0],-tgt[1],tgt[2]))-o.location).to_track_quat('-Z','Y').to_euler();c.lens=lens;c.clip_end=20000
    if ortho:c.type='ORTHO';c.ortho_scale=ortho
    S.camera=o;S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=92;S.render.filepath=out;bpy.ops.render.render(write_still=True)
