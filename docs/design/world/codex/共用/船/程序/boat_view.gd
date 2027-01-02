extends "res://look/review.gd"
# 船放在 $BOAT（文件,x,y,z,转角）的水面上，其余都是游戏自己的。MIRROR=1 打开海面倒影
const KIND={"paint":0,"wood":1,"cloth":2,"metal":3,"rubber":4,"glass":5,"light":6}
var eye2:Camera3D
var _s:Shader
func photos():
	_s=Shader.new();_s.code=FileAccess.get_file_as_string("/home/user/gd/b/boat.gdshader")
	for s in JSON.parse_string(OS.get_environment("BOAT")):
		var d=GLTFDocument.new();var st=GLTFState.new()
		assert(d.append_from_file(s[0],st)==OK)
		var hull=d.generate_scene(st);add_child(hull);hull.global_position=vec([s[1],s[2],s[3]]);hull.rotation.y=s[4]
		for far in ["中","远"]:
			var x=hull.find_child(far,true,false);if x and s.size()<6:x.visible=false
		if s.size()>5:for q in ["近","中","远"]:hull.find_child(q,true,false).visible=q==s[5]
		for m in hull.find_children("*","MeshInstance3D",true,false):
			for i in m.mesh.get_surface_count():
				var old=m.mesh.surface_get_material(i) as BaseMaterial3D
				var k=KIND.get(str(old.resource_name),0)
				if k==5:old.vertex_color_use_as_albedo=true;old.roughness=.1;continue
				var q=ShaderMaterial.new();q.shader=_s;q.set_shader_parameter("kind",k);q.set_shader_parameter("glow",.8 if k==6 else 0.)
				if old.albedo_texture:
					var im=old.albedo_texture.get_image();im.generate_mipmaps();q.set_shader_parameter("skin",ImageTexture.create_from_image(im))
				m.set_surface_override_material(i,q)
	if OS.get_environment("MIRROR")=="1":mirror()
	super.photos()
func mirror():
	var skip=["tide","water"]
	var n=0
	for m in find_children("*","GeometryInstance3D",true,false):
		if not(m is MeshInstance3D or m is MultiMeshInstance3D):continue
		var mat=m.material_override
		if not mat and m is MeshInstance3D and m.mesh and m.mesh.get_surface_count():mat=m.get_active_material(0)
		var p="" if not(mat is ShaderMaterial) else mat.shader.resource_path.get_file().get_basename()
		if p in skip:continue
		m.layers=m.layers|16384;n+=1
	print("MIRROR parts ",n)
	var vp=SubViewport.new();vp.world_3d=get_viewport().world_3d;vp.transparent_bg=true;vp.positional_shadow_atlas_size=0;vp.size=Vector2i(750,500)
	add_child(vp);eye2=Camera3D.new();eye2.cull_mask=16384;eye2.far=600.;vp.add_child(eye2);eye2.current=true;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	var e=Environment.new();e.background_mode=Environment.BG_CLEAR_COLOR;e.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR;eye2.environment=e
	for k in ["Tide","Water"]:
		if mats.has(k):mats[k].set_shader_parameter("mirror",vp.get_texture());mats[k].set_shader_parameter("mirror_on",1.)
func _process(dt):
	super._process(dt)
	if not eye2:return
	var flip=Vector3(1,-1,1)
	eye2.fov=cam.fov;eye2.global_position=cam.global_position*flip
	eye2.global_basis=Basis(cam.global_basis.x*flip,-cam.global_basis.y*flip,cam.global_basis.z*flip)
	eye2.environment.ambient_light_color=cam.environment.ambient_light_color;eye2.environment.ambient_light_energy=cam.environment.ambient_light_energy
	eye2.environment.tonemap_mode=Environment.TONE_MAPPER_LINEAR
