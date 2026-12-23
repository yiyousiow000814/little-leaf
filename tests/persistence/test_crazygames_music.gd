extends SceneTree
const Music=preload("res://scripts/platform/crazygames_music.gd")
class ControlledMusic extends Music:
	var clock=1000
	var start_error=OK
	var visible_bytes=0
	func _received_bytes()->int:return visible_bytes
	var last_request:HTTPRequest
	var reported_warnings=[]
	func _report_warning(message:String):reported_warnings.append(message)
	func _now_msec()->int:return clock
	func _start_request()->Error:
		last_request=request
		return request.request("http://127.0.0.1:1/music.pck") if start_error==OK else start_error
class Settings extends RefCounted:
	var applied=0
	func _apply_buses():applied+=1
class Owner extends Node:
	var setups=0
	var audio_players={}
	var music_catalog_ready=false
	var settings_controls=Settings.new()
	func _setup_music():
		setups+=1
		music_catalog_ready=true
		for state in ["service","busy","decorate"]:
			var player=AudioStreamPlayer.new();add_child(player)
			audio_players[state]=player
func watchdog_cases():
	var owner=Owner.new();root.add_child(owner)
	var m=ControlledMusic.new(owner);m.begin()
	var token=m.attempt_token
	var hard=m.window_deadline
	for n in range(1,9):
		m.clock+=20000;m.visible_bytes+=16384
		m._check_progress(token)
		check(m.request!=null and m.attempts==1 and m.last_progress_msec==m.clock and m.window_deadline==hard,"continuous transfer survives 30 seconds without moving the absolute deadline "+str(n))
	m.clock=m.last_progress_msec+29999;m._check_progress(token)
	check(m.request!=null,"idle transfer remains active at 29999 ms")
	m.clock+=1;m._check_progress(token)
	check(m.request==null and not m.requested and m.attempts==1,"idle transfer stopped at 30000 ms even after progress")
	var failed_clock=m.clock
	for i in range(8):m.clock+=600;m._check_progress(token)
	check(m.attempts==1 and m.request==null,"idle timer never launches an automatic retry")
	m.clock=failed_clock+5000;m.visible_bytes=0;m.begin()
	var second=m.request
	check(m.attempts==2 and m.window_deadline==hard+5000 and is_equal_approx(second.timeout,m.remaining_msec/1000.0),"new foreground retry retains only unspent request budget; backoff costs no transfer time")
	m._loaded(HTTPRequest.RESULT_SUCCESS,200,[],PackedByteArray(),token)
	check(m.request==second and owner.setups==0,"late completion from a retired attempt cannot detach or mount")
	m._check_progress(token)
	check(m.request==second,"obsolete watchdog cannot touch the new request")
	var current=m.attempt_token
	hard=m.window_deadline
	while m.clock+10000<hard:
		m.clock+=10000;m.visible_bytes+=1;m._check_progress(current)
	m.clock=hard-1;m.visible_bytes+=1;m._check_progress(current)
	check(m.request==second,"progress valid one millisecond before overall budget ends")
	m.clock=hard;m.visible_bytes+=1;m._check_progress(current)
	check(m.remaining_msec==0 and m.request==null and owner.setups==0,"even continuous new bytes cannot reset the absolute deadline")
	m.clock+=10000;m.begin()
	check(m.attempts==2 and m.request==null,"no third try after the shared budget")
	owner.free();m=null
	owner=Owner.new();root.add_child(owner);m=ControlledMusic.new(owner);m.begin()
	m.clock+=30001;m.visible_bytes=8192
	m.request.request_completed.emit(HTTPRequest.RESULT_SUCCESS,200,[],PackedByteArray())
	check(m.request==null and owner.setups==0,"completion on resume after idle expiry cannot mount")
	m.clock+=5000;m.begin();current=m.attempt_token
	owner.queue_free();m._check_progress(current);m._loaded(HTTPRequest.RESULT_SUCCESS,200,[],PackedByteArray(),current)
	check(m.request!=null and owner.setups==0,"queued-for-delete scene cannot publish or detach a new owner")
	await process_frame
	check(not is_instance_valid(m.request),"scene teardown removes monitor and transfer")
	m=null
	owner=Owner.new();root.add_child(owner);m=ControlledMusic.new(owner);m.begin()
	owner.process_mode=Node.PROCESS_MODE_DISABLED
	m.clock+=86400000;m.visible_bytes=8192;m._check_progress(m.attempt_token)
	check(m.request==null and m.remaining_msec==210000 and owner.setups==0,"suspended overnight: late progress cannot mount; only 30 seconds charged to the idle attempt")
	m.clock+=5000;m.begin()
	check(m.attempts==1 and m.request==null,"explicit call cannot retry while still hidden")
	owner.process_mode=Node.PROCESS_MODE_INHERIT;m.begin()
	check(m.attempts==2 and is_equal_approx(m.request.timeout,210.0),"returning next day starts only an eligible foreground retry using remaining budget")
	m._failed("Background music could not load");m.clock+=86400000;m.begin()
	check(m.request!=null and m.attempts==3 and m.remaining_msec==210000,"time when no request exists does not silently ban the final foreground retry")
	owner.free();m=null
func scene_reentry_case():
	var owner=Owner.new();root.add_child(owner)
	var m=ControlledMusic.new(owner);m.begin()
	var old=m.request;var token=m.attempt_token
	root.remove_child(owner)
	check(m.request==null and not m.requested,"removal retires the live transfer even if the owner is kept")
	root.add_child(owner);m.begin()
	check(m.request==null and m.attempts==1,"re-added scene does not immediately restart a retired transfer")
	m.clock+=5000;m.begin()
	var fresh=m.request
	m._loaded(HTTPRequest.RESULT_SUCCESS,200,[],PackedByteArray(),token);m._check_progress(token)
	check(m.request==fresh and owner.setups==0,"old completion cannot publish in a re-added live scene")
	await process_frame
	check(not is_instance_valid(old),"obsolete request and its timer are actually freed")
	owner.free();m=null
var checks=0
var failures=[]
func check(ok:bool,label:String):
	checks+=1
	if not ok:failures.append(label)
func _init():call_deferred("run")
func run():
	await watchdog_cases()
	await scene_reentry_case()
	var owner=Owner.new();root.add_child(owner)
	var music=ControlledMusic.new(owner)
	music.begin()
	var first=music.request
	check(first!=null and owner.get_child_count()==1,"one active owned HTTPRequest")
	check(first.timeout==240.0 and Music.IDLE_TIMEOUT_MSEC==30000 and not first.accept_gzip,"bounded download preserves browser decoding")
	for i in range(100):music.begin()
	check(music.request==first and music.attempts==1,"foreground frames never duplicate active request")
	first.request_completed.emit(HTTPRequest.RESULT_CANT_CONNECT,0,PackedStringArray(),PackedByteArray())
	check(music.request==null and owner.get_child_count()==0 and not music.requested,"network failure releases ownership and enables recovery")
	await process_frame
	check(not is_instance_valid(first),"failed HTTPRequest is physically freed")
	for i in range(100):music.begin()
	music.clock=5999;music.begin()
	check(music.attempts==1 and music.request==null,"no retry before five-second deadline")
	music.clock=6000;music.begin()
	var second=music.request
	check(second!=null and music.attempts==2,"next eligible foreground call retries once")
	second.request_completed.emit(HTTPRequest.RESULT_SUCCESS,503,PackedStringArray(),PackedByteArray())
	check(not music.requested and music.request==null,"HTTP failure remains recoverable")
	await process_frame
	check(not is_instance_valid(second),"HTTP error request is physically freed")
	music.clock=11000
	check(owner.get_child_count()==0 and music.attempts==2,"time alone starts no background retry")
	music.begin()
	var third=music.request
	third.request_completed.emit(HTTPRequest.RESULT_TIMEOUT,0,PackedStringArray(),PackedByteArray())
	await process_frame
	check(not is_instance_valid(third),"timed-out request is physically freed")
	music.clock=1000000
	for i in range(100):music.begin()
	check(music.attempts==3 and music.request==null and owner.get_child_count()==0,"three-attempt cap prevents unbounded failure retries")
	check(music.reported_warnings==["Background music could not load; gameplay and saves remain available","Background music could not load; gameplay and saves remain available","Background music could not load; gameplay and saves remain available"],"network/HTTP/timeout preserve all three exact warning diagnostics")
	owner.free();music=null

	# A controlled start rejection has no completion signal to clean up.
	owner=Owner.new();root.add_child(owner);music=ControlledMusic.new(owner)
	music.start_error=ERR_CANT_CONNECT;music.begin()
	var start_rejected=music.last_request
	check(not music.requested and music.request==null and owner.get_child_count()==0,"immediate start error detaches request")
	await process_frame
	check(not is_instance_valid(start_rejected),"start-rejected request is physically freed")
	music.clock+=5000;music.start_error=OK;music.begin()
	check(music.request!=null and music.attempts==2,"start error permits delayed foreground retry")
	check(music.reported_warnings==["Background music could not start loading; gameplay and saves remain available"],"immediate start rejection preserves exact warning diagnostic")
	var interrupted=music.request
	owner.free();music=null
	check(not is_instance_valid(interrupted),"scene teardown frees in-flight request")

	# A generated pack exercises the actual write/mount path without game assets.
	var marker="user://music-test-marker.txt"
	var file=FileAccess.open(marker,FileAccess.WRITE);file.store_string("synthetic music recovery fixture");file.close()
	var pack=PCKPacker.new()
	check(pack.pck_start("user://music-test.pck")==OK,"synthetic pack starts")
	check(pack.add_file("res://music-test-marker.txt",marker)==OK and pack.flush()==OK,"synthetic pack generated")
	var body=FileAccess.get_file_as_bytes("user://music-test.pck")
	owner=Owner.new();root.add_child(owner);music=ControlledMusic.new(owner);music.begin()
	var rejected=music.request
	rejected.request_completed.emit(HTTPRequest.RESULT_SUCCESS,200,PackedStringArray(),PackedByteArray())
	check(not music.requested and owner.setups==0,"unreadable package permits retry without players")
	await process_frame
	check(not is_instance_valid(rejected),"unreadable-package request is freed")
	music.clock+=5000;music.begin()
	var successful=music.request
	successful.request_completed.emit(HTTPRequest.RESULT_SUCCESS,200,PackedStringArray(),body)
	await process_frame
	check(not is_instance_valid(successful) and music.request==null,"successful request is freed")
	check(owner.setups==1 and owner.audio_players.size()==3 and owner.get_child_count()==3,"recovery sets up exactly three owned music players")
	check(owner.settings_controls.applied==1,"recovery reapplies current bus preferences once")
	check(FileAccess.get_file_as_string("res://music-test-marker.txt")=="synthetic music recovery fixture","actual generated pack mounted")
	music.clock=1000000
	for i in range(100):music.begin()
	check(music.requested and music.attempts==2 and owner.setups==1 and owner.get_child_count()==3,"success never retries or duplicates players")
	check(music.reported_warnings==["Background music package could not be opened; gameplay and saves remain available"],"unreadable pack preserves exact warning diagnostic")
	var players=owner.audio_players.values();owner.free();music=null
	for player in players:check(not is_instance_valid(player),"scene teardown frees owned music player")
	print("CRAZYGAMES_MUSIC_RESULT "+JSON.stringify({"checks":checks,"failures":failures,"fixture":"synthetic pack and HTTPRequest completion signals","listening_acceptance":false}))
	quit(0 if failures.is_empty() else 1)
