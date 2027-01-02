extends RefCounted
## The horizon pair is always ready before the first paint. The far pages
## provide one stable shadow caster each and stay resident under detail.
const ROOT := "res://terrain/elder/"
const KEYS := ["trunk","crown"]
const ONLY := GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
const OFF := GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
const ON := GeometryInstance3D.SHADOW_CASTING_SETTING_ON
var pages := []
var stream:FileAccess
var bark:FileAccess
var bark_cut := preload("res://terrain/elder/bough_cut.gd").new("bark")
var trunk_bounds:AABB
var horizon_triangles:=0
var tier := -1
var eye := Vector3.INF
var pending := []
var fallback := []
var ready_count := 0
var canopy_ready := true
var foliage := preload("res://terrain/elder/crown_cards.gd").new()
var roots := {}
var visible_triangles := 0

class Page:
	var kind:int
	var bounds:AABB
	var blocks := []
	var far_mesh:MeshInstance3D
	var detail:MeshInstance3D
	var target := 2
	var active := 2
	var range_sq := 0.

func open(host:Node3D, models:Dictionary, materials:Array):
	roots=models
	foliage.open(host.boughs)
	for i in KEYS.size():
		var parent := Node3D.new()
		parent.name=KEYS[i]
		host.add_child(parent)
		roots[KEYS[i]]=parent
	stream=FileAccess.open(ROOT+"lod.bin",FileAccess.READ)
	var count:=stream.get_32()
	var base:=4+76*count
	for i in count:
		var page:=Page.new()
		page.kind=stream.get_32()
		var lo:=Vector3(stream.get_float(),stream.get_float(),stream.get_float())
		var hi:=Vector3(stream.get_float(),stream.get_float(),stream.get_float())
		page.bounds=AABB(lo,hi-lo)
		for j in 3:
			var block:=Vector4i(base+stream.get_32(),stream.get_32(),stream.get_32(),stream.get_32())
			if page.kind==1 and block.y>0:block.w=foliage.triangles(block)
			if bark_cut.pages.has(block.x):block.w=int(bark_cut.pages[block.x].y/12)
			page.blocks.append(block)
		pages.append(page)
	for page in pages.slice(-2):
		var node:=MeshInstance3D.new()
		node.cast_shadow=OFF
		if page.kind==0:node.material_override=materials[page.kind]
		node.mesh=read(page.blocks[0])
		roots[KEYS[page.kind]].add_child(node)
		fallback.append(node)
		if page.kind==0:trunk_bounds=page.bounds
		horizon_triangles+=page.blocks[0].w
	visible_triangles=horizon_triangles
	pages.resize(count-2)

func read(block:Vector4i) -> ArrayMesh:
	stream.seek(block.x)
	var buf:=stream.get_buffer(block.y).decompress(block.z,FileAccess.COMPRESSION_ZSTD)
	var arrays:=[]
	arrays.resize(Mesh.ARRAY_MAX)
	var offset:=0
	for attr in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_COLOR,Mesh.ARRAY_INDEX]:
		var size:=buf.decode_u32(offset)
		offset+=4
		var raw:=buf.slice(offset,offset+size)
		match attr:
			Mesh.ARRAY_COLOR: arrays[attr]=raw.to_color_array()
			Mesh.ARRAY_INDEX: arrays[attr]=bark_cut.clipped(block.x, raw.to_int32_array())
			_: arrays[attr]=raw.to_vector3_array()
		offset+=size
	if foliage.blocks.has(block.x):return foliage.decorate(arrays,block.x)
	var mesh:=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	return mesh

# Exact point-to-triangle test, including portal cavities. A point projects
# inside a triangle iff all three edge tests have the same sign.
static func touches(p:Vector3,a:Vector3,b:Vector3,c:Vector3,r2:float) -> bool:
	var n:=(b-a).cross(c-a)
	var h:=n.dot(p-a)
	if h*h>r2*n.length_squared():return false
	if n.length_squared()>0. and n.dot((b-a).cross(p-a))>=0. and n.dot((c-b).cross(p-b))>=0. and n.dot((a-c).cross(p-c))>=0.:
		return true
	return Geometry3D.get_closest_point_to_segment(p,a,b).distance_squared_to(p)<=r2 or \
		Geometry3D.get_closest_point_to_segment(p,b,c).distance_squared_to(p)<=r2 or \
		Geometry3D.get_closest_point_to_segment(p,c,a).distance_squared_to(p)<=r2

# All full-resolution bark triangles already exist in disjoint 64 m cells.
# Reject by conservative AABB, accept by a real vertex, test only uncertain cells.
func bark_tier(point:Vector3,sections:Dictionary,ranges:Array) -> int:
	if point.distance_squared_to(point.clamp(trunk_bounds.position,trunk_bounds.end))>ranges[2]:
		return 3
	if not bark:
		bark=FileAccess.open(ROOT+"near.bin",FileAccess.READ)
	var bound:=3
	var candidates:=[]
	for offset in sections:
		var row=sections[offset]
		var d2:=point.distance_squared_to(point.clamp(row[0].position,row[0].end))
		if d2>ranges[bound-1]:continue
		var v2:=point.distance_squared_to(row[2])
		while bound>0 and v2<=ranges[bound-1]:bound-=1
		if bound==0:return 0
		if d2<=ranges[bound-1]:candidates.append([d2,offset,row[1]])
	candidates.sort_custom(func(a,b):return a[0]<b[0])
	for item in candidates:
		if item[0]>ranges[bound-1]:break
		bark.seek(item[1])
		var tri:=bark.get_buffer(item[2]).to_vector3_array()
		for i in range(0,tri.size(),3):
			while touches(point,tri[i],tri[i+1],tri[i+2],ranges[bound-1]):
				bound-=1
				if bound==0:return 0
			if item[0]>ranges[bound-1]:break
	return bound

func select_pages(point:Vector3,sections:Dictionary,scenery:float,horizon:float):
	eye=point
	var limits:=[pow(120.*scenery,2),pow(400.*scenery,2),pow(1500.*horizon,2)]
	tier=bark_tier(point,sections,limits)
	pending.clear()
	if tier==3:
		visible_triangles=horizon_triangles
		if ready_count==0:return
		if not fallback[0].visible:
			for node in fallback:node.visible=true
		for page in pages:
			if page.detail:page.detail.queue_free()
			if page.far_mesh:page.far_mesh.queue_free()
			page.detail=null
			page.far_mesh=null
			page.active=2
		ready_count=0
		return
	for page in pages:
		var bounds:AABB=page.bounds
		page.range_sq=point.distance_squared_to(point.clamp(bounds.position,bounds.end))
		page.target=2
		while page.target>tier and page.range_sq<=limits[page.target-1]:
			page.target-=1
		# Queue close pages last, so pop_back services them first.
		if not page.far_mesh or page.active!=page.target:pending.append(page)
	pending.sort_custom(func(a,b):return a.range_sq>b.range_sq)

func pump():
	if pending.is_empty() and not (canopy_ready and ready_count==pages.size() and fallback[0].visible):return
	var start:=Time.get_ticks_usec()
	while not pending.is_empty():
		var page:Page=pending.pop_back()
		var parent:Node3D=roots[KEYS[page.kind]]
		if not page.far_mesh:
			page.far_mesh=MeshInstance3D.new()
			page.far_mesh.mesh=read(page.blocks[2])
			page.far_mesh.material_override=fallback[page.kind].material_override
			page.far_mesh.visible=false
			parent.add_child(page.far_mesh)
			ready_count+=1
		if page.target!=page.active:
			if page.target<2:
				if not page.detail:
					page.detail=MeshInstance3D.new()
					page.detail.material_override=page.far_mesh.material_override
					page.detail.cast_shadow=OFF
					page.detail.visible=not fallback[0].visible
					parent.add_child(page.detail)
				page.detail.mesh=read(page.blocks[page.target])
				page.far_mesh.cast_shadow=ONLY
			else:
				page.detail.queue_free()
				page.detail=null
				page.far_mesh.cast_shadow=ON
			page.active=page.target
		if Time.get_ticks_usec()-start>=1600:break
	if canopy_ready and ready_count==pages.size() and fallback[0].visible:
		for page in pages:
			page.far_mesh.visible=true
			if page.detail:page.detail.visible=true
		for node in fallback:node.visible=false
	if not fallback[0].visible:
		visible_triangles=0
		for page in pages:visible_triangles+=page.blocks[page.active].w
