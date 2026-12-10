extends SceneTree
const Native=preload("res://scripts/rendering/cafe_native_draw_node.gd")
const PackedActor=preload("res://scripts/rendering/cafe_packed_actor_target.gd")
const Outline=preload("res://scripts/rendering/ordered_pocket_triangles.gd")
const Character=preload("res://scripts/rendering/directional_character_art.gd")
class Artist extends Node2D:
	var opacity=1.0
	func paint_native_object(target,callback):callback.call(target)
	func paint_test_shape(target):target.submit_shape(&"draw_rect",[Rect2(0,0,4,4),Color.WHITE,true,-1.0,false],Transform2D.IDENTITY)
class CountingShape extends "res://scripts/rendering/cafe_shape_2d.gd":
	var draws=0
	func _draw():
		draws+=1
		super._draw()
var checks=0
var failures=[]
func check(condition:bool,label:String):
	checks+=1
	if not condition:failures.append(label);printerr("FAIL ",label)
func _init():run.call_deferred()
func settle():
	for frame in 3:await process_frame
func run():
	var shape=CountingShape.new();root.add_child(shape)
	var points=PackedVector2Array([Vector2(10,10),Vector2(40,10),Vector2(40,40),Vector2(10,40)])
	shape.configure(&"draw_colored_polygon",[points,Color.WHITE],Transform2D.IDENTITY)
	points.append(points[0])
	check(shape.draw_arguments[0].size()==4,"outline closure cannot mutate cached fill")
	check(shape.paint_revision==1 and shape.painted_revision==-1,"new commands are not yet painted")
	await settle()
	check(shape.draws==1,"initial native draw recorded once")
	check(shape.painted_revision==shape.paint_revision,"native draw records completed command revision")
	var unchanged=PackedVector2Array([Vector2(10,10),Vector2(40,10),Vector2(40,40),Vector2(10,40)])
	shape.configure(&"draw_colored_polygon",[unchanged,Color.WHITE],Transform2D(0,Vector2(20,30)))
	unchanged.append(unchanged[0])
	await settle()
	check(shape.draws==1,"same fill and moved transform retain native commands")
	check(shape.paint_revision==1 and shape.painted_revision==1,"transform-only movement retains the completed paint receipt")
	var changed=PackedVector2Array([Vector2(10,10),Vector2(45,10),Vector2(40,40),Vector2(10,40)])
	shape.configure(&"draw_colored_polygon",[changed,Color.WHITE],Transform2D.IDENTITY)
	changed[1]=Vector2(90,10)
	check(shape.paint_revision==2 and shape.painted_revision==1,"changed geometry invalidates receipt until native draw")
	await settle()
	check(shape.draws==2,"actual geometry change redraws once")
	check(shape.painted_revision==2,"changed geometry gets a new completed receipt")
	check(shape.draw_arguments[0][1]==Vector2(45,10),"later edits cannot change submitted geometry")
	var colors=PackedColorArray([Color.WHITE]);var uvs=PackedVector2Array([Vector2.ZERO])
	var texture=ImageTexture.new()
	shape.configure(&"draw_polygon",[changed,colors,uvs,texture],Transform2D.IDENTITY)
	colors[0]=Color.RED;uvs[0]=Vector2.ONE
	check(shape.draw_arguments[1][0]==Color.WHITE,"color array has independent ownership")
	check(shape.draw_arguments[2][0]==Vector2.ZERO,"UV array has independent ownership")
	check(shape.draw_arguments[3]==texture,"texture resource is retained without duplication")
	shape.free()
	var artist=Artist.new();root.add_child(artist)
	var object=Native.new();artist.add_child(object)
	object.configure(artist,artist.paint_test_shape,[["test-furniture"]],Transform2D.IDENTITY)
	check(object.paint_revision==1 and object.painted_revision==-1,"native object appearance is pending before painting")
	await settle()
	check(object.paint_revision==object.painted_revision and object.draw_count==1,"native object callback completes its paint receipt")
	object.configure(artist,artist.paint_test_shape,[["test-furniture"]],Transform2D(0,Vector2(15,20)))
	await settle()
	check(object.paint_revision==1 and object.painted_revision==1 and object.draw_count==1,"native object movement neither invalidates art nor repaints it")
	object.configure(artist,artist.paint_test_shape,[["test-furniture","changed"]],Transform2D.IDENTITY)
	check(object.paint_revision==2 and object.painted_revision==1,"native appearance change invalidates completed art")
	await settle()
	check(object.painted_revision==2 and object.draw_count==2,"changed native appearance completes one new draw")
	artist.free()
	check_shared_actor_templates()
	check_tilted_pan_contours()
	check_zoom_template_reuse()
	print("NATIVE_SHAPE_RETENTION_RESULT ",JSON.stringify({"checks":checks,"failures":failures}))
	quit(0 if failures.is_empty() else 1)


func check_shared_actor_templates() -> void:
	var packed := PackedActor.new()
	var variants: Dictionary[Vector4i, bool] = {}
	for appearance in [Vector2i(0,0), Vector2i(4,0), Vector2i(0,1), Vector2i(0,8), Vector2i(0,512), Vector2i(91,512)]:
		for equipment in [0,11]:
			var key := PackedActor._template_key(appearance.x,appearance.y,0,equipment)
			check(not variants.has(key),"species, clothing and equipment identifiers are independent")
			variants[key] = true
	var active := PackedActor._template_key(91,512,0,11)
	check(packed._ensure_template(active,synthetic_body.bind(true)),"compile a high-ID appearance with an optional attachment")
	var mesh: ArrayMesh = packed._templates[active]
	var actor := PackedActor.Actor.new(0)
	actor.template_id = active
	actor.mesh = mesh
	packed._actors["live actor"] = actor
	for i in PackedActor.MAX_TEMPLATES + 44:
		var key := PackedActor._template_key(400+i,600+i,0,42 if i%2 else 0)
		check(packed._ensure_template(key,synthetic_body.bind(i%2!=0)),"new catalog entries can displace inactive templates")
	var builds := packed.mesh_builds
	var bytes := packed.template_data_bytes
	for i in 120:
		check(packed._ensure_template(active,synthetic_body.bind(true)) and packed._templates[active]==mesh,"a live template stays shared under cache pressure")
	check(builds==packed.mesh_builds and bytes==packed.template_data_bytes,"an unchanged appearance performs no geometry work")
	check(packed._templates.size()<=PackedActor.MAX_TEMPLATES and bytes<=PackedActor.MAX_TEMPLATE_DATA_BYTES,"the resident cache stays within both budgets")
	for action in ["carrying_plate","synthetic_serve"]:
		Character.evaluate_pose(actor.pose,Vector2.ZERO,false,false,false,0.0,true,{},action,0.25,"plate","none",0.0,0.0,true)
		check(actor.pose.near_tip.is_finite() and packed._templates[active]==mesh,"additional action input uses the shared pose interface and equipment layout")
	packed.free()


func synthetic_body(attachment:bool) -> Array:
	var triangle := PackedActor.Geometry.new()
	triangle.points = PackedVector2Array([Vector2.ZERO,Vector2.RIGHT,Vector2.DOWN])
	triangle.indices = PackedInt32Array([0,1,2])
	triangle.uv = PackedVector2Array([Vector2.ZERO,Vector2.RIGHT,Vector2.DOWN])
	triangle.colors = PackedColorArray([Color.WHITE,Color.WHITE,Color.WHITE])
	var parts := []
	for part in PackedActor.PART_POSE.size():
		parts.append([triangle] if part==PackedActor.Part.TORSO or (attachment and part==PackedActor.Part.PROP) else [])
	return parts

func check_zoom_template_reuse() -> void:
	var packed := PackedActor.new()
	var key := Vector4i.ZERO
	packed._bake_basis = 1.0
	check(packed._ensure_template(key, synthetic_body.bind(false)), "base zoom has a template")
	var base: ArrayMesh = packed._templates[key]
	packed._retarget_basis(1.2)
	check(packed._ensure_template(key, synthetic_body.bind(false)), "second zoom has its own exact-scale template")
	var second: ArrayMesh = packed._templates[key]
	var builds := packed.mesh_builds
	var bytes := packed.template_data_bytes
	for cycle in 5:
		packed._retarget_basis(1.0)
		check(packed._templates[key] == base, "returning to the first scale reuses its original mesh")
		packed._retarget_basis(1.2)
		check(packed._templates[key] == second, "returning to the second scale reuses its original mesh")
	check(packed.mesh_builds == builds and packed.template_data_bytes == bytes, "reusing two scales neither recompiles nor grows the cache")
	check(bytes <= PackedActor.MAX_TEMPLATE_DATA_BYTES, "both scales share one cache budget")
	packed.free()


func check_tilted_pan_contours() -> void:
	var packed := PackedActor.new()
	for angle in [-.88, -.31, 0.0, .18, .44, .88]:
		var axis := Vector2.RIGHT.rotated(angle)
		var across := Vector2(-axis.y,axis.x)*Vector2(1,.42)
		var mouth := -axis*3.5
		var back := axis*3.5
		for zoom in [.8,1.0,1.2,2.0]:
			var scale: float = maxf(1.0,zoom)
			var source := Outline.new()
			source.append_contour(Transform2D(0,Vector2.ONE*scale,0,Vector2.ZERO)*PackedVector2Array([mouth-across*6,mouth+across*6,back+across*4+Vector2(0,-2),back-across*4+Vector2(0,-2)]),Color("78958a"),.7*scale)
			source.append_contour(Transform2D(0,Vector2.ONE*scale,0,Vector2.ZERO)*PackedVector2Array([mouth-across*5,mouth+across*5,back+across*3+Vector2(0,-1.2),back-across*3+Vector2(0,-1.2)]),Color("a7beb0"),.7*scale)
			var template: PackedActor.Geometry = packed._pan_contours(zoom)[0]
			var error := 0.0
			for i in source.vertices.size():
				error = maxf(error, source.vertices[i].distance_to(PackedActor._pan_vertex(template.points[i],axis)*scale))
			check(error < .00005 and template.colors == source.colors, "packed tray keeps both authored contours and their native AA joins")
	packed.free()
