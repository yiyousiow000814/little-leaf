extends RefCounted
## 只为了看效果：把旧房子收起来，放上新的。HIDS=11090,11059
var polys:=[]
var tight:=[]
var use_tight:=false
var wide:=false
var big:=[]
var fr:=PackedVector2Array();var fh:=0. # 门前上空：旧的雨篷、招牌
var keep_y:=0.
var keep_on:=true
var home_on:=false   # 旧房子自己的件：除了留着的棚子全部收掉
var home_nodes:=[]
var keep:=PackedVector2Array()   # 院子里要留着的旧棚子
var AG:=[];var AI:=[]   # 新做法（areas_*.json）：AG 整块新地面，AI 院子里面
static func box2(p):
	var b:=Rect2(p[0],Vector2.ZERO)
	for q in p:b=b.expand(q)
	return b
func cut2(m:MeshInstance3D):
	var wb:AABB=m.global_transform*m.get_aabb();var r3:=Rect2(wb.position.x,wb.position.z,wb.size.x,wb.size.z);var near2:=false
	for p in AG:
		if box2(p).grow(3.).intersects(r3):near2=true
	if not near2 or 'Water' in m.name or 'Highway' in m.name or 'Foot' in m.name or 'Kerb' in m.name:return
	if 'Land' in m.name:clip(m,AG);return
	if 'Roof' in m.name or 'Wall' in m.name or 'Window' in m.name or 'Panel' in m.name:return   # 邻居的房子不动
	if 'Walk' in m.name:return   # 人行道照原位放
	if 'Cobbles' in m.name:   # 旧车道露在院子外面的一小截也拿掉
		var A2:=[]
		for p in AI:A2.append_array(Geometry2D.offset_polygon(p,1.6))
		clip(m,A2);return
	var am:=ArrayMesh.new();var did:=0;var t:Transform3D=m.global_transform;var bx:=[]
	for p in AI:bx.append(box2(p).grow(.4))
	for s in m.mesh.get_surface_count():
		var ar=m.mesh.surface_get_arrays(s);var vs:PackedVector3Array=ar[0];var ix=ar[12];var idx:PackedInt32Array=PackedInt32Array(range(vs.size())) if ix==null or ix.size()==0 else ix
		var IN:=PackedByteArray();IN.resize(vs.size())
		for i in vs.size():
			var w3:=t*vs[i];var q:=Vector2(w3.x,w3.z)
			for k in AI.size():
				if bx[k].has_point(q) and Geometry2D.is_point_in_polygon(q,AI[k]):IN[i]=1
		var out:=PackedInt32Array()
		for i in range(0,idx.size(),3):
			if IN[idx[i]]+IN[idx[i+1]]+IN[idx[i+2]]>0:did+=1;continue
			out.append(idx[i]);out.append(idx[i+1]);out.append(idx[i+2])
		if out.size()==0:continue
		ar[12]=out;am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,ar);am.surface_set_material(am.get_surface_count()-1,m.get_active_material(s))
	if did>0:
		var mo=m.material_override;m.mesh=am;m.material_override=mo;print('CUT2 ',m.name,' ',did)
func inside(c:Vector3)->bool:
	if home_on and keep.size()>0:return not Geometry2D.is_point_in_polygon(Vector2(c.x,c.z),keep)
	if keep_on and keep.size()>0 and Geometry2D.is_point_in_polygon(Vector2(c.x,c.z),keep):return not c.y>keep_y
	for p in (tight if use_tight else big if wide else polys):
		if Geometry2D.is_point_in_polygon(Vector2(c.x,c.z),p):return true
	return false
func near(a:AABB)->bool:
	for p in polys:
		for q in p:
			if a.grow(6).has_point(Vector3(q.x,a.get_center().y,q.y)):return true
	return false
func cut(m:MeshInstance3D):
	if not near(m.global_transform*m.get_aabb()):
		for hn in home_nodes:
			if hn.is_ancestor_of(m):print('HOMEFAR ',m.name,m.global_transform*m.get_aabb())
		return
	home_on=false
	for hn in home_nodes:
		if hn.is_ancestor_of(m):home_on=true
	keep_on=not ('Land' in m.name or 'Foot' in m.name)
	wide=tight.size()>0 and ('Fences' in m.name or 'Stone' in m.name)
	use_tight=tight.size()>0 and ('Cobbles' in m.name or 'Walk' in m.name or 'Kerb' in m.name)
	var am:=ArrayMesh.new();var did:=0;var t:Transform3D=m.global_transform
	for s in m.mesh.get_surface_count():
		var ar=m.mesh.surface_get_arrays(s);var vs:PackedVector3Array=ar[0];var ix=ar[12];var idx:PackedInt32Array
		if ix==null or ix.size()==0:idx=PackedInt32Array(range(vs.size()))
		else:idx=ix
		var out:=PackedInt32Array()
		for i in range(0,idx.size(),3):
			var ce:Vector3=t*((vs[idx[i]]+vs[idx[i+1]]+vs[idx[i+2]])/3.)
			if inside(ce) or (fr.size()>0 and ce.y>fh and Geometry2D.is_point_in_polygon(Vector2(ce.x,ce.z),fr)):did+=1;continue
			out.append(idx[i]);out.append(idx[i+1]);out.append(idx[i+2])
		if out.size()==0:continue
		ar[12]=out;am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,ar);am.surface_set_material(am.get_surface_count()-1,m.get_active_material(s))
	if home_on:print('HOMECUT ',m.name,' ',did,' 剩 ',am.get_surface_count(),' ',m.global_transform*am.get_aabb())
	if did>0:
		var mo=m.material_override;m.mesh=am;m.material_override=mo;print("CUT ",m.name," ",did)
func clip(m:MeshInstance3D,P:Array):   # 旧人行道沿新石板的边切开，不留锯齿
	var am:=ArrayMesh.new();var t:Transform3D=m.global_transform;var did:=0;var O2:Vector2=P[0][0];var P0:=P;P=[]
	for p in P0:
		var pp:=PackedVector2Array()
		for q in p:pp.append(q-O2)
		P.append(pp)
	t.origin-=Vector3(O2.x,0,O2.y)
	var PB:=[]
	for p in P:PB.append(box2(p))
	for s in m.mesh.get_surface_count():
		var ar=m.mesh.surface_get_arrays(s);var vs:PackedVector3Array=ar[0];var ix=ar[12];var idx:PackedInt32Array=PackedInt32Array(range(vs.size())) if ix==null or ix.size()==0 else ix
		var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);var put:=func(w:Vector3,a,b,c):
			if ar[1]:st.set_normal((ar[1][a]*w.x+ar[1][b]*w.y+ar[1][c]*w.z).normalized())
			if ar[3]:st.set_color(ar[3][a]*w.x+ar[3][b]*w.y+ar[3][c]*w.z)
			if ar[4]:st.set_uv(ar[4][a]*w.x+ar[4][b]*w.y+ar[4][c]*w.z)
			if ar[5]:st.set_uv2(ar[5][a]*w.x+ar[5][b]*w.y+ar[5][c]*w.z)
			st.add_vertex(vs[a]*w.x+vs[b]*w.y+vs[c]*w.z)
		for i in range(0,idx.size(),3):
			var a:=idx[i];var b:=idx[i+1];var c:=idx[i+2];var A3:=t*vs[a];var B3:=t*vs[b];var C3:=t*vs[c];var T:=PackedVector2Array([Vector2(A3.x,A3.z),Vector2(B3.x,B3.z),Vector2(C3.x,C3.z)]);var R:=[T];var hit:=false
			var TB:Rect2=box2(T).grow(.01)
			for pi in P.size():
				var p=P[pi]
				if not TB.intersects(PB[pi]):continue
				if Geometry2D.intersect_polygons(T,p).size()==0:continue
				hit=true;var R2:=[]
				for g in R:R2.append_array(Geometry2D.clip_polygons(g,p))
				R=R2
			var D:=(T[1]-T[0]).cross(T[2]-T[0])
			if not hit or absf(D)<1e-6:
				put.call(Vector3(1,0,0),a,b,c);put.call(Vector3(0,1,0),a,b,c);put.call(Vector3(0,0,1),a,b,c);continue
			did+=1
			for g in R:
				var q:=Geometry2D.triangulate_polygon(g)
				if q.size()==0:print('CLIPFAIL ',g.size())
				for k in range(0,q.size(),3):
					var tri:=[g[q[k]],g[q[k+1]],g[q[k+2]]]
					if ((tri[1]-tri[0]).cross(tri[2]-tri[0])>0.)!=(D>0.):tri.reverse()
					for v in tri:
						var y:float=(v-T[0]).cross(T[2]-T[0])/D;var z:float=(T[1]-T[0]).cross(v-T[0])/D;put.call(Vector3(1.-y-z,y,z),a,b,c)
		st.commit(am);am.surface_set_material(am.get_surface_count()-1,m.get_active_material(s))
	if did>0:
		var mo=m.material_override;m.mesh=am;m.material_override=mo;print("CLIP ",m.name," ",did)
func build(w):
	var h3:float=float(OS.get_environment('ZM').split(',')[1])
	for id3 in OS.get_environment("HIDS").split(","): # NEARHOUSE 门前属于旧房子的件
		var b3=JSON.parse_string(FileAccess.get_file_as_string("res://maiqiu_houses/foot_%s.json"%id3));var c3:=Vector2((b3[0][0]+b3[1][0])*.5,(b3[0][1]+b3[1][1])*.5)
		for m in w.find_children("*","VisualInstance3D",true,false):
			var ab3:AABB=m.global_transform*m.get_aabb();var g3:=ab3.get_center()
			if ab3.size.length()>=16. and ab3.size.length()<900. and ab3.has_point(Vector3(c3.x,ab3.position.y+.01,c3.y)) and ab3.end.y>h3+2.5 and ab3.position.y<h3+2.5:print('BIG ',w.get_path_to(m),' ',ab3.size)
			if ab3.size.length()<16. and Vector2(g3.x,g3.z).distance_to(c3)<7.:print("NEAR ",w.get_path_to(m)," ",ab3.size)
	if OS.get_environment("HT")!="": # 量地面高
		for q in OS.get_environment("HT").split(";"):
			var xz=q.split(",");var o:=Vector3(float(xz[0]),200,float(xz[1]));var r:=""
			for m in w.find_children("*","MeshInstance3D",true,false):
				if (OS.get_environment("HTALL")=="" and not ("Walk" in m.name or "Cobbles" in m.name or "Kerb" in m.name)) or not m.mesh or not m.is_visible_in_tree():continue
				var ab:AABB=m.global_transform*m.get_aabb()
				if o.x<ab.position.x or o.x>ab.end.x or o.z<ab.position.z or o.z>ab.end.z:continue
				var tm=m.mesh.generate_triangle_mesh();var t:Transform3D=m.global_transform.affine_inverse();var hit=tm.intersect_ray(t*o,Vector3.DOWN)
				if hit:r+="%s %.3f  "%[m.name,(m.global_transform*hit.position).y]
			print("HT ",q," ",r)
	var hs:=[]
	for id in OS.get_environment("HIDS").split(","):
		var h=load("res://maiqiu_houses/house_%s/house_%s.tscn"%[id,id]).instantiate();hs.append(h)
		if OS.get_environment("DOORS"): # closed 全关 / up 上半开 / all 全开
			h.ready.connect(func():
				for d in h.leaves:h.set_open(d,(OS.get_environment("DOORS")=="all" and not d.begins_with("M2")) or (OS.get_environment("DOORS")=="up" and d=="M1_上"),.01))
		var b=JSON.parse_string(FileAccess.get_file_as_string("res://maiqiu_houses/foot_%s.json"%id));var p:=PackedVector2Array()
		for q in b:p.append(Vector2(q[0],q[1]))
		polys.append(p)
		for k in w.homes:
			if id in str(k):
				if FileAccess.file_exists("res://mqyard/keep_%s.json"%id):
					for kq in JSON.parse_string(FileAccess.get_file_as_string("res://mqyard/keep_%s.json"%id)):keep.append(Vector2(kq[0],kq[1]))
					keep_y=h3+.02;print("KEEP ",k)
				w.homes[k].visible=false;print("HIDE ",k)
	for id in OS.get_environment('HIDS').split(','):
		if FileAccess.file_exists('res://mqyard/areas_%s.json'%id):
			var aj=JSON.parse_string(FileAccess.get_file_as_string('res://mqyard/areas_%s.json'%id))
			for kk in ['ground','inner']:
				for g in aj[kk]:
					var p7:=PackedVector2Array()
					for q in g:p7.append(Vector2(q[0],q[1]))
					(AG if kk=='ground' else AI).append(p7)
	for id in OS.get_environment('HIDS').split(','):
		if FileAccess.file_exists('res://mqyard/platform_%s.json'%id):
			polys.clear();var pl=JSON.parse_string(FileAccess.get_file_as_string('res://mqyard/platform_%s.json'%id));var p2:=PackedVector2Array()
			for q in pl['外圈']:p2.append(Vector2(q[0],q[1]))
			tight.append(p2)
			if id=='11090':tight.append(PackedVector2Array([Vector2(7270.31,8524.58),Vector2(7271.71,8522.89),Vector2(7264.83,8517.71),Vector2(7263.36,8519.49)]))
			big.append(Geometry2D.offset_polygon(p2,1.7)[0]);polys.append(Geometry2D.offset_polygon(p2,.05 if id=='13607' else .9)[0])
			for pz in pl.get('另外',[]):   # 一家有几块平台：前院、后院
				var p6:=PackedVector2Array()
				for q in pz['外圈']:p6.append(Vector2(q[0],q[1]))
				tight.append(p6);big.append(Geometry2D.offset_polygon(p6,1.7)[0]);polys.append(Geometry2D.offset_polygon(p6,.9)[0])
			if id=='11090':big.append(Geometry2D.offset_polygon(PackedVector2Array([Vector2(7281.9,8512.4),Vector2(7284.1,8509.8),Vector2(7279.2,8505.69),Vector2(7277.02,8508.3)]),1.)[0])
			if id=='11090':polys.append(PackedVector2Array([Vector2(7280.56,8511.24),Vector2(7282.73,8508.63),Vector2(7279.2,8505.69),Vector2(7277.02,8508.3)]))
	if OS.get_environment('PAVE')!='':pave(w)
	if OS.get_environment("ZM"):
		var b4=JSON.parse_string(FileAccess.get_file_as_string("res://maiqiu_houses/foot_%s.json"%OS.get_environment("HIDS").split(",")[0]));var A4:=Vector2(b4[0][0],b4[0][1]);var B4:=Vector2(b4[1][0],b4[1][1]);var D4:=Vector2(b4[3][0],b4[3][1]);var iv:=(D4-A4).normalized();fr=PackedVector2Array([A4-iv*1.8,B4-iv*1.8,B4+iv*1.6,A4+iv*1.6]);fh=float(OS.get_environment("ZM").split(",")[1])+1.9
	for m in w.find_children("*","MeshInstance3D",true,false):
		if m.mesh and m.is_visible_in_tree():
			if AG.size()>0:cut2(m)
			else:cut(m)
	use_tight=false;wide=false;home_on=false
	if AG.size()>0:polys=AI
	if OS.get_environment('PAVE')!='':pave2(w)
	if OS.get_environment('LEFT')!='':left(w)
	drop(w)
	for id in OS.get_environment("HIDS").split(","):
		if not FileAccess.file_exists("res://mqyard/clip_%s.json"%id):continue
		var P5:=[]
		for g in JSON.parse_string(FileAccess.get_file_as_string("res://mqyard/clip_%s.json"%id)):
			var p5:=PackedVector2Array()
			for q in g:p5.append(Vector2(q[0],q[1]))
			P5.append(p5)
		if P5.size()==0:continue
		for m in w.find_children("*","MeshInstance3D",true,false):
			if m.mesh and m.is_visible_in_tree() and ("Walk" in m.name or "Cobbles" in m.name or "Kerb" in m.name):
				var bb:AABB=m.global_transform*m.get_aabb()
				if bb.grow(1.).intersects(AABB(Vector3(P5[0][0].x,bb.position.y,P5[0][0].y),Vector3.ONE*.1)):clip(m,P5)
	for m in w.find_children("*","MultiMeshInstance3D",true,false):
		var mm:MultiMesh=m.multimesh
		if mm==null or mm.transform_format!=MultiMesh.TRANSFORM_3D or mm.instance_count>400000:continue
		for i in mm.instance_count:
			if inside((m.global_transform*mm.get_instance_transform(i)).origin):mm.set_instance_transform(i,Transform3D(Basis().scaled(Vector3.ZERO),Vector3(0,-500,0)))
	for id in OS.get_environment('HIDS').split(','):yard(w,id)
	w.sky.env.ssao_enabled=false;w.sky.sun.shadow_normal_bias=1.6
	if OS.get_environment("QUIET"): # 统一画面的白天：太阳的软硬；方向照游戏的钟点
		RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_ULTRA);w.sky.sun.shadow_blur=3.;w.sky.sun.directional_shadow_max_distance=90.;w.sky.sun.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
		for m in w.find_children("*","GeometryInstance3D",true,false):
			var ms:=[m.material_override]
			if m is MeshInstance3D and m.mesh:
				for si in m.mesh.get_surface_count():ms.append(m.get_surface_override_material(si))
			for q in ms:
				if q is ShaderMaterial and q.shader and q.shader.resource_path in ["res://maiqiu_houses/materials/yard.gdshader","res://maiqiu_houses/materials/leaf.gdshader"]:load("res://look/day.gd").fill(q)
	for h in hs:h.position=h.world_position;h.rotation_degrees.y=h.world_rotation_y;w.add_child(h)
	if OS.get_environment("ZM"):
		var v=OS.get_environment("ZM").split_floats(",");var z=load("res://zhima/zhima.tscn").instantiate();w.add_child(z);z.position=Vector3(v[0],v[1],v[2]);z.rotation_degrees.y=v[3];z.set_exposure(.725);z.face()

func yard(w,id):
	if not ResourceLoader.exists("res://mqyard/院子_%s.glb"%id):return
	var n:=Node3D.new();n.set_script(load("res://mqyard/整平场景.gd"));n.模型=load("res://mqyard/院子_%s.glb"%id);n.重复件="res://mqyard/重复件_%s.bin"%id;n.形状=load("res://mqyard/重复件形状.glb");n.明暗=load("res://maiqiu_houses/materials/yard.gdshader");n.叶子=load("res://maiqiu_houses/materials/leaf.gdshader");w.add_child(n)
	for m in n.find_children("门前台阶*","",true,false):m.visible=false
	var pl0=JSON.parse_string(FileAccess.get_file_as_string("res://mqyard/platform_%s.json"%id))
	if AG.size()>0:grass2(w,n,id);return
	for pl in [pl0]+pl0.get("另外",[]):grass(w,id,pl)
func grass2(w,n,id):   # 草按面积撒在「院子_草」的三角面上，高低跟着地面
	var TR:=[];var AC:=PackedFloat32Array();var su:=0.
	for m in n.find_children("*","MeshInstance3D",true,false):
		for s in m.mesh.get_surface_count():
			var mt=m.mesh.surface_get_material(s)
			if mt==null or not "院子_草" in str(mt.resource_name):continue
			var ar=m.mesh.surface_get_arrays(s);var vs=ar[0];var ix=ar[12];var t:Transform3D=m.global_transform
			for i in range(0,ix.size(),3):
				var a:Vector3=t*vs[ix[i]];var b:Vector3=t*vs[ix[i+1]];var c:Vector3=t*vs[ix[i+2]];var nn:=(b-a).cross(c-a)
				if absf(nn.y)<.5*nn.length():continue
				TR.append([a,b,c]);su+=nn.length()*.5;AC.append(su)
	if TR.size()==0:print("GRASS 没有草面");return
	var blk:=[]
	for bq in JSON.parse_string(FileAccess.get_file_as_string("res://maiqiu_houses/blocks_%s.json"%id)):
		var b2:=PackedVector2Array()
		for q in bq:b2.append(Vector2(q[0],q[1]))
		blk.append(Geometry2D.offset_polygon(b2,.10)[0])
	for t3 in JSON.parse_string(FileAccess.get_file_as_string("res://mqyard/paved_%s.json"%id)):blk.append(PackedVector2Array([Vector2(t3[0][0],t3[0][1]),Vector2(t3[1][0],t3[1][1]),Vector2(t3[2][0],t3[2][1])]))
	var BB:=[]
	for q in blk:BB.append(box2(q))
	var g:MultiMesh=load("res://house_11082/grass.res");var mm:=MultiMesh.new();mm.transform_format=MultiMesh.TRANSFORM_3D;mm.use_colors=true;mm.mesh=g.mesh;mm.instance_count=mini(int(su*165.),300000);var n2:=0;var r:=RandomNumberGenerator.new();r.seed=5
	for i in mm.instance_count:
		var t3=TR[mini(AC.bsearch(r.randf()*su),TR.size()-1)];var a:=r.randf();var b:=r.randf()
		if a+b>1.:a=1.-a;b=1.-b
		var p:Vector3=t3[0]+(t3[1]-t3[0])*a+(t3[2]-t3[0])*b;var q:=Vector2(p.x,p.z);var bad:=false
		for k in blk.size():
			if BB[k].has_point(q) and Geometry2D.is_point_in_polygon(q,blk[k]):bad=true;break
		if bad:continue
		var s_:=r.randf_range(.5,1.15);mm.set_instance_transform(n2,Transform3D(Basis(Vector3.UP,r.randf()*TAU)*Basis.from_scale(Vector3(s_,s_*r.randf_range(.7,1.2),s_)),p));mm.set_instance_color(n2,g.get_instance_color(r.randi()%g.instance_count));n2+=1
	mm.visible_instance_count=n2;var gi:=MultiMeshInstance3D.new();gi.multimesh=mm;var k2:=ShaderMaterial.new();k2.shader=load("res://maiqiu_houses/materials/leaf.gdshader");gi.material_override=k2;gi.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;w.add_child(gi);print("GRASS2 ",n2," 面积 ",su)
func grass(w,id,pl):
	var c=pl["中心"]
	var g:MultiMesh=load("res://house_11082/grass.res");var p2:=PackedVector2Array()
	for q in pl["外圈"]:p2.append(Vector2(q[0],q[1]))
	var foot:=PackedVector2Array()
	for q in JSON.parse_string(FileAccess.get_file_as_string("res://maiqiu_houses/foot_%s.json"%id)):foot.append(Vector2(q[0],q[1]))
	var blk:=[]
	for bq in JSON.parse_string(FileAccess.get_file_as_string("res://maiqiu_houses/blocks_%s.json"%id)):
		var b2:=PackedVector2Array()
		for q in bq:b2.append(Vector2(q[0],q[1]))
		blk.append(Geometry2D.offset_polygon(b2,.10)[0])
	var pth:=[]
	if FileAccess.file_exists("res://mqyard/paved_%s.json"%id):
		for t3 in JSON.parse_string(FileAccess.get_file_as_string("res://mqyard/paved_%s.json"%id)):pth.append(PackedVector2Array([Vector2(t3[0][0],t3[0][1]),Vector2(t3[1][0],t3[1][1]),Vector2(t3[2][0],t3[2][1])]))
	var r:=RandomNumberGenerator.new();r.seed=5;var mm:=MultiMesh.new();mm.transform_format=MultiMesh.TRANSFORM_3D;mm.use_colors=true;mm.mesh=g.mesh;var AR:=0.
	for q in p2.size():AR+=p2[q].cross(p2[(q+1)%p2.size()])*.5
	var NG:=int(clampf(absf(AR)*165.,2000.,330000.));mm.instance_count=NG;var n2:=0;var bb:=Rect2(p2[0],Vector2.ZERO)
	for q in p2:bb=bb.expand(q)
	for i in NG*4:
		if n2>=NG:break
		var q:=Vector2(r.randf_range(bb.position.x,bb.end.x),r.randf_range(bb.position.y,bb.end.y))
		if not Geometry2D.is_point_in_polygon(q,p2):continue
		var bad:=false
		for a in pth+blk:
			if Geometry2D.is_point_in_polygon(q,a):bad=true
		if bad:continue
		var y:float=pl["高"]+(q.x-c[0])*pl["斜向东"]+(q.y-c[1])*pl["斜向南"];var s_:=r.randf_range(.5,1.15)
		mm.set_instance_transform(n2,Transform3D(Basis(Vector3.UP,r.randf()*TAU)*Basis.from_scale(Vector3(s_,s_*r.randf_range(.7,1.2),s_)),Vector3(q.x,y,q.y)));mm.set_instance_color(n2,g.get_instance_color(r.randi()%g.instance_count));n2+=1
	mm.visible_instance_count=n2;var gi:=MultiMeshInstance3D.new();gi.multimesh=mm;var k2:=ShaderMaterial.new();k2.shader=load("res://maiqiu_houses/materials/leaf.gdshader");gi.material_override=k2;gi.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;w.add_child(gi);print("GRASS ",n2," 面积 ",absf(AR))
var PATHS:={"11090":[PackedVector2Array([Vector2(7277.25,8511.23),Vector2(7274.66,8514.49),Vector2(7273.5,8513.53)])]}
func _mm(m,sh,pl):
	var o=m.material_override;var k:=ShaderMaterial.new();k.shader=sh;k.set_shader_parameter("ground",pl["高"]);var t=o.albedo_color.srgb_to_linear();k.set_shader_parameter("tint",Vector3(t.r,t.g,t.b));print("MMM ",o.resource_name," ",o.albedo_color," ",o.albedo_texture)
	m.material_override=k

func _old(m)->bool:
	for k in ['Water','Highway','Foot','Kerb','Land','Roof','Wall','Window','Panel','Walk','Cobbles']:
		if k in str(m.name):return false
	return true
func left(w):   # 院子边上 2.5 米里还剩什么旧件：写成三角表，给 left.py 看
	var G:=[]
	for p in AI:G.append_array(Geometry2D.offset_polygon(p,2.5))
	var B:=[]
	for p in G:B.append(box2(p))
	var O:={}
	for m in w.find_children("*","MeshInstance3D",true,false):
		if not m.mesh or not m.is_visible_in_tree() or not _old(m):continue
		var t:Transform3D=m.global_transform;var bb:AABB=t*m.get_aabb();var r:=Rect2(bb.position.x,bb.position.z,bb.size.x,bb.size.z);var hit:=false
		for b in B:
			if b.intersects(r):hit=true
		if not hit:continue
		var L:=PackedFloat32Array()
		for s in m.mesh.get_surface_count():
			var ar=m.mesh.surface_get_arrays(s);var vs=ar[0];var ix=ar[12]
			if ix==null or ix.size()==0:ix=PackedInt32Array(range(vs.size()))
			for i in range(0,ix.size(),3):
				var a:Vector3=t*vs[ix[i]];var b2:Vector3=t*vs[ix[i+1]];var c:Vector3=t*vs[ix[i+2]];var q:=Vector2((a.x+b2.x+c.x)/3.,(a.z+b2.z+c.z)/3.);var ok:=false
				for k in G.size():
					if B[k].has_point(q) and Geometry2D.is_point_in_polygon(q,G[k]):ok=true;break
				if ok:L.append_array([a.x,a.y,a.z,b2.x,b2.y,b2.z,c.x,c.y,c.z])
		if L.size()>0:O[str(w.get_path_to(m))]=Array(L)
	var f:=FileAccess.open(OS.get_environment('LEFT'),FileAccess.WRITE);f.store_string(JSON.stringify(O));f.close();print('LEFT ',O.size())
func drop(w):   # drop_*.json：这一家要拿掉的 765 旧件，{"件":网格名,"块":世界坐标的多边形,"低":y,"高":y}
	for id in OS.get_environment('HIDS').split(','):
		if not FileAccess.file_exists('res://mqyard/drop_%s.json'%id):continue
		for d in JSON.parse_string(FileAccess.get_file_as_string('res://mqyard/drop_%s.json'%id)):
			var P:=PackedVector2Array()
			for q in d['块']:P.append(Vector2(q[0],q[1]))
			var R:Rect2=box2(P)
			for m in w.find_children("*","MeshInstance3D",true,false):
				if not m.mesh or not m.is_visible_in_tree() or not _old(m) or not str(w.get_path_to(m)).ends_with(d['件']):continue
				var t:Transform3D=m.global_transform;var bb:AABB=t*m.get_aabb()
				if not R.intersects(Rect2(bb.position.x,bb.position.z,bb.size.x,bb.size.z)):continue
				var am:=ArrayMesh.new();var n:=0
				for s in m.mesh.get_surface_count():
					var ar=m.mesh.surface_get_arrays(s);var vs=ar[0];var ix=ar[12];var out:=PackedInt32Array()
					if ix==null or ix.size()==0:ix=PackedInt32Array(range(vs.size()))
					for i in range(0,ix.size(),3):
						var c:Vector3=t*((vs[ix[i]]+vs[ix[i+1]]+vs[ix[i+2]])/3.)
						if c.y>d['低'] and c.y<d['高'] and Geometry2D.is_point_in_polygon(Vector2(c.x,c.z),P):n+=1;continue
						out.append_array([ix[i],ix[i+1],ix[i+2]])
					if out.size()==0:continue
					ar[12]=out;am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,ar);am.surface_set_material(am.get_surface_count()-1,m.get_active_material(s))
				if n>0:
					var mo=m.material_override;m.mesh=am;m.material_override=mo;print('DROP ',id,' ',d['件'],' ',n)

func pave(w):   # 新人行道：旧的收起来，地形照新的边切开
	var nm:={}
	for m in w.find_children("*","MeshInstance3D",true,false):
		if m.mesh and m.is_visible_in_tree():
			nm[str(m.name).rstrip("0123456789")]=1
			for k in ["Walk","Kerb","Tactile","Drain","Gutter","Paving"]:
				if k in str(m.name):m.visible=false;print("PAVEHIDE ",w.get_path_to(m));break
	print("NAMES ",nm.keys())
	for id in OS.get_environment("HIDS").split(","):
		for g in JSON.parse_string(FileAccess.get_file_as_string("res://mqyard/pave_%s.json"%id)):
			var p:=PackedVector2Array()
			for q in g:p.append(Vector2(q[0],q[1]))
			AG.append(p)
func pave2(w):
	var n=load("res://maiqiu_houses/street/pavement.tscn").instantiate();w.add_child(n)
	var k:=ShaderMaterial.new();k.shader=load("res://maiqiu_houses/materials/pave_day.gdshader");load("res://look/day.gd").fill(k)
	for m in n.find_children("*","MeshInstance3D",true,false):m.material_override=k
