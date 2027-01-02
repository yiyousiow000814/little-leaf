def kk(o):
    n=o.data.materials[0].name if o.data.materials else 'plain'
    for q in MT:
        if (MT[q].m if hasattr(MT[q],'m') else MT[q]) is o.data.materials[0]:n=q
    return n if n in('plaster','stone','tile','metal','paint','wood','boards','glass','leaf','cloth','joint') else 'plain'
SZ={'plaster':2.,'stone':1.,'wood':.8,'tile':.6,'paint':.8};MEAN=json.load(open('/tmp/w/xtex/mean.json'))
XM={}
def xmat(k):
    k={'boards':'wood'}.get(k,k)
    if k in XM:return XM[k]
    m=bpy.data.materials.new('mq_'+k);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Roughness'].default_value={'plaster':.92,'stone':.88,'tile':.80,'metal':.50,'paint':.65,'wood':.72,'glass':.05,'cloth':.95,'leaf':.60}.get(k,.88);b.inputs['Metallic'].default_value=.3 if k=='metal' else 0.
    vc=nt.nodes.new('ShaderNodeVertexColor');vc.layer_name='Col'
    if k in SZ:
        t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f'/tmp/w/xtex/mq_{k}_a.png',check_existing=True);mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1.;nt.links.new(t.outputs[0],mx.inputs[6]);nt.links.new(vc.outputs[0],mx.inputs[7]);nt.links.new(mx.outputs[2],b.inputs['Base Color'])
        tn=nt.nodes.new('ShaderNodeTexImage');tn.image=bpy.data.images.load(f'/tmp/w/xtex/mq_{k}_n.png',check_existing=True);tn.image.colorspace_settings.name='Non-Color';nm=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(tn.outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],b.inputs['Normal'])
    else:nt.links.new(vc.outputs[0],b.inputs['Base Color'])
    if k=='glass':[nt.links.remove(l) for l in list(b.inputs['Base Color'].links)];b.inputs['Base Color'].default_value=(*lin('a9c8dc'),1);b.inputs['Alpha'].default_value=.22
    m.use_backface_culling=k not in('leaf','cloth','glass','plain');XM[k]=m;return m
COLS={};INFO={}
WARM_=np.array((1.,1.109,1.343),'f4') # 统一画面的太阳偏暖（lit_k×q_sun 比原来 1:.90:.74），灰泥和石头本身改得中性一点，晒到太阳才回到用户点过头的米色
def warm_(c):c=c*WARM_;return np.clip(c*(.84/np.maximum(c[:,:1],.84)),0,1) # 最亮的白留一点余地，不然晒面会被截成黄绿
def arrays(obs,org):
    """一组物体按料合并：P,N,C,UV"""
    inv=org.inverted();R={}
    for o in obs:
        k={'boards':'wood'}.get(kk(o),kk(o));k='leaf' if o.name.startswith(('stems','lavst')) else 'plain' if o.name.startswith('apples') else k;me=o.data;me.calc_loop_triangles();mw=np.array(inv@o.matrix_world);nl=len(me.loops);lt=np.empty(len(me.loop_triangles)*3,'i4');me.loop_triangles.foreach_get('loops',lt);vi=np.empty(nl,'i4');me.loops.foreach_get('vertex_index',vi);co=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',co);co=co.reshape(-1,3)@mw[:3,:3].T+mw[:3,3]
        nn=np.empty(nl*3,'f4');me.corner_normals.foreach_get('vector',nn);nn=nn.reshape(-1,3)@mw[:3,:3].T;ca=me.color_attributes.get('c');c=np.ones(nl*4,'f4')
        if ca:ca.data.foreach_get('color',c)
        c=c.reshape(-1,4)[:,:3];p=co[vi]
        if me.uv_layers and k!='plaster':u=np.empty(nl*2,'f4');me.uv_layers[0].data.foreach_get('uv',u);u=u.reshape(-1,2)%64
        else:
            fn=np.repeat(np.cross(p[lt[1::3]]-p[lt[0::3]],p[lt[2::3]]-p[lt[0::3]]),3,0);u=np.zeros((nl,2),'f4');m=np.abs(fn).argmax(1);q=p[lt];u[lt]=np.where((m==0)[:,None],q[:,[1,2]],np.where((m==1)[:,None],q[:,[0,2]],q[:,[0,1]]))
        if k in('plaster','stone','joint'):c=warm_(c)
        if k in('paint','wood','plain','boards'):w_=(c.min(1)>.45)[:,None];c=np.where(w_,warm_(c),c) # 白漆的窗框也一样
        R.setdefault(k,[]).append((p[lt],nn[lt],c[lt],u[lt]/SZ.get(k,1.)))
    return {k:[np.concatenate([a[i] for a in v]) for i in range(4)] for k,v in R.items()}
def node(name,obs,org,far=False):
    A=arrays(obs,org);P=[];N_2=[];C=[];U=[];mi=[];ks=sorted(A)
    for j,k in enumerate(ks):
        p,n,c,u=A[k];P.append(p);N_2.append(n);C.append(np.clip(c/MEAN.get(k,1.),0,1));U.append(u);mi+= [j]*(len(p)//3)
        q=np.round(np.clip(c[::3],0,1)*40).astype(int);COLS.setdefault(k,[]).append(c[::3])
    P=np.concatenate(P);N_2=np.nan_to_num(np.concatenate(N_2));C=np.concatenate(C);U=np.nan_to_num(np.concatenate(U));mi=np.array(mi)
    q=np.round(P*2e4).astype('i8').reshape(-1,3,3);ok=(q[:,0]!=q[:,1]).any(1)&(q[:,1]!=q[:,2]).any(1)&(q[:,0]!=q[:,2]).any(1)&(np.linalg.norm(np.cross(P[1::3]-P[::3],P[2::3]-P[::3]),axis=1)>1e-9);k3=np.repeat(ok,3);P,N_2,C,U,mi=P[k3],N_2[k3],C[k3],U[k3],mi[ok]
    P,N_2,C,U,mi,AO_=soft(name,P,N_2,C,U,mi,ks,HX.inverted()@org) if 'soft' in globals() else (P,N_2,C,U,mi,np.ones(len(P)))
    me=bpy.data.meshes.new(name);m=len(P)
    key=np.round(np.c_[P*2e4,N_2*200,C*400,AO_*200,U*4000,np.repeat(mi,3)]).astype('i8');_,i0,iv=np.unique(key,axis=0,return_index=True,return_inverse=True);iv=iv.reshape(-1)
    me.vertices.add(len(i0));me.vertices.foreach_set('co',P[i0].astype('f4').ravel());me.loops.add(m);me.loops.foreach_set('vertex_index',iv.astype('i4'));me.polygons.add(m//3);me.polygons.foreach_set('loop_start',np.arange(m//3,dtype='i4')*3);me.polygons.foreach_set('material_index',mi.astype('i4'));[me.materials.append(xmat(k)) for k in ks]
    uu=me.uv_layers.new(name='UVMap');uu.data.foreach_set('uv',U.astype('f4').ravel());ca=me.color_attributes.new('Col','FLOAT_COLOR','CORNER');ca.data.foreach_set('color',np.c_[C,AO_].astype('f4').ravel());me.color_attributes.active_color_index=0
    me.update(calc_edges=True);me.polygons.foreach_set('use_smooth',np.ones(m//3,bool));me.normals_split_custom_set(N_2.astype('f4'))
    o=bpy.data.objects.new(name,me);XC.objects.link(o);o.matrix_world=HX.inverted()@org;lo,hi=P.min(0),P.max(0);t=(HX.inverted()@org).translation
    INFO[name]={'三角':m//3,'原点_uvz':[round(t.x,3),round(t.y,3),round(t.z,3)],'大小_uvz':[round(float(q),3) for q in hi-lo],'最低最高_相对原点':[round(float(lo[2]),3),round(float(hi[2]),3)],'材质':['mq_'+k for k in ks]};return o
XC=bpy.data.collections.new('x');sc.collection.children.link(XC)
def save(f,obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f,export_format='GLB',use_selection=True,export_yup=True,export_normals=True,export_texcoords=True,export_vertex_color='ACTIVE',export_materials='EXPORT',export_image_format='AUTO',export_animations=False)
