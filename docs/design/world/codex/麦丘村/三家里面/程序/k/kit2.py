# 造东西的工具：每件东西在自己的坐标里做，合成一个模型；同一个模型画图，也交给游戏
import zlib,bpy,bmesh,math,random,os,numpy as np
from mathutils import Vector,Matrix,noise,Euler
from math import sin,cos,pi,radians as rad
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;COL=S.collection
def hx(h):return tuple(int(h[i:i+2],16)/255 for i in(1,3,5))
lin=lambda c:tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in c)
# 材质：名字 -> 图, 粗糙, 金属, 一张图几米, 法线强度, 特别
MT=dict(oak=('oak',.55,0,.9,.8),oaktop=('oaktop',.42,0,.9,.6),darkoak=('darkoak',.7,0,1.1,.9),pine=('pine',.65,0,1.,.7),blue=('blue',.55,0,.8,.6),cream=('cream',.55,0,.8,.6),sage=('sage',.55,0,.8,.6),
 plaster=('plaster',.92,0,1.9,.55),flag=('flag',.8,0,1.1,.8),soap=('soap',.45,0,.9,.5),mortar=('mortar',.95,0,1.,1.),field=('field',.9,0,.9,1.),
 linen=('linen',.95,0,.17,.5),oat=('oat',.95,0,.24,.6),ticking=('ticking',.95,0,.42,.5),check=('check',.95,0,.44,.5),gingham=('gingham',.95,0,.30,.5),mustard=('mustard',.95,0,.26,.6),sack=('sack',.95,0,.42,.8),
 enamel=('enamel',.22,0,.6,0),glaze=('glaze',.2,0,.5,0),glazeblue=('glazeblue',.2,0,.5,0),glazegreen=('glazegreen',.25,0,.5,0),cotto=('cotto',.78,0,1.3,.5),terra=('terra',.85,0,.5,.5),crock=('crock',.3,0,.5,.4),white=('white',.5,0,1.,0),
 copper=('copper',.28,.9,.5,.5),brass=('brass',.3,.9,.5,0),iron=('iron',.55,.35,.5,.6),steel=('steel',.25,.9,.5,0),crust=('crust',.8,0,.35,1.),crumb=('crumb',.95,0,.25,1.),leaf=('leaf',.6,0,0,.5),leaf2=('leaf2',.75,0,0,.5),dry=('dry',.8,0,0,.5),straw=('straw',.8,0,.3,.8),bean=('bean',.5,0,.10,1.),rice=('rice',.6,0,.06,.6),skin=('skin',.5,0,.3,.3),mirror=('mirror',.25,0,1.,0))
M={}
def mat(n):
    if n in M:return M[n]
    m=bpy.data.materials.new(n);M[n]=m;m.use_nodes=True;t=m.node_tree;b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');N_=t.nodes.new;L=t.links.new
    if n in('glass','bottle'):
        t.nodes.clear();o=N_('ShaderNodeOutputMaterial');a=N_('ShaderNodeBsdfTransparent');a.inputs[0].default_value=(.93,.97,.95,1);g=N_('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.05;f=N_('ShaderNodeLayerWeight');f.inputs[0].default_value=.3;x=N_('ShaderNodeMixShader');q=N_('ShaderNodeMath');q.operation='MULTIPLY_ADD';q.inputs[1].default_value=.55;q.inputs[2].default_value=.05;L(f.outputs['Facing'],q.inputs[0]);L(q.outputs[0],x.inputs[0]);L(a.outputs[0],x.inputs[1]);L(g.outputs[0],x.inputs[2]);L(x.outputs[0],o.inputs[0]);return m
    if n=='flame':
        t.nodes.clear();o=N_('ShaderNodeOutputMaterial');e=N_('ShaderNodeEmission');uv=N_('ShaderNodeUVMap');sp=N_('ShaderNodeSeparateXYZ');r=N_('ShaderNodeValToRGB');L(uv.outputs[0],sp.inputs[0]);L(sp.outputs[1],r.inputs[0]);r.color_ramp.interpolation='CONSTANT'
        for i,(p,c) in enumerate(((0,'#ffe9a0'),(.30,'#ffc94a'),(.55,'#ff963a'),(.80,'#f0662c'))):
            q=r.color_ramp.elements[i] if i<2 else r.color_ramp.elements.new(p);q.position=p;q.color=lin(hx(c))+(1,)
        e.inputs[1].default_value=2.2;L(r.outputs[0],e.inputs[0]);L(e.outputs[0],o.inputs[0]);return m
    if n in('glow','bulb'):
        b.inputs['Base Color'].default_value=lin(hx('#ffb25a'))+(1,);b.inputs['Emission Color'].default_value=lin(hx('#ff9a3c' if n=='glow' else '#ffe0a8'))+(1,);b.inputs['Emission Strength'].default_value=4 if n=='glow' else 9;return m
    thin=n.startswith('纱_');k=n[2:] if thin else n
    if k.startswith('图_'):tex,ro,me,sc,nk=k[2:],.9,0,0,0
    else:tex,ro,me,sc,nk=MT[k]
    i=N_('ShaderNodeTexImage');i.image=bpy.data.images.load(os.path.abspath(f'tex/{tex}.png'),check_existing=True);i.name='图'
    a=N_('ShaderNodeVertexColor');a.layer_name='Col';x=N_('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;L(i.outputs[0],x.inputs[6]);L(a.outputs[0],x.inputs[7]);L(x.outputs[2],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=ro;b.inputs['Metallic'].default_value=me
    if nk and os.path.exists(f'tex/{tex}_n.png'):
        j=N_('ShaderNodeTexImage');j.image=bpy.data.images.load(os.path.abspath(f'tex/{tex}_n.png'),check_existing=True);j.image.colorspace_settings.name='Non-Color';j.name='凹凸';q=N_('ShaderNodeNormalMap');q.inputs[0].default_value=nk;L(j.outputs[0],q.inputs[1]);L(q.outputs[0],b.inputs['Normal'])
    if thin or k in('leaf','leaf2','dry'):
        o=next(z for z in t.nodes if z.type=='OUTPUT_MATERIAL');T=N_('ShaderNodeBsdfTranslucent');L(x.outputs[2],T.inputs[0]);y=N_('ShaderNodeMixShader');y.inputs[0].default_value=.45 if thin else .35;L(b.outputs[0],y.inputs[1]);L(T.outputs[0],y.inputs[2]);L(y.outputs[0],o.inputs[0])
    return m
CUR=[];RND=random.Random(1)
def obj(V,F,m,bev=0,seg=2,ang=35,uv=None,sub=0,solid=0,tint=None,grain=None,flat=False,edge=1.,var=.05,fix=True,name='b'):
    """tint=乘上去的颜色；grain=木纹方向 0/1/2；edge=边角亮多少（手摸过的地方）；var=每块深浅差多少"""
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(map(float,v)) for v in V],[],[list(f) for f in F])
    if uv is not None:
        l=me.uv_layers.new(name='UV');vi=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',vi);l.data.foreach_set('uv',np.asarray(uv,float)[vi].ravel())
    me.materials.append(mat(m));me.materials.append(mat(m))
    o=bpy.data.objects.new(name,me);COL.objects.link(o)
    if fix:
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    if solid:q=o.modifiers.new('s','SOLIDIFY');q.thickness=solid;q.offset=0
    if bev:q=o.modifiers.new('b','BEVEL');q.width=bev;q.segments=seg;q.limit_method='ANGLE';q.angle_limit=rad(28);q.material=1;q.use_clamp_overlap=True
    if sub:q=o.modifiers.new('u','SUBSURF');q.levels=q.render_levels=sub
    o['m']=m;o['tint']=tint or '#ffffff';o['grain']=-1 if grain is None else grain;o['ang']=0 if flat else ang;o['edge']=edge;o['var']=var;o['hasuv']=uv is not None
    CUR.append(o);return o
BF=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
def box(x0,y0,z0,x1,y1,z1,m,r=.006,rot=None,piv=None,jit=0,**k):
    V=[Vector((x,y,z)) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]
    if m in('oak','oaktop','darkoak','pine','blue','sage','cream') and not jit:jit=min(.0008,.02*min(x1-x0,y1-y0,z1-z0))
    if jit:V=[v+Vector([RND.uniform(-jit,jit) for _ in'xyz']) for v in V]
    if rot:
        c=Vector(piv or((x0+x1)/2,(y0+y1)/2,(z0+z1)/2));R=Euler([rad(a) for a in rot]).to_matrix();V=[c+R@(v-c) for v in V]
    d=(x1-x0,y1-y0,z1-z0);k.setdefault('grain',int(np.argmax(d)));return obj(V,BF,m,bev=min(r,min(map(abs,d))*.45),**k)
AX={'y':lambda p,h:(p[0],h,p[1]),'z':lambda p,h:(p[0],p[1],h),'x':lambda p,h:(h,p[0],p[1])}
def prism(P,axis,a,b,m,r=.005,**k):
    f=AX[axis];n=len(P);V=[f(p,a) for p in P]+[f(p,b) for p in P];return obj(V,[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m,bev=r,**k)
def frame(O,I,axis,a,b,m,r=.004,I2=None,**k):
    f=AX[axis];n=len(O);I2=I2 or I;V=[f(p,a) for p in O]+[f(p,a) for p in I]+[f(p,b) for p in O]+[f(p,b) for p in I2];F=[]
    for i in range(n):j=(i+1)%n;F+=[(i,j,n+j,n+i),(2*n+i,3*n+i,3*n+j,2*n+j),(i,2*n+i,2*n+j,j),(n+i,n+j,3*n+j,3*n+i)]
    return obj(V,F,m,bev=r,**k)
def rr(x0,y0,x1,y1,r,k=6):
    P=[]
    for cx,cy,a in((x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180),(x1-r,y0+r,270)):
        for i in range(k+1):t=rad(a+90*i/k);P.append((cx+r*cos(t),cy+r*sin(t)))
    return P
def lathe(P,m,at=(0,0,0),seg=36,rot=None,scale=(1,1,1),wob=0,sp=0,**k):
    if sp:P=[(max(0,q.x),q.y) for q in sm([(a,b,0) for a,b in P],sp)]
    wd=m in('oak','oaktop','darkoak','pine','straw','skin')
    n=len(P);R=max(p[0] for p in P) or .01;L=[0]
    for i in range(1,n):L.append(L[-1]+math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]))
    s0=MT[m][3] or 1 if m in MT else 1;E=Euler([rad(a) for a in(rot or(0,0,0))]).to_matrix();V=[];uv=[];tn=max(1,round(2*pi*R/s0*2)/2)
    if 2*pi*R/s0<.75:tn=2*pi*R/s0
    ph=RND.random()
    for i in range(seg+1):
        a=2*pi*i/seg
        for j,(r,z) in enumerate(P):
            q=r*(1+wob*sin(a*2+ph*6)+wob*.6*sin(a*3+z*20));V.append(Vector(at)+E@Vector((q*cos(a)*scale[0],q*sin(a)*scale[1],z*scale[2])));uv.append((L[j]/s0+ph,i/seg*2*pi*R/s0+ph) if wd else (i/seg*tn+ph,L[j]/s0))
    F=[]
    for i in range(seg):
        for j in range(n-1):
            f=[i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1]
            if P[j][0]<1e-6:f=[f[0],f[2],f[3]]
            elif P[j+1][0]<1e-6:f=[f[0],f[1],f[2]]
            F.append(f)
    o=obj(V,F,m,uv=uv,fix=False,**k);o['weld']=1;o['ax']=list(E@Vector((0,0,1)));return o
def sm(P,n=8,cyc=False):      # 圆滑的线
    P=[Vector(p) for p in P];Q=[P[-1]]+P+P[:2] if cyc else [2*P[0]-P[1]]+P+[2*P[-1]-P[-2]];o=[]
    for i in range(1,len(Q)-2):
        for j in range(n):
            t=j/n;a,b,c,d=Q[i-1:i+3];o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o if cyc else o+[P[-1]]
def tube(P,r,m,seg=8,n=0,cyc=False,flatk=1,up=None,cap=True,**k):   # r 可以是一串粗细；flatk 压扁
    P=sm(P,n,cyc) if n else [Vector(p) for p in P];N=len(P);R=[r]*N if not hasattr(r,'__len__') else list(np.interp(np.linspace(0,1,N),np.linspace(0,1,len(r)),r));T=[]
    for i in range(N):
        a,b=(P[(i-1)%N],P[(i+1)%N]) if cyc else (P[max(0,i-1)],P[min(N-1,i+1)]);d=b-a;T.append(d.normalized() if d.length>1e-9 else Vector((0,0,1)))
    u=Vector(up) if up else Vector((0,0,1)) if abs(T[0].z)<.9 else Vector((1,0,0));u=(u-T[0]*u.dot(T[0])).normalized();V=[];uv=[];L=0;s0=MT[m][3] or 1 if m in MT else 1;ph=RND.random()
    for i in range(N):
        u=(u-T[i]*u.dot(T[i])).normalized();w=T[i].cross(u);L+=(P[i]-P[i-1]).length if i else 0
        for j in range(seg+1):a=2*pi*j/seg;V.append(P[i]+u*(R[i]*cos(a)*flatk)+w*(R[i]*sin(a)));uv.append((L/s0+ph,j/seg*2*pi*R[i]/s0+ph))
    q=seg+1;F=[(i%N*q+j,i%N*q+j+1,(i+1)%N*q+j+1,(i+1)%N*q+j) for i in range(N if cyc else N-1) for j in range(seg)]
    if cap and not cyc:F+=[tuple(range(seg))[::-1],tuple((N-1)*q+j for j in range(seg))]
    o=obj(V,F,m,uv=uv,fix=False,ang=50,**k);o['weld']=1;return o
def grid(f,nu,nv,m,size=None,solid=0,**k):   # f(s,t)->点；布、叶子
    V=[];uv=[];s0=MT[m.replace('纱_','')][3] if m.replace('纱_','') in MT else 1;a,b=size or(1,1)
    for j in range(nv):
        for i in range(nu):s,t=i/(nu-1),j/(nv-1);V.append(f(s,t));uv.append((s*a/s0,t*b/s0) if s0 and size else(s,t))
    return obj(V,[(j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i) for j in range(nv-1) for i in range(nu-1)],m,uv=uv,solid=solid,ang=180,fix=False,**k)
def blob(c,l,m,p=3.,puff=.3,rot=(0,0,0),n=12,wr=0,**k):   # 软垫、面包、布袋
    g=np.linspace(-1,1,n);ids={};V=[];F=[];E=Euler([rad(a) for a in rot]).to_matrix();h=[v/2 for v in l];sd=RND.random()*50
    def vid(*w):
        kk=tuple(round(x,5) for x in w)
        if kk not in ids:
            q=np.array(kk);mm=np.abs(q).max();v=q*mm/max((np.abs(q)**p).sum()**(1/p),1e-6);t=(1-puff)+puff*max(0,1-abs(v[0])**2.6)**.5*max(0,1-abs(v[1])**2.6)**.5;v=Vector((v[0]*h[0],v[1]*h[1],v[2]*t*h[2]))
            if wr:v*=1+wr*noise.noise(Vector(v)*9+Vector((sd,0,0)))
            ids[kk]=len(V);V.append(Vector(c)+E@v)
        return ids[kk]
    for ax in range(3):
        for s in(-1,1):
            for i in range(n-1):
                for j in range(n-1):
                    q=[]
                    for a,b in((0,0),(1,0),(1,1),(0,1)):w=[0,0,0];w[ax]=s;w[(ax+1)%3]=g[i+a];w[(ax+2)%3]=g[j+b];q.append(vid(*w))
                    F.append(q if s>0 else q[::-1])
    o=obj(V,F,m,ang=180,**k);o['ax']=[0,0,1];o['cyl']=[*c,*(E@Vector((1,0,0))),*(E@Vector((0,0,1)))];return o
def leafs(L,m='leaf',n=4):     # 一片片弯的叶子：(根,方向,长,宽,弯,色)
    V=[];F=[];uv=[];C=[]
    for p,d,l,w,bd,c in L:
        p=Vector(p);d=Vector(d).normalized();sd=d.cross(Vector((0,0,1)));sd=sd.normalized() if sd.length>.05 else Vector((1,0,0));up=sd.cross(d).normalized();b0=len(V)
        for i in range(n+1):
            t=i/n;ww=w*(sin(pi*min(1,t*.93+.05)**.8))**.8 if i<n else w*.04;q=p+d*(l*t)+Vector((0,0,-1))*(bd*l*t*t)
            for s in(-1,0,1):V.append(q+sd*(s*ww/2)+up*(abs(s)*ww*.16));uv.append((t,.5+s*.48));C.append(c)
        F+=[(b0+i*3+j,b0+i*3+j+1,b0+i*3+j+4,b0+i*3+j+3) for i in range(n) for j in(0,1)]
    o=obj(V,F,m,uv=uv,ang=180,fix=False,var=0);a=o.data.color_attributes.new('lc','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.array([tuple(hx(c))+(1,) for c in C],'f4').ravel());return o
def wn(me):      # 大面保持平，只有圆角那一条在转（不然每块瓷砖中间会鼓起来）
    t=bpy.data.objects.new('wn',me);COL.objects.link(t);q=t.modifiers.new('w','WEIGHTED_NORMAL');q.mode='FACE_AREA';q.weight=90;q.keep_sharp=True;dg=bpy.context.evaluated_depsgraph_get();e=t.evaluated_get(dg);m2=e.to_mesh();N=np.empty(len(m2.loops)*3,'f4');m2.corner_normals.foreach_get('vector',N);N=N.reshape(-1,3).copy();e.to_mesh_clear();bpy.data.objects.remove(t)
    if len(N)==len(me.loops):me.normals_split_custom_set([tuple(map(float,v)) for v in N])
def piece(me,m,o):      # 零件表要的：材料、真正的长宽厚（斜的件也量对）、中心、朝向、倒角
    V=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',V);V=V.reshape(-1,3).astype(float);a,b=V.min(0),V.max(0);q=V-V.mean(0);w,E=np.linalg.eigh(q.T@q);P=q@E;d=P.max(0)-P.min(0);ab=b-a;til=float(np.prod(d+1e-4))<.9*float(np.prod(ab+1e-4));bv=[z.width for z in o.modifiers if z.type=='BEVEL']
    t=np.array(hx(o['tint']),float)
    if 'lc' in me.color_attributes:t=t*np.array([tuple(z.color[:3]) for z in me.color_attributes['lc'].data]).mean(0)
    return dict(t=[float(x) for x in t],m=m,size=[float(x) for x in(sorted(d) if til else ab)],tilt=til,axis=[float(x) for x in E[:,2]] if til else None,c=[float(x) for x in(a+b)/2],lo=[float(x) for x in a],hi=[float(x) for x in b],bevel=float(bv[0]) if bv else 0,n=len(V))
def finish(objs,name):
    """做完一件：倒角算好，贴图坐标，边角亮色，合成一个"""
    PARTS[name]=pc=[]
    dg=bpy.context.evaluated_depsgraph_get();bm=bmesh.new();mats=[];UVL=bm.loops.layers.uv.new('UV');CL=bm.loops.layers.color.new('Col')
    for o in objs:
        e=o.evaluated_get(dg);me=e.to_mesh();mi=np.empty(len(me.polygons),int);me.polygons.foreach_get('material_index',mi);m=o['m'];sc=(MT[m.replace('纱_','')][3] if m.replace('纱_','') in MT else 1) or 1
        if m not in mats:mats.append(m)
        pc.append(piece(me,m,o))
        r=random.Random(zlib.crc32(repr((name,len(me.vertices),*[round(q,4) for q in me.vertices[0].co])).encode()));off=(r.random(),r.random());tint=np.array(hx(o['tint']))*(1+r.uniform(-1,1)*o['var']);V=[bm.verts.new(v.co) for v in me.vertices];g=o['grain'];ul=me.uv_layers[0].data if o['hasuv'] else None;lc=me.color_attributes['lc'].data if 'lc' in me.color_attributes else None;ang=o['ang'];new=[];ax_=Vector(o['ax']) if 'ax' in o else None
        if ax_ is not None:e1=ax_.cross(Vector((.3,1,.2))).normalized();e2=ax_.cross(e1)
        cy=None
        if 'cyl' in o:a_=list(o['cyl']);cy=(Vector(a_[:3]),Vector(a_[3:6]),Vector(a_[6:]));cyr=max(.3*max((v.co-cy[0]).length for v in me.vertices),.5*max(abs((v.co-cy[0]).dot(cy[2])) for v in me.vertices)+.5*max(abs((v.co-cy[0]).dot(cy[2].cross(cy[1]))) for v in me.vertices))
        dm=max((max(v.co[i] for v in me.vertices)-min(v.co[i] for v in me.vertices)) for i in range(3))
        for p in me.polygons:
            try:f=bm.faces.new([V[i] for i in p.vertices])
            except ValueError:continue
            f.material_index=mats.index(m);f.smooth=ang>0;new.append(f);n=p.normal;ax=max(range(3),key=lambda i:abs(n[i]));oth=[i for i in range(3) if i!=ax]
            if g>=0 and g in oth:uu=g;vv=[i for i in oth if i!=g][0]
            elif g>=0:uu,vv=oth
            else:uu,vv=oth
            ed=mi[p.index]==1;pl=ax_ is not None and abs(n.dot(ax_))>.8
            for l,li in zip(f.loops,p.loop_indices):
                c=me.vertices[me.loops[li].vertex_index].co
                if cy:
                    q=c-cy[0];wy=cy[2].cross(cy[1]);a=math.atan2(q.dot(wy),q.dot(cy[2]));fc=p.center-cy[0];a0=math.atan2(fc.dot(wy),fc.dot(cy[2]));a+=2*pi*round((a0-a)/(2*pi));l[UVL].uv=(q.dot(cy[1])/sc+off[0],a*cyr/sc+off[1])
                elif pl:l[UVL].uv=(c.dot(e1)/sc+off[0],c.dot(e2)/sc+off[1])
                elif ul:l[UVL].uv=ul[li].uv
                else:l[UVL].uv=(c[uu]/sc+off[0],c[vv]/sc+off[1])
                k=tint if lc is None else tint*np.array(lc[me.loops[li].vertex_index].color[:3])
                if ed:w=.10*o['edge']*(1+.9*noise.noise(Vector(c)*7));k=k*(1+w)+np.array([.03,.02,0])*o['edge']*(3 if m in('blue','sage') else .5)*(1+noise.noise(Vector(c)*11))
                l[CL]=(*[min(1.,max(0,x)) for x in k],1)
        if o.get('weld'):
            bmesh.ops.remove_doubles(bm,verts=V,dist=1e-5)
        bm.normal_update()
        if ang and ang<180:
            for f in new:
                if f.is_valid:
                    for ee in f.edges:
                        if len(ee.link_faces)==2 and ee.calc_face_angle(0)>rad(ang):ee.smooth=False
        e.to_mesh_clear()
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free()
    for m in mats:me.materials.append(mat(m))
    wn(me)
    for o in objs:d=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(d)
    return me
IT={};FN={};PL=[];PARTS={}
def item(f):FN[f.__name__]=f;return f
def recolor(h):      # 换色：'sage>cream' 换材料；'linen>linen*#a9c4d0' 换染色；逗号隔开几条；'染#a9c4d0>' 不用
    for o in CUR:
        for r in h.split(','):
            a,b=r.split('>');c=None
            if '*' in b:b,c=b.split('*')
            if o['m'].replace('纱_','')==a:
                o['m']=('纱_' if o['m'].startswith('纱_') else '')+(b or a)
                if c:o['tint']=c
                break
DEF={}      # 这一家的换色：同一件东西在每家不同色
def get(n,**k):
    if n in DEF and '换' not in k:k['换']=DEF[n]
    key=n+''.join(f'_{v}' for v in k.values()).replace('>','换').replace('*#','').replace(',','和');h=k.pop('换',None)
    if key not in IT:
        sv=CUR[:];CUR.clear();global RND;st=RND.getstate();RND.seed(key);FN[n](**k);recolor(h) if h else None;IT[key]=finish(list(CUR),key);CUR.clear();CUR.extend(sv);RND.setstate(st)
    return key
def put(n,at=(0,0,0),rot=0,tilt=(0,0),s=1,**k):
    key=get(n,**k);o=bpy.data.objects.new(key,IT[key]);COL.objects.link(o);o.location=at;o.rotation_euler=(rad(tilt[0]),rad(tilt[1]),rad(rot));o.scale=(s,)*3;PL.append((key,o));return o
