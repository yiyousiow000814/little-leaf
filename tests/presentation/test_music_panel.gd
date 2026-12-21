extends SceneTree
## Synthetic UI state and Dummy audio only; no player profile, hearing or pixels.
const Catalog=preload("res://scripts/ui/cafe_music_catalog.gd")
class TestMain extends "res://scripts/main.gd":
 var saves=0
 var seeks=0
 var observed_audio:Array[WeakRef]=[]
 func _ensure_music_player(id:String)->bool:
  var existed=audio_players.has(id);var available=super._ensure_music_player(id)
  if available and not existed:
   observed_audio.append(weakref(audio_players[id]));observed_audio.append(weakref(audio_players[id].stream))
  return available
 func seek_music_transport(seconds:float)->bool:
  seeks+=1;return super.seek_music_transport(seconds)
 func _load_startup():save_writes_suppressed=true;fresh_start=true;MinimalStart.apply(model)
 func _save():saves+=1;return true
 func _music_playback_supported()->bool:return true
var game
var checks=0
var failures=[]
func check(ok:bool,label:String):
 checks+=1
 if not ok:failures.append(label);printerr("FAIL ",label)
func _initialize():run.call_deferred()
func settle():
 game._update_ui()
 for frame in 8:await process_frame
func click(button:Control):
 var music=game.compact_ui.music_panel
 if music.scroll.is_ancestor_of(button):music.scroll.ensure_control_visible(button)
 await settle()
 var point=button.get_global_rect().get_center()
 var motion=InputEventMouseMotion.new();motion.position=point;motion.global_position=point;root.push_input(motion,true)
 for pressed in [true,false]:
  var event=InputEventMouseButton.new();event.position=point;event.global_position=point;event.button_index=MOUSE_BUTTON_LEFT;event.pressed=pressed;root.push_input(event,true)
  await process_frame
 await settle()
func shelf_touch(point:Vector2,pressed:bool):
 var event=InputEventScreenTouch.new();event.position=point;event.index=0;event.pressed=pressed
 Input.parse_input_event(event);Input.flush_buffered_events();await process_frame
func shelf_drag(point:Vector2,offset:Vector2):
 var event=InputEventScreenDrag.new();event.position=point+offset;event.relative=offset;event.index=0
 Input.parse_input_event(event);Input.flush_buffered_events();await process_frame
func check_shelf_touch(music):
 var old_emulation=Input.emulate_touch_from_mouse;Input.emulate_touch_from_mouse=true
 for view in [Vector2i(390,844),Vector2i(844,390),Vector2i(566,360),Vector2i(360,600)]:
  root.size=view;game.set_meta("hud_safe_insets",Vector4.ZERO if view==Vector2i(566,360) else Vector4(8,20,8,16));await settle()
  music._select("service");music.song_button.grab_focus();music.scroll.scroll_vertical=0;await settle()
  var button=music.scroll.get_child(0).get_child(1);var point=button.get_global_rect().get_center()
  var pressed=[0];var spy=func():pressed[0]+=1
  button.pressed.connect(spy)
  print("MUSIC_TOUCH_GEOMETRY ",JSON.stringify({"view":str(view),"button":str(button.get_global_rect()),"scroll":str(music.scroll.get_global_rect()),"point":str(point)}))
  var selected=game.settings_controls.music_track
  await shelf_touch(point,true)
  for step in 4:
   await shelf_drag(point,Vector2(0,-16));point+=Vector2(0,-16)
  for frame in 16:await process_frame
  await shelf_touch(point,false);await settle()
  check(music.scroll.scroll_vertical>12,"Finger drag from song row scrolls native shelf "+str(view))
  check(pressed[0]==0 and game.settings_controls.music_track==selected,"Song drag never activates or changes the track "+str(view))
  music.scroll.scroll_vertical=0;await settle();point=button.get_global_rect().get_center()
  await shelf_touch(point,true);await shelf_drag(point,Vector2(0,-3));await shelf_touch(point+Vector2(0,-3),false);await settle()
  check(pressed[0]==1 and game.settings_controls.music_track!=selected,"Sub-deadzone song touch still selects on release "+str(view))
  button.pressed.disconnect(spy)
 Input.emulate_touch_from_mouse=old_emulation
 game.set_meta("hud_safe_insets",Vector4.ZERO)
func key(code:Key,shift=false):
 for pressed in [true,false]:
  var event=InputEventKey.new();event.keycode=code;event.shift_pressed=shift;event.pressed=pressed;root.push_input(event,true)
 await settle()
func check_selected_song_markers(music,tag):
 var id=game.settings_controls.music_track
 var effective=music.snapshot.effective_id if id==Catalog.AUTOMATIC else id
 var family_id=Catalog.family_id(effective)
 for key in music.family_cards:
  var card=music.family_cards[key]
  check(card.button.button_pressed==(key==family_id) and card.versions.visible==(key==family_id),"Selected song and editions "+tag+" "+key)

func check_bounds(music,view):
 var bounds=music.panel.get_global_rect()
 var inset=game.compact_ui.hud._safe_insets()
 var safe=Rect2(Vector2.ZERO,Vector2(view)).grow_individual(-inset.x,-inset.y,-inset.z,-inset.w)
 check(safe.encloses(bounds),"Player fits safe rect "+str(view)+" "+str(bounds))
 check(bounds.size.x<=356 and (music.library.visible or bounds.size.y<=205),"Compact size "+str(view))
 var targets=[music.song_button,music.automatic_button,music.close_button,music.play_button,music.previous_button,music.next_button,music.mute_button,music.progress_slider,music.volume_slider]
 if music.library.visible:
  targets.append(music.scroll)
  targets.append_array(music.track_buttons.values())
 var seen=[]
 for button in targets:
  if not button.is_visible_in_tree():continue
  var rect=button.get_global_rect()
  check(bounds.encloses(rect) and rect.size.x>=44 and rect.size.y>=44,"Touch target within player "+str(button.name)+" "+str(view))
  for other in seen:check(not rect.intersects(other),"Independent hit areas "+str(button.name)+" "+str(view))
  seen.append(rect)

func run():
 game=TestMain.new();root.add_child(game);game.set_process(false);game.paused=true
 game.set_meta("hud_reduce_motion",false)
 if game.cafe_intro!=null:game.cafe_intro.finish()
 await process_frame
 var ui=game.compact_ui;var music=ui.music_panel;var controls=game.settings_controls
 var device=game.model._next_item_id
 music.show(device)
 check(not music.panel.visible,"Player refuses missing device")
 music.show(game.model.items[0].id)
 check(not music.panel.visible,"Other furniture cannot open the player")
 check(game.model.place("record_player",5,5),"Buy a record_player")
 check(music.automatic_button.text=="Auto" and music.automatic_button.accessibility_name.contains("Automatic"),"Visible Auto keeps its full accessible meaning")
 check(not music.panel.visible and not game.settings.visible,"Setup is hidden")
 check(music.poll_timer.is_stopped(),"No polling while closed")
 check(music.track_buttons.size()==20 and music.family_cards.size()==7,"All 20 recordings occur in 7 configured song families")
 check(Catalog.selectable_tracks().size()==20,"All 20 retained recordings remain available")
 var sunshine_default="sunshine-skip-176-new-theme";var sunshine_premium="sunshine-skip-150-r6-2nd"
 var sunshine_card=music.family_cards[Catalog.family_id(sunshine_default)]
 check(Catalog.family_id(sunshine_default)==Catalog.family_id(sunshine_premium) and sunshine_card.tracks.size()==2 and music.track_buttons[sunshine_default].get_parent()==sunshine_card.versions and music.track_buttons[sunshine_premium].get_parent()==sunshine_card.versions and music.track_buttons[sunshine_default].text=="Default" and music.track_buttons[sunshine_premium].text=="Premium A","Both original Sunshine Skip IDs share one card with Default and the requested Premium A label")
 check(music.group_note.visible and music.group_note.accessibility_description==Catalog.PREMIUM_TOOLTIP,"Premium terms visible without hover")
 var counts={Catalog.DEFAULT:0,Catalog.PREMIUM:0}
 for entry in Catalog.TRACKS:
  var row=music.rows[entry.id];counts[entry.group]+=1
  check(row.button.get_meta("music_track_id")==entry.id and Catalog.display_title(entry.id) in row.button.accessibility_name,"Stable ID and full accessible title preserved "+entry.id)
  check(row.button.disabled==not entry.get("selectable",true),"Recording availability follows the catalog "+entry.id)
  check(row.button.get_parent()==music.track_buttons[Catalog.family_for_track(entry.id).variants[0].id].get_parent(),"Related editions share the same card "+entry.id)
 var draft_markers=RegEx.new();draft_markers.compile("(?i)(study|fix|\\bR[0-9]+\\b|[0-9]+\\s*bpm|\\b(150|176)\\b|1nd|2nd)")
 for entry in Catalog.TRACKS:
  var button=music.track_buttons[entry.id]
  check(Catalog.display_title(entry.id)==Catalog.song_title(entry.id),"Song title never appends an edition label "+entry.id)
  check(draft_markers.search(Catalog.song_title(entry.id)+Catalog.display_title(entry.id)+button.text+button.tooltip_text+button.accessibility_name)==null,"Player-facing recording labels contain only clean names and edition metadata "+entry.id)
 for family in Catalog.families():
  check(draft_markers.search(family.title)==null,"Song shelf omits draft production markers "+family.id)
 check(counts[Catalog.DEFAULT]==7 and counts[Catalog.PREMIUM]==13,"All Default and Premium recordings retained")
 check(music.family_cards["service"].tracks.size()==3 and music.track_buttons["service"].text=="Default" and music.track_buttons["service-1nd"].text=="Premium A" and music.track_buttons["service-2nd"].text=="Premium B","Doorway Sunshine retains its three recording choices")
 for id in music.track_buttons:
  var button=music.track_buttons[id]
  check(not "1nd" in button.text+button.tooltip_text+button.accessibility_name and not "2nd" in button.text+button.tooltip_text+button.accessibility_name,"Legacy recording suffixes never leak into visible edition UI "+id)
 for view in [Vector2i(1360,880),Vector2i(390,844),Vector2i(844,390),Vector2i(566,360),Vector2i(360,600)]:
  root.size=view;await settle();music.show(device);await settle()
  check(music.panel.visible and not game.settings.visible and not music.library.visible,"Placed record_player opens the small player "+str(view))
  check(ui.has_open_popup() and not ui.shop_ui.root.visible,"World input stays blocked "+str(view))
  check(not music.poll_timer.is_stopped(),"Visible music polls playback "+str(view))
  check_bounds(music,view)
  await click(music.song_button)
  check(music.library.visible,"Tap song title reveals choices "+str(view))
  check_bounds(music,view)
  await key(KEY_ESCAPE)
  check(music.panel.visible and not music.library.visible,"Escape closes the playlist first")
  check_bounds(music,view)
  await click(music.close_button)
  check(not music.panel.visible and root.gui_get_focus_owner()==null,"X releases player focus "+str(view))
  check(music.poll_timer.is_stopped(),"Closing stops progress timer "+str(view))
  music.show(device);await settle();await key(KEY_ESCAPE)
  check(not music.panel.visible and not ui.has_open_popup() and root.gui_get_focus_owner()==null,"Escape dismisses and releases focus "+str(view))
 root.size=Vector2i(390,844);await settle();music.show(device);await settle()
 await click(music.song_button)
 music.close_button.grab_focus();await key(KEY_TAB)
 var shelf_start=root.gui_get_focus_owner();var saved_before_browse=controls.music_track
 check(music.scroll.is_ancestor_of(shelf_start),"Shelf is one keyboard stop after Automatic")
 await key(KEY_DOWN)
 check(music.scroll.is_ancestor_of(root.gui_get_focus_owner()) and root.gui_get_focus_owner()!=shelf_start and controls.music_track==saved_before_browse,"Arrow browsing keeps playback unchanged until activation")
 await key(KEY_ENTER);await key(KEY_TAB)
 check(music.library.is_ancestor_of(root.gui_get_focus_owner()),"Tab moves directly from the song shelf to its editions")
 var premium_id="cloverlight-phrasefix-r3-1nd"
 await click(music.family_cards[Catalog.family_id(premium_id)].button)
 await click(music.track_buttons[premium_id])
 check(controls.music_track==premium_id and music.track_buttons[premium_id].button_pressed,"Premium edition selects by stable ID without entitlement")
 check_selected_song_markers(music,"playing")
 await click(music.track_buttons[premium_id])
 check(music.track_buttons[premium_id].button_pressed,"Repeated selected-edition click preserves selection")
 var selected_family=music.family_cards[Catalog.family_id(premium_id)].button
 await click(selected_family)
 check(selected_family.button_pressed and controls.music_track==premium_id,"Repeated selected-song click retains selection and current edition")
 await click(music.family_cards[Catalog.family_id("service")].button)
 await click(selected_family)
 check(controls.music_track==premium_id,"Returning to a family remembers its selected edition")
 check(music.now_playing.text=="Cloverlight" and "Premium A" in music.song_button.accessibility_name,"Now Playing identifies song and edition separately")
 check(music.group_note.visible and "fees planned" in music.group_note.text and not "charging planned" in music.group_note.text,"Free Premium and planned fees use one disclosure")
 for entry in Catalog.TRACKS:
  if not entry.get("selectable",true):continue
  await click(music.family_cards[Catalog.family_id(entry.id)].button)
  await click(music.track_buttons[entry.id])
  check(controls.music_track==entry.id,"Every selectable recording is reachable from its family "+entry.id)
  var live=game.music_transport_snapshot()
  check(draft_markers.search(live.title+live.context_reason)==null,"Playback status omits production markers "+entry.id)
  var visible_choosers=0
  for card in music.family_cards.values():
   if card.versions.is_visible_in_tree():visible_choosers+=1
  check(visible_choosers==1,"One edition chooser avoids repeated control clutter "+entry.id)
 music._select(premium_id);await settle()
 var sfx_enabled=controls.sfx_enabled;var sfx_volume=controls.sfx_volume
 await click(music.mute_button)
 check(not controls.bgm_enabled and not game.music_enabled and music.speaker_mark.muted,"Mute uses existing BGM owner and visible state")
 check_selected_song_markers(music,"muted")
 music.volume_slider.value=23;await settle()
 check(controls.bgm_volume==23 and music.volume_value.text=="23%","Volume uses existing Settings setter")
 check(controls.sfx_enabled==sfx_enabled and controls.sfx_volume==sfx_volume,"BGM controls leave SFX independent")
 await click(music.mute_button)
 check(controls.bgm_enabled and game.music_enabled,"Unmute keeps existing BGM owner")
 music._poll_playback()
 check(music.progress_slider.editable and music.snapshot.duration>0,"Timeline uses available loaded-stream duration")
 await click(music.play_button)
 check(game.music_transport_paused and music.play_mark.glyph=="play","Pause action reflects actual backend pause")
 check_selected_song_markers(music,"paused")
 music.progress_slider.value=17;await settle();music._poll_playback()
 check(absf(float(music.snapshot.position)-17)<.3 and music.elapsed_label.text=="0:17","Seek display reads actual backend position")
 var seeks_before_refresh=game.seeks
 music.progress_slider.max_value=1000;music.progress_slider.set_value_no_signal(900);music._poll_playback()
 check(game.seeks==seeks_before_refresh and absf(float(music.snapshot.position)-17)<.3,"A shorter duration clamps display without accidentally seeking playback")
 var stable_position=float(music.snapshot.position)
 await create_timer(.55).timeout;music._poll_playback()
 check(absf(float(music.snapshot.position)-stable_position)<.1,"Paused timeline never fabricates elapsed progress")
 await click(music.play_button)
 check(not game.music_transport_paused and music.play_mark.glyph=="pause","Resume uses existing playback controller")
 var before=str(controls.music_track);await click(music.next_button)
 check(controls.music_track==Catalog.sibling_family_track(before,1),"Next follows family navigation rather than edition IDs")
 check_selected_song_markers(music,"next family")
 await click(music.automatic_button)
 check(controls.music_track==Catalog.AUTOMATIC and music.automatic_button.button_pressed,"Automatic restores context-driven music")
 check_selected_song_markers(music,"automatic")
 await click(music.automatic_button)
 check(music.automatic_button.button_pressed,"Repeated Automatic click preserves selection")
 var automatic_effective=str(music.snapshot.effective_id)
 music.track_buttons[automatic_effective].grab_focus()
 var next_automatic="busy" if automatic_effective!="busy" else "service"
 music._sync_cards(next_automatic,next_automatic)
 check(root.gui_get_focus_owner()==music.track_buttons[next_automatic] and music.track_buttons[next_automatic].is_visible_in_tree(),"Automatic family change preserves focus on the visible edition")
 music.last_playback.clear();music._poll_playback()
 game._toggle_edit();await settle();music._poll_playback()
 check(draft_markers.search(music.context_label.text)==null,"Decorate explanation uses the clean song title")
 check("Decorate" in music.context_label.text and game.music_state==Catalog.DECORATE,"Decorate status explains effective Quiet Table override")
 check(music.previous_button.disabled and music.next_button.disabled,"Decorate disables song stepping with a visible reason")
 await click(music.family_cards[Catalog.family_id(premium_id)].button)
 await click(music.track_buttons[premium_id])
 check(controls.music_track==premium_id and game.music_state==Catalog.DECORATE,"Selecting inside Decorate preserves effective Quiet Table")
 game._toggle_edit();await settle()
 check(game.music_state==premium_id,"Selected edition resumes after Decorate")
 music.seeking=true
 var seeks_before_suspend=game.seeks
 game.browser_suspended=true;music.sync();music._poll_playback()
 music._seek_finished(true)
 check(not music.seeking and game.seeks==seeks_before_suspend,"Suspension cancels a seek without committing a stale pointer release")
 check(music.play_button.disabled and not music.progress_slider.editable and "hidden" in music.context_label.text,"Browser suspension exposes unavailable playback and seek")
 game.browser_suspended=false;music.sync()
 var saves=game.saves
 game.ui.hide();await settle()
 check(music.panel.visible and not music.panel.is_visible_in_tree() and music.poll_timer.is_stopped(),"Ancestor hiding stops the visible-only progress timer")
 var hidden_tab=InputEventKey.new();hidden_tab.keycode=KEY_TAB;hidden_tab.pressed=true
 check(not music.handle_input(hidden_tab),"Hidden Music never consumes keyboard focus")
 game.ui.show();await settle()
 check(music.panel.is_visible_in_tree() and not music.poll_timer.is_stopped(),"Ancestor reveal resumes the same progress timer")
 for cycle in 4:
  music.dismiss();await settle();music.show(device);await settle()
 check(music.track_buttons.size()==20 and music.rows.size()==20 and music.family_cards.size()==7,"Repeated opening retains bounded cards")
 check(music.panel.find_children("VisibleMusicProgress","Timer",false,false).size()==1,"Repeated opening retains one panel-owned timer")
 check(game.saves==saves and game.save_writes_suppressed,"Player changes never save restaurant progress")
 game.set_meta("hud_safe_insets",Vector4(18,16,18,20));root.size=Vector2i(390,844);await settle()
 var safe=Rect2(Vector2(18,16),Vector2(354,808))
 check(safe.encloses(music.panel.get_global_rect()),"Player respects portrait safe areas")
 await click(music.song_button)
 for view in [Vector2i(390,844),Vector2i(566,360),Vector2i(844,390),Vector2i(760,600),Vector2i(1360,880)]:
  root.size=view;await settle()
  check_bounds(music,view)
  game.browser_suspended=true;music.sync();await settle()
  check_bounds(music,view)
  game.browser_suspended=false;music.sync();await settle()
 await check_shelf_touch(music)
 music.dismiss();game.settings.show();ui.settings_inbox.grab_focus();await settle()
 check(root.gui_get_focus_owner()==ui.settings_inbox,"Focus return never steals from replacement popup")
 var timer_ref=weakref(music.poll_timer);var audio_refs=game.observed_audio
 var panel_ref=weakref(music.panel)
 game.queue_free();await process_frame;await process_frame
 var deadline=Time.get_ticks_msec()+1000
 while audio_refs.any(func(ref):return ref.get_ref()!=null) and Time.get_ticks_msec()<deadline:
  await create_timer(.05).timeout
 check(not audio_refs.any(func(ref):return ref.get_ref()!=null),"All exercised players and streams release")
 check(timer_ref.get_ref()==null and panel_ref.get_ref()==null,"Player and timer release on teardown")
 print("MUSIC_PANEL_RESULT ",JSON.stringify({"checks":checks,"failures":failures}))
 quit(0 if failures.is_empty() else 1)
