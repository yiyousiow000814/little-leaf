import bpy,bmesh,random,sys
bpy.ops.wm.read_factory_settings(use_empty=True);random.seed(4)
def mk(n,w,h,d,b,j,mat):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:v.co.x=v.co.x*w*(1+random.uniform(-j,j)*(v.co.z>0));v.co.y*=d*(1-.05*(v.co.z>0)*(j>0));v.co.z=(v.co.z+.5)*h*(1+random.uniform(-j*.6,0)*(v.co.z>0))
    bmesh.ops.bevel(bm,geom=[e for e in bm.edges if min(v.co.z for v in e.verts)>.01 or abs(e.verts[0].co.z-e.verts[1].co.z)>.05],offset=b,segments=2,profile=.6,affect='EDGES')
    x=[v.co.x for v in bm.verts];y=[v.co.y for v in bm.verts];z=[v.co.z for v in bm.verts]
    for v in bm.verts:v.co.x=(v.co.x-(max(x)+min(x))/2)/(max(x)-min(x));v.co.y=(v.co.y-(max(y)+min(y))/2)/(max(y)-min(y));v.co.z/=max(z)
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_center_median().z<1e-4],context='FACES')
    me=bpy.data.meshes.new(n);bm.to_mesh(me);o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o);me.materials.append(mat)
    for p in me.polygons:p.use_smooth=True
    me.set_sharp_from_angle(angle=.9);print(n,len(me.polygons))
def M(n,c):
    m=bpy.data.materials.new(n);m.use_nodes=True;f=lambda s:((int(s,16)/255+.055)/1.055)**2.4;b=m.node_tree.nodes['Principled BSDF'];b.inputs[0].default_value=(f(c[:2]),f(c[2:4]),f(c[4:]),1);b.inputs['Roughness'].default_value=.92;return m
s=M('压顶_竖石','cabfa2');w=M('栏杆_木','8a6a4a')
for k in range(3):mk(f'竖石_{k}',.14,.22,.38,.024,.09,s)
mk('木柱',.11,1.12,.11,.012,0,w)
# 树篱：一米一段，暗的芯，外面三层叶子，剪过的圆角；两种长相，一种头，一种远看用的
import numpy as np
from mathutils import noise as mn,Vector as V
rng=np.random.default_rng(5);lin=lambda s:np.array([f_(s[i:i+2]) for i in(0,2,4)]);f_=lambda s:((int(s,16)/255+.055)/1.055)**2.4
GA,GB,GC=lin('2f6b2c')*.9,lin('5e9140'),lin('a3bd66');green=lambda t:(lambda t:np.where(t<.5,GA+(GB-GA)*t*2,GB+(GC-GB)*(t*2-1)))(np.clip(t,0,1)[:,None])
ns=lambda v:mn.noise(V(v))*.6+mn.noise(V(v)*2.6)*.35
W,HH=.6,1.05;S=np.array([(-W/2,0),(-W/2-.02,HH*.5),(-W/2+.02,HH-.12),(-W/2+.11,HH-.03),(0,HH),(W/2-.11,HH-.03),(W/2-.02,HH-.12),(W/2+.02,HH*.5),(W/2,0)]);per=np.r_[0,np.cumsum(np.hypot(*np.diff(S,axis=0).T))]
def obj(n,P,F,C,N,mat):
    me=bpy.data.meshes.new(n);me.from_pydata([tuple(q) for q in P],[],[tuple(int(i) for i in f) for f in F]);o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o);me.materials.append(mat)
    c=me.color_attributes.new('Color','FLOAT_COLOR','POINT');c.data.foreach_set('color',np.c_[C,np.ones(len(C))].ravel());me.color_attributes.active_color=c
    for p in me.polygons:p.use_smooth=True
    me.normals_split_custom_set_from_vertices([tuple(q) for q in N/np.linalg.norm(N,axis=1,keepdims=True)]);print(n,len(me.polygons))
def core(x0,x1,k,seed,nx=5,far=False):
    X=np.linspace(x0,x1,nx);P=[];N=[];C=[];m=len(S);R=1. if far else .84
    for x in X:
        for j,(a,b) in enumerate(S):
            g=np.array([S[min(j+1,m-1)][1]-S[max(j-1,0)][1],-(S[min(j+1,m-1)][0]-S[max(j-1,0)][0])]);g=-g/np.hypot(*g);l=ns((x*3.1+seed,a*4,b*4)) if x0<x<x1 or not far else 0
            P.append((x,a*R+g[0]*l*.05*far,b*(1. if far else .93)+g[1]*l*.05*far));N.append((.25*l,g[0],g[1]+.1));C.append(green(np.array([.34+.30*l+.16*g[1]]))[0] if far else lin('2f5527')*.9)
    F=[(i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1) for i in range(len(X)-1) for j in range(m-1)]
    for i,e in((0,0),(len(X)-1,1)):
        n0=len(P);f=[i*m+j for j in range(m)]
        for j in f:P.append(P[j]);N.append((1. if e else -1.,0,.2));C.append(C[j])
        q=[n0+j for j in range(m)];F.append(q if e else q[::-1])
    return np.array(P),F,np.array(C),np.array(N)
def leaf(at,nn,col,size=.085):
    T=np.array([(0,0),(.46,.45),(0,1.),(-.46,.45)]);m=len(at);n=nn/np.linalg.norm(nn,axis=1,keepdims=True);a=rng.normal(0,1,(m,3))+[0,0,.3];d=a-(a*n).sum(1,keepdims=True)*n*.8;d/=np.linalg.norm(d,axis=1,keepdims=True);s=np.cross(d,n);s/=np.linalg.norm(s,axis=1,keepdims=True)+1e-9;u=np.cross(s,d);sz=size*rng.uniform(.75,1.2,m)
    P=at[:,None]+(T[None,:,0,None]*.72*s[:,None]+T[None,:,1,None]*d[:,None]+(np.abs(T[:,0])*.30-T[:,1]**2*.18)[None,:,None]*u[:,None])*sz[:,None,None]
    F=(np.array([(0,1,2),(0,2,3)])[None]+np.arange(m)[:,None,None]*4).reshape(-1,3);return P.reshape(-1,3),[tuple(f) for f in F],np.repeat(col,4,0),np.repeat(n,4,0)
def join(*A):
    P,F,C,N=[],[],[],[];k=0
    for p,f,c,n in A:P.append(p);F+=[tuple(i+k for i in q) for q in f];C.append(c);N.append(n);k+=len(p)
    return np.concatenate(P),F,np.concatenate(C),np.concatenate(N)
def skin(n,x0,x1,seed):
    s=rng.uniform(x0,x1,n);t=rng.uniform(0,per[-1],n);A=np.stack([np.interp(t,per,S[:,0]),np.interp(t,per,S[:,1])],1);cn=np.stack([-np.interp(t,per,np.gradient(S[:,1])),np.interp(t,per,np.gradient(S[:,0]))],1);cn/=np.linalg.norm(cn,axis=1,keepdims=True)+1e-9
    w=np.minimum(np.minimum(s-x0,x1-s)/.18,1);lump=np.array([ns((a*3.1+seed,b*4,c*4)) for a,(b,c) in zip(s,A)])*w;lay=rng.integers(0,3,n);dp=(lay-1.6)*.035+lump*.06+rng.normal(0,.008,n)
    return leaf(np.c_[s,A+cn*dp[:,None]],np.c_[np.zeros(n),cn[:,0],cn[:,1]+.25]+rng.normal(0,.38,(n,3)),green(.27+.19*lay+lump*.32+rng.normal(0,.08,n)+.12*cn[:,1]))
def cap(n):
    a=rng.uniform(-W/2+.02,W/2-.02,n);b=rng.uniform(.0,HH-.04,n);dp=rng.uniform(-.07,.05,n);r=np.maximum(0,np.abs(a)-W/2+.14)+np.maximum(0,b-HH+.18);return leaf(np.c_[dp-r*.5,a,b],np.c_[np.ones(n),a*1.6,np.full(n,.3)]+rng.normal(0,.38,(n,3)),green(.45+dp*3+rng.normal(0,.09,n)+.1*(b>HH-.2)))
L=M('树篱_叶','5e9140')
for k in range(2):obj(f'树篱_{k}',*join(core(-.5,.5,k,k*7.3),skin(950,-.53,.53,k*7.3)),L)
obj('树篱头',*cap(300),L);obj('树篱_远看',*core(-.5,.5,0,3.,6,True),L)
bpy.ops.export_scene.gltf(filepath='/tmp/lv/shared/重复件形状.glb',export_format='GLB',export_apply=True,export_vertex_color='ACTIVE')
