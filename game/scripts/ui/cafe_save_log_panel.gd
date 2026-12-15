extends RefCounted
const SaveLog=preload("res://scripts/persistence/cafe_save_log.gd")
var compact_ref:WeakRef
var compact:
 get:return compact_ref.get_ref()
var panel:PanelContainer
class LogBody extends TextEdit:
 signal entry_tab(event:InputEvent)
 func _shortcut_input(event:InputEvent):
  # A pointer-opened panel has no focus. Wait for Tab, not a scroll-causing grab.
  if is_visible_in_tree() and event is InputEventKey and event.keycode==KEY_TAB and get_viewport().gui_get_focus_owner()==null:entry_tab.emit(event)
var log_text:LogBody
var copy_button:Button
var copy_note:Label
var back_button:Button
var waiting_for_copy=false
var follow_copy=false

func _init(owner):compact_ref=weakref(owner)

func setup():
 var game=compact.game
 panel=compact._panel();panel.name="SaveLogPanel"
 var body=VBoxContainer.new();body.add_theme_constant_override("separation",9);panel.add_child(body)
 body.add_child(game.label("Log",22))
 var notice=game.label("This session only. Copy before refreshing or closing. Submitted saves are still pending.",13)
 notice.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART;body.add_child(notice)
 log_text=LogBody.new();log_text.name="SaveLogText";log_text.editable=false;log_text.wrap_mode=TextEdit.LINE_WRAPPING_BOUNDARY
 log_text.custom_minimum_size=Vector2(0,220);log_text.size_flags_horizontal=Control.SIZE_EXPAND_FILL
 log_text.add_theme_font_size_override("font_size",12);log_text.add_theme_font_override("font",game.ArtFont)
 log_text.add_theme_stylebox_override("read_only",game._style(Color("f8f2df"),Color("d9dcc4"),8))
 log_text.add_theme_color_override("font_readonly_color",Color("554631"));log_text.add_theme_color_override("selection_color",Color("c6d3b6"))
 log_text.accessibility_name="Read-only save diagnostic events"
 log_text.gui_input.connect(_selection_input)
 # Restoring this while unfocused would clear the selection immediately.
 log_text.focus_entered.connect(log_text.set_deselect_on_focus_loss_enabled.bind(true))
 body.add_child(log_text)
 copy_button=game.button("Copy log",_copy);copy_button.name="CopySaveLog";copy_button.custom_minimum_size.y=44;body.add_child(copy_button)
 copy_note=game.label("",12);copy_note.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART;copy_note.hide();body.add_child(copy_note)
 back_button=game.button("Back to Help",_back);back_button.custom_minimum_size.y=44;body.add_child(back_button)
 compact.hud.theme_panel(panel,true,26);compact.hud.theme_panel_contents(panel);compact._wrap_themed_popup(panel,420)
 # The TextEdit scrollbar paints over the right edge. Inset only this ring.
 var focus:StyleBoxFlat=copy_button.get_theme_stylebox("focus").duplicate()
 focus.expand_margin_right=-log_text.get_v_scroll_bar().get_combined_minimum_size().x
 log_text.add_theme_stylebox_override("focus",focus)
 log_text.entry_tab.connect(_tab.bind(null))
 for control in [log_text,copy_button,back_button]:control.gui_input.connect(_tab.bind(control))
 var refresh=Timer.new();refresh.wait_time=0.5;refresh.timeout.connect(_refresh);panel.add_child(refresh);refresh.start()
 panel.hide()

func make_menu_entry()->Button:
 var entry=compact.game.button("Log",show);entry.name="SaveLogEntry";entry.custom_minimum_size.y=44;entry.accessibility_name="Log"
 compact.hud.theme_button(entry)
 return entry

func show():
 var keyboard=is_instance_valid(compact.help_log) and compact.help_log.has_focus(true)
 compact.game.settings.hide();compact._popup_at(panel,420)
 log_text.text=SaveLog.text();copy_note.hide();waiting_for_copy=false;follow_copy=false
 if keyboard:log_text.grab_focus()
 compact._queue_popup_fit()

func _tab(event:InputEvent,source:Control):
 # The read-only TextEdit keeps Tab; limit navigation to this panel's live controls.
 if not (event is InputEventKey and event.pressed and event.keycode==KEY_TAB) or event.ctrl_pressed or event.alt_pressed or event.meta_pressed:return
 var controls=[log_text,copy_button,back_button]
 var step=-1 if event.shift_pressed else 1
 var start=0 if source==null and event.shift_pressed else controls.find(source)
 for offset in range(1,controls.size()+1):
  var target:Control=controls[posmod(start+step*offset,controls.size())]
  if not target.is_visible_in_tree() or target.get_focus_mode_with_override()!=Control.FOCUS_ALL or (target is BaseButton and target.disabled):continue
  if source:source.accept_event()
  else:log_text.get_viewport().set_input_as_handled()
  if source==log_text and log_text.has_selection():log_text.deselect_on_focus_loss_enabled=false
  target.grab_focus();return

# Only the automatic clipboard fallback can expand with the live log.
func _selection_input(event:InputEvent):
 if not follow_copy or not event.is_pressed():return
 if event is InputEventKey:
  if event.keycode not in [KEY_CTRL,KEY_ALT,KEY_META,KEY_SHIFT,KEY_TAB] and not event.is_action("ui_copy"):follow_copy=false
 elif event is InputEventScreenTouch or (event is InputEventMouseButton and event.button_index in [MOUSE_BUTTON_LEFT,MOUSE_BUTTON_RIGHT]):
  follow_copy=false

func _update_text(value:String):
 var scroll=log_text.scroll_vertical
 var whole=follow_copy and not waiting_for_copy and log_text.get_selected_text()==log_text.text
 var keep=false
 var origin=Vector2i.ZERO
 var caret=Vector2i.ZERO
 if not whole and log_text.has_selection() and log_text.get_caret_count()==1:
  # Use whole rows (including event sequence), never a repeated selected word.
  origin=Vector2i(log_text.get_selection_origin_column(),log_text.get_selection_origin_line())
  caret=Vector2i(log_text.get_caret_column(),log_text.get_caret_line())
  var lines=value.split("\n")
  var first=mini(origin.y,caret.y)
  var start=lines.find(log_text.get_line(first))
  if start>=0 and lines.find(log_text.get_line(first),start+1)==-1:
   var end=maxi(origin.y,caret.y)+1
   var offset=start-first
   keep=end+offset<=lines.size() and lines.slice(start,end+offset)==log_text.text.split("\n").slice(first,end)
   origin.y+=offset;caret.y+=offset
 log_text.text=value
 if whole:log_text.select_all()
 elif keep:log_text.select(origin.y,origin.x,caret.y,caret.x)
 log_text.scroll_vertical=scroll

func _refresh():
 if not is_instance_valid(panel) or not panel.visible:return
 var value=SaveLog.text()
 if value!=log_text.text:_update_text(value)
 if waiting_for_copy:
  var status=SaveLog.copy_status()
  if status!="pending":_show_copy_status(status)

func _copy():
 follow_copy=true
 log_text.text=SaveLog.text()
 _show_copy_status(SaveLog.copy())

func _show_copy_status(status:String):
 follow_copy=status!="copied" and (not waiting_for_copy or follow_copy)
 waiting_for_copy=status=="pending"
 copy_note.text="Copying…" if waiting_for_copy else "Log copied" if status=="copied" else "Copy unavailable. Select the log text and copy manually."
 if follow_copy and not waiting_for_copy:
  log_text.grab_focus();log_text.select_all()
 copy_note.show();compact._queue_popup_fit()

func _back():
 panel.hide()
 var entry=compact.help_log
 compact.return_to_help(entry if is_instance_valid(entry) and entry.visible and not entry.disabled and entry.get_focus_mode_with_override()==Control.FOCUS_ALL else null)
