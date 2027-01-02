extends Node3D
## Adapter for the game's own effects. Draw at the source camera scale with
## ordinary scene depth so a paw or the near rim can occlude the effect.
const Water=preload("res://scripts/rendering/asset_plain_water.gd")
const FloorArt=preload("res://scripts/rendering/floor_mess_art.gd")
const Wash=preload("res://scripts/rendering/cafe_sink_wash_art.gd")
const Timing=preload("res://scripts/rendering/drink_timing.gd")
const U=55.15432893
var ui_scale=1.
var zoom=1.
var opacity=1.
var game
var artist
var camera
var brush=ImmediateMesh.new()
var pigment=StandardMaterial3D.new()
var strokes=false
var layers=[]
var next_layer=0
var origin=Vector3.ZERO
var ground=false
var transform_2d=Transform2D.IDENTITY

func _ready():
	var node=MeshInstance3D.new()
	node.mesh=brush
	add_child(node)
	pigment.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	pigment.vertex_color_use_as_albedo=true
	pigment.vertex_color_is_srgb=true
	pigment.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
	pigment.cull_mode=BaseMaterial3D.CULL_DISABLED
	pigment.render_priority=10

func begin(a,view):
	artist=a
	game=a.game
	camera=view
	next_layer=0
	brush.clear_surfaces()
	strokes=false
	ground=true
	for record in game.service_guests.values()+game.floor_tasks.messes.values():
		if a._floor_mess_active(record):FloorArt.draw(self,record)
	ground=false

func finish():
	if strokes:brush.surface_end()
	for i in range(next_layer,layers.size()):layers[i].hide()

func _cooking_reduced_motion():
	return artist._cooking_reduced_motion()

func iso(x,z,h=0.):
	return Vector2((x-z)*39.,(x+z)*19.5-h)

func world(p):
	if ground:
		# Undo the cafe's screen projection on the floor plane.
		return Vector3((p.x+2*p.y)*.70710678,.5,(2*p.y-p.x)*.70710678)
	return origin+camera.global_basis*Vector3(p.x,-p.y,0)

func poly(points,tint):
	var shape=PackedVector2Array(points)
	var indices=Geometry2D.triangulate_polygon(shape)
	if indices.is_empty():return
	if not strokes:
		brush.surface_begin(Mesh.PRIMITIVE_TRIANGLES,pigment)
		strokes=true
	brush.surface_set_color(Color(tint))
	for i in indices:brush.surface_add_vertex(world(shape[i]))

func line(a,b,tint,width=1.):
	var side=(b-a).normalized().orthogonal()*width*.5
	poly([a-side,a+side,b+side,b-side],tint)

func ellipse(center,radius,tint):
	var shape=PackedVector2Array()
	for i in 12:shape.append(center+Vector2.from_angle(TAU*i/12.)*radius)
	poly(shape,tint)

func art_transform(at:Vector2,angle=0.,size=Vector2.ONE):
	transform_2d=Transform2D(angle,size,0.,at)

func art_draw_texture_rect_region(tex,rect,region,tint=Color.WHITE):
	if next_layer==layers.size():
		var layer=Sprite3D.new()
		layer.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		layer.region_enabled=true
		layer.render_priority=2+next_layer
		add_child(layer)
		layers.append(layer)
	var node=layers[next_layer]
	next_layer+=1
	node.texture=tex.diffuse_texture if tex is CanvasTexture else tex
	node.region_rect=region
	node.pixel_size=rect.size.x/region.size.x
	node.modulate=tint
	var basis=camera.global_basis*Basis(Vector3.BACK,-transform_2d.get_rotation())
	node.global_transform=Transform3D(basis.scaled(Vector3.ONE*transform_2d.get_scale().x),world(transform_2d*rect.get_center()))
	node.show()

func imprint(texture,at,rect,region=Rect2(),alpha=1.):
	origin=at
	art_transform(Vector2.ZERO)
	if not region.has_area():region=Rect2(Vector2.ZERO,texture.get_size())
	art_draw_texture_rect_region(texture,rect,region,Color(1,1,1,alpha))

func dispense(base,seconds):
	# The original Cycles passes include the rising glass holdout and all
	# 119 jet/meniscus/ripple poses. The bore is rotationally symmetric.
	var step=Timing.lift_step(seconds)
	var phase=roundi(Timing.fill(seconds)*120.)
	if step==0:return
	var center=base+camera.global_basis.z*3.15
	if step<17:
		imprint(Water._lift[step-1],center,Rect2(-6,-14,12,20))
	elif phase>0 and phase<120:
		var i=phase-1
		var corner=Vector2(i%17,floori(i/17.))*Vector2(160,320)
		imprint(Water._pour,center,Rect2(-4,-14,8,16),Rect2(corner,Vector2(160,320)))
	else:
		imprint(Water._levels[16 if phase>=120 else 0],center,Rect2(-6,-14,12,20))

func button(at,seconds):
	if seconds<Timing.PRESS or camera.global_basis.z.z<=0.:return
	var strength=smoothstep(0.,.09,seconds-Timing.PRESS)*(1.-smoothstep(Timing.PREP-.30,Timing.PREP,seconds))
	if not _cooking_reduced_motion():strength*=1.-.2*smoothstep(Timing.RISE,Timing.SETTLE,seconds)
	var turn=0 if camera.global_basis.z.x>=0 else 3
	if not Water._lights.has(turn):Water._lights[turn]=Water._make_light(turn)
	imprint(Water._lights[turn],at+camera.global_basis.z*2.,Rect2(-5,-6,10,12),Rect2(),strength)

func recall(base,phase):
	origin=base+camera.global_basis.z*5.
	art_transform(Vector2.ZERO)
	artist._recall_cup(Vector2.ZERO,phase,self)

func sink(plate,seconds,active):
	# Calculate the actual 3D intersection with the tilted plate before
	# applying the original four moving highlights, spray and foam.
	var spout=Vector3(10.5*U,51.38,1.5*U+11.43)
	var normal=plate.global_basis.y
	var contact=spout-Vector3.UP*((spout-plate.position).dot(normal)/normal.y)
	origin=contact+camera.global_basis.z*.55
	var ray=camera.global_basis.inverse()*(spout-contact)
	var g={"seconds":seconds,"outlet":Vector2(ray.x,-ray.y),"water_contact":Vector2.ZERO}
	Wash.draw_water(self,{"water":active},g)
	var stroke=Wash.wrist_stroke(seconds)
	origin=plate.global_transform*Vector3(5.6-stroke.x,1.4,1.5-stroke.y)
	g.merge({"foam":smoothstep(.8,1.8,seconds)*(1.-smoothstep(17.3,19.1,seconds)),
			"scrub_local":Vector2.ZERO,"center":Vector2.ZERO,"basis":Transform2D.IDENTITY})
	Wash.draw_foam(self,g)
