extends Node3D
## Hospital 2350. The wall bank keeps its original physics. Render only the
## exposed skin of those polygons, with the supplied two-tone wall colours.
## Use the house's local frame so the entire assembly follows its parent.
const WOOD := 0
const LIFT := 1
const LANDING := 3
const PIN := .042
var levels := []
var last := Vector3.INF
var rest := true
var moving_floors := {}
var openings := []
var cube := BoxMesh.new()
var panels := StandardMaterial3D.new()
var frame := StandardMaterial3D.new()
var sill := StandardMaterial3D.new()
var steel := StandardMaterial3D.new()

class Door:
	var center:Transform3D
	var width:float
	var height:float
	var hinge:int
	var side:int
	var swing:=0.
	var box:CollisionShape3D
	var planks:MultiMesh
	var knobs:MultiMesh
	var slot:int

func mount(parent:Node3D, paint:Material, brass:Material):
	name="Hospital"
	parent.add_child(self)
	parent.child_entered_tree.connect(fit_shelf)
	panels.albedo_color=Color("e3d2b0")
	frame.albedo_color=Color("d1bd9a")
	sill.albedo_color=Color("d5cdc0")
	steel.albedo_color=Color("a6b4bb")
	steel.metallic=.28
	steel.roughness=.5
	var stream:=FileAccess.open("res://terrain/rooms/hospital.bin",FileAccess.READ)
	var survey=JSON.parse_string(stream.get_buffer(stream.get_32()).get_string_from_utf8())
	for i in survey.size():
		walls(stream,paint)
		equip(survey[i],brass,i==survey.size()-1)

# Temporary until the source pharmacy rack fits below the ceiling at
# 3.08 m. Check the local centre and the exact mesh so a replacement
# model will not be scaled. Footpath takes the same transform as the mesh.
func fit_shelf(piece:Node):
	if not piece is MeshInstance3D:return
	if piece.position.distance_to(Vector3(5.4,0,-19.97))>.001:return
	if not piece.get_aabb().size.is_equal_approx(Vector3(4.4,3.6,1.04)):return
	if not is_equal_approx(piece.scale.y,1.):return
	piece.scale.y=3.02/3.6

func walls(stream:FileAccess,paint:Material):
	var size:=stream.get_32()
	var blob:=stream.get_buffer(stream.get_32()).decompress(size,FileAccess.COMPRESSION_DEFLATE)
	var cut:=int(size*.3)
	var array:=[]
	array.resize(Mesh.ARRAY_MAX)
	array[Mesh.ARRAY_VERTEX]=blob.slice(0,cut).to_vector3_array()
	array[Mesh.ARRAY_NORMAL]=blob.slice(cut,2*cut).to_vector3_array()
	array[Mesh.ARRAY_COLOR]=blob.slice(2*cut).to_color_array()
	var mesh:=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,array)
	var skin:=MeshInstance3D.new()
	skin.mesh=mesh
	skin.material_override=paint
	add_child(skin)

func group(count:int,finish:Material) -> MultiMesh:
	var mesh:=MultiMesh.new()
	mesh.transform_format=MultiMesh.TRANSFORM_3D
	mesh.mesh=cube
	mesh.instance_count=count
	var node:=MultiMeshInstance3D.new()
	node.multimesh=mesh
	node.material_override=finish
	add_child(node)
	return mesh

func collider(body:StaticBody3D,pose:Transform3D,size:Vector3) -> CollisionShape3D:
	var shape:=CollisionShape3D.new()
	var volume:=BoxShape3D.new()
	volume.size=size
	shape.shape=volume
	shape.transform=pose
	body.add_child(shape)
	return shape

func equip(rows:Array,brass:Material,top:bool):
	var wood:=rows.filter(func(q):return int(q[6])==WOOD).size()
	var lifts:=rows.filter(func(q):return int(q[6])==LIFT).size()
	var planks:=group(wood,panels)
	var knobs:=group(wood*3,brass)
	var stops:=group(wood*3,frame)
	var thresholds:=group(rows.size(),sill)
	var cabin:=group(lifts*2,steel)
	var body:=StaticBody3D.new()
	body.collision_mask=0
	add_child(body)
	var doors:=[]
	var joins:=group(2,sill) if rows[0][1]>0. else null
	var joined:=0
	var lift_index:=0
	var splits:=0
	for row in rows:
		var p:=Transform3D(Basis(Vector3.UP,row[3]*PI*.5),Vector3(row[0],row[1],row[2]))
		var w:float=row[4]
		var h:float=row[5]
		var kind:=int(row[6])
		openings.append([p,w,kind])
		# Room flooring ends at each side of the cut. Bridge only the
		# threshold. Finish slightly above the floor to avoid coplanar edges.
		var slab:=Vector3(w-.012,.064,row[9]+.028)
		var span:=p.translated_local(Vector3(0,-.029,0))
		thresholds.set_instance_transform(splits,span.scaled_local(slab))
		collider(body,span,slab)
		splits+=1
		if kind==LANDING and joins:
			# Two adjacent 1.25 m flights in a 2.60 m well. Connect the
			# landing across the 10 cm gap up to the first riser. The last
			# storey has no upward flight and lacks its entire half landing.
			var direction:=-signf(p.origin.x)
			var patch:=Vector3(1.352 if top else .104,.14,.969)
			var bridge:=p.translated_local(Vector3(.625*direction if top else 0.,-.076,.559*direction))
			joins.set_instance_transform(joined,bridge.scaled_local(patch))
			collider(body,bridge,patch)
			joined+=1
		elif kind==LIFT:
			# Same parked two-panel landing doors as the city's other lifts.
			for sign_value in [-1.,1.]:
				var stop:=p.translated_local(Vector3(w*.25*sign_value,h*.5,0))
				var panel:=Vector3(w*.5-.012,h-.016,.048)
				cabin.set_instance_transform(lift_index,stop.scaled_local(panel))
				collider(body,stop,panel)
				lift_index+=1
		elif kind==WOOD:
			var d:=Door.new()
			d.center=p
			d.width=w
			d.height=h
			d.hinge=int(row[7])
			d.side=int(row[8])
			d.slot=doors.size()
			d.planks=planks
			d.knobs=knobs
			d.box=collider(body,p,Vector3(w-.032,h-.024,.04))
			for i in 2:
				var jamb:=p.translated_local(Vector3((i*2-1)*(w*.5+.035),h*.5,0))
				stops.set_instance_transform(d.slot*3+i,jamb.scaled_local(Vector3(.086,h,row[9]+.04)))
			var head:=p.translated_local(Vector3(0,h+.042,0))
			stops.set_instance_transform(d.slot*3+2,head.scaled_local(Vector3(w+.16,.084,row[9]+.04)))
			swing(d)
			doors.append(d)
	levels.append([rows[0][1],doors])

func swing(d:Door):
	var pin:=d.center.translated_local(Vector3(-(d.width*.5-PIN)*d.hinge,d.height*.5,0))
	var angle:=smoothstep(0.,1.,d.swing)*PI*.5*d.hinge*d.side
	var pose:=pin.rotated_local(Vector3.UP,angle).translated_local(Vector3((d.width*.5-PIN)*d.hinge,0,0))
	d.box.transform=pose
	d.planks.set_instance_transform(d.slot,pose.scaled_local(d.box.shape.size))
	var x:float=(d.width*.5-.123)*d.hinge
	var grip:=pose.translated_local(Vector3(x,1.-d.height*.5,0))
	d.knobs.set_instance_transform(d.slot*3,grip.scaled_local(Vector3(.044,.05,.132)))
	for i in 2:
		var lever:=grip.translated_local(Vector3(-.044*d.hinge,0,(i*2-1)*.064))
		d.knobs.set_instance_transform(d.slot*3+1+i,lever.scaled_local(Vector3(.124,.031,.031)))

func tick(point:Vector3,dt:float):
	if rest and point.distance_squared_to(last)<.000025:return
	var approach:=last.is_finite() and point.distance_squared_to(last)<.64
	rest=true
	for floor_data in levels:
		var same_floor:bool=point.y>floor_data[0] and point.y<floor_data[0]+2.45
		if not same_floor and not moving_floors.has(floor_data[0]):continue
		moving_floors.erase(floor_data[0])
		for d:Door in floor_data[1]:
			var probe:Vector3=point-d.center.origin
			var depth:=absf(probe.dot(d.center.basis.z))
			var side:=absf(probe.dot(d.center.basis.x))
			var toward:=approach and absf((last-d.center.origin).dot(d.center.basis.z))>depth+.0003
			var active:=same_floor and side<d.width*.5+.12 and (depth<.86 or (toward and depth<2.15))
			if d.swing>0. and same_floor and depth<d.width+.63 and side<d.width*.5+.27:active=true
			var value:=move_toward(d.swing,1. if active else 0.,dt*(2.9 if active else 1.85))
			if value>0.:moving_floors[floor_data[0]]=true
			if value==d.swing:continue
			rest=false
			d.swing=value
			swing(d)
	last=point

func _process(dt):
	var camera:=get_viewport().get_camera_3d()
	if camera:tick(to_local(camera.global_position),dt)
