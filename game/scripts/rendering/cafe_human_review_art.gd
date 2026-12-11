extends Resource
## Opt-in capability sample. Existing motion owns every joint and contact.
@export var texture: Texture2D
@export var cell_size := 128
@export var native_pixels := false
@export var head_width := 28.0

func role_index(role: String) -> int:
	if role=="chef":return 0
	if role=="customer":return 2
	return 1

func ink(role: int) -> Color:
	return [Color("c78358"),Color("a96d50"),Color("e3aa83")][role]

func _draw(view: Node2D, destination: Rect2, row: int, column: int, tint:=Color.WHITE) -> void:
	var point := Vector2(column,row)*cell_size
	var source := Rect2(point,Vector2.ONE*cell_size)
	if native_pixels:
		var dimensions := destination.size.round()
		if row>=6:dimensions=[Vector2(5,13),Vector2(6,12),Vector2(8,4)][column]
		source=Rect2(point+Vector2(2,2),dimensions)
	preload("res://scripts/rendering/cafe_canvas_draw.gd").draw_texture_rect_region(
		view,texture,destination,source,view.col(tint))

func head(view: Node2D, at: Vector2, role: int, facing: int) -> void:
	_draw(view,Rect2(at+Vector2(-head_width*.5,-54),Vector2(head_width,26)),role,facing)

func torso(view: Node2D, at: Vector2, role: int, facing: int) -> void:
	_draw(view,Rect2(at+Vector2(-11,-31),Vector2(22,22)),role+3,facing)

func limb(view: Node2D, start: Vector2, finish: Vector2, role: int, leg: bool, far: bool) -> void:
	var axis := finish-start
	if axis.length_squared()<.001:return
	var original: Transform2D = view._art_transform
	view._set_art_matrix(original * Transform2D(axis.angle()-PI/2.0,start))
	var width := 5.6 if leg else 5.0
	_draw(view,Rect2(-width*.5,-1.0,width,axis.length()+2.4),role+6,int(leg),
		Color("ded3c7") if far else Color.WHITE)
	view._set_art_matrix(original)

func shoe(view: Node2D, at: Vector2, axis: Vector2, role: int, far: bool) -> void:
	var original: Transform2D = view._art_transform
	view._set_art_matrix(original * Transform2D(axis.angle(),at))
	_draw(view,Rect2(-3.8,-2.2,7.6,4.4),role+6,2,Color("ded3c7") if far else Color.WHITE)
	view._set_art_matrix(original)
