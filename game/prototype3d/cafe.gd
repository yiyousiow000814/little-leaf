extends Node3D
const U=55.15432893
const Rig=preload("res://scripts/rendering/cast_rig.gd")
var pieces={}
const FIXED=["grounds","floor","rear","west","book","tables","sink","water","plant","lamp","stove","bookcase"]
var silver
var effects=preload("res://prototype3d/service_art.gd").new()
var motion
var label
var silver_material
var camera=Camera3D.new()
var holders={}
var waiter
var chef
var cleaner
var elapsed=0.
var simmer=preload("res://prototype3d/simmer.gd").new()
var focus=Vector2.INF
var rise=0.
var server
var yaw=0.
var zoom=1.
var plate_release=Vector3.INF
var released_at=0.

func _ready():
	add_child(camera)
	camera.keep_aspect=Camera3D.KEEP_WIDTH
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.far=4000
	camera.current=true
	var env=Environment.new()
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("fffaf6")
	env.ambient_light_energy=.89
	camera.environment=env
	var light=DirectionalLight3D.new()
	light.light_energy=.54
	light.layers=3
	add_child(light)
	light.look_at_from_position(Vector3(-30,85,50),Vector3.ZERO)
	var src=FileAccess.open("res://prototype3d/furniture.bin",FileAccess.READ)
	var size=src.get_32()
	var f=StreamPeerBuffer.new()
	f.data_array=src.get_buffer(src.get_length()-4).decompress(size,FileAccess.COMPRESSION_DEFLATE)
	var mat=StandardMaterial3D.new()
	mat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.cull_mode=BaseMaterial3D.CULL_DISABLED
	mat.vertex_color_use_as_albedo=true
	mat.vertex_color_is_srgb=true
	for j in f.get_u32():
		var key=f.get_utf8_string(f.get_u32())
		var n=f.get_u32()
		var m=f.get_u32()
		var data=[]
		data.resize(Mesh.ARRAY_MAX)
		data[Mesh.ARRAY_VERTEX]=f.get_data(n*12)[1].to_vector3_array()
		data[Mesh.ARRAY_COLOR]=f.get_data(n*16)[1].to_color_array()
		data[Mesh.ARRAY_INDEX]=f.get_data(m*4)[1].to_int32_array()
		var mesh=ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data)
		mesh.surface_set_material(0,mat)
		var part=MeshInstance3D.new()
		part.mesh=mesh
		part.name=key
		pieces[key]=part
		add_child(part)
		part.visible=key in FIXED

	for k in ["crystal","liquid","surface"]:
		var transparent=mat.duplicate()
		transparent.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
		transparent.albedo_color.a=.19 if k=="crystal" else .84
		transparent.render_priority=1 if k=="crystal" else 0
		pieces[k].material_override=transparent
	for spot in [["tables",3.5,3.5],["plant",1.5,1.5],["bookcase",5.5,.5],["lamp",1.5,7.5],
				["stove",8.5,1.5],["water",9.5,1.5],["sink",10.5,1.5]]:
		show_at(spot[0],spot[1],0,spot[2])
	motion=JSON.parse_string(FileAccess.get_file_as_string("res://prototype3d/motion.json"))
	add_child(effects)
	for key in motion.contacts:
		for c in motion.contacts[key]:
			shadow(pieces[key],c[0],0,c[2],c[3],c[4]).position.z=c[1]*U
	var extras=OS.get_cmdline_user_args().has("--showroom")
	if extras:
		var player=pieces.record_player
		pieces.erase("record_player")
		player.position=Vector3(4.5,0,.5)*U
		player.show()
		label=pieces.record_label
		pieces.erase("record_label")
		label.reparent(player,false)
		label.position=Vector3(motion.spindle[0],0,motion.spindle[2])*U
		label.show()
	for spot in [["retro_table" if extras else "tables",6.5,5.5],
				["retro_chair" if extras else "chair",6.5,6.5+Dining.CHAIR_REST],["plant",10.5,6.5]]:
		var copy=pieces[spot[0]].duplicate()
		add_child(copy)
		copy.position=Vector3(spot[1],0,spot[2])*U
		copy.show()
	silver=pieces.silver
	silver_material=mat.duplicate()
	silver.material_override=silver_material
	pieces.erase("silver")

	var dish=Node3D.new()
	add_child(dish)
	for key in ["plate","lid"]:
		var mesh=pieces[key]
		pieces.erase(key)
		mesh.reparent(dish,false)
		mesh.show()
	dish.scale=Vector3.ONE*Rig.DISH_SCALE
	pieces.dish=dish
	dish.hide()
	add_child(simmer)
	for spot in [[8.5,1.5,.66],[9.5,1.5,.65],[10.5,1.5,.66],[6,12.3,.72],[13.5,-2,.68]]:
		shadow(self,spot[0],spot[1],spot[2],spot[2],.145)
	shadow(self,6.5,4.5,.74,.74,.145)

func place_actor(rig,at,e):
	var id=rig.get_instance_id()
	if not holders.has(id):
		var group=Node3D.new()
		add_child(group)
		for node in [rig.actor,rig.tray,rig.held]:
			if is_instance_valid(node):node.reparent(group,false)
		holders[id]=group
		shadow(group,0,0,.32,.32,.14)
		if e.type=="staff":
			var ring=shadow(group,0,0,.5,.5,.82,true)
			ring.name="Duty"

		rig.view.tree_exiting.connect(func():
			holders.erase(id)
			if is_instance_valid(group):group.queue_free())
		if is_instance_valid(rig.tray):
			for disc in rig.tray.get_children():
				if disc!=rig.cup:disc.hide()
			for old in rig.cup.get_children():old.hide()
			rig.cup.position.y=1.12
			for key in ["tumbler","crystal","liquid","surface"]:
				var part=pieces[key]
				pieces.erase(key)
				part.reparent(rig.cup,false)
				part.show()
			rig.cup.get_node("liquid").position.y=.901
			rig.cup.get_node("surface").position.y=8.176
			pieces.glass=rig.cup.duplicate()
			add_child(pieces.glass)
			pieces.dirty=rig._make_prop("dishes")
			pieces.dirty.reparent(self,false)
			for i in 4:pieces.dirty.get_child(i).hide()
			var porcelain=pieces.dish.get_node("plate").duplicate()
			pieces.dirty.add_child(porcelain)
			porcelain.scale=Vector3.ONE*14./19.108
			porcelain.position.y=-1.68
	var group=holders[id]
	group.position=Vector3(at.x,0,at.y)*U
	group.show()
	if group.has_node("Duty"):group.get_node("Duty").rotation.y=-elapsed*TAU/12.
	if is_instance_valid(rig.tray):
		server=rig
	rig.view.render_target_update_mode=SubViewport.UPDATE_DISABLED

func show_at(key,x,y,z):
	var part=pieces[key]
	part.show()
	part.position=Vector3(x,y,z)*U
	return part

func render(a):
	elapsed=a.game.animation_time
	var size=get_viewport().get_visible_rect().size
	var at=a.screen_to_world(size*.5)
	if focus.is_finite():at=focus
	var center=Vector3(at.x,rise,at.y)*U
	camera.size=size.x*39./a.tile.x/zoom
	var view=Vector3(.612372,.5,.612372).rotated(Vector3.UP,yaw)
	pieces.west.visible=view.x>=0.
	pieces.rear.visible=view.z>=0.
	camera.look_at_from_position(center+view*1800,center)
	for group in holders.values():
		group.rotation.y=0.
		group.position=Vector3.ZERO
		group.hide()
	if label:
		label.rotation.y=motion.label[a.game.record_label.current]
	effects.begin(a,camera)
	var rows=[]
	a._append_people(rows,true)
	var selected=[]
	for row in rows:
		if row.type in ["staff","guest"] and not row.get("reach_overlay",false):
			row.hide_reach=false
			selected.append(row)
	a._paint_rows(selected,true,null,range(selected.size()))
	for staff in a.game.staff_states:
		match staff.role:
			"waiter":waiter=staff
			"chef":chef=staff
			"cleaner":cleaner=staff
	var guest=a.game.model.customers.front() if a.game.model.customers.size() else {}
	var phase=guest.get("phase","")
	var offset=Vector2.ZERO
	if guest.get("chair_id",-1)>=0:
		var chair=a._presentation_item(guest.chair_id)
		if not chair.is_empty():offset=a._meal_chair_offset(chair)
	show_at("chair",3.5+offset.x,0,4.5+Dining.CHAIR_REST+offset.y)
	var record=a.game.service_guests.get(guest.get("id",-1),{})
	for k in pieces:
		if k not in FIXED and k!="chair":pieces[k].hide()
	var tick=a.daybook._tick if a.daybook.clerk_key!="" else -500
	var press=smoothstep(-26.,-20.,tick)*(1.-smoothstep(-18.,-3.,tick))
	show_at("bell",6.13,.838-.015*press,4.5)
	for row in rows:
		if row.type=="daybook" and yaw==0. and zoom==1.:
			a.daybook.paint(a,row)
	if chef==null or waiter==null or cleaner==null or not is_instance_valid(server):
		effects.finish()
		return
	# At the dispenser, turn the whole carrying pose toward the counter
	# so the silver rim clears the neighbouring cook. Leave the rig's own
	# wrist offset and the simulation's position and heading untouched.
	var reach=0.
	if waiter.art_action=="preparing_drink":
		reach=smoothstep(.78,.915,waiter.art_phase)
	elif waiter.art_action=="collecting_drink":
		reach=1.-smoothstep(.66,1.,waiter.art_phase)
	if reach>0.:
		var group=holders[server.get_instance_id()]
		group.rotation.y=-.56*reach
		var side=reach if waiter.art_action=="preparing_drink" else 1.-smoothstep(.79,1.05,waiter.art_phase)
		group.position.x+=.165*U*side
		# Keep the near edge in the palm during the return twist.
		if server.tray.visible:
			var clearance=9.09*U-server.tray.global_position.x
			server.tray.global_position.x+=clampf(clearance,0.,.083*U)*side
	silver.visible=server.tray.is_visible_in_tree()
	if silver.visible:
		silver.global_transform=server.tray.global_transform
		var tray_size=server.tray.scale.x
		silver_material.emission_enabled=tray_size<.999
		silver_material.emission=Color(1,.85,.5)*(1.-tray_size)
	pieces.dirty.rotation=Vector3.ZERO
	for i in range(4,8):pieces.dirty.get_child(i).transparency=0.
	pieces.dirty.scale=Vector3.ONE
	simmer.update(a)
	if server.item=="dishes":
		server.props.dishes.hide()
		pieces.dirty.global_transform=server.held.global_transform
		plate_release=pieces.dirty.global_position
		released_at=elapsed
		pieces.dirty.show()
		for j in range(4,8):pieces.dirty.get_child(j).show()
	# The carrier, stove and dining table share a single physical cloche.
	if server.item=="covered_plate":
		var fixed=server.props.covered_plate.get_child(0)
		fixed.hide()
		pieces.dish.position=server.held.global_position+Vector3.UP*fixed.mesh.get_aabb().position.y*Rig.DISH_SCALE
		pieces.dish.show()
	meal(a,record,guest,phase)
	drink(a,record)
	wash(a,record)
	effects.finish()

const Timing=preload("res://scripts/rendering/drink_timing.gd")
const Dining=preload("res://scripts/gameplay/dining_placement.gd")

func shadow(parent,x,z,w,d,alpha,ring=false):
	var node=MeshInstance3D.new()
	var plane=PlaneMesh.new()
	plane.size=Vector2(w*2,d*2)*U
	var shader=preload("res://prototype3d/foot.gdshader")
	var mat=ShaderMaterial.new()
	mat.shader=shader
	mat.set_shader_parameter("ring",ring)
	mat.set_shader_parameter("strength",alpha)
	plane.material=mat
	node.mesh=plane
	node.position=Vector3(x,.019 if ring else .004,z)*U
	parent.add_child(node)
	return node

func meal(a,record,guest,phase):
	if record.get("plate_owner")!="table" or server.item=="dishes":return
	var dirty=phase in ["checkout_walk","checkout_wait","paying","leaving","dirty","cleaning"]
	var at=Vector3(3.5,.586,3.5+Dining.PLATE_OFFSET*34./39.)*U
	var reveal=1.
	if waiter.art_action=="serving" and waiter.art_service_kind=="meal":
		reveal=smoothstep(a.game.Model.MEAL_SERVE_PHASE,.98,waiter.art_phase)
		var side=(waiter.pos-waiter.art_target).normalized()
		at=Vector3(3.5*U+side.x*2.4,at.y,3.5*U+side.y*2.4).lerp(at,reveal)
	var plate=pieces.dirty
	plate.position=at
	plate.show()
	var portion=a.StanceGeometry.DiningPose.food_left(guest.elapsed/maxf(.01,guest.duration)) if phase=="eating" else 1.
	var eaten=1. if dirty else 1.-portion
	for j in range(4,8):plate.get_child(j).visible=eaten>0 and j-4<=ceili(eaten*3.)
	if dirty:return
	if portion>0.:
		var food=pieces.meal
		food.show()
		food.position=at+Vector3.UP*.055
		food.scale=Vector3.ONE*pow(portion,.57)
	if reveal<1.:
		if not pieces.has("cover"):
			pieces.cover=pieces.dish.get_node("lid").duplicate()
			add_child(pieces.cover)
			var fade=pieces.cover.mesh.surface_get_material(0).duplicate()
			fade.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
			fade.cull_mode=BaseMaterial3D.CULL_FRONT
			pieces.cover.material_override=fade
		var top=pieces.cover
		top.show()
		top.position=at-Vector3.UP*1.68
		top.scale=Vector3.ONE*lerpf(1.,.66,reveal)*Rig.DISH_SCALE
		top.material_override.albedo_color.a=1.-reveal
		effects.origin=at+camera.global_basis.z*10.
		a.cast_3d.glint(effects,Vector2.ZERO,reveal)

func drink(a,record):
	var making=waiter.art_action=="preparing_drink"
	var t=waiter.art_phase*Timing.PREP if making else -1.
	# The original enamel rim projects only .024 scene units past the
	# 22.50 cabinet face. Press in mesh units, never a fraction of a tile.
	var press=smoothstep(Timing.PRESS-.10,Timing.PRESS,t)*(1.-smoothstep(Timing.PRESS+.05,Timing.PRESS+.25,t))
	var button=show_at("waterSwitch",9.5,.701,1.915)
	button.position.z-=.015*press
	var drop=smoothstep(.46,Timing.RISE,t)*(1.-smoothstep(Timing.RISE,Timing.SETTLE,t))
	show_at("glassLift",9.5,.376-.169*drop,1.899)
	var owner=record.get("drink_owner","")
	var visible_glass=false
	var pos=Vector3(9.5,.376,1.899)
	if making:
		var bounds=button.mesh.get_aabb()
		var face=bounds.get_center()
		face.z=bounds.end.z
		effects.button(button.to_global(face),t)
		effects.dispense(pos*U,t)
	elif waiter.art_action=="collecting_drink":
		visible_glass=true
		var k=smoothstep(.30,.96,waiter.art_phase)
		pos=pos.lerp(server.cup.global_position/U,k)
		pos.y+=.08*4.*k*(1.-k)
		server.cup.hide()
	elif owner=="table" or (owner=="staff" and waiter.art_action=="serving" and waiter.art_service_kind=="drink"):
		var collecting=waiter.art_action=="collecting"
		visible_glass=not collecting or waiter.art_phase<a.CUP_RECALL_CONTACT
		var cup_at=Dining.cup_offset(Vector2.DOWN)*34./39.
		pos=Vector3(3.5+cup_at.x,.566,3.5+cup_at.y)
		if waiter.art_action=="serving" and waiter.art_service_kind=="drink":
			var k=smoothstep(Timing.CAST,Timing.LAND,waiter.art_phase*Timing.SERVE)
			pos=(server.cup.global_position/U).lerp(pos,k)
			pos.y+=.17*4.*k*(1.-k)
			server.cup.hide()
		if collecting:effects.recall(pos*U,waiter.art_phase)
		if visible_glass and owner=="table" and not record.is_empty():
			effects.origin=pos*U+camera.global_basis.z*4.
			a.cast_3d.landing(effects,record.guest,record,Vector2.ZERO)
	if visible_glass:
		show_at("glass",pos.x,pos.y,pos.z)
	if waiter.art_action=="collecting_drink":
		effects.origin=Vector3(9.5,.376,1.899)*U+camera.global_basis.z*4.
		a.cast_3d.glint(effects,Vector2.ZERO,(waiter.art_phase-.48)/.36)
	if waiter.art_action=="serving" and waiter.art_service_kind=="drink" and not a._cooking_reduced_motion():
		var seconds=waiter.art_phase*Timing.SERVE
		effects.origin=server.tray.global_position+camera.global_basis.z*6.
		if owner=="staff" and seconds>Timing.CAST:
			a.cast_3d.glint(effects,Vector2.ZERO,(seconds-Timing.CAST)/.34)
		if seconds>=Timing.RECALL and seconds<Timing.NOD:
			a.cast_3d._recall(effects,Vector2.ZERO,(seconds-Timing.RECALL)/.4)

func wash(a,record):
	var washing=cleaner.art_action=="washing"
	if not washing and record.get("plate_owner")!="dish_queue":return
	var t=clampf(cleaner.job_elapsed,0.,20.) if washing else 0.
	var g=a.SinkWashArt.geometry(0,t,1,true)
	var k=smoothstep(.5,1.,minf((t-.26)/.54,(20.-t)/.65))
	var z=lerpf(5.17,16.,k)
	var plate=show_at("dirty",10.5,g.height/(.8660254*U),1.5+z/U)
	# Ownership switches at .65. Slide over the rim before lowering
	# from the actual last two-paw pose into the recessed basin.
	if not washing and plate_release.is_finite() and elapsed-released_at<.34:
		# The waiter can already be pulling away. Keep the world-space
		# release pose independent of subsequent motion of the empty paws.
		var origin=plate_release
		var phase=(elapsed-released_at)/.34
		var target=plate.global_position
		plate.global_position=origin.lerp(target,smoothstep(0.,.70,phase))
		plate.global_position.y=lerpf(origin.y,target.y,smoothstep(.43,1.,phase))
	plate.rotation.x=deg_to_rad(12.)*k
	for i in range(4,8):
		var crumb=plate.get_child(i)
		crumb.visible=not washing or g.dirt>.001
		crumb.transparency=1.-g.dirt if washing else 0.
	if not washing:return
	effects.sink(plate,t,t>0. and t<20. and not a.game.paused)
