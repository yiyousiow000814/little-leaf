extends RefCounted
## Compact player opened by a placed record_player. Main owns all audio.
const Catalog=preload("res://scripts/ui/cafe_music_catalog.gd")
const INK=Color("554631")
const MUTED=Color("75644f")
const CREAM=Color("fff3d8")
const WIDTH=356
const POLL_SECONDS=.25

class SpeakerMark extends Control:
 var muted=false
 func _draw():
  draw_set_transform(size/2,0,Vector2.ONE)
  var c=Vector2.ZERO;var ink=Color("554631")
  draw_colored_polygon(PackedVector2Array([c+Vector2(-9,-4),c+Vector2(-5,-4),c+Vector2(1,-9),c+Vector2(1,9),c+Vector2(-5,4),c+Vector2(-9,4)]),ink)
  if muted:draw_line(c+Vector2(5,-5),c+Vector2(12,5),ink,2,true);draw_line(c+Vector2(12,-5),c+Vector2(5,5),ink,2,true)
  else:
   draw_arc(c+Vector2(1,0),6,-.8,.8,14,ink,1.8,true)
   draw_arc(c+Vector2(1,0),10,-.8,.8,16,ink,1.8,true)
 func _notification(what):
  if what==NOTIFICATION_RESIZED:queue_redraw()

class ControlMark extends Control:
 var glyph="play"
 var ink=Color("554631")
 func _draw():
  draw_set_transform(size/2,0,Vector2.ONE)
  var c=Vector2.ZERO
  match glyph:
   "expand","collapse":
    var dy=3 if glyph=="expand" else -3
    draw_polyline(PackedVector2Array([Vector2(-5,-dy),Vector2(0,dy),Vector2(5,-dy)]),ink,2,true)
   "close":
    draw_line(c+Vector2(-6,-6),c+Vector2(6,6),ink,2.4,true)
    draw_line(c+Vector2(6,-6),c+Vector2(-6,6),ink,2.4,true)
   "play":draw_colored_polygon(PackedVector2Array([c+Vector2(-4.5,-8),c+Vector2(8,0),c+Vector2(-4.5,8)]),ink)
   "pause":
    draw_rect(Rect2(c+Vector2(-6,-8),Vector2(4,16)),ink)
    draw_rect(Rect2(c+Vector2(2,-8),Vector2(4,16)),ink)
   "previous", "next":
    var direction=-1.0 if glyph=="previous" else 1.0
    draw_colored_polygon(PackedVector2Array([c+Vector2(-6*direction,-7),c+Vector2(4*direction,0),c+Vector2(-6*direction,7)]),ink)
    draw_line(c+Vector2(7*direction,-7),c+Vector2(7*direction,7),ink,2.4,true)
 func set_glyph(value:String,color:Color):
  if glyph==value and ink==color:return
  glyph=value;ink=color;queue_redraw()
 func _notification(what):
  if what==NOTIFICATION_RESIZED:queue_redraw()

var compact_ref:WeakRef
var compact:
 get:return compact_ref.get_ref()
var game:
 get:return compact.game if compact!=null else null
var panel:PanelContainer
var song_button:Button
var now_playing:Label
var arrow:ControlMark
var automatic_button:Button
var close_button:Button
var context_label:Label
var timeline:HBoxContainer
var elapsed_label:Label
var duration_label:Label
var progress_slider:HSlider
var previous_button:Button
var play_button:Button
var play_mark:ControlMark
var next_button:Button
var mute_button:Button
var speaker_mark:SpeakerMark
var volume_slider:HSlider
var volume_value:Label
var library:VBoxContainer
var scroll:ScrollContainer
var group_note:Label
var family_cards:Dictionary={}
var family_choices:Dictionary={}
var rows:Dictionary={}
var track_buttons:Dictionary={}
var poll_timer:Timer
var device_id:=-1
var fit_queued=false
var last_layout:Array=[]
var seeking=false
var last_state:Array=[]
var last_playback:Array=[]
var snapshot:Dictionary={}

func _init(owner):compact_ref=weakref(owner)

func setup():
 if is_instance_valid(panel):return
 panel=compact._panel()
 panel.name="MusicPanel"
 compact.hud.theme_panel(panel,false,14)
 var body=VBoxContainer.new()
 body.add_theme_constant_override("separation",0)
 panel.add_child(body)
 var header=HBoxContainer.new()
 header.add_theme_constant_override("separation",6)
 body.add_child(header)
 song_button=_button("",_toggle_library)
 song_button.name="ChooseSong"
 song_button.size_flags_horizontal=Control.SIZE_EXPAND_FILL
 _quiet(song_button)
 header.add_child(song_button)
 var title=HBoxContainer.new()
 title.mouse_filter=Control.MOUSE_FILTER_IGNORE
 title.add_theme_constant_override("separation",6)
 song_button.add_child(title)
 title.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
 title.offset_left=5
 title.offset_right=-5
 var leaf=TextureRect.new()
 leaf.texture=preload("res://assets/ui/music_pearlwood/selected_song_leaves_r25.svg")
 leaf.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
 leaf.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
 leaf.custom_minimum_size=Vector2(23,24)
 leaf.mouse_filter=Control.MOUSE_FILTER_IGNORE
 title.add_child(leaf)
 now_playing=_label("",17,INK)
 now_playing.add_theme_font_override("font",compact.hud.font_bold)
 now_playing.size_flags_horizontal=Control.SIZE_EXPAND_FILL
 now_playing.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
 title.add_child(now_playing)
 arrow=ControlMark.new()
 arrow.glyph="expand"
 arrow.mouse_filter=Control.MOUSE_FILTER_IGNORE
 arrow.custom_minimum_size.x=14
 title.add_child(arrow)
 automatic_button=_button("Auto",_select.bind(Catalog.AUTOMATIC))
 automatic_button.name="AutomaticMusic"
 automatic_button.custom_minimum_size.x=58
 automatic_button.toggle_mode=true
 automatic_button.accessibility_name="Automatic music"
 automatic_button.tooltip_text="Match the music to café activity"
 header.add_child(automatic_button)
 close_button=_icon(header,"CloseMusic","Close music","close",dismiss)
 _quiet(close_button)
 context_label=_label("",12,MUTED)
 context_label.size_flags_horizontal=Control.SIZE_EXPAND_FILL
 context_label.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
 context_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
 context_label.hide()
 body.add_child(context_label)
 _build_library(body)
 _build_controls(body)
 poll_timer=Timer.new();poll_timer.name="VisibleMusicProgress";poll_timer.wait_time=POLL_SECONDS
 panel.add_child(poll_timer);poll_timer.timeout.connect(_poll_playback)
 game.get_viewport().size_changed.connect(_queue_layout);body.minimum_size_changed.connect(_queue_layout)
 panel.visibility_changed.connect(_visibility_changed);panel.tree_exiting.connect(_release_viewport_connection);panel.hide()

func _label(words:String,font_size:int,color:Color)->Label:
 var label=game.label(words,font_size,color)
 label.mouse_filter=Control.MOUSE_FILTER_IGNORE
 label.size_flags_vertical=Control.SIZE_SHRINK_CENTER
 return label

func _surface(color:Color,border:Color=Color.TRANSPARENT,padding:float=10)->StyleBoxFlat:
 var style=StyleBoxFlat.new();style.bg_color=color;style.border_color=border
 style.set_corner_radius_all(10);style.set_border_width_all(1)
 for side in [SIDE_LEFT,SIDE_TOP,SIDE_RIGHT,SIDE_BOTTOM]:style.set_content_margin(side,padding)
 return style

func _face(padding:float=4,tint:Color=Color.WHITE,sage=false)->StyleBoxTexture:
 # Reuse the original shallow painted bevel; no cast shadow, extra decoration,
 # new raster asset or per-frame drawing. All ink stays inside the control rect.
 var style=compact.hud.texture_style("green_face" if sage else "cream_face",14,tint)
 for side in [SIDE_LEFT,SIDE_TOP,SIDE_RIGHT,SIDE_BOTTOM]:style.set_content_margin(side,padding)
 return style

func _button(words:String,callback:Callable,accent=false)->Button:
 var button=game.button(words,callback);button.custom_minimum_size=Vector2(44,44)
 button.size_flags_horizontal=Control.SIZE_SHRINK_CENTER;button.add_theme_font_override("font",compact.hud.font_bold)
 button.add_theme_font_size_override("font_size",14)
 button.add_theme_stylebox_override("normal",_face(4,Color.WHITE,accent))
 button.add_theme_stylebox_override("hover",_face(4,Color(1.04,1.04,1.01),accent))
 button.add_theme_stylebox_override("pressed",_face(4,Color.WHITE,true))
 button.add_theme_stylebox_override("hover_pressed",_face(4,Color(1.04,1.04,1.01),true))
 button.add_theme_stylebox_override("disabled",_face(4,Color(.88,.88,.85)))
 var focus=_surface(Color.TRANSPARENT,Color("927948a0"),0);focus.set_border_width_all(2);button.add_theme_stylebox_override("focus",focus)
 for state in ["font_color","font_hover_color","font_focus_color"]:button.add_theme_color_override(state,CREAM if accent else INK)
 for state in ["font_pressed_color","font_hover_pressed_color"]:button.add_theme_color_override(state,CREAM)
 button.add_theme_color_override("font_disabled_color",Color("857a65"))
 return button

func _quiet(button:Button):
 var clear=StyleBoxEmpty.new()
 button.add_theme_stylebox_override("normal",clear)
 button.add_theme_stylebox_override("hover",_surface(Color("eadebd"),Color.TRANSPARENT,0))
 button.add_theme_stylebox_override("pressed",_surface(Color("dfd1ae"),Color.TRANSPARENT,0))

func _icon(parent:Control,id:String,description:String,glyph:String,callback:Callable,accent=false)->Button:
 var button=_button("",callback,accent)
 button.name=id
 button.accessibility_name=description
 button.tooltip_text=description
 parent.add_child(button)
 if not glyph.is_empty():
  var mark=_control_mark(button,glyph,CREAM if accent else INK)
  if accent:play_mark=mark
 return button

func _control_mark(button:Button,glyph:String,ink:Color)->ControlMark:
 var mark=ControlMark.new();mark.name="MusicControl_"+glyph;mark.glyph=glyph;mark.ink=ink
 mark.mouse_filter=Control.MOUSE_FILTER_IGNORE;button.add_child(mark);mark.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
 return mark

func _build_controls(body:VBoxContainer):
 timeline=HBoxContainer.new()
 timeline.add_theme_constant_override("separation",6)
 body.add_child(timeline)
 elapsed_label=_label("0:00",12,MUTED)
 elapsed_label.custom_minimum_size.x=31
 timeline.add_child(elapsed_label)
 progress_slider=_slider("Playback position")
 progress_slider.name="MusicPosition"
 progress_slider.step=.1
 timeline.add_child(progress_slider)
 progress_slider.drag_started.connect(func():seeking=true)
 progress_slider.drag_ended.connect(_seek_finished)
 progress_slider.value_changed.connect(_seek_changed)
 duration_label=_label("--:--",12,MUTED)
 duration_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
 duration_label.custom_minimum_size.x=31
 timeline.add_child(duration_label)
 var controls=HBoxContainer.new()
 controls.add_theme_constant_override("separation",4)
 body.add_child(controls)
 previous_button=_icon(controls,"PreviousMusic","Previous song","previous",_step.bind(-1))
 play_button=_icon(controls,"PlayPauseMusic","Play music","play",_toggle_pause,true)
 play_button.custom_minimum_size.x=52
 next_button=_icon(controls,"NextMusic","Next song","next",_step.bind(1))
 mute_button=_icon(controls,"MusicEnabled","Mute music","",_toggle_mute)
 _quiet(mute_button)
 speaker_mark=SpeakerMark.new()
 speaker_mark.mouse_filter=Control.MOUSE_FILTER_IGNORE
 mute_button.add_child(speaker_mark)
 speaker_mark.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
 volume_slider=_slider("Background music volume")
 volume_slider.name="MusicVolume"
 controls.add_child(volume_slider)
 volume_value=_label("",12,MUTED)
 volume_value.custom_minimum_size.x=34
 volume_value.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
 controls.add_child(volume_value)
 volume_slider.value_changed.connect(_set_volume)
 volume_slider.drag_ended.connect(func(_changed):game.settings_controls.flush_preferences())

func _build_library(body:VBoxContainer):
 library=VBoxContainer.new()
 library.hide()
 body.add_child(library)
 scroll=ScrollContainer.new()
 scroll.scroll_deadzone=12
 scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
 scroll.follow_focus=true
 scroll.accessibility_name="Choose a song"
 compact.hud.theme_scroll(scroll)
 library.add_child(scroll)
 var list=VBoxContainer.new()
 list.size_flags_horizontal=Control.SIZE_EXPAND_FILL
 list.add_theme_constant_override("separation",1)
 scroll.add_child(list)
 var editions=VBoxContainer.new()
 library.add_child(editions)
 for family in Catalog.families():
  var song=_button(family.title,_choose_family.bind(family.id))
  song.size_flags_horizontal=Control.SIZE_EXPAND_FILL
  song.alignment=HORIZONTAL_ALIGNMENT_LEFT
  song.toggle_mode=true
  song.mouse_filter=Control.MOUSE_FILTER_PASS
  song.action_mode=BaseButton.ACTION_MODE_BUTTON_RELEASE
  for state in ["normal","hover","pressed","hover_pressed"]:
   var color=Color("d9e3c8") if "pressed" in state else Color("ede1c7") if state=="hover" else Color.TRANSPARENT
   song.add_theme_stylebox_override(state,_surface(color,Color.TRANSPARENT,9))
   song.add_theme_color_override("font_"+state+"_color",INK)
  list.add_child(song)
  var versions=HBoxContainer.new()
  versions.hide()
  editions.add_child(versions)
  family_cards[family.id]={"button":song,"versions":versions,"tracks":family.variants}
  for entry in family.variants:
   var id=str(entry.id)
   var button=_button(Catalog.edition_label(id),_select.bind(id))
   button.size_flags_horizontal=Control.SIZE_EXPAND_FILL
   button.add_theme_font_size_override("font_size",12)
   button.set_meta("music_track_id",id)
   button.toggle_mode=true
   button.disabled=not entry.selectable
   button.accessibility_name=family.title+", "+Catalog.edition_label(id)
   button.tooltip_text=Catalog.PREMIUM_TOOLTIP if entry.group==Catalog.PREMIUM else button.accessibility_name
   versions.add_child(button)
   track_buttons[id]=button
   rows[id]={"button":button,"selectable":entry.selectable,"group":entry.group}
 group_note=_label("Premium is free now · fees planned",11,MUTED)
 group_note.tooltip_text=Catalog.PREMIUM_TOOLTIP
 group_note.accessibility_description=Catalog.PREMIUM_TOOLTIP
 group_note.mouse_filter=Control.MOUSE_FILTER_PASS
 group_note.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
 library.add_child(group_note)

func _toggle_library():
 library.visible=not library.visible
 arrow.set_glyph("collapse" if library.visible else "expand",INK)
 layout()
 if library.visible:_reveal_selection.call_deferred()

func _reveal_selection():
 if not is_instance_valid(scroll) or not scroll.is_visible_in_tree():return
 for card in family_cards.values():
  if card.button.button_pressed:
   scroll.ensure_control_visible(card.button)
   return

func _choose_family(id:String):
 var card:Dictionary=family_cards[id]
 var selected=str(game.settings_controls.music_track)
 if Catalog.family_id(selected)==id:
  card.button.set_pressed_no_signal(true);return
 var choice=str(family_choices.get(id,""))
 if choice.is_empty():
  for entry in card.tracks:
   if entry.get("selectable",true):choice=entry.id;break
 if not choice.is_empty():_select(choice)

func _slider(purpose:String)->HSlider:
 var slider=HSlider.new();slider.min_value=0;slider.max_value=100;slider.step=1
 slider.custom_minimum_size=Vector2(44,44);slider.size_flags_horizontal=Control.SIZE_EXPAND_FILL;slider.size_flags_vertical=Control.SIZE_SHRINK_CENTER;slider.accessibility_name=purpose;slider.tooltip_text=purpose
 var settings=game.settings_controls
 slider.add_theme_stylebox_override("slider",settings._rail(Color("c9cfb6")));slider.add_theme_stylebox_override("grabber_area",settings._rail(Color("71865e")))
 var thumb=settings._thumb();slider.add_theme_icon_override("grabber",thumb);slider.add_theme_icon_override("grabber_highlight",thumb)
 return slider
func _select(id:String):
 if id!=Catalog.AUTOMATIC:
  var entry=Catalog.track(id)
  if entry.is_empty() or not entry.get("selectable",true):return
 if game.settings_controls.music_track!=id:game.settings_controls.set_music_track(id)
 last_state.clear();sync()
func _toggle_mute():
 game.settings_controls.set_audio_enabled("BGM",not game.settings_controls.bgm_enabled)
 last_state.clear();sync()

func _set_volume(value:float):
 game.settings_controls.set_audio_volume("BGM",value)
 last_state.clear();sync()

func _step(direction:int):
 game.step_music_transport(direction);last_state.clear();sync()

func _toggle_pause():
 game.set_music_transport_paused(not bool(snapshot.get("paused",false)))
 _poll_playback()

func _seek_changed(value:float):
 if seeking:elapsed_label.text=_time(value)
 else:
  game.seek_music_transport(value);_poll_playback()

func _seek_finished(changed:bool):
 var was_seeking=seeking;seeking=false
 if changed and was_seeking and snapshot.get("seekable",false):game.seek_music_transport(progress_slider.value)
 _poll_playback()

func _time(seconds:float)->String:
 var whole=maxi(0,int(seconds))
 return "%d:%02d"%[whole/60,whole%60]


func sync():
 if not is_instance_valid(panel) or not panel.is_visible_in_tree():return
 var settings=game.settings_controls
 var state=[settings.music_track,settings.bgm_enabled,settings.bgm_volume,game.music_state,game.editing,game.browser_suspended,game.music_catalog_ready]
 if state==last_state:return
 last_state=state
 automatic_button.set_pressed_no_signal(settings.music_track==Catalog.AUTOMATIC)
 automatic_button.add_theme_color_override("font_focus_color",CREAM if settings.music_track==Catalog.AUTOMATIC else INK)
 automatic_button.accessibility_name="Automatic music"+(", selected" if settings.music_track==Catalog.AUTOMATIC else "")
 speaker_mark.muted=not settings.bgm_enabled;speaker_mark.queue_redraw()
 mute_button.accessibility_name="Background music "+("on; mute" if settings.bgm_enabled else "off; unmute");mute_button.tooltip_text=mute_button.accessibility_name
 volume_slider.set_value_no_signal(settings.bgm_volume);volume_value.text="%d%%"%int(settings.bgm_volume)
 volume_slider.tooltip_text="Background music volume: "+volume_value.text
 last_playback.clear();_poll_playback()

func _poll_playback():
 if compact==null or not is_instance_valid(panel) or not panel.is_visible_in_tree():return
 if not _placed(device_id):
  dismiss()
  return
 snapshot=game.music_transport_snapshot()
 if seeking and not snapshot.get("seekable",false):seeking=false
 var duration=float(snapshot.get("duration",0));var position=float(snapshot.get("position",0))
 if not seeking:
  # A shorter duration may clamp the previous value. That is a display refresh,
  # never a user seek on the newly selected recording.
  progress_slider.set_block_signals(true)
  progress_slider.max_value=maxf(1,duration);progress_slider.set_value_no_signal(position)
  progress_slider.set_block_signals(false);elapsed_label.text=_time(position)
 duration_label.text=_time(duration) if duration>0 else "--:--";progress_slider.editable=bool(snapshot.get("seekable",false))
 progress_slider.tooltip_text="Seek within this recording" if progress_slider.editable else str(snapshot.get("unavailable_reason","Playback position is unavailable."))
 if progress_slider.tooltip_text.is_empty():progress_slider.tooltip_text="This recording cannot be seeked yet."
 var selected=str(game.settings_controls.music_track)
 var state=[selected,snapshot.get("effective_id",""),snapshot.get("playing",false),snapshot.get("paused",false),snapshot.get("can_play",false),snapshot.get("can_step",false),snapshot.get("muted",false),snapshot.get("context_reason",""),snapshot.get("unavailable_reason","")]
 if state==last_playback:return
 last_playback=state
 var effective=str(snapshot.get("effective_id",""))
 var shown=effective if selected==Catalog.AUTOMATIC else selected
 now_playing.text=Catalog.song_title(shown) if not Catalog.track(shown).is_empty() else "Choose music"
 var description=now_playing.text+" · "+Catalog.edition_label(shown)
 song_button.accessibility_name="Choose song · "+description
 song_button.tooltip_text=description
 var paused=bool(snapshot.get("paused",false))
 context_label.text=str(snapshot.get("context_reason",""))
 var reason=str(snapshot.get("unavailable_reason",""))
 if not reason.is_empty() and not reason in context_label.text:
  context_label.text+=(" " if not context_label.text.is_empty() else "")+reason
 context_label.visible=not context_label.text.is_empty() and not snapshot.get("muted",false)
 play_button.accessibility_name="Resume music" if paused else "Pause music" if snapshot.get("playing",false) else "Play music"
 play_button.disabled=not bool(snapshot.get("can_play",false));play_button.tooltip_text=reason if play_button.disabled else play_button.accessibility_name
 play_mark.set_glyph("play" if paused or not snapshot.get("playing",false) else "pause",MUTED if play_button.disabled else CREAM)
 for button in [previous_button,next_button]:
  button.disabled=not bool(snapshot.get("can_step",false));button.tooltip_text="Song changes resume after Decorate." if game.editing else reason if button.disabled else button.accessibility_name
 _sync_cards(shown,selected)
 _queue_layout()

func _sync_cards(shown:String,selected:String):
 var focused=game.get_viewport().gui_get_focus_owner()
 var edition_focus=track_buttons.values().has(focused)
 var family_id=Catalog.family_id(shown)
 for id in family_cards:
  var card=family_cards[id]
  card.button.set_pressed_no_signal(id==family_id)
  card.versions.visible=id==family_id
 for id in rows:
  rows[id].button.set_pressed_no_signal(id==selected)
 if rows.has(shown) and rows[shown].selectable:family_choices[family_id]=shown
 if edition_focus and not focused.is_visible_in_tree():
  var replacement=track_buttons.get(shown)
  if replacement!=null and not replacement.disabled:replacement.grab_focus()
  else:song_button.grab_focus()
 if library.visible:_reveal_selection.call_deferred()

func _placed(id:int)->bool:
 return id>=0 and game.model.get_item(id).get("kind","")=="record_player"

func show(id:int):
 if panel.visible or game.editing or not _placed(id):return
 device_id=id
 game.settings.hide();compact._popup_at(panel,WIDTH)
 last_layout.clear()
 last_state.clear()
 sync()
 layout()
 _queue_layout()
 close_button.grab_focus()

func dismiss():
 if not is_instance_valid(panel) or not panel.visible:return
 panel.hide();compact.sync()

func _visibility_changed():
 if compact==null:return
 if panel.is_visible_in_tree():
  if is_instance_valid(poll_timer):poll_timer.start()
 else:
  if is_instance_valid(poll_timer):poll_timer.stop()
  seeking=false
  if not panel.visible:
   library.hide()
   arrow.set_glyph("expand",INK)
   device_id=-1
   game.settings_controls.flush_preferences()

func _release_viewport_connection():
 if is_instance_valid(poll_timer):poll_timer.stop()
 if compact==null:return
 var viewport=game.get_viewport()
 if viewport.size_changed.is_connected(_queue_layout):viewport.size_changed.disconnect(_queue_layout)

func _queue_layout():
 if compact==null or fit_queued:return
 fit_queued=true;_deferred_layout.call_deferred()

func _deferred_layout():
 fit_queued=false;last_layout.clear();layout()

func layout():
 if compact==null or not is_instance_valid(panel) or not panel.visible:return
 var insets=compact.hud._safe_insets()
 var view=game.get_viewport().get_visible_rect().size
 var usable=view-Vector2(insets.x+insets.z,insets.y+insets.w)
 var anchor=compact.hud.layout_host.get_global_rect()
 var state=[view,insets,anchor,library.visible,context_label.visible,context_label.text]
 if state==last_layout:return
 last_layout=state
 var width=minf(WIDTH,usable.x-16)
 var tight=width<326
 now_playing.add_theme_font_size_override("font_size",14 if tight else 17)
 volume_value.visible=not tight
 timeline.visible=not library.visible or usable.y>=470
 if library.visible:scroll.custom_minimum_size.y=clampf(usable.y-244,44,135)
 panel.size=Vector2(width,0)
 var left=clampf(anchor.get_center().x-panel.size.x/2,insets.x+8,view.x-insets.z-panel.size.x-8)
 var top=minf(maxf(anchor.end.y+8,insets.y+8),view.y-insets.w-panel.size.y-8)
 panel.position=Vector2(left,maxf(insets.y+8,top)).round()

func handle_input(event:InputEvent)->bool:
 if not is_instance_valid(panel) or not panel.is_visible_in_tree() or not event is InputEventKey or not event.pressed:return false
 if event.keycode==KEY_ESCAPE and library.visible:
  _toggle_library()
  song_button.grab_focus()
  return true
 var focused=game.get_viewport().gui_get_focus_owner()
 var controls=[song_button,automatic_button,close_button]
 if library.visible:
  var songs=family_cards.values().map(func(card):return card.button)
  var index=songs.find(focused)
  if index>=0 and event.keycode in [KEY_UP,KEY_DOWN,KEY_HOME,KEY_END]:
   var step=-1 if event.keycode==KEY_UP else 1
   var target=0 if event.keycode==KEY_HOME else songs.size()-1 if event.keycode==KEY_END else clampi(index+step,0,songs.size()-1)
   songs[target].grab_focus()
   scroll.ensure_control_visible(songs[target])
   return true
  var current=songs.filter(func(button):return button.button_pressed)
  controls.append(focused if index>=0 else songs[0] if current.is_empty() else current[0])
  for row in rows.values():
   if row.button.is_visible_in_tree() and not row.button.disabled:controls.append(row.button)
 if event.keycode!=KEY_TAB:return false
 if timeline.visible and progress_slider.editable:controls.append(progress_slider)
 for button in [previous_button,play_button,next_button,mute_button,volume_slider]:
  if not button is Button or not button.disabled:controls.append(button)
 var i=controls.find(focused)
 controls[posmod(i+(-1 if event.shift_pressed else 1),controls.size())].grab_focus()
 return true
