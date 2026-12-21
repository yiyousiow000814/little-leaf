extends Node
## Detached CPU work only. In a normal launch _ready is later than the main scene load.
## No SceneTree, texture, gameplay, user storage or renderer calls from a worker.
const Job=preload("res://scripts/rendering/startup_image_job.gd")
static var current_owner:=0
var registered:=false
var traffic
var details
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
func _exit_tree():_retire()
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
