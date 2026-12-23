extends RefCounted
## Lossless background music pack, requested only after real gameplay begins.
const MAX_ATTEMPTS=3
const RETRY_DELAY_MSEC=5000
const IDLE_TIMEOUT_MSEC=30000
const TOTAL_WINDOW_MSEC=240000
const WATCH_INTERVAL_SEC=0.25
var requested=false
var attempts=0
var retry_at_msec=0
var window_deadline=-1
var remaining_msec=TOTAL_WINDOW_MSEC
var attempt_started=-1
var last_progress_msec=0
var last_bytes=0
var attempt_token=0
var game
var request:HTTPRequest
func _init(owner):game=owner
func begin():
	# Main calls this only during playable foreground gameplay. Never schedule
	# background work, or turn a failed download into a request every frame.
	if requested or attempts>=MAX_ATTEMPTS or remaining_msec<=0:return
	if not is_instance_valid(game) or game.is_queued_for_deletion() or not game.is_inside_tree() or not game.can_process():return
	var now=_now_msec()
	if now<retry_at_msec:return
	attempt_started=now
	window_deadline=now+remaining_msec
	requested=true
	attempts+=1
	request=HTTPRequest.new();game.add_child(request)
	attempt_token+=1
	last_progress_msec=now
	last_bytes=0
	# One active budget spans all attempts, excluding periods with no transfer.
	# This attempt has an absolute deadline that progress never extends.
	request.timeout=float(window_deadline-now)/1000.0
	# Browser fetch already decodes Content-Encoding; avoid Godot double decoding.
	request.accept_gzip=false
	request.request_completed.connect(_loaded.bind(attempt_token))
	request.tree_exiting.connect(_request_exiting.bind(attempt_token),CONNECT_ONE_SHOT)
	var watch=Timer.new()
	watch.wait_time=WATCH_INTERVAL_SEC
	watch.ignore_time_scale=true
	watch.process_mode=Node.PROCESS_MODE_ALWAYS
	request.add_child(watch)
	watch.timeout.connect(_check_progress.bind(attempt_token))
	watch.start()
	if _start_request()!=OK:
		_failed("Background music could not start loading")
func _owned(token:int)->bool:
	return token==attempt_token and is_instance_valid(request) and is_instance_valid(game) and request.get_parent()==game and game.is_inside_tree() and not game.is_queued_for_deletion()
func _received_bytes()->int:return request.get_downloaded_bytes()
func _expired(now:int)->bool:
	return now>=mini(window_deadline,last_progress_msec+IDLE_TIMEOUT_MSEC)
func _spend_budget():
	if attempt_started<0:return
	# A suspended event loop may report expiry much later. Charge only to the
	# first actual deadline; time after expiry cannot credit or exhaust a retry.
	var stopped=mini(_now_msec(),mini(window_deadline,last_progress_msec+IDLE_TIMEOUT_MSEC))
	remaining_msec=maxi(0,remaining_msec-maxi(0,stopped-attempt_started))
	attempt_started=-1
func _check_progress(token:int):
	if not _owned(token):return
	var now=_now_msec()
	# A suspended scene cannot re-arm an expired watch with a late sample.
	if _expired(now):
		_failed("Background music could not load");return
	var n=_received_bytes()
	if n>last_bytes:
		last_bytes=n
		last_progress_msec=now
func _now_msec()->int:return Time.get_ticks_msec()
func _start_request()->Error:
	var url=str(JavaScriptBridge.eval('new URL("music.pck",location.href).href'))
	return request.request(url)
func _request_exiting(token:int):
	if token!=attempt_token or not is_instance_valid(request):return
	_spend_budget()
	var retired=request
	request=null
	requested=false
	retry_at_msec=_now_msec()+RETRY_DELAY_MSEC
	retired.cancel_request()
	retired.queue_free()
func _release_request():
	if not is_instance_valid(request):return
	_spend_budget()
	var retired=request
	request=null
	retired.cancel_request()
	game.remove_child(retired)
	retired.queue_free()
func _failed(message:String):
	_release_request()
	requested=false
	retry_at_msec=_now_msec()+RETRY_DELAY_MSEC
	_report_warning(message+"; gameplay and saves remain available")
func _report_warning(message:String):
	push_warning(message)
func _loaded(result:int,code:int,_headers:PackedStringArray,body:PackedByteArray,token:int):
	if not _owned(token):return
	if _expired(_now_msec()):
		_failed("Background music could not load");return
	_release_request()
	if result!=HTTPRequest.RESULT_SUCCESS or code!=200:
		_failed("Background music could not load");return
	DirAccess.make_dir_recursive_absolute("/tmp")
	var path="/tmp/little_leaf_cg_music.pck"
	var file=FileAccess.open(path,FileAccess.WRITE)
	if file==null:
		_failed("Background music package could not be saved");return
	file.store_buffer(body);file.flush()
	var write_error=file.get_error();file.close()
	if write_error!=OK:
		_failed("Background music package could not be saved");return
	if not ProjectSettings.load_resource_pack(path):
		_failed("Background music package could not be opened");return
	game._setup_music()
	# Preserve current preferences; do not create a second SFX player.
	game.settings_controls._apply_buses()

	JavaScriptBridge.eval("globalThis.LittleLeafPlatform.musicReady="+str(game.music_catalog_ready))
