extends RefCounted
signal storm_options_changed
const Feedback=preload("res://scripts/audio/cafe_feedback_sfx.gd")
const MusicCatalog=preload("res://scripts/ui/cafe_music_catalog.gd")
const SaveProfiles=preload("res://scripts/persistence/cafe_save_profiles.gd")
const CloudSettings=preload("res://scripts/persistence/cafe_cloud_settings.gd")
var cloud_settings
const WebPreferences=preload("res://scripts/persistence/cafe_web_preferences.gd")
var web_preferences
var preference_storage_note:Label
# Compact live controls; preferences are independent of restaurant progress.
var game
var panel:PanelContainer
var header:HBoxContainer
var close_button:Button
var music_track=MusicCatalog.AUTOMATIC
var bgm_enabled=true
var sfx_enabled=true
var bgm_volume=70.0
var sfx_volume=55.0
var config_path="user://little_leaf_settings.cfg"
var persist_enabled=true
var progress_profile=""
var loaded_preferences_source=""
var last_seen_update_version=""
var frame_rate=60
var fullscreen=false
var vsync=true
var reduce_flashes=false
var thunder_volume=1.
var quality
var preferences=ConfigFile.new()
var performance_prompted=false
var frame_rate_choice:OptionButton
var show_stats=false
var stats_toggle:Button
var preference_timer:Timer
var preferences_dirty=false
var audio_rows={}
var sfx_player:AudioStreamPlayer
var native_sfx_voices: Array[AudioStreamPlayer] = []
var world_sources:Dictionary = {}
var effects={}
func _init(owner_game=null,profile=""):
	game=owner_game;progress_profile=profile
	persist_enabled=not _review_mode()
	_ensure_bus("BGM");_ensure_bus("SFX")
	load_preferences()
func _ensure_bus(name:String):
	if AudioServer.get_bus_index(name)<0:
		# Godot 4.6 Web Sample playback misorders add_bus(-1)'s JS bus array.
		# Growing the count appends consistently in both the engine and Web mixer,
		# so SFX's mute/volume can never address the Master output by mistake.
		var index=AudioServer.bus_count
		AudioServer.set_bus_count(index+1)
		AudioServer.set_bus_name(index,name)
func load_preferences():
	var cfg=ConfigFile.new()
	var source=config_path
	var loaded=false
	if OS.has_feature("web") and config_path=="user://little_leaf_settings.cfg":
		web_preferences=WebPreferences.new()
		loaded=web_preferences.load_into(cfg)
		source="browser-preferences:"+web_preferences.source
	else:
		if config_path=="user://little_leaf_settings.cfg":
			var existing=SaveProfiles.first_existing(SaveProfiles.settings_candidates(progress_profile))
			if existing!="":source=existing
		loaded=cfg.load(source)==OK
	loaded_preferences_source=source
	preferences=cfg
	var tree=Engine.get_main_loop()
	if tree is SceneTree:quality=tree.root.get_node_or_null("Quality")
	if quality!=null:
		if cfg.has_section("graphics") and not _forced_quality():quality.load_from(cfg)
		quality.writer=save_preferences
	music_track=MusicCatalog.normalize_selection(cfg.get_value("audio","music_track",MusicCatalog.AUTOMATIC))
	if loaded:
		bgm_enabled=bool(cfg.get_value("audio","bgm_enabled",true))
		sfx_enabled=bool(cfg.get_value("audio","sfx_enabled",true))
		bgm_volume=clampf(float(cfg.get_value("audio","bgm_volume",70)),0,100)
		sfx_volume=clampf(float(cfg.get_value("audio","sfx_volume",55)),0,100)
		frame_rate=_valid_rate(cfg.get_value("display","frame_rate",60))
		fullscreen=bool(cfg.get_value("display","fullscreen",false))
		vsync=bool(cfg.get_value("display","vsync",true))
		performance_prompted=bool(cfg.get_value("graphics","prompted",false))
		var stored_stats=cfg.get_value("display","show_stats",false)
		show_stats=stored_stats if stored_stats is bool else false
		var seen=cfg.get_value("updates","last_seen_version","")
		last_seen_update_version=seen if seen is String else ""
	var weather=cfg
	var migrate=false
	if config_path=="user://little_leaf_settings.cfg" and not cfg.has_section("weather") and FileAccess.file_exists("user://thunder.cfg"):
		var old=ConfigFile.new()
		if old.load("user://thunder.cfg")==OK and old.has_section("weather"):
			weather=old
			migrate=loaded or not FileAccess.file_exists(config_path)
	reduce_flashes=bool(weather.get_value("weather","reduce",false))
	thunder_volume=clampf(float(weather.get_value("weather","volume",1.)),0.,1.)
	var automated=game==null and (_capture() or "--script" in OS.get_cmdline_args())
	if not automated:Engine.max_fps=frame_rate
	if DisplayServer.get_name()!="headless" and not OS.has_feature("web") and not _review_mode() and not automated:
		if cfg.has_section_key("display","fullscreen"):_apply_fullscreen()
		if cfg.has_section_key("display","vsync"):_apply_vsync()
	elif OS.has_feature("web"):fullscreen=is_fullscreen()
	_apply_buses()
	if migrate:save_preferences()
func _forced_quality()->bool:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--quality=") or arg.begins_with("--ground="):return true
	return false
func _capture()->bool:
	var args=OS.get_cmdline_user_args()
	var engine_args=OS.get_cmdline_args()
	return "--film" in args or "--scout" in args or "--fixed-fps" in engine_args or "--max-fps" in engine_args or "--write-movie" in engine_args
func _review_mode()->bool:
	var args=OS.get_cmdline_user_args()
	return "--visual-qa" in args or "--fresh-review" in args or "--review-checkpoint" in args
func _preferences_writes_allowed()->bool:
	return persist_enabled and not _review_mode() and (not _capture() if game==null else not bool(game.save_writes_suppressed))
func save_preferences()->bool:
	if not _preferences_writes_allowed():return false
	# Keep unknown sections and the original browser owner, including when
	# saving from a standalone world which has no cafe progress profile.
	var cfg=preferences
	if quality!=null and not _forced_quality():quality.store_to(cfg)
	if performance_prompted:cfg.set_value("graphics","prompted",true)
	cfg.set_value("weather","reduce",reduce_flashes)
	cfg.set_value("weather","volume",thunder_volume)
	cfg.set_value("display","fullscreen",fullscreen)
	if not OS.has_feature("web"):cfg.set_value("display","vsync",vsync)
	cfg.set_value("audio","music_track",music_track)
	cfg.set_value("audio","bgm_enabled",bgm_enabled);cfg.set_value("audio","sfx_enabled",sfx_enabled)
	cfg.set_value("audio","bgm_volume",bgm_volume);cfg.set_value("audio","sfx_volume",sfx_volume)
	# Legacy preferences may contain 2x. Playback is always normal speed;
	# canonicalize only on an ordinary permitted preference save.
	cfg.set_value("play","speed",1)
	cfg.set_value("display","frame_rate",frame_rate)
	cfg.set_value("display","show_stats",show_stats)
	cfg.set_value("updates","last_seen_version",last_seen_update_version)
	if OS.has_feature("web") and config_path=="user://little_leaf_settings.cfg":
		var saved=web_preferences!=null and web_preferences.save_from(cfg)
		_sync_preference_storage_notice()
		return saved
	return cfg.save(config_path)==OK
func mark_update_notes_seen(version:String)->bool:
	version=version.strip_edges()
	if version=="" or not _preferences_writes_allowed():return false
	if last_seen_update_version==version:return true
	var previous=last_seen_update_version
	last_seen_update_version=version
	if save_preferences():return true
	last_seen_update_version=previous
	return false
func _apply_buses():
	for kind in ["BGM","SFX"]:
		var index=AudioServer.get_bus_index(kind)
		var value=bgm_volume if kind=="BGM" else sfx_volume
		var enabled=bgm_enabled if kind=="BGM" else sfx_enabled
		AudioServer.set_bus_mute(index,not enabled or value<=0)
		AudioServer.set_bus_volume_db(index,linear_to_db(maxf(.0001,value/100)))
func setup_audio():
	for player in game.audio_players.values():player.bus="BGM"
	# Each overlapping sound needs independent gain, including on Web.
	for index in range(4):
		var voice := AudioStreamPlayer.new()
		voice.bus="SFX"
		game.add_child(voice)
		native_sfx_voices.append(voice)
	sfx_player=native_sfx_voices[0]
	for kind in ["click","place","coin"]:effects[kind]=_make_effect(kind)
	game.music_enabled=bgm_enabled
	if not bgm_enabled:
		for player in game.audio_players.values():player.stop()
	_apply_buses()
func _make_effect(kind:String) -> AudioStreamWAV:
	var rate=22050
	var seconds=.045 if kind=="click" else (.09 if kind=="place" else .18)
	var length=int(rate*seconds)
	var bytes=PackedByteArray();bytes.resize(length*2)
	for i in range(length):
		var t=float(i)/rate;var u=t/seconds
		var hz=610.0 if kind=="click" else (430.0+180*u if kind=="place" else (880.0 if u<.45 else 1174.7))
		var envelope=sin(minf(1,u*9)*PI/2)*pow(1-u,2)
		var value=sin(t*TAU*hz)*envelope*.12
		bytes.encode_s16(i*2,int(value*32767))
	var stream=AudioStreamWAV.new();stream.format=AudioStreamWAV.FORMAT_16_BITS;stream.mix_rate=rate;stream.stereo=false;stream.data=bytes
	return stream
func update_world_sfx():
	if world_sources.is_empty():return
	for voice in world_sources.keys():
		if not voice.playing:
			world_sources.erase(voice)
			continue
		var source=world_sources[voice]
		var gain=Feedback.gain(game.illustration,source.at,source.height)
		if gain<=0:
			voice.stop()
			world_sources.erase(voice)
		else:
			voice.volume_db=source.level+linear_to_db(gain)

func play_sfx(kind="click",at:Vector2=Vector2.INF,height:float=0.0):
	if not sfx_enabled or sfx_volume<=0 or not is_instance_valid(sfx_player):return
	if not effects.has(kind):return
	var gain=Feedback.gain(game.illustration,at,height) if at.is_finite() else 1.0
	if gain<=0:return
	var free_voice: AudioStreamPlayer
	var playing_click: AudioStreamPlayer
	for voice in native_sfx_voices:
		if not voice.playing:
			if free_voice==null:free_voice=voice
		elif voice.stream==effects["click"]:playing_click=voice
	# Incidental clicks cannot interrupt a longer transaction cue.
	if kind=="click" and playing_click!=null:return
	var target := free_voice if free_voice!=null else (playing_click if kind!="click" else null)
	if target!=null:
		var level:float=Feedback.LEVEL_DB.get(kind,0.0)
		if at.is_finite():world_sources[target]={"at":at,"height":height,"level":level}
		else:world_sources.erase(target)
		target.volume_db=level+linear_to_db(gain)
		target.stream=effects[kind]
		target.play()
func frame_rates()->Array:
	return [30,60] if OS.has_feature("web") else [30,60,120,0]
func _valid_rate(value)->int:
	return value if value is int and value in frame_rates() else 60
func set_frame_rate(value:int):
	frame_rate=_valid_rate(value)
	Engine.max_fps=frame_rate
	sync();save_preferences()
func is_fullscreen()->bool:
	if DisplayServer.get_name()=="headless":return fullscreen
	return DisplayServer.window_get_mode() in [DisplayServer.WINDOW_MODE_FULLSCREEN,DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN]
func _apply_fullscreen():
	if DisplayServer.get_name()!="headless" and is_fullscreen()!=fullscreen:
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if fullscreen else DisplayServer.WINDOW_MODE_WINDOWED)
func set_fullscreen(value:bool):
	fullscreen=value
	_apply_fullscreen()
	save_preferences()
func _apply_vsync():
	if not OS.has_feature("web") and DisplayServer.get_name()!="headless":
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED if vsync else DisplayServer.VSYNC_DISABLED)
func set_vsync(value:bool):
	vsync=value
	_apply_vsync()
	save_preferences()
func set_reduce_flashes(value:bool):
	reduce_flashes=value
	storm_options_changed.emit()
	save_preferences()
func set_thunder_volume(value:float):
	thunder_volume=clampf(value,0.,1.)
	storm_options_changed.emit()
	queue_preferences_save()
func open_graphics():
	var menu=game.get_node_or_null("/root/QualityMenu")
	if menu!=null:menu.open(self)
func set_music_track(value:Variant):
	music_track=MusicCatalog.normalize_selection(value)
	if game!=null:game._apply_music_selection()
	sync();save_preferences()
func set_show_stats(value:bool):
	show_stats=value;sync()
	if game!=null:game._update_ui()
	save_preferences()
func set_audio_enabled(kind:String,value:bool):
	if kind=="BGM":
		bgm_enabled=value;game.set_music_enabled(value)
	else:sfx_enabled=value
	_apply_buses();sync();save_preferences()
func set_audio_volume(kind:String,value:float):
	if kind=="BGM":bgm_volume=clampf(value,0,100)
	else:sfx_volume=clampf(value,0,100)
	_apply_buses();sync();queue_preferences_save()
func queue_preferences_save():
	preferences_dirty=true
	if is_instance_valid(preference_timer):preference_timer.start()
	else:flush_preferences()
func flush_preferences():
	if not preferences_dirty:return
	if is_instance_valid(preference_timer):preference_timer.stop()
	if save_preferences():preferences_dirty=false
func _rail(color:Color) -> StyleBoxFlat:
	var rail=StyleBoxFlat.new();rail.bg_color=color;rail.set_corner_radius_all(3);rail.content_margin_top=3;rail.content_margin_bottom=3;return rail
func _thumb() -> Texture2D:
	var img=Image.new()
	img.load_svg_from_string('<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16"><circle cx="8" cy="8" r="6" fill="#78916c" stroke="#f5efd8" stroke-width="2"/></svg>')
	return ImageTexture.create_from_image(img)
func set_wide_audio(wide:bool):
	audio_rows.SFX.slider.custom_minimum_size.y=44 if wide else 22

func build() -> PanelContainer:
	preference_timer=Timer.new();preference_timer.one_shot=true;preference_timer.wait_time=.2
	game.add_child(preference_timer);preference_timer.timeout.connect(flush_preferences)
	panel=PanelContainer.new()
	panel.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	panel.offset_left=-352;panel.offset_right=-22;panel.offset_top=88;panel.offset_bottom=480
	panel.custom_minimum_size=Vector2(330,0)
	panel.add_theme_stylebox_override("panel",game._style(Color("f8f2df"),Color("d9dcc4"),15))
	var box=VBoxContainer.new();box.add_theme_constant_override("separation",11);panel.add_child(box)
	header=HBoxContainer.new();box.add_child(header)
	var heading=game.label("Settings",21,Color("4d6d56"));heading.size_flags_horizontal=Control.SIZE_EXPAND_FILL;header.add_child(heading)
	close_button=game.button("X",dismiss);close_button.name="CloseSettings";close_button.accessibility_name="Close Settings";close_button.tooltip_text="Close Settings"
	close_button.custom_minimum_size=Vector2(44,44);header.add_child(close_button)
	_build_sound_effects(box)
	var graphics=game.button("画面" if TranslationServer.get_locale().begins_with("zh") else "Graphics",open_graphics)
	graphics.name="Graphics"
	graphics.custom_minimum_size.y=44
	box.add_child(graphics)
	var frames=HBoxContainer.new();box.add_child(frames)
	var frame_title=game.label("Frame rate",15);frame_title.size_flags_horizontal=Control.SIZE_EXPAND_FILL;frames.add_child(frame_title)
	frame_rate_choice=OptionButton.new();frame_rate_choice.add_item("30 FPS",30);frame_rate_choice.add_item("60 FPS",60)
	if not OS.has_feature("web"):
		frame_rate_choice.add_item("120 FPS",120)
		frame_rate_choice.add_item("不限" if TranslationServer.get_locale().begins_with("zh") else "Unlimited",0)
	frame_rate_choice.custom_minimum_size=Vector2(112,44);frame_rate_choice.alignment=HORIZONTAL_ALIGNMENT_CENTER
	frame_rate_choice.add_theme_constant_override("h_separation",8);frames.add_child(frame_rate_choice)
	frame_rate_choice.resized.connect(_center_frame_rate_content)
	frame_rate_choice.theme_changed.connect(_center_frame_rate_content)
	frame_rate_choice.item_selected.connect(func(index):set_frame_rate(frame_rate_choice.get_item_id(index));_center_frame_rate_content())
	preference_storage_note=game.label("Changes are saved automatically",11,Color("8b937b"))
	preference_storage_note.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	box.add_child(preference_storage_note)
	cloud_settings=CloudSettings.new(game)
	var cloud_box=cloud_settings.build()
	if cloud_box!=null:box.add_child(cloud_box)
	sync();panel.hide();return panel
func build_stats_row() -> HBoxContainer:
	var row=HBoxContainer.new();row.add_theme_constant_override("separation",8)
	var title=game.label("Show stats",15);title.size_flags_horizontal=Control.SIZE_EXPAND_FILL;row.add_child(title)
	stats_toggle=game.button("Off",func():set_show_stats(not show_stats));stats_toggle.toggle_mode=true
	stats_toggle.custom_minimum_size=Vector2(60,44);stats_toggle.accessibility_name="Show stats";stats_toggle.tooltip_text="Display live FPS"
	row.add_child(stats_toggle);sync();return row
func _build_sound_effects(group:VBoxContainer):
	var row=HBoxContainer.new();group.add_child(row)
	var title=game.label("Sound effects",15)
	title.size_flags_horizontal=Control.SIZE_EXPAND_FILL;row.add_child(title)
	var toggle=game.button("On",func():set_audio_enabled("SFX",not sfx_enabled))
	toggle.custom_minimum_size=Vector2(60,32);toggle.toggle_mode=true
	toggle.add_theme_stylebox_override("pressed",game._style(Color("4f7056"),Color.TRANSPARENT,9))
	toggle.add_theme_color_override("font_pressed_color",Color("fff3d8"))
	row.add_child(toggle)
	var volumes=HBoxContainer.new();volumes.add_theme_constant_override("separation",10);group.add_child(volumes)
	var slider=HSlider.new();slider.min_value=0;slider.max_value=100;slider.step=1;slider.size_flags_horizontal=Control.SIZE_EXPAND_FILL;slider.custom_minimum_size.y=22
	slider.add_theme_stylebox_override("slider",_rail(Color("d9ddc6")))
	slider.add_theme_stylebox_override("grabber_area",_rail(Color("99ad83")))
	var thumb=_thumb();slider.add_theme_icon_override("grabber",thumb);slider.add_theme_icon_override("grabber_highlight",thumb)
	volumes.add_child(slider)
	var value=game.label("",13,Color("758368"));value.custom_minimum_size.x=42;value.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT;volumes.add_child(value)
	audio_rows["SFX"]={"toggle":toggle,"slider":slider,"value":value}
	slider.value_changed.connect(func(v):set_audio_volume("SFX",v))
	slider.drag_ended.connect(func(_changed):flush_preferences())

func dismiss():
	flush_preferences();panel.hide()
func build_play_controls() -> HBoxContainer:
	var controls=HBoxContainer.new();controls.add_theme_constant_override("separation",5)
	game.pause_button=game.button("Pause",func():game.paused=not game.paused;sync();game._update_ui())
	game.pause_button.custom_minimum_size=Vector2(74,42);game.pause_button.tooltip_text="Pause or resume service"
	controls.add_child(game.pause_button)
	sync();return controls
func _center_frame_rate_content():
	if not is_instance_valid(frame_rate_choice):return
	# Center the selected label and native chevron as one group. Godot already
	# reserves the arrow width + h_separation beside centered Button text.
	var font=frame_rate_choice.get_theme_font("font")
	var text_width=font.get_string_size(frame_rate_choice.text,HORIZONTAL_ALIGNMENT_LEFT,-1,frame_rate_choice.get_theme_font_size("font_size")).x
	var arrow_width=frame_rate_choice.get_theme_icon("arrow").get_width()
	var gap=frame_rate_choice.get_theme_constant("h_separation")
	var inset=maxi(12,roundi((frame_rate_choice.size.x-text_width-arrow_width-gap)*.5))
	if frame_rate_choice.get_theme_constant("arrow_margin")!=inset:frame_rate_choice.add_theme_constant_override("arrow_margin",inset)
func _sync_preference_storage_notice():
	if not is_instance_valid(preference_storage_note):return
	preference_storage_note.text="Changes are saved automatically" if web_preferences==null or web_preferences.last_error=="" else "Preferences not saved · "+web_preferences.last_error
	preference_storage_note.visible=web_preferences!=null and web_preferences.last_error!=""
func sync():
	if game==null:return
	_sync_preference_storage_notice()
	if cloud_settings!=null:cloud_settings.sync()
	if is_instance_valid(stats_toggle):
		stats_toggle.text="On" if show_stats else "Off";stats_toggle.set_pressed_no_signal(show_stats)
		stats_toggle.accessibility_description="Live FPS display on" if show_stats else "Live FPS display off"
	if is_instance_valid(frame_rate_choice):
		var selected=frame_rate_choice.get_item_index(frame_rate)
		if frame_rate_choice.selected!=selected:
			frame_rate_choice.select(selected);_center_frame_rate_content()
	if is_instance_valid(game.pause_button):game.pause_button.text="Resume" if game.paused else "Pause"
	if audio_rows.has("SFX"):
		var row=audio_rows.SFX;var enabled=sfx_enabled;var volume=sfx_volume
		row.toggle.text="On" if enabled else "Off";row.toggle.set_pressed_no_signal(enabled)
		row.slider.set_value_no_signal(volume);row.value.text="%d%%"%int(volume)
