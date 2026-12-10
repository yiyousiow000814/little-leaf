extends Resource
## Optional surface art for the existing game renderer. All logical shapes and
## anchors still come from the renderer and the model.
@export var oak: Texture2D
@export var lawn: Texture2D
@export var wall: Texture2D
@export var wall_half: Texture2D
@export var furniture: Texture2D
@export var heads: Texture2D
@export var oak_tree: Texture2D
@export var shrub: Texture2D
@export var joinery: Texture2D
@export var register: Texture2D
@export var attire: Texture2D
@export var cap_color := Color("d6bb8c")
@export var end_color := Color("8a7956")
@export var window_frame := Color("725139")

func draw_register(view: Node2D, point: Vector2, turn: int) -> bool:
	if register == null:
		return false
	const CELL := Vector2(344, 284)
	var source := Rect2(Vector2(turn % 2, turn / 2) * CELL, CELL)
	preload("res://scripts/rendering/cafe_canvas_draw.gd").draw_texture_rect_region(
		view, register, Rect2(point + Vector2(-43, -49), CELL / 4.0), source, view.col(Color.WHITE))
	return true

func draw_register_screen(view: Node2D, point: Vector2, turn: int) -> void:
	const CELL := Vector2(144, 108)
	var source := Rect2(Vector2(turn % 2, turn / 2) * CELL + Vector2(0,568), CELL)
	preload("res://scripts/rendering/cafe_canvas_draw.gd").draw_texture_rect_region(
		view, register, Rect2(point + Vector2(-18, -48), CELL / 4.0), source, view.col(Color.WHITE))

func draw_attire(view: Node2D, staff: bool, back: bool, profile: bool) -> void:
	if attire == null:
		return
	var direction := 2 if back else (1 if profile else 0)
	var source := Rect2(direction * 80, int(staff) * 80, 80, 80)
	preload("res://scripts/rendering/cafe_canvas_draw.gd").draw_texture_rect_region(
		view, attire, Rect2(-10, -28, 20, 20), source, view.col(Color.WHITE))
