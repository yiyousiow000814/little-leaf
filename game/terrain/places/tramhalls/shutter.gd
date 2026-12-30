extends StaticBody3D
## A roll-up door moves its bottom edge while the hood stays put.
## Never scale the physics body with the visual slats.
var pivot: Node3D
var closed_mid: Vector3
var full: float
var panel := BoxShape3D.new()
var previous := -1.

func attach(chunk: Node3D, gate: Array) -> void:
	pivot = chunk.get_child(-1)
	var across := Vector3(gate[4],0,gate[5])
	full = gate[7]
	closed_mid = Vector3(gate[1],gate[2]+full*.5,gate[3])-across.cross(Vector3.UP)*.084
	basis = Basis(across,Vector3.UP,across.cross(Vector3.UP))
	panel.size = Vector3(gate[6]-.026,full,.084)
	var collision := CollisionShape3D.new()
	collision.shape = panel
	add_child(collision)
	collision_layer = 16
	collision_mask = 0
	sync_panel()
	chunk.add_child(self)

func _physics_process(_delta: float) -> void:
	sync_panel()

func sync_panel() -> void:
	var fraction := pivot.scale.y
	if fraction == previous:return
	previous = fraction
	panel.size.y = full*fraction
	position = closed_mid+Vector3.UP*(full-panel.size.y)*.5
