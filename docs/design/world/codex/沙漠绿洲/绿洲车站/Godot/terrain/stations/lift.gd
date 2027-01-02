extends Node3D
## 车站电梯：两层，门在相邻的两面。轿厢、厅门、轿门、镜子都在这个节点下面，放进场景就能用。
## 自动模式：有人站到厅门前就来接，进去站好就关门开到另一层。要用按钮时把 automatic 关掉，调用 call_to(层)。
signal arrived(level)
@export var rise := 5.45          ## 两层的高差，米
@export var rope_top := 7.9          ## 缆绳挂的地方，离一楼地面多高
@export var automatic := true
@export var travel_time := 7.
@export var door_time := 1.5
@export var hold_time := 5.
enum {SHUT, OPENING, OPEN, CLOSING, MOVING}
var state := SHUT
var level := 0
var target := 0
var gap := 0.          # 0 关，1 全开
var clock := 0.
var start := 0.
var wait := [0., 0.]
var aboard := 0.
var leaves := [[], []]          # [楼层] -> [节点, 关着的位置, 滑开多少]
var eye: Camera3D
var view: SubViewport
@onready var car: AnimatableBody3D = $轿厢
@onready var glass: MeshInstance3D = get_node_or_null("轿厢/镜子")

func _ready():
	for n in find_children("*", "AnimatableBody3D", true, false):
		if n.has_meta("slide"):
			leaves[n.get_meta("level")].append([n, n.position, n.get_meta("slide")])
	for k in 2:          # 只有一边有门的轿厢：轿门两层都要开
		if not leaves[k].any(func(l): return l[0].get_parent() == car):
			leaves[k] += leaves[1 - k].filter(func(l): return l[0].get_parent() == car)

func call_to(floor_index: int):
	target = clampi(floor_index, 0, 1)
	if target == level:
		if state in [SHUT, CLOSING]:state = OPENING
		clock = 0.
	elif state == OPEN:
		state = CLOSING

func people(area: Area3D) -> int:
	var n := 0
	for b in area.get_overlapping_bodies():
		if b is CharacterBody3D:n += 1
	return n

func _physics_process(dt):
	var inside := people($轿厢/里面)
	var door := [people($厅门口_0), people($厅门口_1)]
	var gapway := people($轿厢/门缝_0) if level == 0 else people($轿厢/门缝_1)
	match state:
		SHUT:
			if target != level:_leave()
			elif automatic:
				if inside:
					aboard += dt
					if aboard > 1.:call_to(1 - level)
				else:
					for k in 2:
						wait[k] = wait[k] + dt if door[k] else 0.
						if wait[k] > .5:
							call_to(k)
							wait = [0., 0.]
							break
		OPENING:
			gap = minf(1., gap + dt / door_time)
			_doors()
			if gap >= 1.:
				state = OPEN
				clock = 0.
				aboard = 0.
		OPEN:
			clock += dt
			if gapway:
				clock = minf(clock, hold_time - 2.)
				aboard = 0.
			elif inside:
				aboard += dt
				if automatic and aboard > 1.5:
					target = 1 - level
					state = CLOSING
			if clock > hold_time:state = CLOSING
		CLOSING:
			if gapway:
				state = OPENING          # 有人或东西在门缝里，马上再打开
			else:
				gap = maxf(0., gap - dt / door_time)
				_doors()
				if gap <= 0.:
					state = SHUT
					if target != level:_leave()
		MOVING:
			clock += dt
			var t := clampf(clock / travel_time, 0., 1.)
			car.position.y = lerpf(start, rise * target, t * t * t * (t * (6. * t - 15.) + 10.))
			if has_node("缆绳"):$缆绳.scale.y = maxf(.01, (rope_top - 2.35 - car.position.y) / (rope_top - 2.35))
			if t >= 1.:
				level = target
				state = OPENING
				aboard = 0.
				arrived.emit(level)

func _leave():
	state = MOVING
	clock = 0.
	start = car.position.y

func _doors():
	var k := gap * gap * (3. - 2. * gap)
	for l in leaves[level]:l[0].position = l[1] + l[2] * k

# 镜子：人走近到 4 米以内、又在镜子前面，才开一个小画面真的照；别的时候用一张存好的图
func _process(_dt):
	if not glass:return          # 两边都有门的轿厢没有镜子
	var cam := get_viewport().get_camera_3d()
	if not cam:return
	var c := glass.global_position
	var n := glass.global_basis.z.normalized()
	var d := (cam.global_position - c).dot(n)
	var near := d > .06 and cam.global_position.distance_squared_to(c) < 16.
	if near and not view:
		view = SubViewport.new()
		view.size = Vector2i(456, 360)
		view.positional_shadow_atlas_size = 0
		view.mesh_lod_threshold = 3.
		view.world_3d = get_world_3d()
		add_child(view)
		eye = Camera3D.new()
		eye.cull_mask = cam.cull_mask & ~(1 << 19)          # 第 20 层留给镜子自己
		view.add_child(eye)
		glass.material_override.set_shader_parameter("view", view.get_texture())
	elif not near and view:
		glass.material_override.set_shader_parameter("live", 0.)
		view.queue_free()
		view = null
		eye = null
	if not view:return
	var at := cam.global_position - n * d * 2.
	eye.global_transform = Transform3D(Basis(Vector3.UP.cross(-n), Vector3.UP, -n), at)
	var s: Vector2 = glass.mesh.size
	var off := (c - at) * eye.global_basis
	eye.set_frustum(s.y, Vector2(off.x, off.y), d, 90.)
	glass.material_override.set_shader_parameter("live", 1.)
