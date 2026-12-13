extends RefCounted
## Decorate only. A physical layer owns its ink; model IDs, sales and storage
## still belong to the logical set. No dependence on a previous rendered frame.
const Openings=preload("res://scripts/rendering/illustrated_openings.gd")
const WallQueries=preload("res://scripts/rendering/illustrated_wall_queries.gd")
const Dining=preload("res://scripts/gameplay/dining_placement.gd")

class Footprint:
	var faces:Array[PackedVector2Array]=[]
	var strokes:Array=[]
	var regions:Array=[]
	var bounds:Rect2
	func covers(point:Vector2,view,images:Dictionary)->bool:
		if not bounds.has_point(point):return false
		for tile in regions:
			var rect:Rect2=tile[0]
			if not rect.has_point(point):continue
			var region:Rect2=tile[1]
			var uv=(point-rect.position)/rect.size
			var sample=region.position+uv*region.size-Vector2(.5,.5)
			# Only the current, owner-bound CPU alpha. No GPU or scene readback.
			var texture=view.furniture_art.static_atlas.texture
			if images.has(texture) and view.character_pick_geometry._texture_alpha(texture,sample,images)>=.5:return true
		for face in faces:
			if Geometry2D.is_point_in_polygon(point,face):return true
		for stroke in strokes:
			if not stroke[0].has_point(point):continue
			var path:PackedVector2Array=stroke[1]
			for i in range(1,path.size()):
				if point.distance_squared_to(Geometry2D.get_closest_point_to_segment(point,path[i-1],path[i]))<=stroke[2]:
					return true
		return false

# Like Geometry QA's DiningPlaneProbe, compile only the local source artwork.
# One unparented collector on a cold click; never _draw, a GPU read or a bake.
class Source extends "res://scripts/rendering/illustrated_cafe.gd":
	var footprint:Footprint
	var vase:Vector2
	var turn:int
	func _chair_rotation(_entry)->int:return turn
	func _table_vase_point(_id:int)->Vector2:return vase
	# The source emits these primitives directly for undecorated details.
	# Resolve them as data here; never delegate to CanvasItem.
	func _face_line(a:Vector2,b:Vector2,c,width:float):art_line(a,b,col(c),width)
	func _face_ellipse(p:Vector2,size:Vector2,c):_retained_fill(_ellipse_vertices(p,size),col(c))
	func art_draw_texture_rect_region(_texture:Texture2D,rect:Rect2,region:Rect2,_tint:Color=Color.WHITE,_transpose:bool=false,_clip_uv:bool=true):
		footprint.bounds=footprint.bounds.merge(rect)
		footprint.regions.append([rect,region])
	func _retained_fill(points:PackedVector2Array,tint:Color):
		if tint.a<.5:return # soft shadows and glass do not own the click
		for p in points:footprint.bounds=footprint.bounds.expand(p)
		footprint.faces.append(points)
	func art_line(a:Vector2,b:Vector2,tint:Color,width:float):
		# Godot draws flat line ends. Round caps would pick air above the posts.
		var side=(a-b).orthogonal().normalized()*(width*.5)
		_retained_fill(PackedVector2Array([a+side,b+side,b-side,a-side]),tint)
	func art_polyline(points:PackedVector2Array,tint:Color,width:float):
		if tint.a<.5:return # shadows are not wood
		var bounds=Rect2(points[0],Vector2.ZERO)
		for vertex in points:bounds=bounds.expand(vertex)
		bounds=bounds.grow(width*.5)
		footprint.bounds=footprint.bounds.merge(bounds)
		footprint.strokes.append([bounds,points,width*width*.25])

# Consume the same clipped panels, reveals and casing as the wall author.
class WallPoint:
	var camera
	var point:Vector2
	var hit=false
	func iso(x,z,h=0.0):return camera.iso(x,z,h)
	func art_draw_polygon(vertices,tints,_uvs,_texture):
		art_draw_colored_polygon(vertices,tints[0])
	func art_draw_colored_polygon(vertices,tint,_uvs=null,_texture=null):
		if tint.a>=.5 and Geometry2D.is_point_in_polygon(point,vertices):hit=true

# Finite catalog shapes, not per-instance or world-space coordinates.
var shapes={}
var _source:Source

func _contains(view,layer:Dictionary,local:Vector2,images:Dictionary)->bool:
	var entry:Dictionary=layer.entry
	var id=int(entry.id)
	var rear=layer.type=="chair_back"
	var turn=int(entry.get("rot",0))
	var art_kind=view.game.model.furniture_art_kind(entry.kind)
	var variant=str(entry.get("dining_variant",""))
	if variant=="" and entry.kind in ["table","chair","bench"]:variant=view.game.model.dining_variant_for(id)
	var vase=view._table_vase_point(id) if entry.kind=="table" else Vector2.ZERO
	if entry.kind in ["chair","bench"]:turn=int(layer.rot) if rear else view._chair_rotation(entry)
	var cached=not images.is_empty()
	var key=[art_kind,variant,turn,rear,vase,cached,view.furniture_art.expanded_parts_enabled]
	if not shapes.has(key):
		if _source==null:_source=Source.new()
		_source.furniture_art.cache_enabled=cached
		_source.furniture_art.expanded_parts_enabled=view.furniture_art.expanded_parts_enabled
		_source.footprint=Footprint.new()
		_source.vase=vase
		_source.turn=turn
		# Legacy parts may omit rot. Supply the same default locally; never
		# add a field to the live model just to sample its silhouette.
		if not entry.has("rot"):entry=entry.merged({"rot":turn})
		_source._paint_furniture_body(layer.type,entry,turn,variant,art_kind)
		shapes[key]=_source.footprint
	return shapes[key].covers(local,view,images)

func _append_walls(view,screen:Vector2,layers:Array):
	var model=view.game.model
	var walls
	var sample=WallPoint.new()
	sample.camera=view
	sample.point=screen
	for wall in model.built_walls:
		var line=view.iso(wall.x,wall.z)
		# One segment plus its two corner cuts; exact apertures tested below.
		if absf(screen.x-line.x)>view.tile.x*1.6 or screen.y>line.y+view.tile.y*1.6:continue
		if screen.y<view.iso(wall.x,wall.z,Openings.WallArt.Geometry.HEIGHT_PIXELS[wall.height]).y-view.tile.y:continue
		if walls==null:walls=WallQueries.new(model.built_walls,model.wall_attachments)
		for piece in Openings.built_depth_entries(wall):
			Openings.built_preparation(view,piece,model.wall_attachments,walls)
			sample.hit=false
			Openings.draw_built_piece(sample,piece,[])
			if sample.hit:layers.append(piece)
	if walls==null:return
	var handles=[]
	for opening in walls.apertures:
		var left=view.iso(opening.a.x,opening.a.y).x
		var right=view.iso(opening.b.x,opening.b.y).x
		if screen.x<minf(left,right)-view.tile.x*.5 or screen.x>maxf(left,right)+view.tile.x*.5:continue
		var frame=Openings.depth_entries(opening)
		if Openings.hit_opening(view,screen,opening):handles.append(frame[0])
		for piece in frame:
			sample.hit=false
			Openings.casing(sample,piece.entry,piece.part)
			if sample.hit:layers.append(piece)
	if layers.is_empty():layers.append_array(handles)

# Resolve the visible physical owner on the input event, including a real wall or
# frame. An empty doorway is a handle only when nothing is visible through it.
func pick(game,screen:Vector2)->Dictionary:
	var model=game.model
	var view=game.illustration
	var scale=(view.iso(0,0)-view.iso(0,0,Dining.TABLE_HEIGHT)).y/Dining.TABLE_HEIGHT
	if scale<=0:return {}
	var atlas=view.furniture_art.static_atlas
	var basis=view.get_global_transform_with_canvas().scaled_local(Vector2.ONE*scale)
	var images=view.ground_hit_images() if view.furniture_art.cache_enabled and atlas.is_ready() and view.art_stroke_scale(basis)<=atlas.BAKE_SCALE else {}
	var layers=[]
	for entry in model.items:
		var offset=screen-view.iso(entry.x+.5,entry.z+.5)
		# Broad phase only. One cell either side and up to five half-rows above.
		if absf(offset.x)>view.tile.x*1.25 or offset.y>view.tile.y*1.25 or offset.y< -5*view.tile.y:continue
		var parts=[]
		view.append_furniture_layers(parts,entry,Vector2.ZERO)
		for part in parts:
			if _contains(view,part,offset/scale,images):layers.append(part)
	if _source!=null:
		_source.free()
		_source=null
	_append_walls(view,screen,layers)
	if layers.is_empty():return {}
	var front:Dictionary=layers[view.painter_order(layers)[-1]]
	if front.type=="built_wall":return {"wall":front.entry}
	if front.type=="opening_frame":return {"opening":int(front.entry.id)}
	return {"item":model.logical_item_id(int(front.entry.id))}
