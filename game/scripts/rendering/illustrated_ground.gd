extends RefCounted
## Retained, untextured ground geometry. Furniture and actors are still individual
## live drawing commands. The mesh preserves exact per-tile colors; dark grid and
## fine grain retain the engine's AA triangles in two additional native meshes.
## Pan transforms the retained vertices. Effective scale changes rebuild only
## stroke offsets, preserving the legacy width/feather behavior at every zoom.

const ExteriorExtent=preload("res://scripts/world/exterior_world_extent.gd")
const AAStrokes=preload("res://scripts/rendering/retained_aa_strokes.gd")
# Native multiline keeps zoom-dependent AA generation inside the engine.
# The former scripted mesh path remains available for renderer comparisons.
var use_stroke_mesh := false
var pavement_mesh: ArrayMesh
var floor_mesh: ArrayMesh
var oak_mesh: ArrayMesh
var oak_material: Texture2D:
	set(value):
		if value==oak_material:return
		oak_material=value
		revision=-2147483647
		floor_content_key=""
		oak_mesh=null
var pavement_stroke_mesh: ArrayMesh
var floor_stroke_mesh: ArrayMesh
var pavement_stroke_rebuilds := 0
var floor_stroke_rebuilds := 0
var pavement_stroke_scale := -1.0
var floor_stroke_scale := -1.0
var _ordered_floor: AAStrokes
var _ordered_floor_scale := -1.0
var _last_floor_scale := -1.0
var _web_compatibility: bool = OS.has_feature("web") and RenderingServer.get_current_rendering_method() == "gl_compatibility"
var floor_content_key := ""
var floor_strokes: Array[Dictionary] = []
var pavement_grid := PackedVector2Array()
var floor_grid := PackedVector2Array()
var oak_edit_grid := PackedVector2Array()
var floor_marks := PackedVector2Array()
var pavement_edges := [PackedVector2Array(),PackedVector2Array()]
var floor_edges := [PackedVector2Array(),PackedVector2Array()]
var floor_cells: Array[Vector2i] = []
var revision := -2147483647
var model_ref: WeakRef
var floor_rebuilds := 0
# Edge-AA batches keep their two slots; a purchased indoor product has one tint.
# Alternating colours come only from separately installed products.
const FLOOR_COLORS := [Color("edd5ab"),Color("edd5ab")]
const FLOOR_PALETTES := {"bare":[Color("cbbfa8"),Color("cbbfa8")],"warm_oak":[Color("edd5ab"),Color("edd5ab")],"cream_tile":[Color("ece8d4"),Color("ece8d4")],"sage_tile":[Color("cbd7ba"),Color("cbd7ba")]}
var floor_colors=FLOOR_COLORS
var floor_line_color=Color("d4bf95")
const PAVEMENT_COLORS := [Color("dfe0c8"),Color("d7dcc2")]
const PAVEMENT_LEFT := -3.0

static func point(x: float,z: float) -> Vector2:
	return Vector2((x-z)*39,(x+z)*19.5)

func _add_line(lines: PackedVector2Array,a: Vector2,b: Vector2):
	lines.append(a);lines.append(b)

func _make_mesh(vertices: PackedVector2Array,colors: PackedColorArray,indices: PackedInt32Array) -> ArrayMesh:
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=vertices
	arrays[Mesh.ARRAY_COLOR]=colors
	arrays[Mesh.ARRAY_INDEX]=indices
	var mesh := ArrayMesh.new()
	if not vertices.is_empty():
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays,[],{},Mesh.ARRAY_FLAG_USE_2D_VERTICES)
	return mesh

func _quad(vertices: PackedVector2Array,colors: PackedColorArray,indices: PackedInt32Array,x: float,z: float,color: Color):
	var start := vertices.size()
	for p in [point(x,z),point(x+1,z),point(x+1,z+1),point(x,z+1)]:
		vertices.append(p);colors.append(color)
	for i in [0,1,2,0,2,3]:indices.append(start+i)

static func textured_plane(bounds:Rect2, period:float) -> ArrayMesh:
	var vertices:=PackedVector2Array()
	var uv:=PackedVector2Array()
	for at in [bounds.position,Vector2(bounds.end.x,bounds.position.y),bounds.end,Vector2(bounds.position.x,bounds.end.y)]:
		vertices.append(point(at.x,at.y))
		uv.append(at/period)
	return _textured_mesh(vertices,uv,PackedColorArray([Color.WHITE,Color.WHITE,Color.WHITE,Color.WHITE]),PackedInt32Array([0,1,2,0,2,3]))

static func _textured_mesh(vertices:PackedVector2Array,uv:PackedVector2Array,colors:PackedColorArray,indices:PackedInt32Array) -> ArrayMesh:
	if vertices.is_empty():return null
	var arrays: Array=[]
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=vertices
	arrays[Mesh.ARRAY_TEX_UV]=uv
	arrays[Mesh.ARRAY_COLOR]=colors
	arrays[Mesh.ARRAY_INDEX]=indices
	var mesh:=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays,[],{},Mesh.ARRAY_FLAG_USE_2D_VERTICES)
	return mesh

func prepare(model):
	if pavement_mesh==null:_build_pavement()
	if model_ref==null or model_ref.get_ref()!=model or revision!=int(model.revision):
		model_ref=weakref(model)
		revision=int(model.revision)
		# A notification is a dirty signal, not terrain content. Buying furniture,
		# wages and shifts must not allocate another floor/stroke buffer.
		var key := _floor_content_key(model)
		if key!=floor_content_key:
			floor_content_key=key
			_build_floor(model)

static func floor_palette(style:String)->Array:
	return FLOOR_PALETTES.get(style,FLOOR_PALETTES.bare)

static func floor_line(style:String)->Color:
	return Color("b5bea7") if style=="sage_tile" else (Color("c9c7b2") if style=="cream_tile" else Color("d4bf95"))

func _floor_content_key(model) -> String:
	var key := ""
	for z in range(model.MAX_DEPTH):
		for x in range(model.MAX_WIDTH):
			var cell=Vector2i(x,z)
			# Empty owned land and unowned land expose the same underlying grass.
			key+="/"+model.floor_style_at(cell) if model.is_floor_owned(cell) else "/"
	return key

func _build_pavement():
	var vertices := PackedVector2Array()
	var colors := PackedColorArray()
	var indices := PackedInt32Array()
	pavement_grid.clear()
	pavement_edges=[PackedVector2Array(),PackedVector2Array()]
	for z in range(ExteriorExtent.PAVEMENT_Z_MIN,ExteriorExtent.PAVEMENT_Z_MAX):
		var parity := posmod(z,2)
		for column in range(3):
			var x := PAVEMENT_LEFT+column
			_quad(vertices,colors,indices,x,z,PAVEMENT_COLORS[parity])
			_add_line(pavement_grid,point(x,z),point(x+1,z))
			_add_line(pavement_grid,point(x,z),point(x,z+1))
			if column==0:_add_line(pavement_edges[parity],point(x,z),point(x,z+1))
			if column==2:_add_line(pavement_edges[parity],point(x+1,z),point(x+1,z+1))
			if z==ExteriorExtent.PAVEMENT_Z_MIN:_add_line(pavement_edges[parity],point(x,z),point(x+1,z))
			if z==ExteriorExtent.PAVEMENT_Z_MAX-1:_add_line(pavement_edges[parity],point(x,z+1),point(x+1,z+1))
	pavement_mesh=_make_mesh(vertices,colors,indices)

func _build_floor(model):
	floor_rebuilds+=1
	var vertices := PackedVector2Array()
	var colors := PackedColorArray()
	var indices := PackedInt32Array()
	var oak_vertices:=PackedVector2Array()
	var oak_uvs:=PackedVector2Array()
	var oak_colors:=PackedColorArray()
	var oak_indices:=PackedInt32Array()
	floor_grid.clear();oak_edit_grid.clear();floor_marks.clear();floor_cells.clear();floor_strokes.clear()
	floor_edges=[PackedVector2Array(),PackedVector2Array()]
	var layers={}
	for z in range(model.MAX_DEPTH):
		for x in range(model.MAX_WIDTH):
			var cell := Vector2i(x,z)
			if not model.is_floor_owned(cell):continue
			var style=str(model.floor_style_at(cell))
			# Ownership makes land usable; only an installed finish covers grass.
			if style=="":continue
			floor_cells.append(cell)
			if style=="warm_oak" and oak_material!=null:
				_add_line(oak_edit_grid,point(x,z),point(x+1,z))
				_add_line(oak_edit_grid,point(x,z),point(x,z+1))
				if model.floor_style_at(cell+Vector2i.RIGHT)!="warm_oak":
					_add_line(oak_edit_grid,point(x+1,z),point(x+1,z+1))
				if model.floor_style_at(cell+Vector2i.DOWN)!="warm_oak":
					_add_line(oak_edit_grid,point(x,z+1),point(x+1,z+1))
				var start:=oak_vertices.size()
				for corner in [Vector2(x,z),Vector2(x+1,z),Vector2(x+1,z+1),Vector2(x,z+1)]:
					oak_vertices.append(point(corner.x,corner.y))
					oak_uvs.append(corner/5.0)
					# Soft daylight across the plane, baked with the existing cell mesh.
					var light:=clampf(.87+(corner.x+corner.y)*.009,.87,1.03)
					oak_colors.append(Color(light,minf(light+.015,1.0),minf(light+.025,1.0)))
				for i in [0,1,2,0,2,3]:oak_indices.append(start+i)
				continue
			var palette=floor_palette(style)
			if not layers.has(style):layers[style]={"grid":PackedVector2Array(),"edges":[PackedVector2Array(),PackedVector2Array()]}
			var layer=layers[style]
			var parity := posmod(x+z,2)
			_quad(vertices,colors,indices,x,z,palette[parity])
			_add_line(layer.grid,point(x,z),point(x+1,z));_add_line(layer.grid,point(x,z),point(x,z+1))
			_add_line(floor_grid,point(x,z),point(x+1,z));_add_line(floor_grid,point(x,z),point(x,z+1))
			if style=="warm_oak" and (x*7+z*13)%11==0:_add_line(floor_marks,point(x+.3,z+.4),point(x+.56,z+.4))
			if model.floor_style_at(cell+Vector2i.LEFT)=="":_add_line(layer.edges[parity],point(x,z),point(x,z+1))
			if model.floor_style_at(cell+Vector2i.RIGHT)=="":_add_line(layer.edges[parity],point(x+1,z),point(x+1,z+1))
			if model.floor_style_at(cell+Vector2i.UP)=="":_add_line(layer.edges[parity],point(x,z),point(x+1,z))
			if model.floor_style_at(cell+Vector2i.DOWN)=="":_add_line(layer.edges[parity],point(x,z+1),point(x+1,z+1))
	for style in layers:
		var layer=layers[style];var palette=floor_palette(str(style))
		for i in range(2):
			floor_edges[i].append_array(layer.edges[i])
			floor_strokes.append({"lines":layer.edges[i],"color":palette[i],"width":.7})
		floor_strokes.append({"lines":layer.grid,"color":floor_line(str(style)),"width":.65})
	floor_strokes.append({"lines":floor_marks,"color":Color(.69,.56,.35,.13),"width":.6})
	floor_mesh=_make_mesh(vertices,colors,indices)
	oak_mesh=_textured_mesh(oak_vertices,oak_uvs,oak_colors,oak_indices)
	floor_stroke_mesh=null
	floor_stroke_scale=-1.0
	_ordered_floor=null

func prepare_pavement_strokes(scale: float):
	assert(is_finite(scale) and scale>0.0)
	if pavement_stroke_mesh!=null and pavement_stroke_scale==scale:return
	var strokes := AAStrokes.new()
	for i in range(2):strokes.add_multiline(pavement_edges[i],PAVEMENT_COLORS[i],.7/scale)
	strokes.add_multiline(pavement_grid,Color("c7cbae"),.7/scale)
	pavement_stroke_mesh=strokes.make_mesh()
	pavement_stroke_scale=scale
	pavement_stroke_rebuilds+=1

func prepare_floor_strokes(scale: float):
	assert(is_finite(scale) and scale>0.0)
	if floor_stroke_mesh!=null and floor_stroke_scale==scale:return
	var strokes := AAStrokes.new()
	for batch in floor_strokes:strokes.add_multiline(batch.lines,batch.color,float(batch.width)/scale)
	floor_stroke_mesh=strokes.make_mesh()
	floor_stroke_scale=scale
	floor_stroke_rebuilds+=1

func _prepare_ordered_floor(scale: float) -> void:
	if _ordered_floor != null and _ordered_floor_scale == scale:
		return
	var strokes := AAStrokes.new()
	var half := PackedByteArray()
	half.resize(2)
	for batch in floor_strokes:
		# Compatibility's native AA primitives transport colors as binary16.
		# The indexed canvas command accepts floats, so match that boundary.
		var tint: Color = batch.color
		for channel in 4:
			half.encode_half(0, tint[channel])
			tint[channel] = half.decode_half(0)
		strokes.add_multiline(batch.lines, tint, float(batch.width) / scale)
	_ordered_floor = strokes
	_ordered_floor_scale = scale


func _can_draw_ordered_floor(artist) -> bool:
	if not _web_compatibility or not artist.has_method("draw_ordered_triangles"):
		return false
	if not artist.canvas_stream.active or not artist.use_native_object_nodes:
		return false
	if artist.native_draw_target != null or artist.material != null or artist.use_parent_material:
		return false
	# The native primitive quantizes after modulating its inherited color.
	var canvas: CanvasItem = artist
	while canvas != null:
		if canvas.modulate != Color.WHITE:
			return false
		canvas = canvas.get_parent_item()
	return artist.self_modulate == Color.WHITE


func _begin(artist) -> float:
	var scale: float=artist.tile.x/39.0
	artist.art_transform(artist.origin,0,Vector2.ONE*scale)
	return scale

func draw_pavement(artist):
	var scale := _begin(artist)
	preload("res://scripts/rendering/cafe_canvas_draw.gd").draw_mesh(artist,pavement_mesh,null)
	if use_stroke_mesh:
		prepare_pavement_strokes(scale)
		preload("res://scripts/rendering/cafe_canvas_draw.gd").draw_mesh(artist,pavement_stroke_mesh,null)
	else:
		for i in range(2):
			if not pavement_edges[i].is_empty():preload("res://scripts/rendering/cafe_canvas_draw.gd").draw_multiline(artist,pavement_edges[i],PAVEMENT_COLORS[i],.7/scale,true)
		preload("res://scripts/rendering/cafe_canvas_draw.gd").draw_multiline(artist,pavement_grid,Color("c7cbae"),.7/scale,true)
	artist.art_transform(Vector2.ZERO)

func draw_floor(artist):
	var scale := _begin(artist)
	if oak_material==null or floor_mesh.get_surface_count()>0:
		preload("res://scripts/rendering/cafe_canvas_draw.gd").draw_mesh(artist,floor_mesh,null)
	if oak_mesh!=null:
		preload("res://scripts/rendering/cafe_canvas_draw.gd").draw_mesh(artist,oak_mesh,oak_material)
	var stable_scale = scale == _last_floor_scale
	_last_floor_scale = scale
	if use_stroke_mesh:
		prepare_floor_strokes(scale)
		preload("res://scripts/rendering/cafe_canvas_draw.gd").draw_mesh(artist,floor_stroke_mesh,null)
	elif stable_scale and not floor_strokes.is_empty() and _can_draw_ordered_floor(artist):
		_prepare_ordered_floor(scale)
		artist.draw_ordered_triangles(_ordered_floor)
	else:
		for batch in floor_strokes:
			if not batch.lines.is_empty():preload("res://scripts/rendering/cafe_canvas_draw.gd").draw_multiline(artist,batch.lines,batch.color,float(batch.width)/scale,true)
	artist.art_transform(Vector2.ZERO)

func draw_oak_edit_grid(artist):
	if oak_edit_grid.is_empty():
		return
	var scale := _begin(artist)
	preload("res://scripts/rendering/cafe_canvas_draw.gd").draw_multiline(
		artist,oak_edit_grid,Color(.29,.33,.25,.62),1.15/scale,true)
	artist.art_transform(Vector2.ZERO)
