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
@export var wardrobe: Texture2D
@export var rabbit: Texture2D
@export var human: Resource
@export var tableware: Texture2D
@export var wall_art: Texture2D
@export var garden: Texture2D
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

func draw_apron(view: Node2D, back: bool, profile: bool) -> void:
	var direction := 2 if back else (1 if profile else 0)
	var source := Rect2(direction * 80, 0, 80, 80)
	preload("res://scripts/rendering/cafe_canvas_draw.gd").draw_texture_rect_region(
		view, attire, Rect2(-10, -28, 20, 20), source, view.col(Color.WHITE))

func _sprite(view: Node2D, texture: Texture2D, at: Rect2, source: Rect2, tint: Color) -> void:
	preload("res://scripts/rendering/cafe_canvas_draw.gd").draw_texture_rect_region(
		view, texture, at, source, view.col(tint))

func _wardrobe_cell(column: int, row: int) -> Rect2:
	return Rect2(column * 128, row * 128, 128, 128)

func draw_torso(view: Node2D, origin: Vector2, species: int, cloth: String, back: bool, profile: bool) -> void:
	var direction := 2 if back else (1 if profile else 0)
	var tint := Color(cloth).lerp(Color("fff6da"),.28)
	_sprite(view,wardrobe,Rect2(origin+Vector2(-13,-32),Vector2(26,25)),_wardrobe_cell(direction,species),tint)

func draw_limb(view: Node2D, start: Vector2, finish: Vector2, strength: float, tint: Color, leg: bool) -> void:
	var axis := finish-start
	if axis.length_squared()<.0001:
		return
	var saved: Transform2D = view._art_transform
	view._set_art_matrix(saved * Transform2D(axis.angle(),start))
	_sprite(view,wardrobe,Rect2(-strength*.5,-strength*.5,axis.length()+strength,strength),
		_wardrobe_cell(3,int(leg)),tint.lightened(.12))
	view._set_art_matrix(saved)

func draw_shoe(view: Node2D, center: Vector2, axis: Vector2, back: bool, near: bool) -> void:
	var saved: Transform2D = view._art_transform
	view._set_art_matrix(saved * Transform2D(axis.angle(),center))
	_sprite(view,wardrobe,Rect2(-4,-2.3,8.25,4.6),_wardrobe_cell(4,int(back)),
		Color.WHITE if near else Color("d8d1bf"))
	view._set_art_matrix(saved)

func draw_plate(view: Node2D, center: Vector2, amount: float, dirty: bool) -> void:
	var serving := 4 if dirty or is_zero_approx(amount) else (5 if amount<0.0 else clampi(floori((1.0-amount)*4.0),0,3))
	_sprite(view,tableware,Rect2(center+Vector2(-16,-8),Vector2(32,18)),Rect2(serving*128,0,128,72),Color.WHITE)

func draw_glass(view: Node2D, bottom: Vector2, amount: float, shadow: bool) -> void:
	var full := amount>=.999
	var slot := int(full)+2*int(shadow)
	_sprite(view,tableware,Rect2(bottom+Vector2(-6,-12),Vector2(12,15)),Rect2(slot*48,72,48,60),Color.WHITE)
	if amount>.01 and not full:
		var surface := -.8-5.8*amount
		var width := 2.3+.55*amount
		view.rounded_poly([bottom+Vector2(-width,surface),bottom+Vector2(width,surface),
			bottom+Vector2(2.2,-.8),bottom+Vector2(-2.2,-.8)],.5,"d79a4e")
		view.ellipse(bottom+Vector2(0,surface),Vector2(width,1.05),"f1ba74")

# Painted parts use the existing character-local anchors. The silhouette
# overlaps the upper limb, so a planted sprite reads as a short animal paw.
func rabbit_face(back: bool, profile: bool) -> int:
	return (2 if profile else 3) if back else (1 if profile else 0)

func draw_rabbit_head(view: Node2D, at: Vector2, back: bool, profile: bool) -> void:
	_sprite(view, rabbit, Rect2(at + Vector2(-18,-51),Vector2(36,27)),
		_wardrobe_cell(rabbit_face(back,profile),0), Color.WHITE)

func draw_rabbit_body(view: Node2D, at: Vector2, uniform: bool, back: bool, profile: bool) -> void:
	_sprite(view, rabbit, Rect2(at + Vector2(-13,-30),Vector2(26,26)),
		_wardrobe_cell(rabbit_face(back,profile),2 if uniform else 1), Color.WHITE)

func draw_rabbit_paw(view: Node2D, shoulder: Vector2, contact: Vector2, leg: bool, dark: bool) -> void:
	var axis := contact - shoulder
	if axis.length_squared() < .0001:
		return
	var saved: Transform2D = view._art_transform
	view._set_art_matrix(saved * Transform2D(axis.angle() - PI/2.0,shoulder))
	var width := 9.0 if leg else 6.6
	_sprite(view,rabbit,Rect2(-width*.5,0,width,axis.length()+1.4),
		_wardrobe_cell(int(leg),3), Color("cbbb9f") if dark else Color.WHITE)
	view._set_art_matrix(saved)

func draw_rabbit_foot(view: Node2D, at: Vector2, axis: Vector2, near: bool) -> void:
	var saved: Transform2D = view._art_transform
	view._set_art_matrix(saved * Transform2D(axis.angle(),at))
	_sprite(view,rabbit,Rect2(-4.5,-2.4,9,4.8),_wardrobe_cell(2,3),
		Color.WHITE if near else Color("cbbb9f"))
	view._set_art_matrix(saved)

func draw_rabbit_tail(view: Node2D, at: Vector2) -> void:
	_sprite(view,rabbit,Rect2(at + Vector2(-4,-4),Vector2(8,8)),
		_wardrobe_cell(3,3), Color.WHITE)
