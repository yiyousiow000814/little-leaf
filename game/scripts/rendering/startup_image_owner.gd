extends Node
## Detached CPU work only. In a normal launch _ready is later than the main scene load.
## No SceneTree, texture, gameplay, user storage or renderer calls from a worker.
const Job=preload("res://scripts/rendering/startup_image_job.gd")
static var current_owner:=0
var registered:=false
var traffic
var details

# Optional, native-only reuse of existing imported textures and bit masks.
# Neither the original Water installer nor the startup-readiness gate
# waits for this speculative cache fill.
const WATER_STARTUP_RES := "res://assets/cache/native_white_water_startup.tres"
const WATER_STARTUP_FLAG := "--prepare-water-startup"
var _water_prefetch_pending:=false

static func water_prefetch_allowed(editor:bool,web:bool,threads:bool,args:PackedStringArray)->bool:
	return not editor and not web and threads and WATER_STARTUP_FLAG in args

func _ready():
	set_process(false)
	if not water_prefetch_allowed(Engine.is_editor_hint(),OS.has_feature("web"),OS.has_feature("threads"),OS.get_cmdline_user_args()):return
	if get_tree().root.get_node_or_null(^"BootArtPreparation")!=self:return
	if not ResourceLoader.exists(WATER_STARTUP_RES,"Resource"):return
	_water_prefetch_pending=ResourceLoader.load_threaded_request(WATER_STARTUP_RES,"Resource",false,ResourceLoader.CACHE_MODE_REUSE)==OK
	set_process(_water_prefetch_pending)

func _process(_delta):
	var status:=ResourceLoader.load_threaded_get_status(WATER_STARTUP_RES)
	if status==ResourceLoader.THREAD_LOAD_IN_PROGRESS:return
	set_process(false)
	_finish_water_prefetch(status)

func _finish_water_prefetch(status:int):
	if not _water_prefetch_pending:return
	_water_prefetch_pending=false
	if status==ResourceLoader.THREAD_LOAD_LOADED or status==ResourceLoader.THREAD_LOAD_IN_PROGRESS:
		# Only teardown accepts IN_PROGRESS. During normal processing the
		# artist acquires its original resources without waiting on this job.
		var _completed:=ResourceLoader.load_threaded_get(WATER_STARTUP_RES)

func _init():
	if Engine.is_editor_hint() or not OS.has_feature("threads"):return
	if not ProjectSettings.get_setting("little_leaf/startup/prepare_images",false):return
	if current_owner!=0:return
	current_owner=get_instance_id()
	registered=true
	traffic=Job.new()
	traffic.expected=str(ProjectSettings.get_setting("little_leaf/render/traffic_sha256",""))
	traffic.start(true)
func has_traffic()->bool:return registered and traffic!=null
func take_traffic(bank,expected)->bool:
	if not has_traffic() or not expected is String:return false
	var work=traffic;traffic=null
	var ok:bool=work.join() and work.expected==expected and bank.install_traffic(work.pack,work.pages)
	work.drop()
	if ok and ProjectSettings.get_setting("little_leaf/startup/prepare_stove_details",false):
		details=Job.new()
		details.start(false)
	return ok
func take_stove_parts()->Array:
	if details==null:return []
	var work=details;details=null
	if not work.join():return []
	var parts:Array=work.parts
	work.parts=[]
	return parts
func _exit_tree():
	# A fast exit can reach ResourceLoader shutdown before the optional
	# group finishes. Do not let it outlive its owning boot node.
	if _water_prefetch_pending:
		_finish_water_prefetch(ResourceLoader.load_threaded_get_status(WATER_STARTUP_RES))
	_retire()
func _notification(what):
	if what==NOTIFICATION_PREDELETE:_retire()
func _retire():
	if not registered:return
	registered=false
	if current_owner==get_instance_id():current_owner=0
	for job in [traffic,details]:
		if job!=null:job.stop()
	for job in [traffic,details]:
		if job!=null:job.join();job.drop()
	traffic=null;details=null
