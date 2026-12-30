extends RefCounted
## The original GLB pivots are in metres. Keep reflection and physics attached
## to the same hinges, with shapes only on the primary hull.
const RANGE := 15.
const BUS := 5
const SMALL := 16
const FERRY := 20
const ROOM := {BUS:"m05_room.scn", SMALL:"cabin.scn", FERRY:"m20_room.scn"}
const TOE_HEIGHT := 2.835
var root:Node3D
var shell:Node3D
var cabin:Node3D
var proxy:Node3D
var doors:Array=[]
var cloth:Dictionary
var fabrics:Array=[]
var model:int
var table:MeshInstance3D
var spin:=0.
var goal:=0.

# The upper face of the authored plate has a 2 degree rake. Aim its lip,
# not the pivot centreline, at the 2.8 m quay with 0.5 m of overlap.
static func _angle(hull:Node3D)->float:
	var frame:=hull.global_transform
	var hinge:=frame*Vector3(-16.74,2.59,0.)
	var height:=TOE_HEIGHT-hinge.y
	var pitch:=atan2(frame.basis.x.y,frame.basis.y.y)
	return acos(clampf(height/3.381,-1.,1.))-atan2(.068,3.38)-pitch

static func moor(parent:Node3D):
	for panel in parent.find_children("门_跳板*","MeshInstance3D",true,false):
		panel.rotation.z=_angle(parent)

func fit(parent:Node3D,mats:Dictionary,kind:int=SMALL):
	root=parent
	shell=root.get_child(0)
	cloth=mats
	model=kind
	proxy=shell.get_node("里面_简")
	match kind:
		SMALL:
			for key in ["门_左","门_右"]:_door(key,Vector3.RIGHT*1.07)
			for key in ["门_后","门_驾驶室"]:_door(key,Vector3.ZERO,-77.5)
		BUS:
			for side in ["左","右"]:
				_door("门_"+side+"后",Vector3.LEFT*.62,0.,side)
				_door("门_"+side+"前",Vector3.RIGHT*.62,0.,side)
			_door("门_船尾左",Vector3.FORWARD*.5,0.,"尾")
			_door("门_船尾右",Vector3.BACK*.5,0.,"尾")
		FERRY:
			_door("门_左",Vector3.ZERO,90.)
			_door("门_右",Vector3.ZERO,-90.)
			_door("门_跳板",Vector3.ZERO)
			moor(root)

func _body(panel:Node3D)->AnimatableBody3D:
	var body:=AnimatableBody3D.new()
	body.collision_layer=8
	body.collision_mask=0
	body.sync_to_physics=false
	panel.add_child(body)
	return body

func _box(body:AnimatableBody3D,centre:Vector3,size:Vector3,angle:=0.):
	var hit:=CollisionShape3D.new()
	var shape:=BoxShape3D.new()
	shape.size=size.max(Vector3.ONE*.002)
	hit.position=centre
	hit.rotation.z=angle
	hit.shape=shape
	body.add_child(hit)

func _door(key:String,travel:Vector3,angle:=0.,pair:=""):
	var panel:MeshInstance3D=shell.get_node(key)
	var body:=_body(panel)
	var ramp:=key=="门_跳板"
	if ramp:
		# A single tread plane over the anti-slip ribs, not a vertical box
		# inflated to the full extent of the stiffeners underneath.
		_box(body,Vector3(-.059,1.696,0.),Vector3(.10,3.396,5.49),deg_to_rad(2.))
	elif model==BUS and pair!="尾":
		# The glazing leans inwards by 40 cm at head height.
		var hit:=CollisionShape3D.new()
		hit.shape=panel.mesh.create_convex_shape()
		body.add_child(hit)
	else:
		# Keep the handle outside the leaf's main bounds.
		for surface in panel.mesh.get_surface_count():
			var points:PackedVector3Array=panel.mesh.surface_get_arrays(surface)[Mesh.ARRAY_VERTEX]
			var bounds:=AABB(points[0],Vector3.ZERO)
			for point in points:bounds=bounds.expand(point)
			_box(body,bounds.get_center(),bounds.size)
	var copies:=root.find_children(key+"*","MeshInstance3D",true,false)
	doors.append({"panels":copies,"origin":panel.position,"centre":panel.position+panel.get_aabb().get_center(),
		"travel":travel,"angle":deg_to_rad(angle),"group":pair if pair else key,
		"ramp":ramp,"phase":1. if ramp else 0.,"open":ramp})

func approach(eye:Vector3):
	var dist:=eye.distance_to(root.global_position)
	if model==FERRY:
		# Stream the large room at boarding, not for passers-by on the quay.
		var p:=root.to_local(eye)
		dist=RANGE-1.+maxf(maxf(-16.74-p.x,p.x-9.),maxf(absf(p.z)-4.45,absf(p.y-5.)-4.))
	if cabin:
		if dist<RANGE+2.:return
		for mat in fabrics:cloth.erase(mat)
		fabrics.clear()
		table=null
		cabin.queue_free()
		cabin=null
		proxy.show()
	elif dist<=RANGE:
		cabin=load("res://terrain/boats/"+ROOM[model]).instantiate()
		root.add_child(cabin)
		proxy.hide()
		if model==FERRY:
			table=cabin.get_node("动_转盘")
			table.rotation.y=_turn_angle()
			var disk:=CylinderShape3D.new()
			disk.height=.02
			disk.radius=2.58
			var hit:=CollisionShape3D.new()
			hit.shape=disk
			hit.position.y=.01
			_body(table).add_child(hit)
		for m in cabin.find_children("*","MeshInstance3D",true,false):
			for i in m.mesh.get_surface_count():
				var mat=m.mesh.surface_get_material(i)
				if mat.resource_name=="cloth":
					cloth[mat]=true
					fabrics.append(mat)

func _blocked(d:Dictionary,at:Vector3)->bool:
	var gap:Vector3=at-d.centre
	if d.ramp:
		return at.x< -16.4 and at.x> -20.48 and absf(at.z)<3.05 and at.y>2.4 and at.y<7.8
	if absf(gap.y)>=1.4:return false
	if model==BUS:
		if d.group=="尾":return absf(gap.x)<.39 and absf(at.z)<.94
		return absf(gap.z)<.56 and absf(at.x+5.33)<1.
	if model==FERRY:
		return gap.x>-.72 and gap.x<.72 and gap.z*signf(d.centre.z)>-.33 and gap.z*signf(d.centre.z)<1.1
	if d.travel.x!=0.:return absf(gap.z)<.43 and absf(gap.x)<.86
	return gap.x> -1.24 and gap.x<.34 and absf(gap.z)<.8

func _turn_angle()->float:
	return goal-PI+smoothstep(0.,PI,spin-goal+PI)*PI

# Upper-deck leaves swing into a narrow outside walkway. Pause before
# touching the player, then resume once the swept sector is clear.
func _in_swing(d:Dictionary,at:Vector3)->bool:
	var gap:Vector3=at-d.origin
	var outwards:=gap.z*signf(d.origin.z)
	var offset:=Vector2(gap.x,outwards)
	var closest:=Vector2(maxf(0.,gap.x),maxf(0.,outwards)).limit_length(.78)
	return offset.distance_to(closest)<.26

func _set_group(group:String,value:bool):
	for d in doors:
		if d.group==group:d.open=value

func toggle(eye:Vector3,direction:Vector3)->bool:
	var at:=root.to_local(eye)
	var best:=2.45
	var chosen:Dictionary={}
	for d in doors:
		if not cabin and not d.ramp:continue
		var aim:Vector3=d.centre
		if d.ramp:
			# Operate from either side of the sweep, even with the ramp up.
			if _blocked(d,at):continue
			aim=Vector3(clampf(at.x,-20.12,-16.74),3.25 if d.open else 4.,clampf(at.z,-2.74,2.74))
		var delta:Vector3=root.global_basis*(aim-at)
		var dist:=delta.length()
		var facing:=direction.dot(delta.normalized())
		if facing<.32 or dist>2.:continue
		var score:=dist+.65*(1.-facing)
		if score<best:
			chosen=d
			best=score
	if not chosen.is_empty():
		_set_group(chosen.group,not chosen.open)
		return true
	if table and at.y>2.62 and at.y<5. and at.distance_to(table.position)<3.95:
		var ray:=root.global_basis.inverse()*direction
		if ray.y<-.1 and (at+ray*((2.64-at.y)/ray.y)).distance_to(table.position)<=2.58:
			if spin==goal:goal+=PI
			return true
	return false

func step(dt:float,eye:Vector3):
	var local:=root.to_local(eye)
	for d in doors:
		var target:=1. if d.open else 0.
		if d.phase==target and not d.ramp:continue
		if d.phase!=target and _blocked(d,local):
			if not d.open:
				_set_group(d.group,true)
				continue
			if d.ramp or (model==FERRY and _in_swing(d,local)):continue
		var duration:=4. if d.ramp else (.67 if d.angle!=0. else .82)
		d.phase=move_toward(d.phase,target,dt/duration)
		var f:=smoothstep(0.,1.,d.phase)
		for panel in d.panels:
			if d.ramp:panel.rotation.z=_angle(root)*f
			elif d.angle!=0.:panel.rotation.y=d.angle*f
			else:panel.position=d.origin+d.travel*f
	if table and spin!=goal:
		spin=move_toward(spin,goal,dt*PI/6.)
		table.rotation.y=_turn_angle()
