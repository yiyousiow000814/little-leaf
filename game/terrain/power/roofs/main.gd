extends Node3D
## Keep the existing house batches and their LODs. Only the stand and PV skin
## are streamed separately so they can share materials with the solar farms.
const DIR:="res://terrain/power/roofs/"
var host
var sites:Array
var open:={}
var cell:=ShaderMaterial.new()
var frame:=ShaderMaterial.new()
var last_eye:=Vector3.INF
var last_reach:=-1.
var last_fill:=-1.

func setup(world):
	host=world
	sites=JSON.parse_string(FileAccess.get_file_as_string(DIR+"sites.json"))
	cell.shader=preload("res://terrain/power/solar/panel.gdshader")
	frame.shader=preload("res://terrain/power/dam/material/metal.gdshader")
	frame.set_shader_parameter("paint",Color("b9c2cb"))
	frame.set_shader_parameter("paint2",Color("c9d0d6"))
	frame.set_shader_parameter("shine",.5)

func _load_site(i:int,p:Vector3):
	var fp:=FileAccess.open(DIR+"modules.bin",FileAccess.READ)
	fp.seek(int(sites[i][3]))
	var mesh:=ArrayMesh.new()
	for material in [cell,frame]:
		var n:=fp.get_32()
		var arrays:=[]
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX]=fp.get_buffer(n*12).to_vector3_array()
		arrays[Mesh.ARRAY_NORMAL]=fp.get_buffer(n*12).to_vector3_array()
		arrays[Mesh.ARRAY_TEX_UV]=fp.get_buffer(n*8).to_vector2_array()
		arrays[Mesh.ARRAY_COLOR]=fp.get_buffer(n*16).to_color_array()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		mesh.surface_set_material(mesh.get_surface_count()-1,material)
	var node:=MeshInstance3D.new()
	node.mesh=mesh
	node.position=p
	node.name="Roof%d"%i
	node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	add_child(node)
	open[i]=node

func tick(eye:Vector3,_t:float):
	var reach:float=host.horizon_scale
	if last_eye.distance_squared_to(eye)>256. or reach!=last_reach:
		last_eye=eye
		last_reach=reach
		for i in sites.size():
			var data:Array=sites[i]
			var p:=Vector3(data[0],data[1],data[2])
			var gap:=p.distance_to(eye)
			if open.has(i):
				if gap>reach*965.:
					open[i].queue_free()
					open.erase(i)
			elif gap<reach*840.:_load_site(i,p)
	if open.is_empty():return
	var dark:=clampf(1.-host.sky.day+.16*host.sky.rain,0.,1.) if host.sky else 0.
	if absf(dark-last_fill)>.001:
		last_fill=dark
		for m in [cell,frame]:
			m.set_shader_parameter("fill",lerpf(.76,.11,dark))
			m.set_shader_parameter("sky_c",Vector3(.6,.66,.86).lerp(Vector3(.18,.27,.49),dark))
			m.set_shader_parameter("ground_c",Vector3(.72,.64,.59).lerp(Vector3(.19,.22,.29),dark))
