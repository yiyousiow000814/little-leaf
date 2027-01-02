# 两张设计图共用：材料、墙、窗、瓦、路、石板、树篱
import sys,json,math,os
exec(open('/tmp/w/head.py').read().replace("SHUT=lin('77664a');SHUT=[c*1.35 for c in SHUT]","SHUT=lin('8f8468')"))
import numpy as np
from shapely.geometry import Polygon,LineString,Point,MultiPolygon,box as sbox
from shapely.ops import unary_union
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
rng=np.random.default_rng(5)
# ---------- 材料 ----------
class N_:
    def __init__(s,name):
        s.m=bpy.data.materials.new(name);s.m.use_nodes=True;s.t=s.m.node_tree;s.b=s.t.nodes['Principled BSDF'];s.b.inputs['Specular IOR Level'].default_value=.25;s.pos=s.n('ShaderNodeNewGeometry').outputs['Position']
        s.col=s.n('ShaderNodeVertexColor');s.col.layer_name='c'
    def n(s,k,**p):
        q=s.t.nodes.new(k)
        for a,b in p.items():setattr(q,a,b)
        return q
    def link(s,a,b):s.t.links.new(a,b)
    def put(s,sock,v):
        if hasattr(v,'is_output') or hasattr(v,'links'):s.link(v,sock)
        else:sock.default_value=v
    def math(s,op,a,b=0.,c=None,clamp=False):
        q=s.n('ShaderNodeMath',operation=op,use_clamp=clamp);s.put(q.inputs[0],a);s.put(q.inputs[1],b)
        if c is not None:s.put(q.inputs[2],c)
        return q.outputs[0]
    def noise(s,scale,detail=3.,vec=None,stretch=None,rough=.55,off=(0,0,0)):
        v=vec or s.pos
        if stretch or off!=(0,0,0):
            q=s.n('ShaderNodeMapping');s.link(v,q.inputs[0]);q.inputs[3].default_value=stretch or (1,1,1);q.inputs[1].default_value=off;v=q.outputs[0]
        q=s.n('ShaderNodeTexNoise');s.link(v,q.inputs['Vector']);q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=detail;q.inputs['Roughness'].default_value=rough;return q.outputs[0]
    def scale(s,col,f):
        q=s.n('ShaderNodeVectorMath',operation='SCALE');s.put(q.inputs[0],col);s.put(q.inputs['Scale'],f);return q.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        q=s.n('ShaderNodeMix',data_type='RGBA',blend_type=mode);s.put(q.inputs[0],f);s.put(q.inputs[6],a if hasattr(a,'links') else (*a[:3],1.));s.put(q.inputs[7],b if hasattr(b,'links') else (*b[:3],1.));return q.outputs[2]
    def bump(s,h,dist,st=1.):
        q=s.n('ShaderNodeBump');s.put(q.inputs['Height'],h);q.inputs['Distance'].default_value=dist;q.inputs['Strength'].default_value=st;s.link(q.outputs[0],s.b.inputs['Normal'])
    def uv(s,layer='uv'):q=s.n('ShaderNodeUVMap');q.uv_map=layer;return q.outputs[0]
    def attr(s,k):q=s.n('ShaderNodeAttribute');q.attribute_name=k;return q.outputs['Fac']
    def ramp(s,f,a,b):q=s.n('ShaderNodeMapRange');s.put(q.inputs[0],f);q.inputs[1].default_value=a;q.inputs[2].default_value=b;return q.outputs[0]
    def out(s,col,rough=.8):
        s.put(s.b.inputs['Base Color'],col if hasattr(col,'links') else (*col[:3],1.));s.put(s.b.inputs['Roughness'],rough);return s.m
def mk_mats():
    D={}
    n=N_('plaster');a=n.noise(.55,2.);b=n.noise(5.,4.);c=n.noise(38.,3.);f=n.math('ADD',n.math('MULTIPLY_ADD',a,.17,.865),n.math('MULTIPLY',b,.10));h=n.math('ADD',n.math('MULTIPLY',b,1.),n.math('MULTIPLY',c,.16));n.bump(h,.014,.55);D['plaster']=n.out(n.scale(n.col.outputs[0],f),.92)
    n=N_('stone');a=n.noise(2.2,3.);b=n.noise(26.,4.);f=n.math('ADD',n.math('MULTIPLY_ADD',a,.26,.80),n.math('MULTIPLY',b,.16));n.bump(n.math('ADD',b,n.math('MULTIPLY',a,.8)),.006,.6);D['stone']=n.out(n.scale(n.col.outputs[0],f),.85)
    n=N_('tile');a=n.noise(7.,3.);b=n.noise(45.,3.);f=n.math('ADD',n.math('MULTIPLY_ADD',a,.30,.78),n.math('MULTIPLY',b,.12));n.bump(b,.004,.5);D['tile']=n.out(n.scale(n.col.outputs[0],f),.78)
    n=N_('metal');D['metal']=n.out(n.col.outputs[0],.45);n.b.inputs['Metallic'].default_value=.35
    def grain(n):
        u=n.uv();a=n.noise(1.,4.,u,(2.2,34.,1.),.6);b=n.noise(1.,3.,u,(.8,7.,1.));return a,b
    n=N_('paint');a,b=grain(n);f=n.math('ADD',n.math('MULTIPLY_ADD',a,.22,.80),n.math('MULTIPLY',b,.16));n.bump(a,.003,.5);D['paint']=n.out(n.scale(n.col.outputs[0],f),.62)
    n=N_('wood');a,b=grain(n);f=n.math('ADD',n.math('MULTIPLY_ADD',a,.42,.64),n.math('MULTIPLY',b,.34));n.bump(a,.004,.6);D['wood']=n.out(n.scale(n.col.outputs[0],f),.68)
    n=N_('boards');u=n.uv();s=n.n('ShaderNodeSeparateXYZ');n.link(u,s.inputs[0]);w=n.math('SUBTRACT',n.attr('kind'),1.3);q=n.math('DIVIDE',s.outputs[1],w);fr=n.math('FRACT',q);ix=n.math('FLOOR',q);e=n.math('MINIMUM',fr,n.math('SUBTRACT',1.,fr));e=n.math('MULTIPLY',e,w);seam=n.ramp(e,.0008,.0045)
    cx=n.n('ShaderNodeCombineXYZ');n.link(n.math('MULTIPLY',ix,3.7),cx.inputs[0]);wn=n.n('ShaderNodeTexWhiteNoise',noise_dimensions='1D');n.link(ix,wn.inputs['W']);a,b=grain(n);f=n.math('ADD',n.math('MULTIPLY_ADD',a,.26,.70),n.math('ADD',n.math('MULTIPLY',b,.16),n.math('MULTIPLY',wn.outputs[0],.13)));f=n.math('MULTIPLY',f,n.math('MULTIPLY_ADD',seam,.62,.38));n.bump(n.math('ADD',n.math('MULTIPLY',a,.25),n.math('MULTIPLY',seam,1.)),.006,.8);D['boards']=n.out(n.scale(n.col.outputs[0],f),.66)
    n=N_('cloth');f=n.math('MULTIPLY_ADD',n.noise(260.,1.),.10,.95);D['cloth']=n.out(n.scale(n.col.outputs[0],f),.95);tr=n.n('ShaderNodeBsdfTranslucent');n.link(n.col.outputs[0],tr.inputs[0]);mx=n.n('ShaderNodeMixShader');mx.inputs[0].default_value=.35;n.link(n.b.outputs[0],mx.inputs[1]);n.link(tr.outputs[0],mx.inputs[2]);n.link(mx.outputs[0],n.t.nodes['Material Output'].inputs[0])
    n=N_('leafm');D['leaf']=n.out(n.col.outputs[0],.55);n.b.inputs['Specular IOR Level'].default_value=.35;tr=n.n('ShaderNodeBsdfTranslucent');n.link(n.mix(1.,n.col.outputs[0],(1.25,1.35,.55),'MULTIPLY'),tr.inputs[0]);mx=n.n('ShaderNodeMixShader');mx.inputs[0].default_value=.38;n.link(n.b.outputs[0],mx.inputs[1]);n.link(tr.outputs[0],mx.inputs[2]);n.link(mx.outputs[0],n.t.nodes['Material Output'].inputs[0])
    n=N_('glass');lw=n.n('ShaderNodeLayerWeight');lw.inputs[0].default_value=.35;tr=n.n('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.93,.97,.98,1);gl=n.n('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.03;mx=n.n('ShaderNodeMixShader');f=n.math('MULTIPLY_ADD',lw.outputs['Fresnel'],GLASSK,.05,clamp=True);n.link(f,mx.inputs[0]);n.link(tr.outputs[0],mx.inputs[1]);n.link(gl.outputs[0],mx.inputs[2]);n.link(mx.outputs[0],n.t.nodes['Material Output'].inputs[0]);D['glass']=n.m
    n=N_('plain');D['plain']=n.out(n.col.outputs[0],.85)
    n=N_('glow');n.link(n.col.outputs[0],n.b.inputs['Emission Color']);n.b.inputs['Emission Strength'].default_value=1.;D['glow']=n.out((0,0,0),1.);D['glowN']=n
    return D
GLASSK=.75
MT=mk_mats()
# ---------- 网格 ----------
def tris(name,P,F,C,mat,U=None,kind=None,smooth=False,parent=None):
    """P 顶点，F 三角或四边（同一种），C 每面或每点颜色"""
    P=np.asarray(P,'f4');F=np.asarray(F,'i4');k=F.shape[1];m=bpy.data.meshes.new(name);n=len(F)
    m.vertices.add(len(P));m.vertices.foreach_set('co',P.ravel());m.loops.add(n*k);m.loops.foreach_set('vertex_index',F.ravel());m.polygons.add(n);m.polygons.foreach_set('loop_start',np.arange(n,dtype='i4')*k)
    C=np.asarray(C,'f4');C=np.tile(C,(n,1)) if C.ndim==1 else C;L=np.repeat(C[:,:3],k,0) if len(C)==n and len(C)!=len(P) else C[F.ravel()][:,:3]
    a=m.color_attributes.new('c','FLOAT_COLOR','CORNER');a.data.foreach_set('color',np.c_[L,np.ones(len(L))].astype('f4').ravel())
    if U is not None:u=m.uv_layers.new(name='uv');u.data.foreach_set('uv',np.asarray(U,'f4').ravel())
    if kind is not None:a=m.attributes.new('kind','FLOAT','POINT');a.data.foreach_set('value',np.asarray(kind,'f4'))
    m.update(calc_edges=True);m.materials.append(MT[mat] if isinstance(mat,str) else mat)
    if smooth:m.polygons.foreach_set('use_smooth',np.ones(n,bool))
    o=bpy.data.objects.new(name,m);sc.collection.objects.link(o)
    if parent is not None:o.matrix_world=parent
    return o
def kmat(k):return np.select([k<.15,k<.28,k<.5,k<.95,k<1.295],['metal','stone','plaster','paint','wood'],'boards')
def part(name,tf=None,over=None):
    """把 H 里的零件变成物体，按料分开；返回物体列表"""
    global H
    h=H;H=Part();out=[]
    if not h.f:return out
    P=np.array(h.v,'f4');K=np.array(h.k);C=np.array(h.c)[:,:3];fk=np.array([K[f[0]] for f in h.f]);mt=kmat(fk);lens=[len(f) for f in h.f]
    for q in sorted(set(mt)):
        T=[];U=[];
        for i in np.nonzero(mt==q)[0]:
            f=h.f[i];u=h.u[i]
            for a in range(1,len(f)-1):T.append((f[0],f[a],f[a+1]));U+=[u[0],u[a],u[a+1]]
        T=np.array(T);ids,inv=np.unique(T,return_inverse=True);o=tris(f'{name}_{q}',P[ids],inv.reshape(-1,3),C[ids],(over or {}).get(q,q),U,K[ids],parent=tf);bv(o);out.append(o)
    return out
def bv(o,ang=40):
    bpy.context.view_layer.objects.active=o
    for q in bpy.context.selected_objects:q.select_set(False)
    o.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT');bpy.ops.object.shade_smooth_by_angle(angle=math.radians(ang))
def npz(f,tf,mat=None):
    d=np.load(f);P=d['v'];n=len(P)//3;C=d['c'][:,:3];K=d['u2'][:,0] if 'u2' in d else np.zeros(len(P));fk=K[::3]
    mt=np.array([mat]*n) if mat else kmat(fk)
    if not mat: # 瓦：暖红的那些
        fc=C[::3];mt[(mt=='stone')&(fc[:,0]>fc[:,2]*2.2)]='tile'
    for q in sorted(set(mt)):
        i=np.nonzero(np.repeat(mt==q,3))[0];o=tris(os.path.basename(f)[:-4]+'_'+q,P[i],np.arange(len(i)).reshape(-1,3),C[i],q,d['uv'][i],K[i],parent=tf);me=o.data
        o.data.polygons.foreach_set('use_smooth',np.ones(len(i)//3,bool));me.normals_split_custom_set(d['n'][i].astype('f4'))
def frame(o,r,z):
    """局部（x 往右，y 往屋里，z 上）到世界；o,r 是 blender 的 x,y"""
    return M(((r[0],-r[1],0,o[0]),(r[1],r[0],0,o[1]),(0,0,1,z),(0,0,0,1)))
# ---------- 墙：一面，留窗洞 ----------
def wall(name,w,z0,z1,win,col,tf,top=None,step=.35):
    """win: (中, 底, 宽, 高)"""
    X=sorted(set(np.round(np.r_[np.linspace(-w/2,w/2,max(2,int(w/step)+1)),[c+s*(ww/2+.03) for c,b,ww,hh in win for s in(-1,1)]],4)));Z=sorted(set(np.round(np.r_[np.linspace(z0,z1,max(2,int((z1-z0)/step)+1)),[b-.03 for c,b,ww,hh in win],[b+hh+.03 for c,b,ww,hh in win]],4)))
    P=[(x,0,min(z,top(x)) if top else z) for x in X for z in Z];n=len(Z);F=[]
    for i in range(len(X)-1):
        for j in range(n-1):
            cx=(X[i]+X[i+1])/2;cz=(Z[j]+Z[j+1])/2
            if any(abs(cx-c)<ww/2+.03 and b-.03<cz<b+hh+.03 for c,b,ww,hh in win):continue
            if top and Z[j]>=max(top(X[i]),top(X[i+1])):continue
            F.append((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1))
    return tris(name,P,F,col,'plaster',parent=tf)
# ---------- 窗：做一次，到处放 ----------
WINS={}
WSRC=open('/tmp/w/head.py').read();WSRC=WSRC[WSRC.index('def window('):].replace('tz=.985','tz=HH*.68')
exec(WSRC)
def curtain(x0,x1,z0,z1,y,col,amp=.022,wave=.11,tie=0.):
    nx=int((x1-x0)/.012)+2;nz=12;P=[];ph=rng.uniform(0,6);mid=(x0+x1)/2
    for j in range(nz):
        t=j/(nz-1);z=z1+(z0-z1)*t
        for i in range(nx):
            u=i/(nx-1);x=x0+(x1-x0)*u;P.append((x,y+amp*(.6+.5*t)*math.sin(x/wave*2*pi+ph+.6*math.sin(t*2+u*3)),z))
    F=[(j*nx+i,(j+1)*nx+i,(j+1)*nx+i+1,j*nx+i+1) for j in range(nz-1) for i in range(nx-1)];return P,F
def win_proto(W_,H_,box_,shut,lit=0,cur=0,shc=None):
    key=(W_,H_,box_,shut,lit,cur,shc)
    if key in WINS:return WINS[key]
    global HH,SHUT,H
    kept=H;H=Part();HH=H_
    if shc:SHUT=list(shc)
    g=window(box_,17+cur,W=W_,shutters=shut);obs=part('win');H=kept;P=[];F=[]
    for x,y,z,a,b,ra,rb in g:
        i=len(P);P+=[(x-a/2-.004,y,z+.036),(x+a/2+.004,y+ra*.6,z+.036),(x+a/2+.004,y+ra*.6+rb*.6,z+.044+b),(x-a/2-.004,y+rb*.6,z+.044+b)];F.append((i,i+1,i+2,i+3))
    obs.append(tris('win_glass',P,F,(1,1,1),'glass'))
    if box_: # 花箱里的叶子和花
        m=230;p=np.c_[rng.uniform(-W_/2,W_/2,m),rng.normal(-.20,.07,m),.02+np.abs(rng.normal(0,.09,m))];p[:60,1]=-.31;p[:60,2]=rng.uniform(-.16,.02,60);obs.append(leaves('win_boxl',p,np.tile([0,-.6,.8],(m,1))+rng.normal(0,.5,(m,3)),.085,green(.35+.5*rng.random(m))))
        k=34;c=np.c_[rng.uniform(-W_/2,W_/2,k),rng.normal(-.22,.06,k),.07+np.abs(rng.normal(0,.08,k))];q=np.repeat(c,7,0)+rng.normal(0,.016,(k*7,3));obs.append(leaves('win_boxf',q,rng.normal(0,1,(k*7,3))+[0,-.6,.5],.042,np.tile(lin('dfa08c'),(k*7,1))*rng.uniform(.85,1.1,(k*7,1))))
    # 房间：浅的暖墙，帘子
    d=1.7;x=W_/2+.45;rc=np.array(lin('c9b592'))*.95;a=-.35;b=H_+.45;Q=[(-x,.34,a),(x,.34,a),(x,.34,b),(-x,.34,b),(-x,d,a),(x,d,a),(x,d,b),(-x,d,b)]
    obs.append(tris('win_room',Q,[(4,5,6,7),(0,4,7,3),(1,2,6,5),(3,7,6,2),(0,1,5,4)],[rc,rc*.92,rc*.92,rc*1.1,np.array(lin('8a6c4c'))],GLOWROOM[lit]))
    if cur is not None:
        k=.23 if cur%3 else .40;cc=lin(('efe6d6','e6d6bb','efe6d6')[cur%3])
        for s in(-1,1):
            q=sorted((s*(W_/2+.02),s*(W_/2-W_*k)));p,f=curtain(q[0],q[1],-.02,H_+.02,.26,cc);obs.append(tris('win_cur',p,f,cc,CURT[lit],smooth=True))
    for o in obs:o.hide_render=True
    WINS[key]=obs;return obs
GLOWROOM={0:'plain'};CURT={0:'cloth'}
def put(obs,tf):
    for o in obs:
        c=o.copy();c.hide_render=False;sc.collection.objects.link(c);c.matrix_world=tf@o.matrix_world
# ---------- 瓦 ----------
def tile_tpl(w=.185,L=.36,t=.014):
    P=[];n=7
    for k,(y,l) in enumerate(((0,0),(.12,0),(.30,0),(.345,0),(.36,0))):
        for i in range(n):
            u=i/(n-1)*2-1;hw=w/2*(1 if k<3 else (.86 if k==3 else .55));P.append((u*hw,-y,.010*(1-u*u)+t+.0*k))
    F=[(k*n+i,(k+1)*n+i,(k+1)*n+i+1,k*n+i+1) for k in range(4) for i in range(n-1)]
    b=len(P);P+=[(p[0],p[1],p[2]-t) for p in P[4*n:5*n]]+[(p[0],p[1],p[2]-t) for p in P[3*n:4*n]];F+=[(4*n+i,b+i,b+i+1,4*n+i+1) for i in range(n-1)];F+=[(3*n,b+n,b,4*n),(4*n-1,5*n-1,b+n-1,b+2*n-1)]
    return np.array(P),np.array(F)
TP,TF=tile_tpl()
def roof(name,quad,col,sp=.19,ex=.21):
    """quad: 檐口左、檐口右、脊右、脊左（世界坐标，从外面看）"""
    a,b,c,d=[np.array(q,float) for q in quad];u=b-a;W_=np.linalg.norm(u);u/=W_;n=np.cross(u,d-a if np.linalg.norm(d-a)>.1 else c-a);n/=np.linalg.norm(n);v=np.cross(n,u);H_=max((d-a)@v,(c-a)@v);x0=(d-a)@u;x1=(c-a)@u
    nr=int(H_/ex)+1;A=[];cs=[]
    for r in range(nr):
        y=r*ex+.30;t=min(1,(y-.12)/H_);lo=x0*t;hi=W_+(x1-W_)*t;m=int((hi-lo)/sp)+1;xs=lo+sp*(.5 if r%2 else 0)+np.arange(m)*sp;xs=xs[(xs<=hi+.02)]
        for x in xs:A.append((x,min(y,H_+.05)))
    A=np.array(A);m=len(A);j=rng.normal(0,.006,(m,2));tilt=.055
    Q=TP[None].repeat(m,0).copy();Q[:,:,2]+=-Q[:,:,1]*tilt+rng.uniform(0,.006,(m,1));x=A[:,:1]+j[:,:1]+Q[:,:,0];y=A[:,1:]+j[:,1:]+Q[:,:,1]
    P=a+x[...,None]*u+y[...,None]*v+Q[:,:,2:3]*n;F=(TF[None]+np.arange(m)[:,None,None]*len(TP)).reshape(-1,4);k=rng.normal(1,.085,m);w=rng.normal(0,.03,m);C=np.array(col)[None]*np.c_[k*(1+w),k,k*(1-w)]
    o=tris(name,P.reshape(-1,3),F,np.repeat(C,len(TF),0),'tile',smooth=True)
    tris(name+'_u',[a,b,c,d],[(0,3,2,1)],np.array(lin('6d5844')),'plain');return o
def ridge(p,q,col,tfz=.03):
    p,q=np.array(p,float),np.array(q,float);L=np.linalg.norm(q-p);n=max(1,round(L/.33));d=(q-p)/L;s=np.cross(d,[0,0,1.]);s/=np.linalg.norm(s);u=np.cross(s,d);P=[];F=[];C=[]
    for i in range(n):
        k=rng.normal(1,.07)
        for e,(t,r) in enumerate(((i-.06,.115),(i+1.,.135))):
            for a in np.linspace(-.15,pi+.15,9):P.append(p+d*t*L/n+s*r*math.cos(a)+u*(r*math.sin(a)*.85+.012*e-.03))
        b=len(P)-18;F+=[(b+j,b+j+1,b+j+10,b+j+9) for j in range(8)];C+=[np.array(col)*k]*8
    tris('ridge',P,F,C,'tile',smooth=True)
# ---------- 高度 ----------
class Hgt:
    def __init__(s,P,sm=.8,cell=.5):
        q=np.floor(P[:,:2]/cell).astype(int);_,i,inv=np.unique(q,axis=0,return_index=True,return_inverse=True);inv=inv.reshape(-1);n=np.bincount(inv);s.p=np.c_[np.bincount(inv,P[:,0])/n,np.bincount(inv,P[:,1])/n];s.z=np.bincount(inv,P[:,2])/n;s.t=cKDTree(s.p);s.sm=sm
    def __call__(s,xy,k=14):
        xy=np.atleast_2d(np.asarray(xy,float));d,i=s.t.query(xy,k=min(k,len(s.z)));w=np.exp(-(d/s.sm)**2)+1e-3/(d+.05)**3
        A=(w*s.z[i]).sum(1)/w.sum(1)
        return A
# ---------- 石板 ----------
SL={'v':[],'f':[],'c':[],'n':0}
def slab(poly,hf,col,lift=0.,gap=.006,bev=.012,thick=.06,jit=.002):
    if poly.is_empty or poly.area<.006:return
    if isinstance(poly,MultiPolygon):
        for q in poly.geoms:slab(q,hf,col,lift,gap,bev,thick,jit)
        return
    p=poly.buffer(-gap,join_style=2)
    if p.is_empty or isinstance(p,MultiPolygon):return
    p=p.simplify(.004);q=p.buffer(-bev,join_style=2)
    if q.is_empty or isinstance(q,MultiPolygon):return
    from shapely.geometry.polygon import orient
    a=np.array(orient(p).exterior.coords)[:-1]
    cen=a.mean(0);r=np.linalg.norm(a-cen,axis=1).max();b=cen+(a-cen)*(1-bev/max(r*.7,.02));m=len(a)
    if m<3:return
    za=hf(a)+lift;zb=hf(b)+lift;t=rng.normal(0,jit,3);zb=zb+t[0]+(b-cen)@t[1:]*1.2
    n=SL['n'];SL['v']+=[*np.c_[a,za-thick],*np.c_[a,za-bev*.55+t[0]],*np.c_[b,zb],np.r_[cen,zb.mean()]]
    for i in range(m):
        j=(i+1)%m;SL['f']+=[(n+i,n+j,n+m+j,n+m+i),(n+m+i,n+m+j,n+2*m+j,n+2*m+i),(n+2*m+i,n+2*m+j,n+3*m,n+3*m)]
        SL['c']+=[col]*3
    SL['n']+=3*m+1
def slabs(name,mat='stone'):
    P=np.array(SL['v']);F=np.array(SL['f']);T=np.concatenate([F[:,[0,1,2]],F[F[:,2]!=F[:,3]][:,[0,2,3]]]);C=np.array(SL['c']);C=np.concatenate([C,C[F[:,2]!=F[:,3]]]);o=tris(name,P,T,C,mat);SL.update(v=[],f=[],c=[],n=0);bv(o,28);return o
def smooth_line(P,step,sig):
    L=LineString(P);n=max(3,int(L.length/step));q=np.array([L.interpolate(i/n*L.length).coords[0] for i in range(n+1)]);k=max(1e-6,sig/step);a=np.pad(q,((40,40),(0,0)),mode='reflect',reflect_type='odd');return gaussian_filter(a,(k,0))[40:-40]
# ---------- 叶子 ----------
def leaves(name,at,nrm,size,col,mat='leaf',droop=.3,per=1):
    """每片：六个三角，中脉折一点，尖头。at 位置，nrm 朝外"""
    m=len(at);T=np.array([(0,0),(.42,.30),(.5,.62),(.0,1.),(-.5,.62),(-.42,.30),(0,.5)]);F=np.array([(0,1,6),(1,2,6),(2,3,6),(3,4,6),(4,5,6),(5,0,6)])
    n=nrm/np.linalg.norm(nrm,axis=1,keepdims=True);a=rng.normal(0,1,(m,3))+np.array([0,0,droop]);d=a-(a*n).sum(1,keepdims=True)*n*.8;d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;s=np.cross(d,n);s/=np.linalg.norm(s,axis=1,keepdims=True)+1e-9;u=np.cross(s,d)
    sz=np.asarray(size)*rng.uniform(.75,1.2,m);P=at[:,None]+(T[None,:,0,None]*.62*s[:,None]+T[None,:,1,None]*d[:,None]+(np.abs(T[:,0])*.28-T[:,1]**2*.18)[None,:,None]*u[:,None])*sz[:,None,None]
    FF=(F[None]+np.arange(m)[:,None,None]*7).reshape(-1,3);C=np.repeat(np.asarray(col),6,0);o=tris(name,P.reshape(-1,3),FF,C,mat);nn=np.repeat(n,7,0);o.data.polygons.foreach_set('use_smooth',np.ones(len(FF),bool));o.data.normals_split_custom_set_from_vertices(nn.tolist()) if os.environ.get('ANIME') else o.data.polygons.foreach_set('use_smooth',np.zeros(len(FF),bool));return o
GA,GB,GC=np.array(lin('2f6b2c')),np.array(lin('5f9a3a')),np.array(lin('9cc25a'))
GA,GB,GC=GA*.9,np.array(lin('5e9140')),np.array(lin('a3bd66'))
def green(t):t=np.clip(t,0,1)[:,None];return np.where(t<.5,GA+(GB-GA)*t*2,GB+(GC-GB)*(t*2-1))
def hedge(pts,hf,w=.6,h=1.15,dens=420,size=.052,seed=0,ends=True):
    """暗的芯，外面三层叶子；剪过的圆角，表面有手剪出来的起伏"""
    q=smooth_line(pts,.12,.18);d=np.gradient(q,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True);nrm=np.c_[-d[:,1],d[:,0]];z=gaussian_filter(hf(q),6 if len(q)>30 else 1);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    sec=[(-w/2,.05),(-w/2-.02,h*.5),(-w/2+.02,h-.10),(-w/2+.10,h-.02),(0,h),(w/2-.10,h-.02),(w/2-.02,h-.10),(w/2+.02,h*.5),(w/2,.05)]
    S=np.array(sec);P=[];k=.80
    for i in range(len(q)):
        e=min(1,(min(L[i],L[-1]-L[i])+.03)/.14)
        for a,b in S:P.append((*(q[i]+nrm[i]*a*k*(e**.4)),z[i]+b*(k+.06)*(.75+.25*e)))
    m=len(S);F=[(i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1) for i in range(len(q)-1) for j in range(m-1)];tris('hedge_core',P,F,np.array(lin('24421f'))*.8,'plain',smooth=True)
    per=np.r_[0,np.cumsum(np.linalg.norm(np.diff(S,axis=0),axis=1))];N=int(L[-1]*per[-1]*dens);s=rng.uniform(0,L[-1],N);t=rng.uniform(0,per[-1],N);A=np.stack([np.interp(t,per,S[:,0]),np.interp(t,per,S[:,1])],1);cn=np.stack([np.interp(t,per,np.gradient(S[:,1])),-np.interp(t,per,np.gradient(S[:,0]))],1);cn=-cn;cn/=np.linalg.norm(cn,axis=1,keepdims=True)+1e-9
    Q=np.stack([np.interp(s,L,q[:,0]),np.interp(s,L,q[:,1])],1);NN=np.stack([np.interp(s,L,nrm[:,0]),np.interp(s,L,nrm[:,1])],1);NN/=np.linalg.norm(NN,axis=1,keepdims=True)
    lump=np.array([noise_(V((a*1.6,b*2.1+c*1.3,seed))) for a,b,c in zip(s,t,A[:,1])]);lay=rng.integers(0,3,N);dep=(lay-1.6)*.035+lump*.055+rng.normal(0,.008,N)
    off=A[:,0]+cn[:,0]*dep;zz=A[:,1]+cn[:,1]*dep;pos=np.c_[Q+NN*off[:,None],np.interp(s,L,z)+zz];nn=np.c_[NN*cn[:,:1],cn[:,1]+.25]+rng.normal(0,.42,(N,3));tone=.16+.20*lay+lump*.30+rng.normal(0,.09,N)+.10*cn[:,1]
    leaves('hedge_leaf',pos,nn,size,green(tone))
    if ends:
        for e in(0,-1):
            M_=int(w*h*dens*1.3);o=-d[0] if e==0 else d[-1];a=rng.uniform(-w/2+.03,w/2-.03,M_);b=rng.uniform(.05,h-.05,M_);dp=rng.uniform(-.07,.03,M_);pos=np.c_[q[e]+nrm[e]*a[:,None]+o*dp[:,None],z[e]+b];leaves('hedge_end',pos,np.c_[np.tile(o,(M_,1)),np.full(M_,.3)]+rng.normal(0,.4,(M_,3)),size,green(.35+dp*4+rng.normal(0,.1,M_)))
from mathutils import noise as mn
noise_=lambda v:mn.noise(v)*.6+mn.noise(v*2.6)*.35
def grass(name,poly,hf,n,h=(.07,.16),w=.012,tone=(.45,.95)):
    x0,y0,x1,y1=poly.bounds;from shapely import contains_xy
    P=np.c_[rng.uniform(x0,x1,n),rng.uniform(y0,y1,n)];P=P[contains_xy(poly,P[:,0],P[:,1])];m=len(P)
    if not m:return
    z=hf(P);a=rng.uniform(0,2*pi,m);H_=rng.uniform(*h,m);d=np.c_[np.cos(a),np.sin(a)];s=np.c_[-d[:,1],d[:,0]];b=rng.uniform(.1,.7,m)*H_
    v=np.stack([np.c_[P-s*w/2,z-.01],np.c_[P+s*w/2,z-.01],np.c_[P+d*b[:,None]*.35+s*w*.4,z+H_*.62],np.c_[P+d*b[:,None]*.35-s*w*.4,z+H_*.62],np.c_[P+d*b[:,None],z+H_]],1)
    i=np.arange(m)[:,None]*5;F=np.concatenate([i+[0,1,2],i+[0,2,3],i+[3,2,4]]);c=np.array([noise_(V((q[0]*.35,q[1]*.35,3))) for q in P[:]]);C=green(rng.uniform(*tone,m)+c*.35);tris(name,v.reshape(-1,3),F,np.tile(C,(3,1)),'leaf')
# ---------- 天 ----------
def cloud(cen,R0,n,flat=.55,seed=0,mat=None):
    # 几个大团打底，每个大团外面再长小团
    r=np.random.default_rng(seed);import bmesh as bm_
    b=bm_.new();bm_.ops.create_icosphere(b,subdivisions=4,radius=1.);ico=np.array([v.co for v in b.verts]);b.verts.index_update();fi=np.array([[v.index for v in f.verts] for f in b.faces]);b.free()
    cen=np.array(cen,float);rad=math.hypot(cen[0],cen[1]);side=np.array([-cen[1],cen[0],0])/rad;fw=np.array([cen[0],cen[1],0])/rad;S=[]
    for i in range(max(5,n//6)):
        u=np.clip(r.normal(0,.45),-1,1);h=flat*(1-abs(u)**1.6);q=R0*r.uniform(.20,.32)*(.55+.45*(1-abs(u)));c=cen+side*u*R0+np.array([0,0,r.uniform(.1,1)*h*R0*.7])+fw*r.uniform(-.15,.15)*R0;S.append((c,q))
        for k in range(16):
            d=r.normal(0,1,3);d-=fw*max(0,d@fw)*1.6;d[2]=abs(d[2])*1.1-.25;d/=np.linalg.norm(d);q2=q*r.uniform(.22,.50);c2=c+d*q*.92;S.append((c2,q2))
            for m in range(3):
                e=r.normal(0,1,3);e-=fw*max(0,e@fw)*1.6;e[2]=abs(e[2])-.2;e/=np.linalg.norm(e);S.append((c2+e*q2*.9,q2*r.uniform(.25,.5)))
    P=[];F=[]
    for i,(c,q) in enumerate(S):
        p=c+ico*q;lo=cen[2]-.03*R0;p[:,2]=np.where(p[:,2]<lo,lo+(p[:,2]-lo)*.12,p[:,2]);F.append(fi+len(P)*len(ico));P.append(p)
    return tris('cloud',np.concatenate(P),np.concatenate(F),(1,1,1),mat,smooth=True)
def cloud_old(cen,R0,n,flat=.55,seed=0,mat=None):
    r=np.random.default_rng(seed);P=[];F=[]
    import bmesh as bm_
    b=bm_.new();bm_.ops.create_icosphere(b,subdivisions=4,radius=1.);ico=np.array([v.co for v in b.verts]);fi=np.array([[v.index for v in f.verts] for f in b.faces]);b.free()
    cen=np.array(cen,float);rad=math.hypot(cen[0],cen[1]);side=np.array([-cen[1],cen[0],0])/rad
    for i in range(n):
        u=r.normal(0,.42);u=np.clip(u,-1,1);top=(1-u*u)*flat;zz=r.uniform(0,top)*R0;q=R0*r.uniform(.12,.30)*(1.15-.5*zz/R0/max(flat,.1)*.8);c=cen+side*u*R0+np.array([0,0,zz])+np.array([cen[0],cen[1],0])/rad*r.uniform(-.2,.2)*R0
        d=np.array([1+.10*mn.noise(V(p*1.7+i*7.3))+.05*mn.noise(V(p*4.+i)) for p in ico])
        p=c+ico*d[:,None]*q;p[:,2]=np.maximum(p[:,2],cen[2]-.02*R0+.06*(p[:,2]-cen[2]));F.append(fi+len(P)*len(ico));P.append(p)
    return tris('cloud',np.concatenate(P),np.concatenate(F),(1,1,1),mat,smooth=True)
def glb(f,tf):
    a=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f);N=[o for o in bpy.data.objects if o not in a]
    for o in N:
        if o.parent is None:o.matrix_world=tf@o.matrix_world
    return N
