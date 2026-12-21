extends Node2D
## Use the exact working rig and its neutral body pose in the staff panel.
const Cast=preload("res://scripts/rendering/live_cast.gd")
# Rigs, materials and expression state belong to each card; only this raw
# authored pose is shared. Keep the lazy load off the closed-panel path.
static var _rest: Dictionary = {}

static func portrait_rest() -> Dictionary:
	if _rest.is_empty():
		_rest = Cast.new(false).clips.idle0[0][1]
		_rest.make_read_only()
	return _rest

var staff_role="chef"
var member_id=0
var backdrop=Color("dce9d5")
var rig
func _ready():
	material=preload("res://scripts/rendering/cafe_shape_2d.gd").viewport_blend()
	texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR
func set_member(index:int):
	member_id=index
	queue_redraw()
func _draw():
	draw_circle(Vector2(0,-37),33,backdrop)
	if rig==null:
		rig=Cast.Rig.new()
		if not rig.setup(self,member_id,staff_role):return
		rig.apply("idle0",portrait_rest(),.75,0,0,false,0,[])
	draw_texture_rect(rig.view.get_texture(),Rect2(-Cast.Rig.PIVOT*.72,Cast.Rig.REGION.size*.72),false)
