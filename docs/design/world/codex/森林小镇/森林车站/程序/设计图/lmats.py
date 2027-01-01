def attrmat(n,shade,grp_):
    m=bpy.data.materials.new(n);m.use_nodes=True;m.pass_index=grp_;t=m.node_tree;N=t.nodes;L=t.links;b=N['Principled BSDF'];a=N.new('ShaderNodeAttribute');a.attribute_name='col';out=a.outputs['Color']
    if n=='wood':
        i=N.new('ShaderNodeTexImage');i.image=bpy.data.images.load('/tmp/t/wood.png');i.image.colorspace_settings.name='Non-Color';u=N.new('ShaderNodeUVMap');mp=N.new('ShaderNodeVectorMath');mp.operation='MULTIPLY';mp.inputs[1].default_value=(.35,1.6,0);L.new(u.outputs[0],mp.inputs[0]);L.new(mp.outputs[0],i.inputs[0]);s=N.new('ShaderNodeSeparateColor');L.new(i.outputs[0],s.inputs[0]);r=N.new('ShaderNodeMapRange');r.inputs['From Min'].default_value=.3;r.inputs['From Max'].default_value=.7;r.inputs['To Min'].default_value=.80;r.inputs['To Max'].default_value=1.12;L.new(s.outputs['Blue'],r.inputs[0]);h=N.new('ShaderNodeHueSaturation');L.new(out,h.inputs['Color']);L.new(r.outputs[0],h.inputs['Value']);out=h.outputs[0]
    if n in('stone','rough'):
        g=N.new('ShaderNodeNewGeometry');q=N.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=3.2 if n=='stone' else 5;q.inputs['Detail'].default_value=6;L.new(g.outputs['Position'],q.inputs[0]);r=N.new('ShaderNodeMapRange');r.inputs['From Min'].default_value=.3;r.inputs['From Max'].default_value=.7;r.inputs['To Min'].default_value=.93;r.inputs['To Max'].default_value=1.05;L.new(q.outputs[0],r.inputs[0]);h=N.new('ShaderNodeHueSaturation');L.new(out,h.inputs['Color']);L.new(r.outputs[0],h.inputs['Value']);out=h.outputs[0]
        if n=='rough':bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.35;bp.inputs['Distance'].default_value=.02;L.new(q.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    L.new(out,b.inputs['Base Color'])
    if grp_==4 and A.get('sunk',1)<.9 or n=='glow':L.new(out,b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=.95
    return m
def station(E):
    Z=np.load('/tmp/t/leaf.npz');names=sorted({k.rsplit('|',1)[0] for k in Z.files});MT={};B={}
    for nm in names:
        if nm.split('|')[1]=='dots' and V_=='全站':continue
        v,n,c,u,k=[Z[f'{nm}|{q}'] for q in'vncuk'];kd=k[::3,0] if k.ndim>1 else k[::3];sh=nm.split('|')[1]
        cls=np.where(kd>=1.28,'board',np.where(kd>.45,'wood',np.where(kd>.3,'stone',np.where(kd>.1,'rough','paint'))))
        if sh=='glass':cls[:]='glass'
        if sh=='clear':cls[:]='clear'
        if sh=='leaf':cls[:]='leafy'
        if sh=='paper':cls[:]='glow' if NI_ else 'paint'
        for q in np.unique(cls):
            f=np.repeat(cls==q,3)
            if q=='board':                 # 木板一条一条，缝里深一点：把颜色按板分
                pass
            B.setdefault(q,[]).append((v[f],n[f],c[f],u[f],(k[f] if k.ndim==1 else k[f][:,0])))
    for q,Ls in B.items():
        v,n,c,u,k=[np.concatenate([l[i] for l in Ls]) for i in range(5)];co=np.stack([ST[0]-v[:,2],-(v[:,0]+ST[1]),v[:,1]+ST[2]],1);no=np.stack([-n[:,2],-n[:,0],n[:,1]],1);no/=np.maximum(1e-6,np.linalg.norm(no,axis=1))[:,None]
        me=bpy.data.meshes.new(q);m=len(co);me.vertices.add(m);me.vertices.foreach_set('co',co.astype('f').ravel());me.loops.add(m);me.loops.foreach_set('vertex_index',np.arange(m));me.polygons.add(m//3);me.polygons.foreach_set('loop_start',np.arange(0,m,3));me.polygons.foreach_set('use_smooth',np.ones(m//3,bool))
        a=me.attributes.new('col','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[anime.lin(c),np.ones(m)].astype('f').ravel());uv=me.uv_layers.new(name='UVMap');uv.data.foreach_set('uv',u.astype('f').ravel());a=me.attributes.new('kd','FLOAT','POINT');a.data.foreach_set('value',k.astype('f'))
        me.update();me.normals_split_custom_set_from_vertices(no.tolist());gr={'glass':3,'glow':4,'leafy':1}.get(q,7);mt=attrmat('wood' if q=='board' else q,None,gr)
        if q=='board':boards(mt)
        if q=='clear':clear(mt)
        me.materials.append(mt);o=bpy.data.objects.new('st_'+q,me);bpy.context.scene.collection.objects.link(o)
def boards(m):
    t=m.node_tree;N=t.nodes;L=t.links;b=N['Principled BSDF'];src=b.inputs['Base Color'].links[0].from_socket;u=N.new('ShaderNodeUVMap');s=N.new('ShaderNodeSeparateXYZ');L.new(u.outputs[0],s.inputs[0]);k=N.new('ShaderNodeAttribute');k.attribute_name='kd'
    def M(op,a,b_=None):
        q=N.new('ShaderNodeMath');q.operation=op
        for i,v in enumerate((a,b_)):
            if v is None:continue
            if isinstance(v,(int,float)):q.inputs[i].default_value=v
            else:L.new(v,q.inputs[i])
        return q.outputs[0]
    w=M('SUBTRACT',k.outputs['Fac'],1.3);r=M('DIVIDE',s.outputs['Y'],w);fr=M('FRACT',r);e=M('MULTIPLY',M('MINIMUM',fr,M('SUBTRACT',1.,fr)),w);g=M('GREATER_THAN',e,.0045);wn=N.new('ShaderNodeTexWhiteNoise');wn.noise_dimensions='1D';L.new(M('FLOOR',r),wn.inputs['W']);v=M('MULTIPLY',M('ADD',M('MULTIPLY',wn.outputs['Value'],.10),.95),M('ADD',M('MULTIPLY',g,.38),.62));h=N.new('ShaderNodeHueSaturation');L.new(src,h.inputs['Color']);L.new(v,h.inputs['Value']);L.new(h.outputs[0],b.inputs['Base Color'])
def clear(m):          # 看得透的玻璃，斜斜两道反光
    t=m.node_tree;N=t.nodes;L=t.links;o=N['Material Output'];b=N['Principled BSDF'];T=N.new('ShaderNodeBsdfTransparent');X=N.new('ShaderNodeMixShader');g=N.new('ShaderNodeNewGeometry');s=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Position'],s.inputs[0])
    def M(op,a,c=None):
        q=N.new('ShaderNodeMath');q.operation=op
        for i,v in enumerate((a,c)):
            if v is None:continue
            if isinstance(v,(int,float)):q.inputs[i].default_value=v
            else:L.new(v,q.inputs[i])
        return q.outputs[0]
    k=M('ADD',M('MULTIPLY',s.outputs['Z'],.55),M('MULTIPLY',M('ADD',s.outputs['X'],s.outputs['Y']),.42));f=M('FRACT',M('DIVIDE',k,3.1));h=M('ADD',M('MULTIPLY',M('LESS_THAN',M('ABSOLUTE',M('SUBTRACT',f,.40)),.10),.13),M('MULTIPLY',M('LESS_THAN',M('ABSOLUTE',M('SUBTRACT',f,.60)),.03),.13));L.new(M('ADD',h,.12),X.inputs[0]);L.new(T.outputs[0],X.inputs[1]);L.new(b.outputs[0],X.inputs[2])
    lp=N.new('ShaderNodeLightPath');X2=N.new('ShaderNodeMixShader');L.new(lp.outputs['Is Shadow Ray'],X2.inputs[0]);L.new(X.outputs[0],X2.inputs[1]);L.new(T.outputs[0],X2.inputs[2]);L.new(X2.outputs[0],o.inputs['Surface'])
