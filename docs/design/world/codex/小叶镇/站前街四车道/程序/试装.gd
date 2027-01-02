extends RefCounted
const SH="shader_type spatial;
render_mode cull_disabled,diffuse_burley,specular_disabled;
#include \"res://terrain/places/mai_sun.gdshaderinc\"
#include \"res://town/relative.gdshaderinc\"
uniform vec3 col;uniform int kind=0;varying vec3 wp;varying vec3 wn;
void vertex(){wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;wn=mat3(MODEL_MATRIX)*NORMAL;POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
float h(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*37.);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
void fragment(){
 vec3 n=normalize(wn);vec3 c=col;float a=vn(UV*.45),b=vn(UV*6.);
 c*=1.+(a-.5)*.07+(b-.5)*.035;
 if(kind==2||kind==3||kind==4){
  vec2 z=kind==2?vec2(.80,.55):kind==3?vec2(.55,.55):vec2(.42,.21);vec2 p=UV/z;if(mod(floor(p.y),2.)>.5)p.x+=.5;vec2 i=floor(p),f=p-i;
  vec2 fw=fwidth(UV/z);float fade=1.-smoothstep(.22,.75,max(fw.x,fw.y));
  c*=1.+(h(i+17.)-.5)*.09*mix(.35,1.,fade);vec2 w=vec2(.008,.008)/z;vec2 e=min(f,1.-f);vec2 l=1.-smoothstep(w,w+fw*1.2+.004,e);c=mix(c,c*vec3(.76,.74,.76),max(l.x,l.y)*fade);}
 if(kind==1){float g=vn(UV*38.);c*=.985+.03*g;}
 if(kind==5){c*=.9+.2*vn(UV*2.5);}
 if(kind==6){vec2 p=fract(UV/.15)-.5;float fw=fwidth(UV.x)/.15;c*=1.-.14*smoothstep(.34,.30,length(p))*(1.-smoothstep(.3,.9,fw));}
 vec3 A,B;mai_pair(c*255.,c*vec3(176.,181.,211.),c*vec3(81.,99.,148.),1.,A,B);
 ALBEDO=A;EMISSION=B;NORMAL=normalize(mat3(VIEW_MATRIX)*n);ROUGHNESS=1.;
}"
var made:Node3D
var mades=[]
var old=[]
var lifts=[]
var moved=[]
var hid=[]
func walk(n,f):
	f.call(n)
	for c in n.get_children():walk(c,f)
func mm_count(n):return n.multimesh.instance_count if n is MultiMeshInstance3D and n.multimesh and n.multimesh.transform_format==MultiMesh.TRANSFORM_3D else 0
func under_car(n):
	var p=n
	for i in 4:
		if p==null:return false
		if String(p.name).begins_with("车_"):return true
		p=p.get_parent()
	return false
func basis_at(a):return Basis(Vector3.UP,a)
var DB=[0,0]
func bigs(V,I,gt,MV,MC,DY,w,C):
	# 连在一起的三角算一件东西。 -1 = 大件（房子、雨棚），不搬不抬； m = 跟着 m 搬
	var out={};var up={};var T=[]
	for i in range(0,I.size(),3):
		var a=gt*V[I[i]];var ok=MC.has(Vector2i(floori(a.x/4.),floori(a.z/4.)))
		if not ok and DY.has(Vector2i(roundi(a.x),roundi(a.z))) and a.y-hgt(w,C,a.x,a.z)<2.:ok=true
		if not ok:continue
		var b=gt*V[I[i+1]];var c=gt*V[I[i+2]]
		T.append([i,Vector3i((a*400.).round()),Vector3i((b*400.).round()),Vector3i((c*400.).round())])
	for t in T:
		var p=root_(up,t[1])
		for k in [2,3]:
			var q=root_(up,t[k])
			if q!=p:up[q]=p
	var bb={}
	for t in T:
		var p=root_(up,t[1])
		for k in [1,2,3]:
			var v=Vector3(t[k])/400.
			if not bb.has(p):bb[p]=AABB(v,Vector3.ZERO)
			else:bb[p]=bb[p].expand(v)
	var who={}
	for p in bb:
		var z=bb[p];var l=Vector2(z.size.x,z.size.z).length();var c=z.get_center();who[p]=-1 if l>3.5 else 0
		for m in MC.get(Vector2i(floori(c.x/4.),floori(c.z/4.)),[]):
			var r=m[2];var lim=(9. if r<.6 or r>3. else (4.4 if r>2. else 2.8))
			if (r<1.5 or (r>2.5 and r<2.7 and z.size.y>.3 and Vector2(c.x-m[0],c.z-m[1]).length()<1.2) or z.size.y>.7 or z.position.y>m[6]+1.) and l<(8. if r>2. else 2.*r+1.6) and Vector2(c.x-m[0],c.z-m[1]).length()<r and z.end.y>m[6]+(.3 if r>2.5 and r<2.7 else .45) and z.position.y<m[6]+lim-.3 and (z.end.y<m[6]+lim or r<.6 or r>3.):who[p]=m;break
	for t in T:out[t[0]]=who[root_(up,t[1])]
	return out
func root_(up,k):
	if not up.has(k):up[k]=k;return k
	while up[k]!=k:
		up[k]=up[up[k]];k=up[k]
	return k
func run(w,root):
	DB=JSON.parse_string(FileAccess.get_file_as_string('/tmp/g/v/db.json'))
	W_=w;tree_=w.get_tree()
	for i in w.loaded.keys():
		if w.tiles[i].material_override==w.mats[0]:w.loaded.erase(i);print('FIXTILE ',i)
	var pl=w.get_node("places")
	for k in FileAccess.get_file_as_string("/tmp/g/v/win.txt").strip_edges().split(" "):
		var j=JSON.parse_string(FileAccess.get_file_as_string("/tmp/g/v/geo_"+k+".json"));var q=j.things.er[j.things.er.size()/2].p[0]
		var eye=Vector3(q[0],w.height_at(q[0],q[1])+12.,q[1]);w.cam.transform=Transform3D(Basis.IDENTITY,eye).looking_at(eye+Vector3(5,-5,0),Vector3.UP);w.update_lod(true);pl.focus(eye)
		for i in 400:
			w.atmosphere(4.);w.update_lod();await tree_.process_frame
			if i%15==14:pl.focus(eye)
			if i>25 and pl.active.size()>=pl.wanted.size():break
		one(w,root,k)
	tree_.process_frame.connect(tick)
func one(w,root,wn):
	var g=JSON.parse_string(FileAccess.get_file_as_string("/tmp/g/v/geo_"+wn+".json"))
	var DY={};for q in g.things.get("dy",[]):
		if absf(q[2])>.035:DY[Vector2i(int(q[0]),int(q[1]))]=q[2]
	var sz_=FileAccess.get_file_as_string("/tmp/g/v/size.txt").split(" ");root.size=Vector2i(int(sz_[0]),int(sz_[1]))
	var t0=Time.get_ticks_msec();made=Node3D.new();made.name="Design_"+wn;w.add_child(made);mades.append(made)
	var O=Vector3(9100,66,7099);made.position=O
	var sh=Shader.new();sh.code=SH
	if FileAccess.file_exists('/tmp/g/v/use.txt'):
		var ps_=ResourceLoader.load('res://leaf_street/part_%s.tscn'%wn,'',ResourceLoader.CACHE_MODE_IGNORE_DEEP).instantiate();made.add_child(ps_);print('USE ',wn,' ',ps_.get_child_count())
		if wn=='b' and ResourceLoader.exists('res://leaf_clock/clock_square.tscn'):
			var cs=load('res://leaf_clock/clock_square.tscn').instantiate();w.add_child(cs);cs.position=Vector3(9056,64.0339,7131);cs.rotation.y=-.05;mades.append(cs)
	else:
		var ref=w.get_node_or_null("station/FirstBlock");var mats={}
		var st=null
		for p in g.parts:
			var V=PackedVector3Array();var U=PackedVector2Array();var N=PackedVector3Array()
			var v=p.v
			for i in range(0,v.size(),9):
				var a=Vector3(v[i],v[i+1],v[i+2])-O;var b=Vector3(v[i+3],v[i+4],v[i+5])-O;var c=Vector3(v[i+6],v[i+7],v[i+8])-O
				var n=(c-a).cross(b-a).normalized();if p.k!=9 and n.y<0:n=-n
				V.append_array([a,b,c]);N.append_array([n,n,n])
				for q in 3:U.append(Vector2(p.u[i/9*6+q*2],p.u[i/9*6+q*2+1]) if p.has("u") else Vector2(V[-3+q].x+V[-3+q].z,V[-3+q].y))
			if V.is_empty():continue
			var A=[];A.resize(Mesh.ARRAY_MAX);A[0]=V;A[1]=N;A[4]=U
			var m=ArrayMesh.new();m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,A)
			var mt=ShaderMaterial.new();mt.shader=sh;var k_=Color(p.c);mt.set_shader_parameter("col",Vector3(k_.r,k_.g,k_.b));mt.set_shader_parameter("kind",int(p.k))
			var q=MeshInstance3D.new();q.mesh=m;q.material_override=mt;made.add_child(q);q.name="d_"+p.name
		# 矮绿篱：街树的叶子压矮
		var fd=[]
		walk(w,func(n):
			if n is MeshInstance3D and "leaf" in String(n.name) and "tree0" in String(n.name) and n.mesh:fd.append(n))
		print('LEAFS ',fd.size())
		if not fd.is_empty():
			var lf=fd[0]
			for z in fd:
				if z.mesh.surface_get_array_len(0)<lf.mesh.surface_get_array_len(0):lf=z
			var far=load("res://town/station/meshes/tree0_leaf.res");var ab=lf.mesh.get_aabb();print("LEAF ",lf.name," ",ab)
			var mm=MultiMesh.new();mm.transform_format=MultiMesh.TRANSFORM_3D;mm.mesh=lf.mesh.duplicate(true);mm.instance_count=g.things.hedge.size();var k=0
			for h in g.things.hedge:
				var s=Vector3(1.05/ab.size.x,.62/ab.size.y,1.0/ab.size.z)*h[3]
				var b=Basis(Vector3.UP,h[4])*Basis().scaled(s);mm.set_instance_transform(k,Transform3D(b,Vector3(h[0],h[1],h[2])-O-b*Vector3(ab.get_center().x,ab.position.y+ab.size.y*.06,ab.get_center().z)));k+=1
			var q=MultiMeshInstance3D.new();q.multimesh=mm;q.material_override=lf.get_active_material(0).duplicate();made.add_child(q);q.name="d_green";q.extra_cull_margin=50.;print('HEDGE ',lf.visibility_range_begin,' ',lf.visibility_range_end,' ',q.get_aabb())
		for it in [[g.things.patch,Color("#c3b8a6"),.108],[g.things.over,Color("#f1efe6"),.135]]:
			if it[0].is_empty():continue
			var so=SurfaceTool.new();so.begin(Mesh.PRIMITIVE_TRIANGLES)
			for q in it[0]:
				var c=[]
				for p in q:c.append(Vector3(p[0],(w.height_at(p[0],p[1]) if p.size()<4 else w.height_at(p[2],p[3]))+it[2]-(.0 if p.size()<4 else .004),p[1])-O)
				var up=(c[1]-c[0]).cross(c[2]-c[0]).y
				for i in ([0,1,2,0,2,3] if up<0 else [0,2,1,0,3,2]):
					so.set_normal(Vector3.UP);so.set_uv(Vector2(c[i].x,c[i].z));so.add_vertex(c[i])
			var oq=MeshInstance3D.new();oq.mesh=so.commit();var om=ShaderMaterial.new();om.shader=sh;om.set_shader_parameter("col",Vector3(it[1].r,it[1].g,it[1].b));oq.material_override=om;made.add_child(oq);oq.name="d_over"
	if FileAccess.file_exists('/tmp/g/v/pack.txt'):save_piece(wn)
	var tf=w.cover.tufts
	if tf is Node3D and tf.visible:tf.visible=false;hid.append([tf])
	var E=g.things.er;var n_=0
	if g.things.has('er_test') and FileAccess.file_exists('/tmp/g/v/st5.txt'):
		E.append_array(g.things.er_test)
		for f in DirAccess.get_files_at('res://leaf_test'):
			if f.ends_with('.res'):
				var q=MeshInstance3D.new();q.mesh=load('res://leaf_test/'+f);made.add_child(q);q.name='st5_'+f.get_basename();q.position=Vector3(9333,65.1,7115)-O;print('ST5 ',f,' ',q.mesh.get_aabb() if q.mesh else null)
	for e in E:
		var poly=PackedVector2Array();var lo=Vector2(1e9,1e9);var hi=-lo
		for p in e.p:poly.append(Vector2(p[0],p[1]));lo=lo.min(poly[-1]);hi=hi.max(poly[-1])
		e.poly=poly;e.box=AABB(Vector3(lo.x,50,lo.y),Vector3(hi.x-lo.x,40,hi.y-lo.y))
	var MV=g.things.mv
	for q in g.things.get('oldsig',[]):MV.append([q[0],q[1],q[2],0.,-60.,0.])
	for m in MV:m.append(w.height_at(m[0],m[1]))
	var want={};for q in g.things.ground:want[Vector2i(int(q[0]),int(q[1]))]=q[2]
	var SK={};for q in g.things.get('sink',[]):SK[Vector2i(int(q[0]),int(q[1]))]=q[2]
	var LP=PackedVector2Array();for p in g.things.lift.p:LP.append(Vector2(p[0],p[1]))
	var BX=Rect2(Vector2(E[0].box.position.x,E[0].box.position.z),Vector2.ZERO)
	for e in E:BX=BX.merge(Rect2(Vector2(e.box.position.x,e.box.position.z),Vector2(e.box.size.x,e.box.size.z)))
	BX=BX.grow(4.)
	var BXH=BX.grow(3.)
	var EC={};var MC={}
	for e in E:
		for x in range(floori(e.box.position.x/4.),floori(e.box.end.x/4.)+1):
			for z in range(floori(e.box.position.z/4.),floori(e.box.end.z/4.)+1):EC.get_or_add(Vector2i(x,z),[]).append(e)
	for m in MV:
		for x in range(floori((m[0]-m[2])/4.),floori((m[0]+m[2])/4.)+1):
			for z in range(floori((m[1]-m[2])/4.),floori((m[1]+m[2])/4.)+1):MC.get_or_add(Vector2i(x,z),[]).append(m)
	var C={T=g.things,seen={},E=E,BX=BX,BXH=BXH,EC=EC,MC=MC,MV=MV,DY=DY,LP=LP,want=want,D0={},SK=SK};ctx.append(C)
	var r_=pass_(w,C,[w]);n_+=r_[0]
	var Car=load("res://terrain/leafcar/vehicle.gd")
	for c in g.things.cars:
		var k=Car.new();k.position=Vector3(c[0],c[1],c[2])-O;k.sky=w.sky;made.add_child(k);k.rotation.y=-c[3]+PI/2.
	for b in g.things.bus:
		var d=GLTFDocument.new();var s=GLTFState.new();d.append_from_file("/tmp/g/v/bus.glb",s);var k=d.generate_scene(s);made.add_child(k);k.position=Vector3(b[0],b[1],b[2])-O;k.rotation.y=-b[3]+PI/2.
	if g.things.has("zm"):
		var d=GLTFDocument.new();var s=GLTFState.new();d.append_from_file("/tmp/ll3/game/zhima/zhima.glb",s);var k=d.generate_scene(s);made.add_child(k);k.position=Vector3(g.things.zm[0],g.things.zm[1],g.things.zm[2])-O;k.rotation.y=-g.things.zm[3]-PI/2.
		var ps=load("res://zhima/person.gdshader")
		walk(k,func(n):
			if n is MeshInstance3D:
				for i in n.mesh.get_surface_count():
					var b=n.mesh.surface_get_material(i);print("ZM ",n.name," ",b.resource_name," ",b.albedo_texture," ",b.vertex_color_use_as_albedo))
	if g.things.has('sig') and not g.things.sig.is_empty():
		OS.set_environment('SIG','/tmp/p740/docs/design/world/codex/共用/红绿灯')
		var sc=GDScript.new();sc.source_code=FileAccess.get_file_as_string('/tmp/p740/docs/design/world/codex/共用/红绿灯/signal.gd');sc.reload()
		for c in g.things.sig:
			var k=sc.make('小叶镇','车绿',1.);made.add_child(k);k.position=Vector3(c[0],c[1],c[2])-O;k.rotation.y=c[3]
	var fl=load("res://terrain/fleet/road.gd").new();fl.daylight(1.)
	for c in g.things.vans:
		var f=Vector3(c.d[0],0,c.d[1]).normalized();var o_=Vector3(c.r[0],0,c.r[1]);var a=w.height_at(o_.x+f.x*1.5,o_.z+f.z*1.5);var b=w.height_at(o_.x-f.x*1.5,o_.z-f.z*1.5)
		f=(f*3.+Vector3(0,a-b,0)).normalized();var r=f.cross(Vector3.UP).normalized();fl.mount(made,"g_dou",Transform3D(Basis(r,r.cross(f),-f),Vector3(c.p[0],(a+b)/2.+.11,c.p[1])-O),3);print("VAN ",c.t," ",made.get_child(-1).mesh.get_aabb())
	for c in g.things.nodes:
		var B_=[null,2.6]
		walk(w,func(n):
			if n is Node3D and (not n is MeshInstance3D or n.has_meta('fleet_model')) and not (n.get_path().get_concatenated_names().contains("Design_")) and (n.has_meta("fleet_model") or n.has_node("车_中") or n.has_node("车_远") or n.has_node("车_近") or (n.get_script()!=null and "leafcar" in String(n.get_script().resource_path)) or (n.get_child_count()>0 and n.get_child(0) is MeshInstance3D and String(n.get_path()).begins_with("/root/LittleLeafWorld/places/") and not "Entry" in String(n.name) and n.global_position.length()>10. and Vector2(n.global_position.x-c.old[0],n.global_position.z-c.old[1]).length()<1.5)):
				var q=n.global_position;var l=Vector2(q.x-c.old[0],q.z-c.old[1]).length()
				if l<B_[1]:B_[1]=l;B_[0]=n)
		var best=B_[0]
		if best==null:print("NOCAR ",c.k," ",c.t);continue
		var f=Vector3(c.dir[0],0,c.dir[1]);var o=Vector3(c.new[0],0,c.new[1]);moved.append([best,best.global_position,best.global_transform])
		var fw=-best.global_transform.basis.z
		if c.y!=null:
			f=(f*2.2+Vector3(0,c.y[0]-c.y[1],0)).normalized();o.y=(c.y[0]+c.y[1])/2.
			if fw.dot(f)<0.:f=-f
			var r=f.cross(Vector3.UP).normalized();best.global_transform=Transform3D(Basis(r,r.cross(f),-f),o)
		else:
			o.y=best.global_position.y+w.height_at(o.x,o.z)-w.height_at(best.global_position.x,best.global_position.z);best.global_position=o
		print("CAR ",c.k," ",snappedf(c.t,.1)," ",best.name," fwd ",snappedf(fw.dot(f),.01))
	if wn=='z' and FileAccess.file_exists('/tmp/g/v/st5.txt'):      # PR 740 里车站门前三棵街树（圆树，0.72），只在照片里补上
		var tn=[null,1e9]
		walk(w,func(n):
			if n is Node3D and String(n.name).begins_with('tree_') and n.is_visible_in_tree():
				var d_=n.global_position.distance_to(Vector3(9265,70,7110))
				if d_<tn[1]:tn[1]=d_;tn[0]=n)
		print('TREE0 ',tn)
		if tn[0]:
			for t in [[9292.52,7103.4],[9292.8,7098.6],[9293.06,7093.8]]:
				var yy=-1e9
				for q in made.get_children():
					if q is MeshInstance3D and String(q.name).begins_with('st5_'):
						for v in q.mesh.get_faces():
							var g_=q.position+v+O
							if Vector2(g_.x-t[0],g_.z-t[1]).length()<1.1:yy=maxf(yy,g_.y)
				var k=tn[0].duplicate(0);made.add_child(k);k.global_transform=tn[0].global_transform;k.scale*=.56;k.global_position=Vector3(t[0],yy-.05,t[1]);print('TREE+ ',yy)
	# 地面跟着新的坡走；那一格地形重新载入时再做一次
	for q in g.things.ground:
		if q.size()>3:want[Vector2i(int(q[0]),int(q[1]))]=w.height_at(float(q[0])+.0001,float(q[1])+.0001)+q[3]
	C.IM={};ground_(w,C)
	print("EDITED meshes ",n_," of ",r_[1]," hidden ",hid.size()," ms ",Time.get_ticks_msec()-t0)
func ground_(w,C):
	var want=C.want;var D1=C.D0.duplicate()
	for index in w.loaded:
		if w.loaded[index]==null:continue
		if C.IM.has(index) and GM.get(index)==w.loaded[index]:continue
		var tp=w.tiles[index].position;var im:Image=w.loaded[index].duplicate();var ch=0
		for q in want:
			var px=q.x-roundi(tp.x);var py=q.y-roundi(tp.z)
			if px<0 or py<0 or px>768 or py>768:continue
			var now=w.height_at(float(q.x)+.0001,float(q.y)+.0001)
			im.set_pixel(px,py,Color(im.get_pixel(px,py).r+want[q]-now,0,0))
			if not D1.has(q):D1[q]=want[q]-now
			ch+=1
		if ch:
			if GM.get(index)!=w.loaded[index]:
				for C2 in ctx:
					if C2!=C and C2.has('IM'):C2.IM.erase(index)
			var mt=w.tiles[index].material_override;lifts.append([w,index,w.loaded[index],mt,mt.get_shader_parameter("lift")]);w.loaded[index]=im;GM[index]=im;C.IM[index]=true;mt.set_shader_parameter("lift",ImageTexture.create_from_image(im));print("GROUND ",ch," ",tp)
		else:C.IM[index]=true
	C.D0=D1
var GM={}
func pass_(w,C,starts):
	var seen=C.seen;var E=C.E;var BX=C.BX;var BXH=C.BXH;var EC=C.EC;var MC=C.MC;var MV=C.MV;var DY=C.DY;var LP=C.LP;var want=C.want;var n_=0
	var todo=[]
	var visit=func(n):
		var key=n.get_instance_id()
		if n is MeshInstance3D:key=[key,n.mesh.get_instance_id() if n.mesh else 0]
		if seen.has(key):return
		seen[key]=true
		for m_ in mades:
			if m_.is_ancestor_of(n):return
		if n is MeshInstance3D and n.mesh is ArrayMesh:
			var bx=n.global_transform*n.get_aabb()
			for e in E:
				if bx.intersects(e.box) and not under_car(n):todo.append(n);break
		if n is MultiMeshInstance3D and n.multimesh:
			var bx=n.global_transform*n.get_aabb()
			for e in E:
				if bx.intersects(e.box):
					var mm=n.multimesh
					for i in mm.instance_count:
						var o=(n.global_transform*mm.get_instance_transform(i)).origin
						var keep_=false
						for m in MV:
							if m[4]>-50. and m[2]>1.5 and Vector2(o.x-m[0],o.z-m[1]).length()<m[2]:keep_=true
						if not keep_ and e.y1>.5 and not e.has('big') and not e.has('flat2') and Geometry2D.is_point_in_polygon(Vector2(o.x,o.z),e.poly) and o.y>hgt(w,C,o.x,o.z)-.3:
							hid.append([mm,i,mm.get_instance_transform(i)]);mm.set_instance_transform(i,Transform3D(Basis().scaled(Vector3.ONE*.0001),Vector3(0,-500,0)))
			for i in mm_count(n):
				var o=(n.global_transform*n.multimesh.get_instance_transform(i)).origin
				if not BX.has_point(Vector2(o.x,o.z)):continue
				var d=Vector3.ZERO
				for m in MV:
					if Vector2(o.x-m[0],o.z-m[1]).length()<m[2]:d=Vector3(m[3],m[4],m[5])
				if d==Vector3.ZERO and DY.has(Vector2i(roundi(o.x),roundi(o.z))):d.y=DY[Vector2i(roundi(o.x),roundi(o.z))]
				if d==Vector3.ZERO and LP.size()>2 and Geometry2D.is_point_in_polygon(Vector2(o.x,o.z),LP):d.y=want.get(Vector2i(roundi(o.x),roundi(o.z)),hgt(w,C,o.x,o.z))-hgt(w,C,roundf(o.x)+.0001,roundf(o.z)+.0001)
				if d!=Vector3.ZERO:
					var t=n.multimesh.get_instance_transform(i);hid.append([n.multimesh,i,t]);pass
					t.origin+=n.global_transform.basis.inverse()*d;n.multimesh.set_instance_transform(i,t)
		if String(n.name).begins_with("tree_") and n is Node3D:
			for m in MV:
				if Vector2(n.global_position.x-m[0],n.global_position.z-m[1]).length()<minf(m[2],1.5):
					moved.append([n,n.global_position]);n.global_position+=Vector3(m[3],m[4],m[5]);print('TREE ',n.name);return
			for e in E:
				if e.y1>4. and Geometry2D.is_point_in_polygon(Vector2(n.global_position.x,n.global_position.z),e.poly):
					if e.has("to"):moved.append([n,n.global_position]);n.global_position=Vector3(e.to[0],e.to[1],e.to[2])
					else:n.visible=false;hid.append([n])
	for q in starts:
		if is_instance_valid(q) and q.is_inside_tree():walk(q,visit)
	for n in todo:
		var rr=0;var dc=0;var dm=0;var dh={}
		var pave=String(n.name).begins_with('paving') or String(n.name).begins_with('joint')
		var pth=n.get_path().get_concatenated_names();var intree='/tree_' in pth;var inshop='/shop_' in pth;var leaf='leaf' in String(n.name)
		var gt=n.global_transform;var src=n.mesh;var out=ArrayMesh.new();var ch=false
		for s in src.get_surface_count():
			var A=src.surface_get_arrays(s);var V=A[0];var I=A[Mesh.ARRAY_INDEX];var J=PackedInt32Array();var any=false
			if I==null or I.is_empty():
				I=PackedInt32Array();I.resize(V.size());for i in V.size():I[i]=i
			var hitv={}
			var BIG={} if pave or leaf or intree else bigs(V,I,gt,MV,MC,DY,w,C)
			for i in range(0,I.size(),3):
				var va=gt*V[I[i]];var cell=Vector2i(floori(va.x/4.),floori(va.z/4.))
				if not BXH.has_point(Vector2(va.x,va.z)):J.append(I[i]);J.append(I[i+1]);J.append(I[i+2]);continue
				var vb=gt*V[I[i+1]];var vc=gt*V[I[i+2]];var nn=(vb-va).cross(vc-va);var flat=absf(nn.normalized().y)>.9 and nn.length()>1e-6
				var c=gt*((V[I[i]]+V[I[i+1]]+V[I[i+2]])/3.);var kill=false;var mv=null;cell=Vector2i(floori(c.x/4.),floori(c.z/4.));var hc=hgt(w,C,c.x,c.z)
				var bi=BIG.get(i,0)
				if bi is Array and c.y<bi[6]+.125 and flat:bi=0
				if not pave and not intree and not leaf and not bi is Array:       # 候车亭里的长椅，木条一条一条的，跟着亭子走
					for m in MC.get(cell,[]):
						if m[2]>2.5 and m[2]<2.7 and Vector2(c.x-m[0],c.z-m[1]).length()<2.2 and c.y>m[6]+.28 and c.y<m[6]+1.2:bi=m;break
				if bi is Array:mv=bi
				if leaf and not intree:
					for m in MC.get(cell,[]):
						if m[2]>3. and Vector2(c.x-m[0],c.z-m[1]).length()<m[2] and c.y>m[6]+1.5:mv=m;break
				if A[3]!=null and A[3].size()>I[i]:
					var k_=A[3][I[i]]
					if absf(k_.r-.6392)+absf(k_.g-.5686)+absf(k_.b-.4745)<.01:
						if mv:kill=true;mv=null
						elif C.T.has('dbg') and Vector2(c.x-C.T.dbg[0],c.z-C.T.dbg[1]).length()<1.9:kill=true
				if mv and not C.SK.is_empty() and not leaf and not intree and nn.length()>.15 and nn.normalized().y*signf(nn.y)>.45:
					for e in EC.get(cell,[]):
						if e.y0<-4. and Geometry2D.is_point_in_polygon(Vector2(c.x,c.z),e.poly):kill=true
					if kill:ch=true;any=true;continue
				if mv and not C.SK.is_empty() and not leaf and not intree and absf(nn.normalized().y)>.45 and c.y<mv[6]+3.2 and nn.length()>.004:
					ch=true;any=true;continue
				if mv:
					for q in 3:hitv[I[i+q]]=mv
					any=true;J.append(I[i]);J.append(I[i+1]);J.append(I[i+2]);continue
				var st_='/LeafStation/' in pth;var cut_=false
				if not st_ and mv==null:
					for e in EC.get(cell,[]):
						if not e.has('st'):continue
						for zb in [7073.,7157.]:
							var si=1. if zb<7100. else -1.;var z_=[(va.z-zb)*si,(vb.z-zb)*si,(vc.z-zb)*si]
							if z_.min()<-.02 and z_.max()>.02 and Geometry2D.is_point_in_polygon(Vector2(c.x,zb+si*.3),e.poly):
								var W3=[va,vb,vc]
								for q in 3:
									if z_[q]>0.:
										var bo=-1
										for r in 3:
											if z_[r]<=0. and (bo<0 or absf(W3[r].x-W3[q].x)<absf(W3[bo].x-W3[q].x)):bo=r
										var nw=W3[bo].lerp(W3[q],(zb-W3[bo].z)/(W3[q].z-W3[bo].z));var dl=nw-W3[q];hitv[I[i+q]]=[0.,0.,0.,dl.x,dl.y,dl.z,0.]
								cut_=true
				if cut_:any=true;ch=true;J.append(I[i]);J.append(I[i+1]);J.append(I[i+2]);continue
				if mv==null and c.y>hc-(1.5 if pave else .4) and (c.y<hc+2.5 if pave else maxf(maxf(va.y,vb.y),vc.y)<hc+(.5 if flat else (.75 if minf(minf(va.y,vb.y),vc.y)<hc+.03 and absf(nn.normalized().y)<.2 and maxf((va-vb).length(),(vb-vc).length())>.6 else .3))):
					for e in EC.get(cell,[]):
						if e.y1<.5 and e.y0<0. and not (st_ and e.has('st')) and e.box.has_point(c) and Geometry2D.is_point_in_polygon(Vector2(c.x,c.z),e.poly):kill=true;break
				if not kill: for e in EC.get(cell,[]):
					if not (st_ and e.has('st')) and e.box.has_point(c) and Geometry2D.is_point_in_polygon(Vector2(c.x,c.z),e.poly):
						var y=c.y-hc
						if y>e.y0 and y<e.y1 and ((e.y1!=.45 and e.y1!=1.01 and not e.has('flat2')) or flat) and (not e.has('small') or (vb-va).cross(vc-va).length()<.9) and (not e.has('big') or e.has('van') or ((vb-va).cross(vc-va).length()>e.big and absf((vb-va).cross(vc-va).normalized().y)>.25)):kill=true;break
				if not kill and not pave and not inshop and not intree and bi is int and bi==0 and not DY.is_empty():
					var vi=Vector2i(roundi(c.x),roundi(c.z))
					if DY.has(vi):
						var y=c.y-hgt(w,C,c.x,c.z)
						if y>.13 and y<1.45 and maxf(maxf(va.y,vb.y),vc.y)-hgt(w,C,c.x,c.z)<1.7:
							for q in 3:hitv[I[i+q]]=[0.,0.,0.,0.,DY[vi],0.,0.]
							any=true
				if not kill and rr<12 and c.y<hc+1. and c.y>hc-.5 and maxf((va-c).length(),maxf((vb-c).length(),(vc-c).length()))>.7:
					for z in DB:
						if Vector2(c.x-z[0],c.z-z[1]).length()<z[2]:rr+=1;print('REST ',z[3],' ',n.get_path(),' y ',snappedf(c.y-hc,.01),' ',snapped(va-c,Vector3.ONE*.1),snapped(vb-c,Vector3.ONE*.1),snapped(vc-c,Vector3.ONE*.1),' ',flat,' ',bi if bi is int else 'mv')
				if not kill and not C.SK.is_empty() and not hitv.has(I[i]):
					var z0=C.SK.get(Vector2i(roundi(c.x),roundi(c.z)),0.)
					if z0<0. and c.y>hc-1. and c.y<hc+3.3:
						for q in 3:
							var p_=[va,vb,vc][q];var x0=floori(p_.x);var y0=floori(p_.z);var fx=p_.x-x0;var fy=p_.z-y0
							var dd=lerpf(lerpf(C.SK.get(Vector2i(x0,y0),0.),C.SK.get(Vector2i(x0+1,y0),0.),fx),lerpf(C.SK.get(Vector2i(x0,y0+1),0.),C.SK.get(Vector2i(x0+1,y0+1),0.),fx),fy)
							hitv[I[i+q]]=[0.,0.,0.,0.,dd,0.,0.]
						any=true
				if kill:any=true;ch=true
				else:J.append(I[i]);J.append(I[i+1]);J.append(I[i+2])
			if not hitv.is_empty():
				var iv=gt.basis.inverse()
				for q in hitv:var m=hitv[q];V[q]+=iv*Vector3(m[3],m[4],m[5])
				A[0]=V
			if J.is_empty():ch=true;continue
			A[Mesh.ARRAY_INDEX]=J;out.add_surface_from_arrays(src.surface_get_primitive_type(s),A,[],{},src.surface_get_format(s)&~(Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES)&(0xffffff<<13));out.surface_set_material(out.get_surface_count()-1,src.surface_get_material(s));ch=ch or any
		if ch:old.append([n,src]);n.mesh=out;n_+=1;seen[[n.get_instance_id(),out.get_instance_id()]]=true
	return [n_,todo.size()]
func hgt(w,C,x,z):return w.height_at(x,z)-C.D0.get(Vector2i(roundi(x),roundi(z)),0.)
var ctx=[]
var tree_
var W_
var fr=0
func tick():
	fr+=1
	if fr%9:return
	var t=Time.get_ticks_msec();var a=0
	for C in ctx:
		if C.has('IM'):ground_(W_,C)
		a+=pass_(W_,C,[W_])[0]
	if a:print("LATE ",a," ms ",Time.get_ticks_msec()-t)
func undo():
	if tree_:tree_.process_frame.disconnect(tick)
	for l in moved:
		if is_instance_valid(l[0]):
			if l.size()>2:l[0].global_transform=l[2]
			else:l[0].global_position=l[1]
	old.reverse();lifts.reverse();moved.reverse()
	for l in lifts:
		if l[0].loaded.has(l[1]) and l[0].tiles[l[1]].material_override==l[3]:l[0].loaded[l[1]]=l[2];l[3].set_shader_parameter("lift",l[4])
	for o in old:
		if is_instance_valid(o[0]):o[0].mesh=o[1]
	for h in hid:
		if h.size()==1:
			if is_instance_valid(h[0]):h[0].visible=true
		else:h[0].set_instance_transform(h[1],h[2])
	for m_ in mades:m_.get_parent().remove_child(m_);m_.queue_free()

func save_piece(wn):
	var D='res://leaf_street/';DirAccess.make_dir_recursive_absolute(D+'mesh');DirAccess.make_dir_recursive_absolute(D+'mat')
	var R=Node3D.new();R.name='Street_'+wn;var faces=PackedVector3Array();var tot=0
	if not ResourceLoader.exists(D+'street.gdshader'):
		var f=FileAccess.open(D+'street.gdshader',FileAccess.WRITE);f.store_string(SH);f.close()
	for q in made.get_children():
		if q is MeshInstance3D:
			var nm=String(q.name).trim_prefix('d_');var m=q.mesh
			var st=SurfaceTool.new();st.create_from(m,0);st.index();m=st.commit();tot+=m.surface_get_array_index_len(0)/3
			if nm.begins_with('over'):nm='over_'+str(q.get_index())
			var mt=q.material_override;var c=mt.get_shader_parameter('col');var kd=mt.get_shader_parameter('kind');if kd==null:kd=0
			var mp=D+'mat/c%s_k%d.tres'%[Color(c.x,c.y,c.z).to_html(false),kd]
			if not ResourceLoader.exists(mp):
				var t=ShaderMaterial.new();t.shader=load(D+'street.gdshader');t.set_shader_parameter('col',c);t.set_shader_parameter('kind',kd);ResourceSaver.save(t,mp)
			m.surface_set_material(0,load(mp));var p=D+'mesh/%s_%s.res'%[wn,nm];ResourceSaver.save(m,p,ResourceSaver.FLAG_COMPRESS)
			var o=MeshInstance3D.new();o.name=nm;o.mesh=load(p);R.add_child(o);o.owner=R
			if nm=='plaza':o.visible=false
			o.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON if nm.begins_with('sg_') or nm.begins_with('post') or nm.begins_with('rail') or nm.begins_with('newhedge') else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			for k in ['road','lane','pave','kerb','refuge','isl','med','newhedge','sg_post','post','wcap','wside','step','riser','rail','edge','sq','bedside','bedkerb','rim','soil']:
				if nm.begins_with(k):faces.append_array(m.get_faces());break
		elif q is MultiMeshInstance3D:
			var o=MultiMeshInstance3D.new();o.name='green';var ms=D+'mesh/hedge_leaf.res'
			if not ResourceLoader.exists(ms):ResourceSaver.save(q.multimesh.mesh,ms,ResourceSaver.FLAG_COMPRESS);ResourceSaver.save(q.material_override,D+'mat/hedge_leaf.tres')
			var mm=q.multimesh.duplicate();mm.mesh=load(ms);ResourceSaver.save(mm,D+'mesh/%s_green.res'%wn,ResourceSaver.FLAG_COMPRESS);o.multimesh=load(D+'mesh/%s_green.res'%wn);o.material_override=load(D+'mat/hedge_leaf.tres');R.add_child(o);o.owner=R
	var b=StaticBody3D.new();b.name='Body';R.add_child(b);b.owner=R;var cs=CollisionShape3D.new();cs.name='Shape';var sh=ConcavePolygonShape3D.new();sh.backface_collision=true;sh.set_faces(faces);var sp=D+'mesh/%s_body.res'%wn;ResourceSaver.save(sh,sp,ResourceSaver.FLAG_COMPRESS);cs.shape=load(sp);b.add_child(cs);cs.owner=R
	var ps=PackedScene.new();ps.pack(R);print('PACKED ',wn,' ',ResourceSaver.save(ps,D+'part_%s.tscn'%wn),' tris ',tot);R.free()
