extends Node
## Keep command-line overrides local to the running storm.
var calendar
var preferences


func setup(driver):
	calendar = driver


func _ready():
	var menu = get_node_or_null("/root/QualityMenu")
	if menu == null: return
	preferences = menu.preferences()
	preferences.storm_options_changed.connect(_apply)
	_apply()


func _apply():
	var args = OS.get_cmdline_user_args()
	if not args.has("--dim") and not args.has("--reduced-flashes"):
		calendar.reduced = preferences.reduce_flashes
	if not Array(args).any(func(s):return s.begins_with("--thunder-volume=")):
		calendar.volume = preferences.thunder_volume
	if is_instance_valid(calendar.storm):
		calendar.storm.reduced_flashes = calendar.reduced
		calendar.storm.thunder_volume = calendar.volume
