extends Node3D
const StoveLid=preload("res://scripts/gameplay/stove_lid.gd")
const DrinkTiming=preload("res://scripts/rendering/drink_timing.gd")

func _drink_order(staff:Dictionary)->bool:
	return staff.job_kind in ["brew","deliver_drink"] and staff.role=="waiter"

const MusicCatalog=preload("res://scripts/ui/cafe_music_catalog.gd")
const SaveLog=preload("res://scripts/persistence/cafe_save_log.gd")
const AutosavePolicy=preload("res://scripts/persistence/cafe_autosave_policy.gd")
const Money=preload("res://scripts/gameplay/cafe_money.gd")

const ArtFont = preload("res://assets/fonts/NotoSans-Regular.ttf")
const Illustration = preload("res://scripts/rendering/illustrated_cafe.gd")
const Model = preload("res://scripts/core/cafe_model.gd")
const MinimalStart = preload("res://scripts/minimal_start.gd")
const Interaction = preload("res://scripts/gameplay/cafe_interaction.gd")
const CameraGestures = preload("res://scripts/rendering/cafe_camera_gestures.gd")
var camera_gestures
const WebLifecycle = preload("res://scripts/platform/cafe_web_lifecycle.gd")
const WebSave = preload("res://scripts/persistence/cafe_web_save.gd")
var web_lifecycle
var web_save
const BuildTools = preload("res://scripts/gameplay/cafe_build_tools.gd")
const SettingsControls = preload("res://scripts/ui/cafe_settings.gd")
const DaybookLayers = preload("res://scripts/rendering/daybook_layers.gd")
const FeedbackSfx = preload("res://scripts/audio/cafe_feedback_sfx.gd")
const EatingSfx = preload("res://scripts/audio/cafe_eating_sfx.gd")
const SaveProfiles = preload("res://scripts/persistence/cafe_save_profiles.gd")
const FloorTasks = preload("res://scripts/gameplay/cafe_floor_tasks.gd")
const Dishwashing = preload("res://scripts/gameplay/cafe_dishwashing.gd")
const WorkClaims=preload("res://scripts/gameplay/cafe_work_claims.gd")
const CompactUI = preload("res://scripts/ui/cafe_compact_ui.gd")
var compact_ui
const SaveContract=preload("res://scripts/persistence/cafe_save_contract.gd")
const Checkout=preload("res://scripts/gameplay/cafe_checkout.gd")
const SAVE_FILE = SaveContract.PRIMARY_FILE
const RECENT_SAVE_FILE = "user://little_leaf_illustrated_r9.json"
const LEGACY_SAVE_FILE = "user://little_leaf_illustrated_r7.json"
const OLDER_SAVE_FILE = "user://little_leaf_illustrated_r6.json"
const OLDEST_SAVE_FILE = "user://little_leaf_illustrated_r5.json"
const HISTORICAL_SAVE_FILE = "user://little_leaf_illustrated_r4.json"
const CREAM = Color("f6f0dc")
const SAGE = Color("72896b")
const DARK = Color("29473c")
var model = Model.new()
var people = Node3D.new()
var ui = CanvasLayer.new()
var tray: PanelContainer
var top_text: Label
var state_badge: Label
var tool_text: Label
var business_button: Button
var catalog_prices={}
var catalog_mode="Shop"
var catalog_stock={}
var selected_stored_id=-1
var catalog_cards={}
var category_buttons={}
var catalog_category="Tables"
var build_panel:Control
var build_tools
var catalog_scroll:ScrollContainer
var startup_save_source=""
var fresh_start=false
var startup_notice=""
var edit_button: Button
var expand_button: Button
var pause_button: Button
var settings: PanelContainer
var selected_kind = ""
var selected_id = -1
var rotation_step = 0
const LayoutHold=preload("res://scripts/persistence/cafe_layout_hold.gd")
const LayoutReconcile=preload("res://scripts/gameplay/cafe_layout_reconcile.gd")
var editing = false
var paused = false
var platform_music
var platform_autosave_dirty=false
var platform_dirty_generation=0
var _event_model=null
var hover_cell = Vector2i(-100,-100)
var save_timer = 0.0
var progress_unsaved = false
var progress_save_error = ""
var save_recovery_blocked = false
var save_writes_suppressed = false
var visual_timer = 0.0
var loading = false
var staff_states = []
# Runtime-only service ledger. No decorative loops: every job belongs to a live
# model guest, and each bounded action must reach its real furnishing first.
const Menu=preload("res://scripts/gameplay/cafe_menu.gd")
var service_menu=Menu.new()
var service_guests = {}
var ground_mess_generation=0
var floor_tasks=FloorTasks.new(self)
var dishwashing=Dishwashing.new(self)
var service_serial = 0
var active_staff_passages = {}
var static_service_paths = {}
var static_service_trees:Dictionary={}
var static_service_missed_origins:Dictionary={}
var static_service_revision = -1
const SERVICE_STEPS = {
	"take_payment": [{"kind":"register","action":"taking_payment","seconds":Checkout.PAYMENT_SECONDS}],
	"floor": FloorTasks.STEPS,
	"wash": Dishwashing.STEPS,
	"order": [{"kind":"table","action":"taking_order","seconds":Model.ORDER_TAKING_SECONDS}],
	# Cook indices 2 and 3 are retained for old saves with a counter handoff.
	"cook": [{"kind":"stove","action":"preparing_food","seconds":1.5},{"kind":"stove","action":"cooking","seconds":Model.BASE_COOK_SECONDS},{"kind":"stove","action":"plating","seconds":1.5},{"kind":"stove","action":"placing_plate","seconds":.8}],
	"brew": [{"kind":"beverage","action":"preparing_drink","seconds":3.5},{"kind":"beverage","action":"collecting_drink","seconds":.7},{"kind":"table","action":"serving","seconds":.8}],
	"deliver_meal": [{"kind":"stove","action":"collecting_plate","seconds":.7},{"kind":"table","action":"serving","seconds":.8}],
	"deliver_drink": [{"kind":"beverage","action":"collecting_drink","seconds":.7},{"kind":"table","action":"serving","seconds":.8}],
	"cleanup": [{"kind":"table","action":"collecting","seconds":1.45},{"kind":"sink","action":"dropping_dishes","seconds":Dishwashing.DROP_SECONDS},{"kind":"table","action":"wiping","seconds":1.2},{"kind":"table","action":"sweeping","debris_kind":"banana","seconds":.85},{"kind":"table","action":"sweeping","debris_kind":"crumbs","seconds":1.25},{"kind":"bin","action":"disposing_trash","seconds":.9},{"kind":"table","action":"mopping","seconds":1.5}]
}
const ROLE_JOBS={"chef":["cook"],"waiter":["order","deliver_meal","brew","deliver_drink","cleanup"],"cleaner":["cleanup"],"cashier":["take_payment"]}
const MEAL_IMPATIENCE_SECONDS=70.0
const MEAL_DEPARTURE_SECONDS=120.0
var idle_home_revision=-1
# Detached inputs used for the last home assignment, never serialized.
var _idle_home_source: Array = []
var idle_home_count=-1

var animation_time = 0.0
var wall_detail = false
var audio_players = {}
var eating_sfx
var music_state = ""
var music_age = 0.0
var music_enabled = true
var music_toggle: Button
var detail_stats: Label
var music_tween: Tween
var music_positions={}
var music_available={}
var music_catalog_ready=false
var music_fade_generation=0
var music_resume_pending=false
# Session-only transport state; never part of saved audio preferences.
var music_transport_paused=false
var decorating_music_active=false
var music_before_decoration=""
var music_selection_before_decoration=""
var music_age_before_decoration=0.0
var browser_suspended=false
var _browser_process_mode=Node.PROCESS_MODE_INHERIT
var _resume_frame=-1
var cafe_intro
var startup_readiness
var startup_preparation_report = {}
var tutorial
var illustration: Node2D
var _stove_art
var interaction
var settings_controls
var responsive_view=Vector2(-1,-1)

func _ready():
	var renderer = preload("res://scripts/rendering/asset_cafe.gd").create("7808948f6d94e98008e84e2b223dc2a54de2f754ade9670b3ac038bcd4b51164")
	if renderer == null:
		const MESSAGE = "Little Leaf renderer resources are missing or damaged. Please reload the game."
		push_error(MESSAGE)
		process_mode = Node.PROCESS_MODE_DISABLED
		if OS.has_feature("web"):
			JavaScriptBridge.eval("window.LittleLeafBoot?.fail(" + JSON.stringify(MESSAGE) + ")")
		else:
			if DisplayServer.get_name() != "headless":
				OS.alert(MESSAGE, "Little Leaf")
			get_tree().quit(1)
		return
	_sync_window_scale()
	get_window().size_changed.connect(_sync_window_scale)
	get_tree().auto_accept_quit=false
	get_window().close_requested.connect(_on_window_close)
	# The game renders through IllustratedCafe; staff nodes only retain identity.
	get_viewport().disable_3d=true
	if not "--visual-qa" in OS.get_cmdline_user_args():
		DisplayServer.window_set_title("Little Leaf Cafe · "+str(ProjectSettings.get_setting("application/config/version","R7 review")))
	_load_startup()
	add_child(people)
	build_tools=BuildTools.new(self)
	_build_ui()
	if web_save!=null and web_save.ready:compact_ui.support_mail.refresh()
	if OS.has_feature("crazygames"):
		platform_music=preload("res://scripts/platform/crazygames_music.gd").new(self)
		_mark_platform_dirty()
	else:_setup_music()
	settings_controls.setup_audio()
	FeedbackSfx.install(settings_controls)
	eating_sfx=EatingSfx.new(self)
	eating_sfx.setup_audio()
	_connect_model_events()
	_rebuild_room()
	_rebuild_furniture()
	illustration = renderer
	illustration.game=self
	add_child(illustration)
	preload("res://scripts/rendering/asset_terrain.gd").install(illustration)
	_stove_art=preload("res://scripts/rendering/asset_stove.gd").install(illustration)
	if fresh_start:illustration.focus_fresh_start()
	interaction=Interaction.new(self)
	camera_gestures=CameraGestures.new(self)
	web_lifecycle=WebLifecycle.new(self)
	_restore_service_runtime()
	_ensure_checkout_deployment()
	_update_ui()
	print("NATIVE_READY children=",get_child_count()," ui=",ui.get_child_count())
	if "--capture-diagnostics" in OS.get_cmdline_user_args():
		get_tree().create_timer(3).timeout.connect(_capture)
	if save_recovery_blocked:compact_ui.show_help()
	web_lifecycle.start()
	cafe_intro=preload("res://scripts/ui/cafe_intro.gd").new()
	cafe_intro.start(self)
	tutorial=preload("res://scripts/ui/cafe_tutorial.gd").new()
	tutorial.setup(self)
	if DisplayServer.get_name() != "headless" and cafe_intro.active:
		startup_readiness = preload("res://scripts/core/cafe_startup_readiness.gd").new()
		startup_readiness.start(self)
	elif OS.has_feature("web"):
		RenderingServer.frame_post_draw.connect(_notify_first_web_frame, CONNECT_ONE_SHOT)
	if "--self-check" in OS.get_cmdline_user_args():
		print("SCENE_READY furniture=", model.items.size(), " wall_thickness=0.24 expansion_parcels=24 parcel_tiles=9")
		get_tree().quit()

func _notify_first_web_frame():
	# The HTML loader waits for a real frame, not just a resolved engine promise.
	JavaScriptBridge.eval("if (window.LittleLeafBoot) window.LittleLeafBoot.firstFrameReady();")

func _mark_platform_dirty():
	# One dirty generation covers every backend; mutation events never write.
	platform_dirty_generation+=1
	platform_autosave_dirty=true
	progress_unsaved=true

func _connect_model_events():
	# Startup retry may retain the same model or replace it. Only the live model
	# owns these callbacks, and repeated setup must not multiply dirty events.
	if _event_model!=null and _event_model!=model:
		if _event_model.changed.is_connected(_mark_platform_dirty):_event_model.changed.disconnect(_mark_platform_dirty)
		if _event_model.meal_completed.is_connected(_on_meal_completed):_event_model.meal_completed.disconnect(_on_meal_completed)
	_event_model=model
	if not model.changed.is_connected(_mark_platform_dirty):model.changed.connect(_mark_platform_dirty)
	if not model.meal_completed.is_connected(_on_meal_completed):model.meal_completed.connect(_on_meal_completed)

func _on_meal_completed(customer_id,payment):
	if is_instance_valid(illustration) and illustration.daybook!=null:
		illustration.daybook.settled(customer_id,animation_time)
	compact_ui.show_earnings(payment)

func _resume_loaded_cafe():
	# Only called after startup retry has validated a complete saved model.
	editing=false
	_connect_model_events()
	_cancel_selection()
	for staff in staff_states:staff.node.queue_free()
	staff_states.clear();service_guests.clear()
	floor_tasks=FloorTasks.new(self)
	dishwashing=Dishwashing.new(self)
	_rebuild_room();_rebuild_furniture();_restore_service_runtime()
	_ensure_checkout_deployment()
	compact_ui.help_panel.hide()
	_update_ui();illustration.queue_redraw()
	if web_save!=null and web_save.ready:compact_ui.support_mail.refresh()

func _exit_tree():
	if eating_sfx!=null:eating_sfx.stop()
	if web_lifecycle!=null:web_lifecycle.stop()
	if web_save!=null:web_save.stop()

func _load_startup():
	SaveLog.record("boot_requested",{"layer":"controller" if OS.has_feature("web") else "native"})
	if OS.has_feature("web"):
		web_save=WebSave.new(self)
		web_save.load_startup()
		return
	var args=OS.get_cmdline_user_args()
	save_writes_suppressed="--visual-qa" in args or "--fresh-review" in args or "--review-checkpoint" in args
	if "--fresh-review" in args:
		SaveLog.record("read_accepted",{"layer":"native","source":"review"})
		fresh_start=true;MinimalStart.apply(model);return
	if "--review-checkpoint" in args:
		if not model.load_save("res://docs/reconstructed_runtime_save.json"): MinimalStart.apply(model)
		return
	# Each prior build remains a read-only import source. An invalid priority
	# source is never skipped, and every R10 write uses only the R10 profile.
	var source=SaveProfiles.first_existing(SaveProfiles.progress_candidates(SAVE_FILE))
	startup_save_source=source
	if source!="":
		if model.load_save(source):
			SaveLog.native_read_accepted(source,SAVE_FILE)
			return
		# Never skip a corrupt primary/import source or treat it as absent.
		# Recovery preserves both profile files and prevents all progress writes.
		SaveLog.record("read_failure",{"layer":"native","code":"VALIDATION_FAILED"})
		save_recovery_blocked=true;paused=true
		MinimalStart.apply(model);return
	SaveLog.record("read_accepted",{"layer":"native","source":"fresh"})
	fresh_start=true;MinimalStart.apply(model)

func _rebuild_room():
	if is_instance_valid(illustration):
		illustration.update_projection();illustration.queue_redraw()

func _rebuild_furniture():
	_reset_static_service_routes(model.revision)
	if editing:return
	for staff in staff_states:
		staff.destination=Vector2i(-100,-100); staff.path=[]; staff.index=0

func _style(bg: Color, border=Color.TRANSPARENT, radius=14) -> StyleBoxFlat:
	var s=StyleBoxFlat.new()
	s.bg_color=bg
	s.border_color=border
	s.set_border_width_all(1 if border.a>0 else 0)
	s.set_corner_radius_all(radius)
	s.content_margin_left=16
	s.content_margin_right=16
	s.content_margin_top=10
	s.content_margin_bottom=10
	return s

func label(words: String,size=16,color=DARK) -> Label:
	var n=Label.new()
	n.text=words
	n.add_theme_font_size_override("font_size",size)
	n.add_theme_font_override("font",ArtFont)
	n.add_theme_color_override("font_color",color)
	return n

func button(words: String,callback: Callable,accent=false) -> Button:
	var n=Button.new()
	n.text=words
	n.custom_minimum_size=Vector2(80,38)
	n.add_theme_font_size_override("font_size",15)
	n.add_theme_font_override("font",ArtFont)
	n.add_theme_color_override("font_color",CREAM if accent else DARK)
	n.add_theme_color_override("font_hover_color",CREAM if accent else DARK)
	n.add_theme_color_override("font_pressed_color",CREAM if accent else DARK)
	n.add_theme_color_override("font_focus_color",CREAM if accent else DARK)
	n.add_theme_stylebox_override("normal",_style(DARK if accent else Color("ebe8d7"),Color.TRANSPARENT,9))
	n.add_theme_stylebox_override("hover",_style(Color("547961") if accent else Color("dfdfc8"),Color.TRANSPARENT,9))
	n.add_theme_stylebox_override("pressed",_style(SAGE,Color.TRANSPARENT,9))
	n.add_theme_stylebox_override("disabled",_style(Color("e3e0d1"),Color.TRANSPARENT,9))
	n.add_theme_color_override("font_disabled_color",Color("5b6850"))
	n.pressed.connect(callback)
	n.pressed.connect(func():
		if settings_controls!=null: settings_controls.play_sfx("click"))
	return n

func _build_ui():
	add_child(ui)
	var top=PanelContainer.new()
	top.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	top.offset_left=18; top.offset_top=14; top.offset_right=-18; top.offset_bottom=76
	top.add_theme_stylebox_override("panel",_style(Color("f8f4e7"),Color("dfdec7"),17))
	ui.add_child(top)
	var row=HBoxContainer.new(); row.add_theme_constant_override("separation",15); top.add_child(row)
	row.add_child(label("Little Leaf Cafe",23,Color("4c6b58")))
	state_badge=label("Open",16,Color("819072"));row.add_child(state_badge)
	var gap=Control.new(); gap.size_flags_horizontal=Control.SIZE_EXPAND_FILL; row.add_child(gap)
	top_text=label("",22,Color("ad8845")); row.add_child(top_text)
	business_button=button("Close cafe",_toggle_business);row.add_child(business_button)
	business_button.tooltip_text="Stop new arrivals; current guests finish and staff keep working"
	edit_button=button("Decorate",_toggle_edit); row.add_child(edit_button)
	row.add_child(button("Settings",func(): settings.visible=not settings.visible))
	settings_controls=SettingsControls.new(self,SAVE_FILE)
	settings=settings_controls.build()
	ui.add_child(settings)
	tray=PanelContainer.new()
	tray.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	tray.offset_left=18; tray.offset_right=-18; tray.offset_top=-220; tray.offset_bottom=-16
	tray.add_theme_stylebox_override("panel",_style(Color("f8f4e7"),Color("dfdec7"),18))
	ui.add_child(tray); tray.hide()
	var column=VBoxContainer.new(); tray.add_child(column)
	var tools=HBoxContainer.new(); tools.add_theme_constant_override("separation",8); column.add_child(tools)
	tool_text=label("Choose an item · click a floor tile to place",14); tool_text.size_flags_horizontal=Control.SIZE_EXPAND_FILL; tools.add_child(tool_text)
	tools.add_child(button("Rotate  R",_rotate))
	tools.add_child(button("Sell selected",_sell))
	expand_button=button("Next plot",_expand); tools.add_child(expand_button)
	expand_button.tooltip_text="Buy the next unowned plot, or click a specific FOR SALE sign"
	tools.add_child(button("Hire cook",_hire))
	var categories=HFlowContainer.new();categories.add_theme_constant_override("separation",6);column.add_child(categories)
	for category in ["Tables","Kitchen","Drinks","Cleaning","Decor","Build"]:
		var tab=button(category,func():_set_catalog_category(category));tab.toggle_mode=true;tab.button_pressed=category==catalog_category
		categories.add_child(tab);category_buttons[category]=tab
	var scroll=ScrollContainer.new();catalog_scroll=scroll; scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_AUTO; scroll.vertical_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED; column.add_child(scroll)
	virtual_catalog=model.catalog.size()>RESIDENT_CARD_LIMIT
	var products=Control.new() if virtual_catalog else HBoxContainer.new()
	products.mouse_filter=Control.MOUSE_FILTER_PASS
	products.add_theme_constant_override("separation",8)
	scroll.add_child(products)
	if not virtual_catalog:
		for spec in model.catalog:_make_catalog_card(products,spec.kind,{"kind":spec.kind})
	build_panel=build_tools.build();column.add_child(build_panel);build_panel.hide()
	compact_ui=CompactUI.new(self);compact_ui.setup()
	_filter_catalog()

func _make_catalog_card(products,kind:String,binding:Dictionary)->Button:
	var card=button("",func():
		if binding.kind!="" and binding.get("pressed_kind",binding.kind)==binding.kind:
			_choose(binding.kind)
		binding.erase("pressed_kind"))
	card.button_down.connect(func():binding.pressed_kind=binding.kind)
	card.custom_minimum_size=Vector2(99,105)
	products.add_child(card)
	catalog_cards[kind]=card
	var v=VBoxContainer.new(); v.mouse_filter=Control.MOUSE_FILTER_IGNORE; v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); v.offset_top=1; v.offset_left=4; v.offset_right=-4; card.add_child(v)
	var icon_holder=Control.new(); icon_holder.custom_minimum_size=Vector2(91,57); icon_holder.mouse_filter=Control.MOUSE_FILTER_IGNORE; v.add_child(icon_holder)
	var icon=preload("res://scripts/rendering/retro_dining.gd").new(); icon.icon_kind=model.furniture_art_kind(kind); icon_holder.add_child(icon)
	var title=label(model.name_of(kind),11); title.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER; v.add_child(title)
	var price=label("",11,Color("7b856c")); price.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER; v.add_child(price);catalog_prices[kind]=price

	return card

func _catalog_group(kind:String)->String:
	kind=model.service_kind(kind)
	if model.is_dining_product(kind) or kind in ["table","chair","bench"]:return "Tables"
	if kind in ["stove","register"]:return "Kitchen"
	if kind=="beverage":return "Drinks"
	if kind in ["sink","bin"]:return "Cleaning"
	return "Decor"

# Small catalogs keep all controls for native focus traversal. Larger ones
# retain only ordered IDs, with the Shop owning the visible controls.
const RESIDENT_CARD_LIMIT=24
var virtual_catalog=false
var catalog_groups={}
var catalog_order={}
var catalog_products:Array=[]
var indexed_size=-1

# Call after replacing metadata or reordering a live catalog in place.
# Names, prices and stock are always read from the model on refresh.
func rebuild_catalog_index():
	catalog_groups.clear()
	catalog_order.clear()
	for spec in model.catalog:
		var kind=str(spec.kind)
		catalog_order[kind]=catalog_order.size()
		if spec.get("hidden",false):continue
		var group=_catalog_group(kind)
		if not catalog_groups.has(group):catalog_groups[group]=[]
		catalog_groups[group].append(kind)
	indexed_size=model.catalog.size()

func _filter_catalog():
	if indexed_size!=model.catalog.size():rebuild_catalog_index()
	var owned=catalog_mode=="Storage"
	catalog_stock.clear()
	if owned:
		var counts=Model.Storage.counts(model)
		var kinds=counts.keys()
		kinds.sort_custom(func(a,b):return catalog_order.get(a,-1)<catalog_order.get(b,-1))
		catalog_products=[]
		for kind in kinds:
			if not catalog_order.has(kind):continue
			catalog_stock[kind]=counts[kind]
			if _catalog_group(kind)==catalog_category:catalog_products.append(kind)
	else:
		catalog_products=catalog_groups.get(catalog_category,[])
		catalog_stock["register"]=model.stored_ids("register").size()
	if not virtual_catalog:
		for kind in catalog_cards:
			catalog_cards[kind].visible=kind in catalog_products
			if not catalog_stock.has(kind):catalog_stock[kind]=0
	if category_buttons.has("Build"):category_buttons.Build.visible=not owned
func _set_catalog_mode(mode:String):
	if mode not in ["Shop","Storage"]:return
	catalog_mode=mode
	if mode=="Storage" and catalog_category=="Build":catalog_category="Tables"
	_set_catalog_category(catalog_category)
func _set_catalog_category(category:String):
	catalog_category=category
	_cancel_selection()
	for key in category_buttons:category_buttons[key].button_pressed=key==category
	_filter_catalog()
	if is_instance_valid(build_panel):build_panel.visible=category=="Build"
	if is_instance_valid(catalog_scroll):catalog_scroll.visible=category!="Build"
	if compact_ui!=null:compact_ui.sync()

func _toggle_business():
	if save_recovery_blocked:return
	model.set_operating_open(not model.operating_open)
	_sync_service_guests();_update_ui()

func _toggle_edit():
	if save_recovery_blocked:return
	if not editing:
		model.service_snapshot=_service_save_snapshot()
		model.begin_decoration_session()
		if _stove_art!=null:_stove_art.clear_releases()
		editing=true
	else:
		var proposal=LayoutReconcile.plan(model,model._decoration_baseline.items,_current_service_snapshot())
		if not proposal.ok:
			model.last_error=str(proposal.error);_update_ui();return
		_publish_layout_plan(proposal)
		model.finish_decoration_session()
		editing=false
	_apply_music_selection()
	_cancel_selection()
	if not editing:_save()
	_update_ui()
	compact_ui.set_tray_open(editing)

func _seed_active_payment(index:int):
	var worker=staff_states[index]
	var register=model.get_item(int(worker.station_id))
	var guest=service_guests[int(worker.job_guest_id)].guest
	_set_staff_art(worker,"taking_payment",register,worker.job_elapsed/Checkout.PAYMENT_SECONDS,_staff_payload(worker,index))
	if not is_instance_valid(illustration):return
	for cashier in [false,true]:
		var key="staff_%s"%index if cashier else "guest_%s"%guest.id
		var position:Vector2=worker.pos if cashier else Vector2(guest.x,guest.z)
		var heading:Vector2=Vector2(register.x+.5,register.z+.5)-position
		illustration.motion.remove(key)
		illustration._update_character_facing(key,heading)
		if illustration.daybook!=null:
			illustration.stance_offsets[key]=illustration.daybook.stance(register,position,cashier)
		else:
			illustration.stance_offsets[key]=heading.normalized()*illustration.CheckoutArt.payment_inset(heading,int(register.rot),cashier)
	illustration.queue_redraw()

func _publish_layout_plan(proposal:Dictionary):
	# Planning already validated the complete snapshot. Publish synchronously,
	# retaining live identity objects and every surviving route/claim cache.
	for index in model.customers.size():model.customers[index].merge(proposal.customers[index],true)
	model.service_snapshot=proposal.service.duplicate(true)
	for saved in proposal.service.records:
		var record=service_guests[int(saved.guest_id)]
		var fields=saved.duplicate(true);fields.erase("guest_id");record.merge(fields,true)
	for index in staff_states.size():
		var staff=staff_states[index];var saved=proposal.service.staff[index]
		var released_sweep=staff.job_kind=="floor" and saved.job_kind==""
		# A paused Apply can remove the station before the next pose update.
		var old_station=int(staff.station_id)
		var lost_station_pose=(old_station>0 and old_station!=int(saved.station_id)
			and old_station==int(staff.get("art_target_id",-1)) and model.get_item(old_station).is_empty())
		var changed=released_sweep
		for key in ["pos","destination","path","station_id","table_face_id","table_face_cell"]:
			if staff.get(key)!=saved.get(key):changed=true
		staff.merge(saved,true)
		if changed:
			for key in ["work_endpoint","validated_route_signature","work_route_key","work_route_lengths"]:staff.erase(key)
		if released_sweep:staff.erase("work_wait_seconds")
		if released_sweep or lost_station_pose or model.layout_held("staff",index):
			staff.erase("work_endpoint");_set_staff_art(staff,"idle",{},0.0,_staff_payload(staff,index))
		elif staff.art_action=="collecting_drink" and staff.art_target_id==staff.station_id:
			# Apply may move this machine without changing its ID before the next pose update.
			var machine=model.get_item(int(staff.station_id))
			if not machine.is_empty() and staff.art_target!=Vector2(machine.x+.5,machine.z+.5):
				_set_staff_art(staff,"idle",{},0.0,_staff_payload(staff,index))
		staff.node.position=Vector3(staff.pos.x,0,staff.pos.y)
	if proposal.get("turned_payment",-1)>=0:_seed_active_payment(int(proposal.turned_payment))
	floor_tasks.restore(proposal.service.floor_tasks);dishwashing.restore(proposal.service.dishwashing)
	_reset_static_service_routes();idle_home_revision=-1
	model._notify()
	_layout_retry_signature=_layout_capacity_signature()

var _layout_retry_signature:Array=[]
func _layout_capacity_signature()->Array:
	var capacity=[]
	for record in service_guests.values():
		capacity.append([int(record.guest.id),str(record.guest.phase),record.plate_owner,record.plate_target_id,record.drink_owner,record.drink_target_id,record.pass_reserved,record.meal_pass_id,record.dish_sink_id,record.dish_id])
	for staff in staff_states:capacity.append([staff.job_kind,staff.job_guest_id,staff.station_id])
	for dish in dishwashing.dishes.values():capacity.append([dish.id,dish.sink_id])
	return [model.navigation_signature().slice(1),hash(model.dining_sets),hash(model.duty_counts),capacity]

func _retry_layout_holds():
	var hold=LayoutHold.registry(model.service_snapshot)
	if editing or hold.is_empty() or (hold.guests.is_empty() and hold.staff.is_empty() and hold.dishes.is_empty() and hold.floor.is_empty()):return
	var signature=_layout_capacity_signature()
	if signature==_layout_retry_signature:return
	_layout_retry_signature=signature
	var proposal=LayoutReconcile.plan(model,model.items,_service_save_snapshot())
	if proposal.ok:_publish_layout_plan(proposal)

func _cancel_edit():
	if not editing:return
	_cancel_selection()
	if not model.cancel_decoration_session():return
	editing=false
	_rebuild_room();_rebuild_furniture();_restore_service_runtime()
	static_service_revision=-1;idle_home_revision=-1
	_update_ui();compact_ui.set_tray_open(false)
	illustration.queue_redraw()

func _choose(kind: String):
	_cancel_selection()
	selected_kind=kind
	if catalog_mode=="Storage":
		var owned=model.stored_ids(kind)
		if owned.is_empty():selected_kind="";return
		selected_stored_id=int(owned[0])
		var group=model.Storage.group_for(model,selected_stored_id)
		rotation_step=int(group.rot) if not group.is_empty() else int(model.Storage.item_for(model,selected_stored_id).rot)
	tool_text.text="Place %s · R rotates · right click cancels" % (model.name_of(kind) if model.furniture_art_kind(kind)!=kind else kind.capitalize())

func _cancel_selection():
	if compact_ui!=null:compact_ui.clear_selection()
	if build_tools!=null:build_tools.cancel()
	if interaction!=null: interaction.cancel(false)
	selected_kind=""; selected_id=-1;selected_stored_id=-1
	if is_instance_valid(tool_text): tool_text.text="Choose an item · click a floor tile to place"

func _rotate():
	if save_recovery_blocked:return
	if build_tools!=null and build_tools.active():build_tools.rotate();return
	if interaction!=null: interaction.rotate_selection()

func _expand():
	for parcel in model.expansion_parcels():
		if not parcel.owned:
			_buy_parcel(str(parcel.id));return

func _buy_parcel(parcel_id: String):
	if not editing:return
	if save_recovery_blocked:return
	if model.buy_parcel(parcel_id):
		_cancel_selection();_rebuild_room();_update_ui()

func _hire():_hire_staff("chef")
func _hire_staff(role:String):
	if save_recovery_blocked:return
	if model.hire_staff(role):_update_people();_sync_staff_duty();_update_ui()
func _change_staff_duty(role:String,change:int):
	if save_recovery_blocked:return
	var before_revision = model.revision
	if model.request_duty(role,change):
		_sync_staff_duty()
		# A shift changes the roster, not the floor. Carry forward a current
		# assignment only if no nested edit or newly affected role invalidated it.
		if idle_home_revision == before_revision and model.revision == before_revision + 1 and _idle_home_inputs() == _idle_home_source:
			idle_home_revision = model.revision
		_update_ui()
func _sync_staff_duty():
	model.checkout_staff_claims.clear()
	for worker in staff_states:
		model.checkout_staff_claims.append(worker.pos)
		for route_index in range(int(worker.index),worker.path.size()):model.checkout_staff_claims.append(model.cell_center(worker.path[route_index]))
	var home_assignment_changed=false;var counts={"chef":0,"waiter":0,"cleaner":0,"cashier":0};var ranks={"chef":0,"waiter":0,"cleaner":0,"cashier":0}
	for staff in staff_states:
		var role=str(staff.role);var wanted=int(ranks[role])<int(model.duty_targets[role]);ranks[role]+=1
		var working=wanted or staff.job_kind!=""
		var pending=not wanted and staff.job_kind!=""
		if bool(staff.get("on_duty",true))!=working:
			# Only effective chef/cleaner duty changes alter reserved home choices.
			if role=="chef" or role=="cleaner":home_assignment_changed=true
			staff.blocked_reason=""
		staff.on_duty=working;staff.duty_pending=pending
		if working:counts[role]+=1
	if not staff_states.is_empty():model.duty_counts=counts
	if home_assignment_changed:idle_home_revision=-1
func _staff_on_duty()->bool:
	if model.operating_open or not model.customers.is_empty() or not floor_tasks.messes.is_empty() or not dishwashing.dishes.is_empty():return true
	for staff in staff_states:
		if staff.job_kind!="":return true
	return false

const EditPlan=preload("res://scripts/gameplay/cafe_edit_plan.gd")
var sell_plan=EditPlan.new()
var store_plan=EditPlan.new()
func _store_quote()->Dictionary:return store_plan.prepare_store(model,selected_id)
func _store_selected():
	if save_recovery_blocked or not editing or selected_id<0:return
	var quote=_store_quote()
	if store_plan.commit(model,quote):_cancel_selection();_rebuild_furniture();_update_ui()

func _sell_quote()->Dictionary:
	return sell_plan.prepare_sell(model,selected_id,EditPlan.Context.DECORATE)
func _sell():
	if save_recovery_blocked or not editing or selected_id<0:return
	var quote=_sell_quote()
	if sell_plan.commit(model,quote):
		_cancel_selection();_rebuild_furniture();_update_ui()

func _update_ui():
	_filter_catalog()
	top_text.text="Leaf Coins  %s" % Money.amount(model.coins)
	if is_instance_valid(detail_stats): detail_stats.text="%s served · %s guests" % [model.served,model.customers.size()]
	pause_button.text="Resume" if paused else "Pause"
	edit_button.text="Done decorating" if editing else "Decorate"
	if is_instance_valid(business_button):business_button.text="Close cafe" if model.operating_open else "Open cafe"
	if not virtual_catalog:
		for kind in catalog_prices:
			var cost=model.price_of(kind);catalog_prices[kind].text="Included" if cost==0 else Money.amount(cost)+" coins"
	if is_instance_valid(expand_button):
		expand_button.disabled=model.expanded or save_recovery_blocked
		var next_plot=model.next_parcel()
		expand_button.text="All plots owned" if next_plot.is_empty() else "Next plot · %s"%Money.amount(int(next_plot.cost))
	if is_instance_valid(state_badge): state_badge.text="Recovery" if save_recovery_blocked else ("Unsaved" if progress_unsaved else ("Decorating" if editing else ("Paused" if paused else model.operating_status())))
	if settings_controls!=null: settings_controls.sync()
	if build_tools!=null:build_tools.sync()
	if compact_ui!=null:compact_ui.sync()

func _service_save_snapshot()->Dictionary:
	if editing and model.decoration_session_active:return model._decoration_baseline.service_snapshot.duplicate(true)
	_sync_staff_duty();_sync_service_guests()
	var snapshot := _current_service_snapshot()
	if is_instance_valid(illustration) and illustration.get("plain_water") != null:
		illustration.plain_water.save_glasses(service_guests,snapshot)
	return snapshot

func _current_service_snapshot()->Dictionary:
	var records=[]
	for id in service_guests:
		var record=service_guests[id].duplicate(true);record.erase("guest");record["guest_id"]=int(id);records.append(record)
	var staff=[]
	for source in staff_states:
		var state={}
		for key in ["role","on_duty","duty_pending","pos","destination","path","index","yield_time","blocked_reason","blocked_target_id","blocked_guest_id","job_guest_id","job_mess_id","job_dish_id","job_token","job_kind","job_step","job_elapsed","station_id","blocked_time","stalled_time","art_heading","table_face_id","table_face_cell"]:
			if source.has(key):state[key]=source[key].duplicate(true) if source[key] is Array or source[key] is Dictionary else source[key]
		staff.append(state)
	var result= {"version":SaveContract.SERVICE_VERSION,"checkout_format":SaveContract.CHECKOUT_FORMAT,"serial":service_serial,"records":records,"staff":staff,"animation_time":animation_time,"floor_tasks":floor_tasks.snapshot(),"dishwashing":dishwashing.snapshot()}
	if model.service_snapshot.has("layout_hold"):result.layout_hold=model.service_snapshot.layout_hold.duplicate(true)
	return result

func _service_step_seconds(staff:Dictionary,step:Dictionary,target:Dictionary)->float:
	if _drink_order(staff):
		if step.action=="serving":return DrinkTiming.SERVE
		if step.action=="preparing_drink":return DrinkTiming.PREP
	if step.action=="cooking":return Model.cooking_seconds(Model.stove_speed_multiplier(target))
	if (step.action=="preparing_food" or step.action=="preparing_drink") and service_guests.has(int(staff.job_guest_id)):
		return Menu.prep_seconds(service_guests[int(staff.job_guest_id)],step.action,float(step.seconds))
	return float(step.seconds)

func _restore_service_runtime():
	_reset_service_clock()
	if _stove_art!=null:_stove_art.clear_releases()
	# Homes belong to the runtime roster, even when revision and count match.
	idle_home_revision=-1;idle_home_count=-1
	ground_mess_generation+=1
	var snapshot=model.service_snapshot
	if snapshot.is_empty():
		dishwashing.restore({})
		_update_people()
		if fresh_start and not save_recovery_blocked:_place_fresh_staff_at_posts()
		_sync_service_guests();return
	service_serial=int(snapshot.serial);animation_time=float(snapshot.animation_time)
	floor_tasks.restore(snapshot.get("floor_tasks",{}))
	dishwashing.restore(snapshot.get("dishwashing",{}))
	service_guests.clear()
	for saved in snapshot.records:
		for guest in model.customers:
			if int(guest.id)==int(saved.guest_id):
				var record=saved.duplicate(true);record.erase("guest_id");record["guest"]=guest
				record["meal_wait_seconds"]=float(saved.get("meal_wait_seconds",0.0))
				service_guests[int(guest.id)]=record;break
	# Preserve staff ordering: later chef hires were appended, and payloads
	# refer to stable staff indices. Recreating all chefs first would swap hands.
	for staff in staff_states:staff.node.queue_free()
	staff_states.clear()
	for saved in snapshot.staff:
		_add_staff(str(saved.role),saved.pos)
		var staff=staff_states[-1]
		for key in saved:staff[key]=saved[key].duplicate(true) if saved[key] is Array or saved[key] is Dictionary else saved[key]
		staff.node.position=Vector3(staff.pos.x,0,staff.pos.y)
	_update_people();_sync_service_guests()
	if is_instance_valid(illustration) and illustration.get("plain_water") != null:
		illustration.plain_water.restore_glasses(service_guests,snapshot)
	dishwashing.migrate_legacy()
	for index in range(staff_states.size()):
		var staff=staff_states[index]
		if model.layout_held("staff",index):
			_set_staff_art(staff,"idle",{},0.0,_staff_payload(staff,index));continue
		if staff.job_kind=="":_set_staff_art(staff,"idle",{},0.0,"none");continue
		_prepare_cleanup_step(staff,index);floor_tasks.prepare(staff,index)
		if staff.job_kind=="":_set_staff_art(staff,"idle",{},0.0,"none");continue
		var target=_service_target(staff);var step=SERVICE_STEPS[staff.job_kind][int(staff.job_step)]
		var seconds=_service_step_seconds(staff,step,target)
		var payload=_staff_payload(staff,index)
		var destination=_service_destination(staff,target,Vector2i(floori(staff.pos.x),floori(staff.pos.y))) if not target.is_empty() else Vector2i(-1,-1)
		var arrived=destination!=Vector2i(-1,-1) and staff.pos.distance_to(Vector2(destination)+Vector2(.5,.5))<.03
		var travel_action={"plate":"carrying_to_pass" if staff.role=="chef" else "carrying_plate","covered_plate":"carrying_plate","drink":"carrying_drink","dishes":"carrying_dishes","trash":"carrying_trash"}.get(payload,"walking")
		_set_staff_art(staff,str(step.action) if arrived else travel_action,target,clampf(float(staff.job_elapsed)/seconds,0,1) if arrived else 0.0,payload)
		if arrived and step.action=="taking_payment" and staff.job_elapsed>0:
			var guest=service_guests[int(staff.job_guest_id)].guest
			if guest.phase=="paying" and guest.checkout_token==staff.job_token and guest.checkout_register_id==target.id and guest.checkout_cell==model.workface_cell(target):
				_seed_active_payment(index)

func _place_fresh_staff_at_posts():
	# Only a genuinely new cafe has no saved positions to resume. Use the same
	# reachable posts as ordinary idle work, before its first illustrated frame.
	# Saved snapshots and recovery fallbacks never pass through this placement.
	var claimed=[]
	for index in staff_states.size():
		var staff=staff_states[index]
		var cell=_staff_idle_cell(index,claimed)
		if not _staff_walkable(cell):continue
		claimed.append(cell)
		staff.pos=model.cell_center(cell)
		staff.node.position=Vector3(staff.pos.x,0,staff.pos.y)
		staff.destination=cell;staff.path=[];staff.index=0
		var station=model.get_item(int(staff.get("idle_home_id",-1)))
		_set_staff_art(staff,"standby",station,0.0,"none")

func _on_window_close():
	if settings_controls!=null:settings_controls.flush_preferences()
	# Persist the same validated runtime transaction before an ordinary close.
	# Isolated QA suppresses all writes and can still exit its own process.
	if _save():get_tree().quit()
	elif compact_ui!=null:compact_ui.show_help()

func _recovery_notice()->String:
	return startup_notice if startup_notice!="" else "Saved café needs recovery · original file kept untouched"

func _unsaved_progress_message()->String:
	# Existing Help shows failure details; pending and successful saves stay silent.
	if not progress_unsaved or progress_save_error=="":return ""
	var action="Open Settings → Quick help" if save_recovery_blocked else "Keep this page open; saving will retry" if web_save!=null else "Keep the game open; saving will retry"
	return "Unsaved changes · "+progress_save_error+" · "+action

func _tick_autosave(delta:float):
	# A missed slot retains dirty work. Long frames never burst catch-up writes.
	save_timer+=delta
	if save_timer<AutosavePolicy.INTERVAL_SECONDS:return
	save_timer=fmod(save_timer,AutosavePolicy.INTERVAL_SECONDS)
	if AutosavePolicy.due(OS.has_feature("crazygames"),platform_autosave_dirty,AutosavePolicy.INTERVAL_SECONDS,web_save!=null and web_save.pending,save_recovery_blocked or save_writes_suppressed,interaction!=null and interaction.drag_active):_autosave()

func _autosave():
	if OS.has_feature("web") and not OS.has_feature("crazygames") and web_save!=null:
		return web_save.request_save(true)
	return _save()

func _save():
	if OS.has_feature("web"):return web_save.request_save() if web_save!=null else false
	SaveLog.record("save_requested",{"layer":"native"})
	if save_recovery_blocked or save_writes_suppressed or "--visual-qa" in OS.get_cmdline_user_args() or "--fresh-review" in OS.get_cmdline_user_args() or "--review-checkpoint" in OS.get_cmdline_user_args():
		SaveLog.record("save_skipped",{"layer":"native","code":"RECOVERY_BLOCKED" if save_recovery_blocked else "WRITES_SUPPRESSED"});return true
	# Only this version's profile is mutable. Older import sources and the
	# reconstructed source checkpoint remain byte-for-byte untouched.
	_update_people()
	model.service_snapshot=_service_save_snapshot()
	var dirty_snapshot=platform_dirty_generation
	if not model.save(SAVE_FILE):
		SaveLog.record("save_failure",{"layer":"native","code":"NATIVE_SAVE_FAILED"})
		platform_autosave_dirty=true
		progress_unsaved=true;progress_save_error=model.last_error;return false
	SaveLog.record("save_accepted",{"layer":"native"})
	platform_autosave_dirty=platform_dirty_generation!=dirty_snapshot
	progress_unsaved=platform_autosave_dirty;progress_save_error=""
	return true

func _input(event):
	if cafe_intro!=null and cafe_intro.active and web_lifecycle!=null and web_lifecycle.consume_canceled_session_press(event):
		get_viewport().set_input_as_handled();return
	if cafe_intro!=null and cafe_intro.handle_input(event):
		get_viewport().set_input_as_handled();return
	if web_lifecycle!=null and web_lifecycle.handle_input(event):
		get_viewport().set_input_as_handled();return
	# A dismissed modal owns its complete pointer sequence before camera pinch.
	if compact_ui!=null and compact_ui.consume_modal_dismissal(event):
		get_viewport().set_input_as_handled();return
	if compact_ui!=null and compact_ui.viewport_too_small:
		get_viewport().set_input_as_handled();return
	if camera_gestures!=null and camera_gestures.handle_input(event):
		get_viewport().set_input_as_handled();return
	# Touch ownership must see releases first. A world drag released over the
	# guide is canceled before its GUI button receives input, never left held.
	if tutorial!=null and tutorial.owns_pointer(event):
		if interaction!=null:interaction.on_focus_lost()
		if build_tools!=null:build_tools.on_focus_lost()
		return
	if compact_ui!=null and compact_ui.handle_input(event):
		get_viewport().set_input_as_handled();return
	# Modal Controls keep GUI dispatch, but world tools never own their input.
	if compact_ui!=null and compact_ui.has_open_popup():return
	if build_tools!=null and build_tools.handle_input(event):get_viewport().set_input_as_handled();return
	if interaction!=null and interaction.handle_input(event):
		get_viewport().set_input_as_handled();return
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode==KEY_F12: _capture()
		if event.keycode==KEY_F10: _toggle_wall_detail()

func _unhandled_input(event):
	if compact_ui!=null and (compact_ui.viewport_too_small or compact_ui.has_open_popup()):get_viewport().set_input_as_handled();return
	if compact_ui!=null and compact_ui.handle_unhandled_input(event):return
	if build_tools!=null and build_tools.handle_unhandled_input(event):get_viewport().set_input_as_handled();return
	if interaction!=null and interaction.handle_unhandled_input(event): get_viewport().set_input_as_handled()

func _sync_window_scale():
	# Responsive UI lays out in device-independent window units. A fixed
	#1360x880 canvas would letterbox narrow windows before breakpoints run.
	var window=get_window()
	var scale=maxf(1.0,DisplayServer.screen_get_scale(window.current_screen))
	if not is_equal_approx(window.content_scale_factor,scale):window.content_scale_factor=scale
	var view=get_viewport().get_visible_rect().size
	if view!=responsive_view:
		responsive_view=view
		# A late release in the new projection cannot commit a prior GUI/world press.
		if web_lifecycle!=null:web_lifecycle.cancel_pending()
	if compact_ui!=null:compact_ui.sync()
	if is_instance_valid(illustration):
		illustration.update_projection();illustration.queue_redraw()
		if interaction!=null:interaction.pan_offset=illustration.pan_offset

func _notification(what):
	if what==NOTIFICATION_WM_WINDOW_FOCUS_OUT:
		if cafe_intro!=null:cafe_intro.finish()
		if web_lifecycle!=null:web_lifecycle.cancel_pending()
		if compact_ui!=null:compact_ui.cancel_modal_pointer()
		if camera_gestures!=null:camera_gestures.on_focus_lost()
		if interaction!=null:interaction.on_focus_lost()
		if build_tools!=null:build_tools.on_focus_lost()

func _floor_cell(screen: Vector2) -> Vector2i:
	if is_instance_valid(illustration): return illustration.screen_to_cell(screen)
	return Vector2i(-100,-100)

func effective_frame_delta(delta:float)->float:
	# Background time is never applied to simulation, earnings or presentation.
	return 0.0 if browser_suspended or Engine.get_process_frames()<=_resume_frame else delta

func set_browser_suspended(value:bool):
	if value==browser_suspended:return
	browser_suspended=value
	if value:
		if settings_controls!=null:settings_controls.flush_preferences()
		_browser_process_mode=process_mode
		if OS.has_feature("crazygames"):
			var platform=JavaScriptBridge.get_interface("LittleLeafPlatform")
			if platform!=null:platform.update(false)
		process_mode=Node.PROCESS_MODE_DISABLED
	else:
		_resume_frame=Engine.get_process_frames()+1
		process_mode=_browser_process_mode
		if music_resume_pending:
			var resumed_age=music_age
			_switch_music(music_state)
			music_age=resumed_age

# Service transactions advance at 60 Hz regardless of presentation rate.
# Input, music and player-facing timers remain on the display clock.
const SERVICE_STEP := 1.0/60.0
var _service_remainder := 0.0
var _smooth_service := false
# Synchronous catch-up can span several ticks. Simulation always advances,
# including heading, custody and contact. Only the last pose reaches a draw.
var _intermediate_service_step := false
var _check_deadlines := true
var _previous_positions := {}
var service_blend := 1.0

func _reset_service_clock():
	_service_remainder=0.0
	_smooth_service=false
	service_blend=1.0
	_previous_positions.clear()

func _step_service(world_delta:float):
	if model.first_guest_pending and model.operating_open and model._arrival_elapsed+world_delta+.000001>=model.ARRIVAL_INTERVAL:model.first_guest_start=preload("res://scripts/gameplay/cafe_first_guest.gd").offscreen_start(self)
	model.begin_routing()
	_tick_live_service(world_delta)
	if paused or editing or save_recovery_blocked:_intermediate_service_step=false
	_animate_staff(world_delta,true)
	_check_deadlines=true
	model.end_routing()

func _advance_service(elapsed:float):
	# Explicit zero-time refreshes must still synchronize both guest views.
	if elapsed<=0.0:
		_step_service(0.0)
		return
	_service_remainder+=elapsed
	# Hysteresis prevents camera-relative jitter around the 60 Hz boundary.
	if elapsed<SERVICE_STEP*.9:_smooth_service=true
	elif elapsed>SERVICE_STEP*1.1:_smooth_service=false
	var interpolate=_smooth_service
	while _service_remainder+1e-9>=SERVICE_STEP:
		var remaining=maxf(0.0,_service_remainder-SERVICE_STEP)
		var catch_up=remaining+1e-9>=SERVICE_STEP
		# A layout retry can consume the previous art to reconcile a held
		# worker. Keep all intermediate poses in that exceptional case.
		_intermediate_service_step=catch_up and LayoutHold.registry(model.service_snapshot).is_empty()
		if interpolate and not _intermediate_service_step:
			_previous_positions.clear()
			for i in staff_states.size():_previous_positions["staff_%s"%i]=staff_states[i].pos
			for guest in model.customers:_previous_positions["guest_%s"%guest.id]=Vector2(guest.x,guest.z)
		_step_service(SERVICE_STEP)
		_intermediate_service_step=false
		_service_remainder=remaining
		if catch_up:
			_update_people()
			_sync_staff_duty()
		if paused or editing or save_recovery_blocked:
			_service_remainder=0.0
			break
	service_blend=_service_remainder/SERVICE_STEP if interpolate else 1.0
	_mark_platform_dirty()

func service_position(key:String,current:Vector2)->Vector2:
	if service_blend>=1.0:return current
	var previous:Vector2=_previous_positions.get(key,current)
	# Never interpolate a relocation or a newly seated guest across furniture.
	return previous.lerp(current,service_blend) if previous.distance_squared_to(current)<.01 else current

func _process(delta):
	delta=effective_frame_delta(delta)
	if OS.has_feature("web") and OS.has_feature("crazygames"):
		var platform=JavaScriptBridge.get_interface("LittleLeafPlatform")
		if platform!=null:
			if not bool(platform.ready):
				paused=true;save_recovery_blocked=true;save_writes_suppressed=true
				startup_notice="Platform account changed or storage failed. Reload to load progress."
			var playable=preload("res://scripts/platform/cafe_platform_state.gd").playable(paused,editing,save_recovery_blocked,cafe_intro!=null and cafe_intro.active,compact_ui.viewport_too_small,compact_ui.has_open_popup())
			platform.viewportPlayable=not compact_ui.viewport_too_small
			platform.update(playable)
			if platform_music!=null and playable and bool(platform.playing):platform_music.begin()
			AudioServer.set_bus_mute(AudioServer.get_bus_index("Master"),bool(platform.muteAudio))
	var intro_active=cafe_intro!=null and cafe_intro.active
	var world_delta=cafe_intro.motion_delta(delta) if intro_active else delta
	if settings_controls!=null:settings_controls.update_world_sfx()
	if eating_sfx!=null:eating_sfx.tick()
	if compact_ui!=null and compact_ui.viewport_too_small:
		if intro_active:_music_tick(delta)
		return
	if intro_active and world_delta<=0.0:
		_music_tick(delta);return
	if not editing and (paused or save_recovery_blocked or world_delta<=0.0 or _service_remainder+world_delta+1e-9>=SERVICE_STEP):_sync_staff_duty()
	# The descent reveals live service, but still owns all player interaction.
	if not intro_active:
		if interaction!=null: interaction.refresh(get_viewport().get_mouse_position())
		if build_tools!=null:build_tools.refresh(get_viewport().get_mouse_position())
		if compact_ui!=null:compact_ui.update_pointer()
	if compact_ui!=null:compact_ui.tick_earnings(world_delta)
	if not editing and not paused and not save_recovery_blocked:
		_advance_service(world_delta)
		# An interval save must see contact and deadline results through the
		# current frame, even when less than one service tick is outstanding.
		if not intro_active and not save_writes_suppressed and save_timer+delta>=AutosavePolicy.INTERVAL_SECONDS and _service_remainder>1e-9:
			_sync_staff_duty()
			_step_service(_service_remainder)
			_reset_service_clock()
	else:
		_reset_service_clock()
	visual_timer+=world_delta
	# First periodic save remains after entry, never during the title/descent.
	if not intro_active:_tick_autosave(delta)
	if visual_timer>.2:
		visual_timer=0; _update_ui()
	if not editing:_update_people()
	animation_time+=world_delta if not editing and not paused and not save_recovery_blocked else 0.0
	_music_tick(delta)

func _update_people():
	# Keep stable staff indices, including the former drink worker. Both
	# waiters now take whole customer-facing tasks from start to finish.
	var chef_count=0
	for staff in staff_states:
		if staff.role=="chef":chef_count+=1
	while chef_count<model.cooks:
		_add_staff("chef");chef_count+=1
	for role in ["waiter","cleaner","cashier"]:
		var present=0
		for staff in staff_states:
			if staff.role==role:present+=1
		while present<model.staff_count(role):
			if not _add_staff(role):break
			present+=1

func _ensure_checkout_deployment():
	if not model.included_checkout_pending:return
	_sync_staff_duty()
	var actors=[]
	for staff in staff_states:actors.append(staff.pos)
	if model.ensure_basic_register(actors):
		_update_people();_sync_staff_duty();_rebuild_furniture()

func _add_staff(role: String, restored_position=null) -> bool:
	var cashier_start=Vector2.ZERO
	if role=="cashier" and restored_position==null:
		var register=model.checkout_register()
		if register.is_empty():return false
		var rear=model.checkout_rear(register)
		cashier_start=model.cell_center(rear)
		if not _staff_walkable(rear):return false
		for staff in staff_states:
			if staff.pos.distance_to(cashier_start)<.9:return false
		for guest in model.customers:
			if guest.phase not in ["dirty","cleaning"] and Checkout.point(guest).distance_to(cashier_start)<.9:return false
	var n=Node3D.new()
	people.add_child(n)
	var start=Vector2(7.5,1.5)
	var found=false
	for z in range(model.depth):
		for x in range(2,model.width):
			var cell=Vector2i(x,z)
			if not _staff_walkable(cell) or _is_station_workface(cell): continue
			var point=Vector2(x+.5,z+.5)
			var occupied=false
			for staff in staff_states:
				if point.distance_to(staff.pos)<.9: occupied=true;break
			for guest in model.customers:
				if str(guest.phase) not in ["dirty","cleaning"] and point.distance_to(Vector2(float(guest.x),float(guest.z)))<.9: occupied=true;break
			if occupied or _static_service_path(Model.ENTRY_LANDING,cell).is_empty(): continue
			start=point;found=true;break
		if found: break
	if restored_position!=null:start=restored_position
	elif role=="cashier":start=cashier_start
	n.position=Vector3(start.x,0,start.y)
	staff_states.append({"node":n,"role":role,"art_role":role,"pos":start,"destination":Vector2i(-100,-100),"path":[],"index":0,"yield_time":0.0,
		"on_duty":true,"duty_pending":false,"blocked_reason":"","blocked_target_id":-1,"blocked_guest_id":-1,"art_block_reason":"","job_guest_id":-1,"job_token":-1,"job_kind":"","job_step":0,"job_elapsed":0.0,"station_id":-1,"blocked_time":0.0,"stalled_time":0.0,
		"table_face_id":-1,"table_face_cell":Vector2i(-1,-1),"idle_home_id":-1,"idle_home_cell":Vector2i(-1,-1),"idle_return_delay":0.0,
		"art_action":"idle","art_phase":0.0,"art_contact":false,"art_tool":"none","art_service_kind":"","art_guest_id":-1,"art_guest_phase":"","art_target":start,"art_target_id":-1,"art_station":start,"art_payload":"none"})
	return true

# Build once per synchronous movement pass. Keep item order so bins before
# a matching service face still query the wall index in their original order.
func _idle_stations(frame:Dictionary)->Dictionary:
	if frame.has("idle_stations"):return frame.idle_stations
	var station_ordinals={}
	var bins=[]
	for ordinal in model.items.size():
		var item:Dictionary=model.items[ordinal]
		var kind=model.service_kind(item.kind)
		if kind=="bin":bins.append([ordinal,item]);continue
		if not kind in ["stove","beverage","sink","register"]:continue
		var face:Vector2i=model.workface_cell(item)
		if not station_ordinals.has(face):station_ordinals[face]=ordinal
		if kind in ["register"]:
			var rear=Vector2i(int(item.x),int(item.z))*2-face
			if not station_ordinals.has(rear):station_ordinals[rear]=ordinal
	var result={"faces":station_ordinals,"bins":bins}
	if frame.get("navigation_occupancy")!=null:frame.idle_stations=result
	return result

func _idle_workface(cell:Vector2i,stations:Dictionary)->bool:
	var first:int=stations.faces.get(cell,model.items.size())
	for entry in stations.bins:
		if entry[0]>=first:break
		if model.bin_service_cells(entry[1]).has(cell):return true
	return first<model.items.size()

func _is_station_workface(cell: Vector2i) -> bool:
	for item in model.items:
		if str(item.kind)=="bin" and model.bin_service_cells(item).has(cell):return true
		if model.service_kind(item.kind) in ["stove","beverage","sink","register"] and model.workface_cell(item)==cell: return true
		if str(item.kind) in ["register"] and Vector2i(int(item.x),int(item.z))*2-model.workface_cell(item)==cell: return true
	return false

func _layout_guest_held(id:int)->bool:
	return model.layout_held("guests",id)

# The roster is stable for a synchronous sweep, except at settlement callbacks.
# Keep identity separate from value equality for runtime actors. Detached test
# and preview dictionaries retain the original first-equal lookup semantics.
var _sweep:Variant=null

func _staff_index(staff:Dictionary)->int:
	if _sweep!=null:
		var slot:int=_sweep.identity.get(staff.get("node"),-1)
		if slot>=0 and slot<staff_states.size() and is_same(staff_states[slot],staff):return slot
	return staff_states.find(staff)

class StaffSweep:
	var identity={}
	var homes={}
	var plates={}
	var drinks={}
	var stations={}
	var equipment={}
	var resources={}
	var targets={}
	var claims={}
	var idle_exclusions={}
	var chef_exclusions={}
	var assignment_cells={"peer_cells":null}
	var releasing=true
	var washers={}
	var bodies={}
	var moving=false

	func move_body(before:Vector2i,after:Vector2i):
		if before!=after:
			bodies[before]-=1
			bodies[after]=bodies.get(after,0)+1

	var standing_cursor={}
	var offer_cursor={}
	var demand={}
	var stoves_checked:=false
	var stove_available:=false
	var payment_head=[]
	var work_rows={}
	var claimed:Array

	func index_staff(index:int,staff:Dictionary):
		if is_instance_valid(staff.get("node")):identity[staff.node]=index
		var cell=Vector2i(staff.pos.floor())
		bodies[cell]=bodies.get(cell,0)+1
		var home=staff.get("idle_home_cell",Vector2i(-1,-1))
		homes[home]=homes.get(home,0)+1

	func add_custody(row:Dictionary):
		if row.plate_owner=="station":plates[row.plate_target_id]=plates.get(row.plate_target_id,0)+1
		if row.drink_owner=="station":drinks[row.drink_target_id]=drinks.get(row.drink_target_id,0)+1

	func release_custody(row:Dictionary):
		if row.plate_owner=="station":plates[row.plate_target_id]-=1
		if row.drink_owner=="station":drinks[row.drink_target_id]-=1

	func index_station(index:int,staff:Dictionary,target:Dictionary):
		if target.is_empty() or int(target.id)!=int(staff.station_id):return
		if not equipment.has(target.id):equipment[target.id]={}
		equipment[target.id][index]=true

	func busy(id:int,index:int)->bool:
		if plates.get(id,0)>0 or drinks.get(id,0)>0:return true
		var owners:Dictionary=equipment.get(id,{})
		return owners.size()>int(owners.has(index))

	func claim(cell:Vector2i):
		claims[cell]=claims.get(cell,0)+1

	func reserved(cell:Vector2i,chef:bool)->bool:
		return claims.has(cell) or idle_exclusions.has(cell) or (chef and chef_exclusions.has(cell))

	func publish(index:int,resource:Array):
		var previous=targets.get(index,[])
		if previous==resource:return
		if not previous.is_empty():resources[previous].erase(index)
		if not resource.is_empty():
			if not resources.has(resource):resources[resource]={}
			resources[resource][index]=true
		targets[index]=resource

func _layout_staff_held(staff:Dictionary)->bool:
	return model.layout_held("staff",_staff_index(staff))

func _sync_service_guests():
	var active={}
	for guest in model.customers:
		var id=int(guest.id)
		active[id]=true
		if service_guests.has(id) and is_same(service_guests[id].guest,guest):
			if not _layout_guest_held(id):_update_floor_state(service_guests[id])
			continue
		service_serial+=1
		var phase=str(guest.phase)
		service_guests[id]={"guest":guest,"token":service_serial,"meal_wait_seconds":0.0,
			"order_done":phase in ["cooking","drinking","eating","checkout_wait","checkout_walk","paying","leaving","dirty","cleaning"],"meal_ready":phase in ["drinking","eating","checkout_wait","checkout_walk","paying","leaving","dirty","cleaning"],"drink_ready":phase in ["eating","checkout_wait","checkout_walk","paying","leaving","dirty","cleaning"],"meal_station_id":-1,"meal_pass_id":-1,"pass_reserved":false,"drink_station_id":-1,"floor_cleaned":false,"floor_dirty":phase in ["eating","checkout_wait","checkout_walk","paying","leaving","dirty","cleaning"],
			"meal_done":phase in ["drinking","eating","checkout_wait","checkout_walk","paying","leaving","dirty","cleaning"],
			"drink_done":phase in ["eating","checkout_wait","checkout_walk","paying","leaving","dirty","cleaning"],
			"dishes_collected":false,"table_wiped":false,"cleanup_done":false,"dish_sink_id":-1,"dish_id":-1,
			"plate_owner":"table" if phase in ["drinking","eating","checkout_wait","checkout_walk","paying","leaving","dirty","cleaning"] else "kitchen",
			"plate_staff_index":-1,"plate_target_id":int(guest.table_id) if phase in ["drinking","eating","checkout_wait","checkout_walk","paying","leaving","dirty","cleaning"] else -1,
			"drink_owner":"table" if phase in ["eating","checkout_wait","checkout_walk","paying","leaving","dirty","cleaning"] else "beverage",
			"drink_staff_index":-1,"drink_target_id":int(guest.table_id) if phase in ["eating","checkout_wait","checkout_walk","paying","leaving","dirty","cleaning"] else -1}
		service_menu.bind_order(service_guests[id])
		_init_floor_state(service_guests[id])
		_update_floor_state(service_guests[id])
	for id in service_guests.keys():
		if not active.has(id): service_guests.erase(id)
	_retire_service_station_references()

func _init_floor_state(record:Dictionary):
	var guest=record.guest
	var kind="none";var wet=false
	record.floor_dirty=false;record.floor_cleaned=true
	var table=model.get_item(int(guest.table_id))
	var center=Vector2(float(table.get("x",0))+.5,float(table.get("z",0))+.5)
	var floor_cell=_choose_floor_cell(table)
	var floor_center=Vector2(floor_cell)+Vector2(.5,.5)
	var side=(floor_center-center).normalized()
	var cross=Vector2(-side.y,side.x)
	record.floor_debris=kind;record.floor_spill=wet
	record.trash_owner="none" if kind=="none" else "floor"
	record.trash_staff_index=-1;record.trash_target_id=-1
	record.spill_cleaned=not wet;record.spill_remaining=1.0 if wet else 0.0
	record.floor_cell=floor_cell
	record.floor_target=floor_center+side*.22
	record.debris_target=record.floor_target+cross*.14
	record.spill_target=record.floor_target-cross*.14

func _choose_floor_cell(table:Dictionary)->Vector2i:
	# A mess belongs on a clear floor tile, not the projected chair seat.
	# Prefer the camera-facing sides and pin this tile for the whole job.
	var base=Vector2i(int(table.get("x",0)),int(table.get("z",0)))
	var service_side=base+model.table_service_direction(int(table.get("id",-1)))
	for offset in [Vector2i.RIGHT,Vector2i.DOWN,Vector2i(1,1),Vector2i(2,0),Vector2i(0,2),Vector2i.LEFT,Vector2i.UP,Vector2i(-1,1),Vector2i(1,-1)]:
		var cell=base+offset
		if not _staff_walkable(cell):continue
		if model.has_method("edge_blocked") and absi(offset.x)+absi(offset.y)==1 and model.edge_blocked(base,cell):continue
		if not _static_service_path(service_side,cell).is_empty():return cell
	return service_side

func _is_floor_cleanup(staff:Dictionary)->bool:
	if str(staff.get("job_kind",""))=="floor":return int(staff.job_step)!=2
	if str(staff.get("job_kind",""))!="cleanup":return false
	var index=int(staff.get("job_step",-1))
	return index>=0 and index<SERVICE_STEPS.cleanup.size() and str(SERVICE_STEPS.cleanup[index].action) in ["sweeping","mopping"]

func _task_owned(identity:Array,except_index:int=-1)->bool:
	if _offers!=null and not identity.is_empty():
		for owner in _assignment_owners.get([identity[0],identity[1]],[]):
			if owner[0]!=except_index and WorkClaims.task_conflicts(identity,owner[1]):return true
		return false
	for index in staff_states.size():
		if index!=except_index and WorkClaims.task_conflicts(identity,WorkClaims.task(staff_states[index])):return true
	return false

func _work_intent(staff:Dictionary,target:Dictionary,cell:Vector2i,prospective:Dictionary={})->Dictionary:
	return WorkClaims.contact(staff if prospective.is_empty() else prospective,target,cell,_staff_index(staff))

func _floor_work_intent(staff:Dictionary,entry:Dictionary,cell:Vector2i)->Dictionary:
	var guest=entry.get("guest",{})
	var state={"role":staff.role,"job_kind":"floor" if guest.is_empty() else "cleanup","job_step":0 if guest.is_empty() else 3,"job_token":int(entry.token),"job_guest_id":int(guest.get("id",-1)),"job_mess_id":int(entry.get("id",-1))}
	return _work_intent(staff,{"kind":"floor","id":-1000000-int(entry.get("id",-1))},cell,state)

# Reuse the furniture lookup while the installed layout and seating links
# are identical. Validate guest identity as well as IDs after load/reseating.
var _order_layout:Dictionary={}
var _order_seats:Array=[]
var _order_links:Array=[]

func _same_order_layout()->bool:
	if _order_layout.is_empty() or _order_seats.size()!=model.customers.size() or _order_links!=model.dining_sets:return false
	for i in _order_seats.size():
		var guest:Dictionary=model.customers[i]
		var seat:Vector3i=_order_seats[i]
		if seat!=Vector3i(guest.get("id",-1),guest.get("table_id",-1),guest.get("chair_id",-1)) or not is_same(_order_layout.active.get(guest.id),guest):return false
	return true

func _order_geometry()->Dictionary:
	if _sweep==null or model.active_routes==null or model.get_script()!=Model or not is_same(_work_layout,model.active_routes.layout):
		return model.order_assignment_layout()
	if not _same_order_layout():
		_order_layout=model.order_assignment_layout()
		_order_links=model.dining_sets.duplicate(true)
		_order_seats.clear()
		for guest in model.customers:_order_seats.append(Vector3i(guest.get("id",-1),guest.get("table_id",-1),guest.get("chair_id",-1)))
	return _order_layout


func _workface_layout(frame_claims:Dictionary)->Dictionary:
	if not frame_claims.has("workface_layout"):return {}
	if frame_claims.workface_layout==null:frame_claims.workface_layout=_order_geometry()
	return frame_claims.workface_layout

func _workface_checkout_claimed(frame_claims:Dictionary,cell:Vector2i)->bool:
	if not frame_claims.has("checkout_cells"):return model.checkout_claims().has(cell)
	if frame_claims.checkout_cells==null:frame_claims.checkout_cells=model.checkout_claims()
	return frame_claims.checkout_cells.has(cell)

func _staff_workface_walkable(cell:Vector2i,frame_claims:Dictionary)->bool:
	var occupied=frame_claims.get("navigation_occupancy")
	if occupied==null:return _staff_walkable(cell)
	return model.staff_floor_owned(cell) and not bool(occupied.get(cell,false))

# Floor jobs use synthetic negative target IDs. They have no catalog entry.
# A real installed item with the same name still resolves its live definition.
func _service_target_kind(target:Dictionary)->String:
	var kind:String=target.get("kind","")
	if kind in ["floor","floor_disposal"] and int(target.get("id",0))<0:return kind
	return model.service_kind(kind)

func _work_contact_valid(staff:Dictionary,target:Dictionary,cell:Vector2i,frame_claims:Dictionary={},known_index:int=-1)->bool:
	# Validate the selected endpoint without choosing a destination. This is not
	# a pure read: route misses can populate the worker memo or static path cache.
	if (model.layout_held("staff",known_index) if known_index>=0 else _layout_staff_held(staff)) or staff.job_kind=="" or target.is_empty() or not _staff_workface_walkable(cell,frame_claims) or _workface_checkout_claimed(frame_claims,cell):return false
	var kind=_service_target_kind(target);var valid=false
	if kind=="floor_disposal":valid=cell==Vector2i(staff.pos.floor())
	elif _is_floor_cleanup(staff):
		var record=floor_tasks.record(staff) if staff.job_kind=="floor" else service_guests.get(int(staff.job_guest_id),{})
		var action=str(SERVICE_STEPS[staff.job_kind][int(staff.job_step)].action)
		valid=not record.is_empty() and floor_tasks.geometry.work_cells(record,action).has(cell) and floor_tasks.geometry.space_available(cell)
	elif kind=="table":
		valid=model.ordinary_table_service_face(target,cell,_workface_layout(frame_claims))
		if staff.job_kind=="order" and service_guests.has(int(staff.job_guest_id)):valid=valid or model.order_rear_cell(target,service_guests[int(staff.job_guest_id)].guest,_workface_layout(frame_claims))==cell
	elif kind=="bin":valid=model.bin_service_cells(target,null,_workface_layout(frame_claims)).has(cell)
	elif kind=="stove" and staff.role=="waiter":
		valid=staff.job_kind=="deliver_meal" and int(staff.job_step)==0 and model.stove_pickup_cells(target,frame_claims.get("navigation_occupancy")).has(cell)
	elif kind in ["stove","beverage","sink","register"]:
		var center=Vector2i(int(target.x),int(target.z));var face=model.workface_cell(target)
		if kind=="register" and staff.role=="cashier":face=2*center-face
		valid=cell==face
		if kind=="sink" and staff.job_kind=="cleanup" and int(staff.job_step)==1:
			var direction=face-center;var side=Vector2i(-direction.y,direction.x)
			valid=cell in [face,center+side,center-side]
		valid=valid and not model.edge_blocked(center,cell)
	if not valid:return false
	return _work_route_length(staff,known_index if known_index>=0 else _staff_index(staff),Vector2i(staff.pos.floor()),cell,frame_claims)>=0

func _staff_work_claim(staff:Dictionary,cell:Vector2i,frame_claims:Dictionary={},known_index:int=-1)->Dictionary:
	if staff.get("table_face_cell",Vector2i(-1,-1))!=cell and staff.destination!=cell:return {}
	# Runtime roster slots own distinct staff nodes. Non-roster/synthetic
	# callers preserve Dictionary.find (including its first match and -1).
	if known_index>=0 and not is_instance_valid(staff.get("node")):known_index=-1
	var target=_service_target(staff,known_index)
	if not _work_contact_valid(staff,target,cell,frame_claims,known_index):return {}
	return WorkClaims.contact(staff,target,cell,known_index) if known_index>=0 else _work_intent(staff,target,cell)

func _staff_owns_work_endpoint(staff:Dictionary,cell:Vector2i,known_index:int=-1)->bool:
	return not _staff_work_claim(staff,cell,{},known_index).is_empty()

func _work_cell_available(cell:Vector2i,staff:Dictionary,intent:Dictionary,claimed:Array,frame_claims:Dictionary={})->bool:
	return _available_work_route_length(cell,staff,intent,claimed,frame_claims)>=0

# Index membership, not eligibility: pending peer geometry, jobs and ranks
# are still evaluated live. Realized claims keep their original value/order.
func _mark_work_peer_cell(index:Dictionary,cell:Vector2i,peer:int)->void:
	if not index.has(cell):index[cell]=[peer];return
	var owners:Array=index[cell]
	owners.insert(owners.bsearch(peer),peer)

func _staff_work_peers(cell:Vector2i,frame:Dictionary):
	if not frame.has("peer_cells"):
		if _sweep==null or (not _sweep.releasing and _offers==null):return range(staff_states.size())
		frame=_sweep.assignment_cells
	if frame.peer_cells==null:
		var cells={}
		var positions=[]
		for peer in staff_states.size():
			var recorded:bool=frame.has(peer)
			var staff:Dictionary=staff_states[peer]
			var endpoints=[frame[peer].get("cell",Vector2i(-1,-1))] if recorded else [staff.destination]
			if not recorded:
				var face:Vector2i=staff.get("table_face_cell",Vector2i(-1,-1))
				if face!=endpoints[0]:endpoints.append(face)
			if model.active_routes!=null:
				endpoints=endpoints.filter(func(point):return point.x>=0 and point.y>=0)
			positions.append(endpoints)
			for endpoint in endpoints:
				if not cells.has(endpoint):cells[endpoint]=[]
				cells[endpoint].append(peer)
		frame.peer_cells=cells
		frame.peer_positions=positions
	return frame.peer_cells.get(cell,[])

func _publish_assignment(peer:int):
	var frame=_sweep.assignment_cells
	if frame.peer_cells==null:return
	var worker=staff_states[peer]
	var cells=[worker.destination]
	if worker.table_face_cell!=worker.destination:cells.append(worker.table_face_cell)
	cells=cells.filter(func(point):return point.x>=0 and point.y>=0)
	if frame.peer_positions[peer]==cells:return
	for old in frame.peer_positions[peer]:frame.peer_cells[old].erase(peer)
	for cell in cells:_mark_work_peer_cell(frame.peer_cells,cell,peer)
	frame.peer_positions[peer]=cells

func _publish_work_peer(frame:Dictionary,peer:int,cell:Vector2i)->void:
	if frame.peer_cells==null:return
	var index:Dictionary=frame.peer_cells
	var endpoints:Array=frame.peer_positions[peer]
	if endpoints==[cell]:return
	for previous in endpoints:index[previous].erase(peer)
	_mark_work_peer_cell(index,cell,peer)
	frame.peer_positions[peer]=[cell]

func _available_work_route_length(cell:Vector2i,staff:Dictionary,intent:Dictionary,claimed:Array,frame_claims:Dictionary={})->int:
	if intent.is_empty():return -1
	var own=int(intent.get("worker",-1))
	if own<0 or own>=staff_states.size() or not is_same(staff_states[own],staff):own=_staff_index(staff)
	if model.layout_held("staff",own) or not _staff_workface_walkable(cell,frame_claims) or _workface_checkout_claimed(frame_claims,cell):return -1
	var route_length=_work_route_length(staff,own,Vector2i(staff.pos.floor()),cell,frame_claims)
	if route_length<0:return -1
	# Plan one real geometry-valid endpoint per task so idle standing gives way
	# to all work. Resource/task acquisition remains in the assignment owners.
	if bool(frame_claims.get("planning",false)):return route_length
	var remaining=_sweep.claims.get(cell,0) if _sweep!=null and is_same(claimed,_sweep.claimed) else claimed.count(cell)
	for index in _staff_work_peers(cell,frame_claims):
		if index==own:continue
		if frame_claims.has(index):
			var snapshot:Dictionary=frame_claims[index]
			if snapshot.get("cell",Vector2i(-1,-1))!=cell:continue
			if bool(snapshot.get("claimed",true)):remaining-=1
			if WorkClaims.conflicts(intent,snapshot):return -1
		else:
			var peer=_staff_work_claim(staff_states[index],cell,frame_claims,index)
			if not WorkClaims.conflicts(intent,peer):continue
			# Duplicate task ownership is never arbitration. Other exclusive
			# work follows the existing order, including chef incumbency/fairness.
			if WorkClaims.task_conflicts(intent.task,peer.task):return -1
			# Independent shared-stance work cannot steal a real selected
			# equipment workspace, including an in-flight later roster owner.
			if not intent.exclusive and peer.exclusive:return -1
			if own<0:return -1
			# Only active cooks can change slots. Every other pair stays
			# in roster order even when the chef priority order changes.
			if staff.job_kind!="cook" and staff_states[index].job_kind!="cook":
				if index<own:return -1
			else:
				var order=_chef_work_order()
				if order.find(index)<order.find(own):return -1
	# Only identifiable frame claims can be waived, never anonymous extras.
	return route_length if remaining<=0 else -1

func _table_face_available(cell:Vector2i,staff:Dictionary,claimed:Array,intent:Dictionary={},frame_claims:Dictionary={})->bool:
	if intent.is_empty():intent=_work_intent(staff,_service_target(staff),cell)
	return _work_cell_available(cell,staff,intent,claimed,frame_claims)

func _work_route_length(staff:Dictionary,staff_index:int,from:Vector2i,cell:Vector2i,frame_claims:Dictionary={})->int:
	if model.active_routes!=null:
		var cost=model.active_routes.service.distance(from,cell) if staff_index<0 else model.active_routes.staff.distance(Vector2i(staff.pos.floor()),cell)
		return 0 if cost<0 and from==cell else cost
	# Cache positive and negative route lengths, never claims or diner eligibility.
	# Only owned floor candidates enter: at most MAX_WIDTH*MAX_DEPTH (324) small
	# verdicts per staff. A changed start/topology drops the entire prior set.
	var geometry=frame_claims.get("route_geometry")
	var key=[model.navigation_signature() if geometry==null else geometry,from]
	if staff.get("work_route_key",[])!=key:
		if geometry!=null:key[0]=geometry.duplicate()
		staff.work_route_key=key;staff.work_route_lengths={}
	if not staff.work_route_lengths.has(cell):
		var route=_staff_route(staff_index,cell) if staff_index>=0 else _static_service_path(from,cell)
		staff.work_route_lengths[cell]=Model.RouteTable.cost(from,route) if not route.is_empty() or from==cell else -1
	return int(staff.work_route_lengths[cell])

func _work_route_is_warm(staff:Dictionary,geometry:Variant)->bool:
	if geometry==null:return false
	if model.active_routes!=null:return model.active_routes.staff.index(Vector2i(staff.pos.floor()))>=0
	var key:Array=staff.get("work_route_key",[])
	return key.size()==2 and key[0]==geometry and key[1]==Vector2i(staff.pos.floor()) and staff.work_route_lengths.has(staff.destination)

func _order_face_route_length(staff:Dictionary,staff_index:int,from:Vector2i,cell:Vector2i,claimed:Array,intent:Dictionary,frame_claims:Dictionary)->int:
	if intent.is_empty():intent=_work_intent(staff,_service_target(staff),cell)
	var available_length=_available_work_route_length(cell,staff,intent,claimed,frame_claims)
	if available_length<0 or from==Vector2i(staff.pos.floor()):return available_length
	# The availability verdict always uses the live start. An explicitly
	# different planning start still requires its own original route query.
	return _work_route_length(staff,staff_index,from,cell,frame_claims)

func _table_service_destination(staff:Dictionary,item:Dictionary,from:Vector2i,claimed:Array,order_guest:Dictionary={},frame_claims:Dictionary={},order_layout:Dictionary={})->Vector2i:
	var prospective={}
	if not order_guest.is_empty() and staff.job_kind=="":prospective={"role":staff.role,"job_kind":"order","job_step":0,"job_guest_id":int(order_guest.id),"job_token":int(service_guests[int(order_guest.id)].token)}
	var intent=_work_intent(staff,item,Vector2i(-1,-1),prospective)
	var pinned:Vector2i=staff.get("table_face_cell",Vector2i(-1,-1))
	var staff_index=_staff_index(staff)
	var force_replan=float(staff.get("stalled_time",0.0))>.65
	var pinned_to_table=int(staff.get("table_face_id",-1))==int(item.id)
	var tried_ordinary_order_pin=pinned_to_table and not order_guest.is_empty() and model.ordinary_table_service_face(item,pinned,order_layout)
	if tried_ordinary_order_pin and _order_face_route_length(staff,staff_index,from,pinned,claimed,intent,frame_claims)>=0:return pinned
	var cells=model.table_service_cells(item,model.items,order_layout)
	var rear=model.order_rear_cell(item,order_guest,order_layout) if not order_guest.is_empty() else Vector2i(-1,-1)
	if rear!=Vector2i(-1,-1):cells.append(rear)
	if not tried_ordinary_order_pin and pinned_to_table and cells.has(pinned):
		if not order_guest.is_empty():
			if _order_face_route_length(staff,staff_index,from,pinned,claimed,intent,frame_claims)>=0:return pinned
		elif _table_face_available(pinned,staff,claimed,intent,frame_claims) and not _static_service_path(from,pinned).is_empty():
			if not force_replan or staff_index<0 or from==pinned or not _staff_route(staff_index,pinned).is_empty():return pinned
	var best=Vector2i(-1,-1);var shortest=1000000
	for cell in cells:
		# The rear is a fallback only. A still-valid pinned rear above remains
		# stable even if an ordinary table face becomes available during travel.
		if cell==rear and best!=Vector2i(-1,-1):break
		var length=-1
		if not order_guest.is_empty():length=_order_face_route_length(staff,staff_index,from,cell,claimed,intent,frame_claims)
		else:
			if not _table_face_available(cell,staff,claimed,intent,frame_claims):continue
			var route=_staff_route(staff_index,cell) if staff_index>=0 else _static_service_path(from,cell)
			if not route.is_empty() or from==cell:length=Model.RouteTable.cost(from,route)
		if length>=0 and length<shortest:best=cell;shortest=length
	staff.table_face_id=int(item.id) if best!=Vector2i(-1,-1) else -1
	staff.table_face_cell=best
	return best

func _bin_service_destination(staff:Dictionary,item:Dictionary,from:Vector2i,claimed:Array,frame_claims:Dictionary={})->Vector2i:
	return _side_service_destination(staff,item,from,claimed,frame_claims,model.bin_service_cells(item,null,_workface_layout(frame_claims)))

func _side_service_destination(staff:Dictionary,item:Dictionary,from:Vector2i,claimed:Array,frame_claims:Dictionary,cells:Array[Vector2i])->Vector2i:
	var intent=_work_intent(staff,item,Vector2i(-1,-1))
	var staff_index=_staff_index(staff)
	var pinned:Vector2i=staff.get("destination",Vector2i(-1,-1))
	# Keep an in-flight approach stable. Replan when a peer, wall or changed
	# layout makes that route unavailable; no new persistent save fields.
	if cells.has(pinned) and _table_face_available(pinned,staff,claimed,intent,frame_claims):
		if staff_index>=0:
			if (from==pinned or not _staff_route(staff_index,pinned).is_empty()):return pinned
		elif not _static_service_path(from,pinned).is_empty():return pinned
	var best=Vector2i(-1,-1);var shortest=1000000
	for cell in cells:
		if not _table_face_available(cell,staff,claimed,intent,frame_claims):continue
		var route=_staff_route(staff_index,cell) if staff_index>=0 else _static_service_path(from,cell)
		if route.is_empty() and from!=cell:continue
		var cost=Model.RouteTable.cost(from,route)
		if cost<shortest:best=cell;shortest=cost
	return best

func _service_destination(staff:Dictionary,item:Dictionary,from:Vector2i,claimed=[],front_claims:Dictionary={})->Vector2i:
	if str(item.get("kind",""))=="floor_disposal":
		return from if _staff_walkable(from) and _work_cell_available(from,staff,_work_intent(staff,item,from),claimed,front_claims) else Vector2i(-1,-1)
	if staff.job_kind=="floor" and _is_floor_cleanup(staff):return floor_tasks.destination(staff,from,claimed,front_claims)
	if _is_floor_cleanup(staff) and service_guests.has(int(staff.job_guest_id)):
		staff.table_face_id=-1;staff.table_face_cell=Vector2i(-1,-1)
		return floor_tasks.destination_for_record(service_guests[int(staff.job_guest_id)],staff,from,claimed,front_claims)
	if str(item.get("kind",""))=="table":
		var guest:Dictionary=service_guests.get(int(staff.job_guest_id),{}).get("guest",{}) if staff.job_kind=="order" else {}
		return _table_service_destination(staff,item,from,claimed,guest,front_claims,_workface_layout(front_claims))
	staff.table_face_id=-1;staff.table_face_cell=Vector2i(-1,-1)
	if str(item.get("kind",""))=="bin":return _bin_service_destination(staff,item,from,claimed,front_claims)
	if staff.job_kind=="deliver_meal" and int(staff.job_step)==0 and staff.role=="waiter" and _service_target_kind(item)=="stove":
		return _side_service_destination(staff,item,from,claimed,front_claims,model.stove_pickup_cells(item,front_claims.get("navigation_occupancy")))
	if str(item.get("kind",""))=="sink":
		if staff.job_kind=="cleanup" and int(staff.job_step)==1:return dishwashing.drop_destination(staff,item,from,claimed,bool(front_claims.get("planning",false)),front_claims)
		if not bool(front_claims.get("planning",false)) and not dishwashing.front_available(staff,item,claimed,front_claims):return Vector2i(-1,-1)
	var cell=_service_cell(item,from,[],str(staff.role))
	return cell if cell!=Vector2i(-1,-1) and _work_cell_available(cell,staff,_work_intent(staff,item,from),claimed,front_claims) else Vector2i(-1,-1)

func _update_floor_state(record:Dictionary):
	var guest=record.guest
	if bool(guest.get("withdrawn",false)):
		for key in ["order_done","meal_ready","drink_ready","meal_done","drink_done","dishes_collected","table_wiped","cleanup_done","floor_cleaned","spill_cleaned"]:record[key]=true
		record.floor_dirty=false;record.floor_debris="none";record.floor_spill=false;record.spill_remaining=0.0
		record.plate_owner="clean";record.drink_owner="cleared";record.trash_owner="none"
		return
	var after_meal=str(guest.phase) in ["checkout_wait","checkout_walk","paying","leaving","dirty","cleaning"]
	var during_meal=str(guest.phase)=="eating" and float(guest.elapsed)>=float(guest.duration)*.55
	if (after_meal or during_meal) and not bool(record.floor_cleaned):record.floor_dirty=true

func _cleanup_step_needed(record:Dictionary,action:String,debris_kind="")->bool:
	match action:
		"collecting":return not record.dishes_collected
		"dropping_dishes":return record.plate_owner=="staff"
		"wiping":return not record.table_wiped
		"sweeping":return record.floor_debris in ["banana","crumbs"] and record.trash_owner=="floor" and (debris_kind=="" or record.floor_debris==debris_kind)
		"disposing_trash":return record.trash_owner in ["staff","bin"]
		"mopping":return record.floor_spill and not record.spill_cleaned
	return false

func _cleanup_role_step(record:Dictionary,role:String)->int:
	# Keep the save's seven stage indices: table 0–2, floor 3–6.
	for candidate in (range(0,3) if role=="waiter" else range(3,7)):
		var step=SERVICE_STEPS.cleanup[candidate]
		if _cleanup_step_needed(record,str(step.action),step.get("debris_kind","")):return candidate
	return SERVICE_STEPS.cleanup.size()

# Transient identities intentionally are not saved: a restore invalidates old
# clicks even when a saved ledger rewinds its numeric IDs and tokens.
func ground_mess_identity(ledger:String,id:int)->Dictionary:
	var record:Dictionary=floor_tasks.messes.get(id,{}) if ledger=="floor" else service_guests.get(id,{}) if ledger=="guest" else {}
	if record.is_empty():return {}
	return {"generation":ground_mess_generation,"floor_generation":floor_tasks.generation,"floor_instance":floor_tasks.get_instance_id(),"ledger":ledger,"id":id,"token":int(record.token)}

func resolve_ground_mess(identity:Dictionary,visible_only=true)->Dictionary:
	if identity.get("generation",-1)!=ground_mess_generation or identity.get("floor_generation",-1)!=floor_tasks.generation or identity.get("floor_instance",-1)!=floor_tasks.get_instance_id():return {}
	var ledger=str(identity.get("ledger",""));var id=int(identity.get("id",-1))
	var record:Dictionary=floor_tasks.messes.get(id,{}) if ledger=="floor" else service_guests.get(id,{}) if ledger=="guest" else {}
	if record.is_empty() or int(record.token)!=int(identity.get("token",-1)):return {}
	if visible_only and not (bool(record.floor_dirty) and (str(record.trash_owner)=="floor" or (bool(record.floor_spill) and not bool(record.spill_cleaned)))):return {}
	return record

func complete_ground_mess(identity:Dictionary,source="manual")->bool:
	# Manual completion may touch visible ground work only. Tableware, wages,
	# dishwashing and rewards are deliberately outside this boundary.
	if source!="manual":return false
	var record=resolve_ground_mess(identity)
	if record.is_empty():return false
	# A remaining spill can share its record with already carried/bin trash.
	# Only visible floor debris belongs to this click; retain physical custody.
	if str(record.trash_owner)=="floor":
		record.trash_owner="disposed"
		record.trash_staff_index=-1;record.trash_target_id=-1
	record.spill_cleaned=true;record.spill_remaining=0.0
	complete_ground_mess_if_ready(identity)
	return true

func complete_ground_mess_if_ready(identity:Dictionary)->bool:
	var record=resolve_ground_mess(identity,false)
	if record.is_empty() or str(record.trash_owner) not in ["none","disposed"] or not bool(record.spill_cleaned):return false
	var ledger=str(identity.ledger);var id=int(identity.id)
	if ledger=="guest":
		if bool(record.floor_cleaned):return false
		_sync_cleanup_completion(record)
	else:
		return floor_tasks.complete_if_ready(record)
	# Only release floor claims. A waiter can still own dishes/table wiping.
	for staff in staff_states:
		var matches=(ledger=="floor" and staff.job_kind=="floor" and int(staff.job_mess_id)==id) or (ledger=="guest" and staff.job_kind=="cleanup" and int(staff.job_guest_id)==id and int(staff.job_step)>=3)
		if matches and int(staff.job_token)==int(identity.token):_clear_service_job(staff)
	return true

func _sync_cleanup_completion(record:Dictionary):
	# Either worker may finish first. Never erase the other role's work.
	record.floor_cleaned=record.trash_owner in ["none","disposed"] and record.spill_cleaned
	record.floor_dirty=not record.floor_cleaned
	record.cleanup_done=record.dishes_collected and record.plate_owner in ["clean","dish_queue"] and record.drink_owner=="cleared" and record.table_wiped and record.floor_cleaned

func _prepare_cleanup_step(staff:Dictionary,index:int):
	if staff.job_kind!="cleanup" or not service_guests.has(int(staff.job_guest_id)):return
	var record=service_guests[int(staff.job_guest_id)]
	var current_action=str(SERVICE_STEPS.cleanup[mini(int(staff.job_step),SERVICE_STEPS.cleanup.size()-1)].action)
	var held_dishes=record.plate_owner=="staff" and int(record.plate_staff_index)==index
	var held_trash=record.trash_owner=="staff" and int(record.trash_staff_index)==index
	var elapsed=float(staff.job_elapsed);var desired=int(staff.job_step)
	# A legacy cleaner may finish an already-started gesture/transport, but
	# every newly assigned table task belongs to a waiter.
	var legacy_table=staff.role=="cleaner" and int(staff.job_step)<3
	if held_dishes:
		if current_action!="collecting" or elapsed<=0.0:desired=1
	elif held_trash:
		if current_action!="sweeping" or elapsed<=0.0:desired=5
	elif legacy_table and elapsed>0.0:
		pass
	elif elapsed<=0.0:desired=_cleanup_role_step(record,str(staff.role))
	if desired!=int(staff.job_step):
		staff.job_step=desired;staff.job_elapsed=0.0;staff.path.clear();staff.index=0;staff.destination=Vector2i(-100,-100)
		staff.table_face_id=-1;staff.table_face_cell=Vector2i(-1,-1)
	if int(staff.job_step)>=SERVICE_STEPS.cleanup.size():
		complete_ground_mess_if_ready(ground_mess_identity("guest",int(record.guest.id)))
		_sync_cleanup_completion(record);_clear_service_job(staff);return
	var step=SERVICE_STEPS.cleanup[int(staff.job_step)]
	if int(staff.job_step) in [0,1] and (record.plate_owner not in ["dish_queue","clean"] or record.drink_owner=="table"):
		var sink=dishwashing.reserve(record,staff)
		if sink.is_empty():
			staff.station_id=-1;staff.blocked_guest_id=int(staff.job_guest_id);staff.blocked_target_id=-1
			# Capacity alone is not a physical obstruction. A free sink with
			# no usable drop side is, just like a blocked table or beverage tap.
			for basin in model.items:
				if basin.kind=="sink" and dishwashing.load_at(int(basin.id),record)<Dishwashing.CAPACITY:
					staff.blocked_target_id=int(basin.id)
					break
			staff.blocked_reason="Sinks full or blocked · waiting for space" if model.count_kind("sink")>0 else "Add a sink in Decorate"
			return
		staff.station_id=int(sink.id) if int(staff.job_step)==1 else -1
		staff.blocked_reason="";return
	if step.kind=="table":staff.station_id=-1;return
	if step.action=="disposing_trash":
		staff.station_id=-1;staff.blocked_reason="";return
	var current=model.get_item(int(staff.station_id))
	if not current.is_empty() and model.service_kind(current.kind)==step.kind:return
	var station=_service_station(str(step.kind),Vector2i(floori(staff.pos.x),floori(staff.pos.y)),index)
	if not station.is_empty():staff.station_id=int(station.id);staff.blocked_reason="";return
	staff.station_id=-1;staff.blocked_guest_id=int(staff.job_guest_id);staff.blocked_target_id=-1
	for item in model.items:
		if model.service_kind(item.kind)==step.kind:staff.blocked_target_id=int(item.id);break
	staff.blocked_reason=("Add the included trash bin in Decorate" if model.included_bin_pending else "Buy a trash bin in Decorate") if step.kind=="bin" and staff.blocked_target_id<0 else ("Bin sides blocked · clear any adjacent side in Decorate" if step.kind=="bin" else "%s front blocked · make space in Decorate"%str(step.kind).capitalize())

func _guest_waiting_for_meal(record:Dictionary)->bool:
	var guest:Dictionary=record.get("guest",{})
	# Ordering begins only when the arrival route reaches the actual seat.
	# Keep counting if that seat is relocated; its meal phase is preserved.
	return not _layout_guest_held(int(guest.get("id",-1))) and not model.waiting_for_table_cleanup(guest) and not bool(guest.get("meal_abandoned",false)) and str(guest.get("phase","")) in ["ordering","cooking"] and not bool(record.get("meal_done",false)) and str(record.get("plate_owner",""))!="table"

func _advance_meal_wait(delta:float)->bool:
	if not is_finite(delta) or delta<=0.0:return true
	var due:=false
	for record in service_guests.values():
		if _guest_waiting_for_meal(record):
			record.meal_wait_seconds=minf(1000000000.0,float(record.get("meal_wait_seconds",0.0))+minf(delta,60.0))
			# Normalize accumulated roundoff so saved and displayed clocks agree
			# with the exact deadline used to decide whether the guest leaves.
			if absf(record.meal_wait_seconds-MEAL_DEPARTURE_SECONDS)<1e-9:
				record.meal_wait_seconds=MEAL_DEPARTURE_SECONDS
		# Include paused/held clocks in case they become eligible within
		# this tick. Check actual eligibility only after all meal contacts.
		if float(record.get("meal_wait_seconds",0.0))>=MEAL_DEPARTURE_SECONDS:due=true
	return due

func _guest_bubble_symbol(guest:Dictionary,table_guests:Variant=null)->String:
	var record:Dictionary=service_guests.get(int(guest.id),{})
	var dirty_cue=model.dirty_table_cue(guest,table_guests)
	if not dirty_cue.is_empty():return dirty_cue
	var waited=float(record.get("meal_wait_seconds",0.0))
	if bool(guest.get("meal_abandoned",false)):
		return "meal_abandoned" if Model.angry_departure(guest) and not _layout_guest_held(int(guest.id)) else ""
	if bool(guest.get("seated",false)) and waited>=MEAL_IMPATIENCE_SECONDS and _guest_waiting_for_meal(record):
		return "meal_delay_notice"
	if guest.phase=="ordering" and guest.get("seated",false):
		for worker in staff_states:
			if worker.art_action=="taking_order" and worker.job_guest_id==guest.id and worker.job_token==record.get("token") and worker.art_phase>.05 and worker.art_phase<.95:
				return "…"
	return ""

func _meal_prepared(record:Dictionary)->bool:
	var owner=str(record.plate_owner)
	if owner=="table" and int(record.plate_target_id)==int(record.guest.table_id):return true
	if owner=="station" and int(record.plate_target_id)==int(record.meal_station_id):
		return model.service_kind(model.get_item(int(record.plate_target_id)).get("kind",""))=="stove"
	for worker in staff_states:
		if int(worker.job_guest_id)!=int(record.guest.id) or int(worker.job_token)!=int(record.token):continue
		# The recipe is done during lid descent. Preserve the patience deadline
		# without transferring custody or offering the dish to a waiter yet.
		if worker.job_kind=="cook" and int(worker.job_step)==1:
			var stove=model.get_item(int(worker.station_id))
			if float(worker.job_elapsed)+.000001>=Model.cooking_seconds(Model.stove_speed_multiplier(stove)):return true
		# Cooking actually completed when the existing job entered plating.
		# This saved stage also covers plating and the chef's trip to the pass.
		if worker.job_kind=="cook" and int(worker.job_step)>=2:return true
		if worker.job_kind=="deliver_meal" and bool(record.meal_ready) and owner=="staff" and int(record.plate_staff_index)==_staff_index(worker):return true
	return false

func _resolve_meal_deadlines():
	for record in service_guests.values():
		if float(record.get("meal_wait_seconds",0.0))>=MEAL_DEPARTURE_SECONDS and _guest_waiting_for_meal(record) and not _meal_prepared(record):
			_abandon_unfinished_meal(record)

func _abandon_unfinished_meal(record:Dictionary):
	var guest:Dictionary=record.guest
	if bool(guest.get("meal_abandoned",false)):return
	var old_token=int(record.token);var cleanup_workers=[]
	for worker in staff_states:
		if int(worker.get("blocked_guest_id",-1))==int(guest.id):
			worker.blocked_reason="";worker.blocked_guest_id=-1;worker.blocked_target_id=-1
		if int(worker.job_guest_id)!=int(guest.id) or int(worker.job_token)!=old_token:continue
		if worker.job_kind=="cleanup":
			# Existing real cleanup retains its work/payload under the new token.
			cleanup_workers.append(worker);continue
		_clear_service_job(worker)
		worker.path.clear();worker.index=0;worker.destination=Vector2i(-100,-100)
		worker.yield_time=0.0;worker.blocked_time=0.0;worker.stalled_time=0.0
		_set_staff_art(worker,"idle",{},0.0,"none")
	service_serial+=1;record.token=service_serial
	for worker in cleanup_workers:worker.job_token=record.token
	record.pass_reserved=false;record.meal_station_id=-1;record.meal_pass_id=-1;record.drink_station_id=-1
	record.meal_ready=false;record.meal_done=false
	# Discard only unfinished kitchen payloads. A delivered cup and existing
	# carried/queued dirty dishes still belong to the normal cleanup lifecycle.
	if record.plate_owner in ["kitchen","station"]:
		record.plate_owner="clean";record.plate_staff_index=-1;record.plate_target_id=-1
	if record.drink_owner!="table":
		record.drink_owner="cleared";record.drink_staff_index=-1;record.drink_target_id=-1
	else:
		record.dishes_collected=false;record.table_wiped=false
	if record.plate_owner=="clean" and record.drink_owner=="cleared":
		record.dishes_collected=true;record.table_wiped=true;record.dish_sink_id=-1
	_sync_cleanup_completion(record)
	model.abandon_meal(guest)
	_retire_service_station_references()

const GUEST_HOLD_KEYS={"ordering":"order_done","cooking":"meal_done","drinking":"drink_done","cleaning":"cleanup_done"}
func _tick_live_service(delta: float):
	_retry_layout_holds()
	_sync_service_guests()
	# Advance before model movement: a guest reaching its seat this tick starts
	# at zero, and none of the arrival tick is mistaken for seated waiting.
	_check_deadlines=_advance_meal_wait(delta)
	# A completed real meal settles cooking; the remaining phase lengths and
	# physical-service holds stay timed. Contact alone cannot finish delivery.
	var held=[]
	var confirmed_cleanup:Dictionary={}
	var advances:=delta>0.0 and is_finite(delta)
	for guest in model.customers:
		if _layout_guest_held(int(guest.id)) or not guest.get("mobility",{}).is_empty():continue
		var record=service_guests[int(guest.id)]
		if advances and bool(record.cleanup_done) and Model.is_table_cleanup_debt(guest):
			confirmed_cleanup[int(guest.id)]=guest
			continue
		if str(guest.phase)=="cooking" and advances:
			var delivered=bool(record.meal_ready) and bool(record.meal_done) and not bool(record.dishes_collected)
			if delivered and str(record.plate_owner)=="table" and int(record.plate_target_id)==int(guest.table_id):
				model.complete_meal_delivery(guest)
		var key=GUEST_HOLD_KEYS.get(str(guest.phase),"")
		if key=="" or bool(record[key]): continue
		held.append({"guest":guest,"phase":str(guest.phase),"duration":float(guest.duration)})
		guest.duration=1.0e12
	model.guest_obstacle_positions.clear()
	for staff in staff_states:model.guest_obstacle_positions.append(staff.pos)
	if not confirmed_cleanup.is_empty():model._finish_confirmed_runtime_cleanup(confirmed_cleanup)
	model.tick(delta)
	floor_tasks.observe_walks()
	var payroll=model.advance_payroll(delta,_staff_on_duty())
	if payroll.paid>0:
		if compact_ui!=null:compact_ui.show_wage_payment(int(payroll.paid))
	elif payroll.charged>0 and payroll.due>0:
		if compact_ui!=null:compact_ui.show_wages_due(int(payroll.due))
	for entry in held:
		if str(entry.guest.phase)==entry.phase:
			entry.guest.duration=entry.duration
			entry.guest.elapsed=0.0 if entry.phase=="drinking" else minf(float(entry.guest.elapsed),entry.duration)
	_sync_service_guests()

func _staff_walkable(cell: Vector2i, occupied:Variant=null) -> bool:
	if not model.staff_floor_owned(cell): return false
	if occupied==null and model.active_routes!=null:occupied=model.navigation_cells()
	if occupied!=null:return not occupied.get(cell,false)
	var item=model.item_at(cell.x,cell.y)
	return item.is_empty() or str(item.kind)=="rug"

func _reset_static_service_routes(revision: int = -1) -> void:
	static_service_paths.clear()
	static_service_trees.clear()
	static_service_missed_origins.clear()
	static_service_revision=revision

func _static_service_path(from: Vector2i, to: Vector2i) -> Array:
	if model.active_routes!=null:return model.active_routes.service.route(from,to)
	# Furniture-only reachability is stable while a layout is unchanged. Cache
	# it with a hard size cap; actor bodies are not part of navigation.
	return _path_for_geometry(from,to,hash(model.navigation_signature()))

func _path_for_geometry(from:Vector2i,to:Vector2i,geometry_key:int)->Array:
	if model.active_routes!=null:return model.active_routes.service.route(from,to)
	if static_service_revision!=geometry_key:
		_reset_static_service_routes(geometry_key)
	var key=Vector4i(from.x,from.y,to.x,to.y)
	if static_service_paths.has(key): return static_service_paths[key]
	return _build_static_service_path(from,to,key,geometry_key)

func _build_static_service_path(from:Vector2i,to:Vector2i,key:Vector4i,geometry_key:int,idle_scope:Variant=null)->Array:
	if static_service_paths.size()>=4096: static_service_paths.clear()
	var path:Array[Vector2i]=[]
	if not static_service_trees.has(from) and int(static_service_missed_origins.get(from,0))>=2 and static_service_trees.size()<16:
		static_service_trees[from]=model.path_tree_from(from)
		static_service_missed_origins.erase(from)
	if static_service_trees.has(from):
		path=_static_tree_route(static_service_trees[from],from,to)
	else:
		if idle_scope==null:
			path=model.path_between(from,to)
		else:
			var occupied=model.navigation_cells()
			# The original invalid/identity target paths do not touch a wall.
			if from==to or not model.is_floor_owned(from) or not model.is_floor_owned(to) or occupied.get(from,false) or occupied.get(to,false):
				path=model.path_between(from,to)
			else:
				if idle_scope.get("geometry",-1)!=geometry_key:
					idle_scope.geometry=geometry_key
					idle_scope.tree=model.path_tree_from(from)
				path=_static_tree_route(idle_scope.tree,from,to)
		if static_service_missed_origins.size()<256:static_service_missed_origins[from]=int(static_service_missed_origins.get(from,0))+1
	static_service_paths[key]=path
	return path


func _static_tree_route(previous:Dictionary,from:Vector2i,to:Vector2i)->Array[Vector2i]:
	var path:Array[Vector2i]=[]
	if previous.has(to):
		path.append(to)
		while path[-1]!=from:path.append(previous[path[-1]])
		path.reverse()
	return path

func _idle_scoped_static_path(from:Vector2i,to:Vector2i,scope:Variant,geometry_key:int=hash(model.navigation_signature()))->Array:
	if scope==null or static_service_revision!=geometry_key or static_service_trees.size()<16 or static_service_trees.has(from):
		return _path_for_geometry(from,to,geometry_key)
	var key=Vector4i(from.x,from.y,to.x,to.y)
	if static_service_paths.has(key):return static_service_paths[key]
	return _build_static_service_path(from,to,key,geometry_key,scope)

func _service_cell(item: Dictionary, from=Vector2i(7,1), claimed=[], role="") -> Vector2i:
	if item.is_empty(): return Vector2i(-1,-1)
	if str(item.kind)=="table":
		var best=Vector2i(-1,-1);var shortest=1000000
		for side in model.table_service_cells(item):
			if claimed.has(side):continue
			var route=_static_service_path(from,side)
			if not route.is_empty() and Model.RouteTable.cost(from,route)<shortest:best=side;shortest=Model.RouteTable.cost(from,route)
		return best
	if str(item.kind)=="bin" or (role=="waiter" and _service_target_kind(item)=="stove"):
		var best=Vector2i(-1,-1);var shortest=1000000
		var cells=model.bin_service_cells(item) if str(item.kind)=="bin" else model.stove_pickup_cells(item)
		for cell in cells:
			if claimed.has(cell):continue
			var route=_static_service_path(from,cell)
			if not route.is_empty() and Model.RouteTable.cost(from,route)<shortest:best=cell;shortest=Model.RouteTable.cost(from,route)
		return best
	# Directional stations have one designated rotated +z workface. A blocked
	# front is unavailable; no actor is silently sent around to work from behind.
	if model.service_kind(item.kind) in ["stove","beverage","sink","register"]:
		var face=model.workface_cell(item)
		if str(item.kind)=="register" and role=="cashier": face=Vector2i(int(item.x),int(item.z))*2-face
		if model.active_routes!=null and model.active_routes.faces.has(item.id):
			if not model.active_routes.faces[item.id].has(face) or claimed.has(face):return Vector2i(-1,-1)
			return face if model.active_routes.service.lookup(from,face) else Vector2i(-1,-1)
		if not _staff_walkable(face) or claimed.has(face) or model.edge_blocked(Vector2i(int(item.x),int(item.z)),face): return Vector2i(-1,-1)
		return face if not _static_service_path(from,face).is_empty() else Vector2i(-1,-1)
	var front=[Vector2i.DOWN,Vector2i.LEFT,Vector2i.UP,Vector2i.RIGHT][posmod(int(item.get("rot",0)),4)]
	var directions=[front,Vector2i(front.y,-front.x),Vector2i(-front.y,front.x),-front]
	for direction in directions:
		var cell=Vector2i(int(item.x),int(item.z))+direction
		if not _staff_walkable(cell) or claimed.has(cell) or model.edge_blocked(Vector2i(int(item.x),int(item.z)),cell): continue
		if not _static_service_path(from,cell).is_empty(): return cell
	return Vector2i(-1,-1)

func _item_service_locked(id: int) -> bool:
	if Checkout.busy(model,id) or dishwashing.busy(id):return true
	# The paused decorating UI cannot remove the surface currently holding an
	# action or a dish. Unused stations remain freely editable.
	for staff in staff_states:
		if staff.job_kind!="" and int(staff.station_id)==id: return true
		var target=_service_target(staff)
		if not target.is_empty() and int(target.id)==id: return true
	for record in service_guests.values():
		if record.plate_owner =="station" and int(record.plate_target_id)==id: return true
		if record.drink_owner=="station" and int(record.drink_target_id)==id: return true
		if record.plate_owner=="sink" and int(record.plate_target_id)==id: return true
		if str(record.get("trash_owner","none"))=="bin" and int(record.get("trash_target_id",-1))==id:return true
	return false

func _local_trash_target(staff:Dictionary,known_index:int=-1)->Dictionary:
	# Disposal stays a timed stage for old saves, but needs no furniture trip.
	return {"id":-3000000-(known_index if known_index>=0 else _staff_index(staff)),"kind":"floor_disposal","x":floori(staff.pos.x),"z":floori(staff.pos.y),"rot":0}

func _service_target(staff: Dictionary, known_index:int=-1) -> Dictionary:
	if staff.job_kind=="wash":return dishwashing.target(staff)
	if staff.job_kind=="floor":return floor_tasks.target(staff)
	if staff.job_kind=="" or not service_guests.has(int(staff.job_guest_id)): return {}
	var steps=SERVICE_STEPS[staff.job_kind]
	if int(staff.job_step)<0 or int(staff.job_step)>=steps.size():return {}
	var kind=str(steps[int(staff.job_step)].kind)
	if staff.job_kind=="cleanup" and str(steps[int(staff.job_step)].action)=="disposing_trash":return _local_trash_target(staff,known_index)
	if staff.job_kind=="cleanup" and int(staff.job_step)==0 and int(service_guests[int(staff.job_guest_id)].get("dish_sink_id",-1))<0:return {}
	var guest=service_guests[int(staff.job_guest_id)].guest
	return model.get_item(int(guest.table_id) if kind=="table" else int(staff.station_id))

func _clear_service_job(staff: Dictionary):
	staff.erase("work_wait_seconds");staff.erase("work_endpoint")
	if staff.job_kind=="cleanup" and (staff.role=="waiter" or int(staff.job_step)<3) and service_guests.has(int(staff.job_guest_id)):
		var record=service_guests[int(staff.job_guest_id)]
		if record.plate_owner!="staff":record.dish_sink_id=-1
	staff.job_guest_id=-1; staff.job_mess_id=-1;staff.job_dish_id=-1;staff.job_token=-1; staff.job_kind=""; staff.job_step=0; staff.job_elapsed=0.0; staff.station_id=-1
	staff.table_face_id=-1;staff.table_face_cell=Vector2i(-1,-1)
	staff.erase("work_route_key");staff.erase("work_route_lengths")
	# Release can remove a face before the next blocked floor task is
	# evaluated. Keep the assignment index live across both passes.
	if _sweep!=null and _sweep.releasing and _sweep.assignment_cells.peer_cells!=null:
		var slot=_staff_index(staff)
		if slot>=0:_publish_assignment(slot)
	_retire_service_station_references()

func _retire_service_station_references():
	# These IDs locate unfinished physical work; completed meals do not keep
	# an idle stove, pass or beverage station alive as historical provenance.
	# #563's empty-reference fast path avoids any roster access when there
	# is no work to retire. Group remaining live owners once by visit.
	var owners:Variant=null
	for record in service_guests.values():
		if _layout_guest_held(int(record.guest.id)):continue
		if record.get("meal_station_id")==-1 and record.get("meal_pass_id")==-1 and record.get("drink_station_id")==-1:continue
		if owners==null:
			owners={}
			for peer in staff_states:
				if peer.job_kind not in ["cook","deliver_meal","brew","deliver_drink"]:continue
				var task=[int(peer.job_guest_id),int(peer.job_token)]
				if not owners.has(task):owners[task]=[]
				owners[task].append(peer)
		var needs_stove=record.plate_owner=="station"
		var needs_drink=record.drink_owner=="station"
		for worker in owners.get([int(record.guest.id),int(record.token)],[]):
			match str(worker.job_kind):
				"cook":
					needs_stove=true
				"deliver_meal":
					needs_stove=needs_stove or int(worker.station_id)==int(record.meal_station_id)
				"brew","deliver_drink":needs_drink=true
		if not needs_stove:record.meal_station_id=-1
		if not needs_drink:record.drink_station_id=-1

func _occupied_service_station_ids(staff_index:int)->Dictionary:
	# Derived from live custody and each peer's actual active target. Never
	# retained beyond a query: an earlier worker may have just taken a job.
	var occupied={}
	for record in service_guests.values():
		if record.plate_owner=="station":occupied[int(record.plate_target_id)]=true
		if record.drink_owner=="station":occupied[int(record.drink_target_id)]=true
	for index in staff_states.size():
		if index==staff_index or model.layout_held("staff",index):continue
		var other=staff_states[index]
		if other.job_kind=="":continue
		var target=_service_target(other)
		if not target.is_empty() and int(target.id)==int(other.station_id):occupied[int(target.id)]=true
	return occupied

func _index_service_stations():
	for item in model.items:
		var category=model.service_kind(item.kind)
		if not _sweep.stations.has(category):_sweep.stations[category]=[]
		_sweep.stations[category].append(item)
	for peer in staff_states.size():
		_index_equipment(peer)

func _service_station(kind: String, from: Vector2i, staff_index: int) -> Dictionary:
	# Only assignment adds owners monotonically. Completion and cleanup
	# outside that window still consult live targets.
	if _offers!=null and _sweep!=null:
		if _sweep.stations.is_empty():_index_service_stations()
		for item in _sweep.stations.get(kind,[]):
			if not _sweep.busy(item.id,staff_index) and _service_cell(item,from)!=Vector2i(-1,-1):return item
		return {}
	var occupied={}
	var scanned=false
	for item in model.items:
		if model.service_kind(item.kind)!=kind:continue
		if not scanned:
			occupied=_occupied_service_station_ids(staff_index)
			scanned=true
		if not occupied.has(int(item.id)) and _service_cell(item,from)!=Vector2i(-1,-1):return item
	return {}

func _mark_blocked_job(staff: Dictionary, guest: Dictionary, kind: String, order_layout:Dictionary={}):
	staff.blocked_guest_id=int(guest.id);staff.blocked_target_id=-1
	var station_kind={"cook":"stove","brew":"beverage","cleanup":"sink","deliver_meal":"stove","deliver_drink":"beverage","order":"table","take_payment":"register"}[kind]
	var from=Vector2i(floori(staff.pos.x),floori(staff.pos.y))
	var has_usable=false
	if kind=="deliver_meal":
		var source=model.get_item(int(service_guests[int(guest.id)].plate_target_id))
		if not source.is_empty():
			staff.blocked_target_id=int(source.id)
			staff.blocked_reason="%s pickup side blocked · make space in Decorate"%str(source.kind).capitalize()
		return
	if kind=="order" and not order_layout.is_empty():
		var table:Dictionary=order_layout.records.get(int(guest.table_id),{})
		if not table.is_empty() and str(table.kind)=="table":
			staff.blocked_target_id=int(table.id)
			for side in model.table_service_cells(table,model.items,order_layout):
				if not _static_service_path(from,side).is_empty():has_usable=true;break
		staff.blocked_reason="Waiting for a free table" if has_usable else "Table service side blocked · make space beside the diner in Decorate"
		return
	for item in model.items:
		if model.service_kind(item.kind)!=station_kind or (station_kind=="table" and int(item.id)!=int(guest.table_id)): continue
		staff.blocked_target_id=int(item.id)
		if _service_cell(item,from,[],str(staff.role))!=Vector2i(-1,-1): has_usable=true;break
	staff.blocked_reason="Waiting for a free %s"%station_kind if has_usable else ("Table service side blocked · make space beside the diner in Decorate" if station_kind=="table" else ("%s front blocked · make space in Decorate"%station_kind.capitalize() if staff.blocked_target_id>=0 else "Add a %s in Decorate"%station_kind))

func _cleanup_ready(guest: Dictionary, allow_checkout:bool=false) -> bool:
	if bool(guest.get("withdrawn",false)):return false
	if str(guest.phase) in ["dirty","cleaning"]: return true
	# Table clearing follows the actual chair departure, not payment or exit.
	# Floor jobs retain their existing lifecycle and never borrow this gate.
	var early_table=allow_checkout and str(guest.phase) in ["checkout_walk","checkout_wait","paying"]
	if str(guest.phase)!="leaving" and not early_table:return false
	if bool(guest.get("seated",false)) or bool(guest.get("dismounting",false)) or str(guest.get("mobility",{}).get("kind",""))=="to_assigned_seat":return false
	var chair=model.get_item(int(guest.chair_id))
	var table=model.get_item(int(guest.table_id))
	if chair.is_empty() or table.is_empty(): return false
	var position=Vector2(float(guest.x),float(guest.z))
	return position.distance_to(Vector2(chair.x+.5,chair.z+.5))>.9 and position.distance_to(Vector2(table.x+.5,table.z+.5))>1.3

# A roster pass is synchronous. Index eligible phases once and still
# arbitrate every assignment against ownership as earlier workers commit.
var _offers:Variant=null
var _assignment_owners:Dictionary={}

# Index only during the synchronous assignment sweep. A guest can have
# separate payment, clearing and litter owners. WorkClaims still arbitrates.
func _index_equipment(index:int):
	var worker=staff_states[index]
	if worker.job_kind!="" and not model.layout_held("staff",index):
		_sweep.index_station(index,worker,_service_target(worker,index))

func _index_assignment(index:int):
	var worker=staff_states[index]
	if worker.job_kind=="wash":_sweep.washers[worker.station_id]=true
	var task=WorkClaims.task(worker)
	if task.is_empty():return
	var key=[task[0],task[1]]
	if not _assignment_owners.has(key):_assignment_owners[key]=[]
	_assignment_owners[key].append([index,task])


# Keep order by customer ordinal. A transition rewrites only changed queue
# slots. Reference comparisons also catch save restoration with identical IDs.
var _queues={"order":[],"cook":[],"brew":[],"deliver_meal":[],"deliver_drink":[],"cleanup":[]}
var offer_mutations:=0

func _offer_kind(guest:Dictionary,record:Dictionary)->String:
	if guest.get("withdrawn",false) or _layout_guest_held(int(guest.id)):return ""
	match guest.phase:
		"ordering":
			if not record.order_done:return "order"
		"cooking":
			if not record.meal_ready:return "cook"
			if not record.meal_done and record.plate_owner =="station":return "deliver_meal"
		"drinking":
			if not record.drink_ready:return "brew"
			if not record.drink_done:return "deliver_drink"
		"dirty","cleaning","leaving","checkout_walk","checkout_wait","paying":
			if not record.cleanup_done:return "cleanup"
	return ""

func _service_offers()->Dictionary:
	var counts={}
	for guest in model.customers:
		if guest.get("withdrawn",false) or not service_guests.has(int(guest.id)):continue
		var kind=_offer_kind(guest,service_guests[int(guest.id)])
		if kind=="":continue
		if kind!="cleanup" and (guest.get("meal_abandoned",false) or _assignment_owners.has(["guest",int(guest.id)])):continue
		var ordinal:int=counts.get(kind,0)
		var queue:Array=_queues[kind]
		if ordinal==queue.size():
			queue.append(guest)
			offer_mutations+=1
		elif not is_same(queue[ordinal],guest):
			queue[ordinal]=guest
			offer_mutations+=1
		counts[kind]=ordinal+1
	for kind in _queues:
		var length:int=counts.get(kind,0)
		if _queues[kind].size()!=length:
			offer_mutations+=_queues[kind].size()-length
			_queues[kind].resize(length)
	return _queues

# Resolve shared eligibility once per role. During this synchronous pass
# only a new claim can consume an offer. Paths, holds and the final choice
# still belong to the individual worker. Never persist a negative answer.
func _collect_demand():
	_sweep.payment_head=model.checkout_queue().slice(0,1)

func _unclaimed_cleanup(role:String)->bool:
	for guest in _offers.cleanup:
		var record=service_guests[int(guest.id)]
		if record.cleanup_done or not _cleanup_ready(guest,role=="waiter"):continue
		var step=_cleanup_role_step(record,role)
		if step>=SERVICE_STEPS.cleanup.size():continue
		var domain="table" if step<3 else "floor"
		if not _task_owned(["guest",int(guest.id),int(record.token),domain]):return true
	return false

func _role_has_work(role:String)->bool:
	match role:
		"cashier":
			if _sweep.payment_head.is_empty():return false
			var head=_sweep.payment_head[0]
			return model.checkout_ready(head,int(head.get("checkout_register_id",-1))) and not _task_owned(["guest",int(head.id),0,"payment"])
		"cleaner":
			for dish in dishwashing.dishes.values():
				if not _sweep.washers.has(int(dish.sink_id)) and not model.layout_held("dishes",int(dish.id)) and not _assignment_owners.has(["dish",int(dish.id)]):return true
			for mess in floor_tasks.messes.values():
				if not _assignment_owners.has(["mess",int(mess.id)]) and not model.layout_held("floor",int(mess.id)):return true
			return _unclaimed_cleanup(role)
		"waiter":
			for kind in ["order","deliver_meal","brew","deliver_drink"]:
				if _sweep.offer_cursor.get(kind,0)<_offers[kind].size():return true
			return _unclaimed_cleanup(role)
		"chef":return _sweep.offer_cursor.get("cook",0)<_offers.cook.size()
	return true

func _dispatch_needed(worker:Dictionary,index:int)->bool:
	if _offers==null:return true
	var role:String=worker.role
	if not _sweep.demand.has(role):_sweep.demand[role]=_role_has_work(role)
	if not _sweep.demand[role]:return false
	if role!="chef":return true
	# When every stove is occupied, all idle chefs share the same failure.
	# Keep the original per-origin blocked hint (including the last diner).
	if _sweep.stations.is_empty():_index_service_stations()
	if not _sweep.stoves_checked:
		_sweep.stoves_checked=true
		_sweep.stove_available=false
		for stove in _sweep.stations.get("stove",[]):
			if not _sweep.busy(stove.id,index):
				_sweep.stove_available=true
				break
	if _sweep.stove_available:return true
	if _layout_staff_held(worker) or not worker.get("on_duty",true) or worker.get("duty_pending",false):return true
	var plan:=_work_plans[index]
	var origin:=Vector2i(worker.pos.floor())
	var guest:Dictionary=_offers.cook.back()
	if plan.block_origin!=origin or plan.block_hint.is_empty():
		_mark_blocked_job(worker,guest,"cook")
		plan.block_origin=origin
		plan.block_hint=[worker.blocked_target_id,worker.blocked_reason]
	else:
		worker.blocked_guest_id=int(guest.id)
		worker.blocked_target_id=plan.block_hint[0]
		worker.blocked_reason=plan.block_hint[1]
	return false

func _assign_service_job(staff: Dictionary, index: int):
	if _layout_staff_held(staff):return
	if not bool(staff.get("on_duty",true)) or bool(staff.get("duty_pending",false)):return
	staff.blocked_reason="";staff.blocked_target_id=-1;staff.blocked_guest_id=-1
	var from=Vector2i(floori(staff.pos.x),floori(staff.pos.y))
	if dishwashing.assign(staff,index):return
	for kind in ROLE_JOBS[str(staff.role)]:
		# Cook/brew select a station from the same worker and starting cell
		# regardless of the diner. Until the first success (which returns),
		# only blocked-job diagnostics change; refresh on the next assignment.
		var station_checked=false
		var station_blocked_known=false
		var station_candidate={}
		var station_face=Vector2i(-1,-1)
		var order_layout:Dictionary={}
		var order_retried:=false
		var candidates:Array=model.customers if _offers==null else _offers.get(kind,model.customers)
		if kind=="take_payment":
			# Only the authoritative FIFO head can pass checkout_ready.
			# Do not skip a held or unready head to pay a later guest.
			candidates=_sweep.payment_head if _offers!=null else model.checkout_queue().slice(0,1)
		var serial=_offers!=null and kind not in ["cleanup","take_payment"]
		var cursor:int=_sweep.offer_cursor.get(kind,0) if serial else 0
		for ordinal in range(cursor,candidates.size()):
			var guest=candidates[ordinal]
			if _layout_guest_held(int(guest.id)) or bool(guest.get("withdrawn",false)):continue
			if bool(guest.get("meal_abandoned",false)) and kind!="cleanup":continue
			var record=service_guests[int(guest.id)]
			var phase=str(guest.phase)
			if kind=="take_payment" and not model.checkout_ready(guest,int(guest.get("checkout_register_id",-1))):continue
			if kind=="order" and (phase!="ordering" or record.order_done or model.waiting_for_table_cleanup(guest)): continue
			if kind=="cook" and (phase!="cooking" or record.meal_ready): continue
			if kind=="brew" and (phase!="drinking" or record.drink_ready): continue
			if kind=="deliver_meal" and (phase!="cooking" or not record.meal_ready or record.meal_done or record.plate_owner !="station"): continue
			if kind=="deliver_drink" and (phase!="drinking" or not record.drink_ready or record.drink_done): continue
			if kind=="cleanup" and (not _cleanup_ready(guest,staff.role=="waiter") or record.cleanup_done or _cleanup_role_step(record,str(staff.role))>=SERVICE_STEPS.cleanup.size()): continue
			var task_state={"job_kind":kind,"job_guest_id":int(guest.id),"job_token":int(record.token),"job_step":_cleanup_role_step(record,str(staff.role)) if kind=="cleanup" else 0}
			if _task_owned(WorkClaims.task(task_state),index):
				if serial and cursor==ordinal:
					cursor+=1
					_sweep.offer_cursor[kind]=cursor
				continue
			if kind=="cleanup":
				var cleanup_step=_cleanup_role_step(record,str(staff.role))
				if str(SERVICE_STEPS.cleanup[cleanup_step].action) in ["sweeping","mopping"] and floor_tasks.destination_for_record(record,staff,from,[])==Vector2i(-1,-1):
					staff.blocked_reason="Floor cleanup side blocked · make space beside the mess in Decorate";staff.blocked_target_id=int(guest.table_id);staff.blocked_guest_id=int(guest.id)
					continue
				# Floor work must not depend on a sink or a table-service face.
				staff.job_kind=kind;staff.job_guest_id=int(guest.id);staff.job_token=int(record.token)
				staff.job_step=_cleanup_role_step(record,str(staff.role));staff.job_elapsed=0.0;staff.station_id=-1
				staff.table_face_id=-1;staff.table_face_cell=Vector2i(-1,-1);staff.yield_time=0.0
				_prepare_cleanup_step(staff,index);return
			var station={}
			if kind=="take_payment":station=model.get_item(int(guest.checkout_register_id))
			elif kind=="order": station=model.get_item(int(guest.table_id)) if order_layout.is_empty() else order_layout.records.get(int(guest.table_id),{})
			elif kind=="deliver_meal": station=model.get_item(int(record.plate_target_id))
			elif kind=="deliver_drink": station=model.get_item(int(record.drink_station_id))
			else:
				if not station_checked:
					station_candidate=_service_station({"cleanup":"sink","brew":"beverage","cook":"stove"}[kind],from,index)
					station_face=_service_cell(station_candidate,from,[],str(staff.role))
					station_checked=true
				station=station_candidate
			var service_cell:Vector2i
			if station_checked:service_cell=station_face
			elif kind=="order" and not station.is_empty():service_cell=_table_service_destination(staff,station,from,[],guest,{},order_layout)
			else:service_cell=_service_cell(station,from,[],str(staff.role))
			if service_cell==Vector2i(-1,-1):
				if not station_checked or not station_blocked_known:
					if kind=="order" and not order_retried:
						# Nothing here changes placement/custody; the first successful
						# order returns immediately and the next worker scans live state.
						order_layout=_order_geometry()
						order_retried=true
					_mark_blocked_job(staff,guest,kind,order_layout)
					if station_checked:
						station_blocked_known=true
						# Serial queues contain only unowned jobs in diner order.
						# Cook/brew use the same station for every candidate in
						# this sweep. Keep the final diagnostic without rescanning.
						if serial:
							staff.blocked_guest_id=int(candidates.back().id)
							break
				else:
					# Preserve the final eligible diner's diagnostic identity.
					staff.blocked_guest_id=int(guest.id)
				continue
			staff.blocked_reason="";staff.blocked_target_id=-1;staff.blocked_guest_id=-1
			staff.job_kind=kind;staff.job_guest_id=int(guest.id);staff.job_token=int(record.token)
			staff.job_step=0;staff.job_elapsed=0.0;staff.station_id=int(station.id)
			if kind!="order":staff.table_face_id=-1;staff.table_face_cell=Vector2i(-1,-1)
			staff.yield_time=0.0
			if serial and cursor==ordinal:_sweep.offer_cursor[kind]=cursor+1
			if kind=="take_payment":guest.checkout_token=int(record.token)
			if kind=="cook": record.meal_station_id=int(station.id)
			if kind=="brew": record.drink_station_id=int(station.id)
			return

	floor_tasks.assign(staff,index)

func _is_door_landing(cell:Vector2i)->bool:
	var point=Vector2(cell.x+.5,cell.y+.5)
	for attachment in model.wall_attachments:
		if attachment.kind!="door":continue
		var opening=model.OpeningGeometry.aperture(attachment,model.built_walls)
		if not opening.is_empty() and Geometry2D.get_closest_point_to_segment(point,opening.a,opening.b).distance_to(point)<.76:return true
	return false

func _idle_fallback_door_landing(cell:Vector2i,scope:Array)->bool:
	var apertures=scope[0]
	if apertures is bool:return false
	var saw_door=false
	var point=Vector2(cell.x+.5,cell.y+.5)
	for ordinal in model.wall_attachments.size():
		var attachment=model.wall_attachments[ordinal]
		if attachment.kind!="door":continue
		saw_door=true
		var opening=null if apertures==null else apertures.get(ordinal)
		if opening==null:
			opening=model.OpeningGeometry.aperture(attachment,model.built_walls)
			# Unresolved and nonfinite geometry still follows the stock path.
			if not opening.is_empty() and opening.a.is_finite() and opening.b.is_finite():
				if apertures==null:
					apertures={}
					scope[0]=apertures
				apertures[ordinal]=opening
		if not opening.is_empty() and Geometry2D.get_closest_point_to_segment(point,opening.a,opening.b).distance_to(point)<.76:return true
	if not saw_door:scope[0]=false
	return false

func _standby_cell_static(cell:Vector2i)->bool:
	if not _staff_walkable(cell) or _is_station_workface(cell) or _is_door_landing(cell) or cell==Model.ENTRY_LANDING or cell==Model.ENTRANCE:return false
	# Keep the perimeter entry lanes, dining faces and narrow passages clear.
	if cell.x<=1 or cell.x>=model.width-1 or cell.y>=model.depth-1:return false
	var exits=0
	for direction in [Vector2i.RIGHT,Vector2i.DOWN,Vector2i.LEFT,Vector2i.UP]:
		var neighbor=cell+direction
		if _staff_walkable(neighbor) and not model.edge_blocked(cell,neighbor):exits+=1
		var item=model.item_at(neighbor.x,neighbor.y)
		if not item.is_empty() and item.kind in ["table","chair","bench"]:return false
	if exits<3:return false
	return true

# Capture only at a real rebuild or a successful shift, never in the normal
# per-worker/per-frame fast path. Synchronous observers can replace or mutate
# the layout without bumping revision. Compare values, not identities/hashes.
func _idle_home_inputs() -> Array:
	var definitions := {}
	for item in model.items:
		if not definitions.has(item.kind):
			definitions[item.kind] = [model.furniture_size(item.kind), model.service_kind(item.kind)]
	var roster := []
	for index in staff_states.size():
		var staff = staff_states[index]
		var reserving: bool = staff.role in ["chef", "cleaner"] and bool(staff.get("on_duty", true))
		roster.append([staff.role, reserving, model.layout_held("staff", index),
			staff.get("idle_home_id", -1), staff.get("idle_home_cell", Vector2i(-1, -1))])
	return [model.width, model.depth, model.items, model.owned_parcels, model.built_walls,
		model.wall_attachments, definitions, roster]

func _standby_cells_for_new_layout(reachable:Dictionary)->Array[Vector2i]:
	var w:int=model.width;var h:int=model.depth;var pitch=w+2
	var flags=PackedByteArray();flags.resize((h+2)*pitch)
	var occupied:Dictionary=model.navigation_cells() if model.active_routes!=null else {}
	for item in model.items:
		var bounds:Rect2i=model.furniture_bounds(item)
		for y in range(maxi(-1,bounds.position.y),mini(h+1,bounds.end.y)):
			for x in range(maxi(-1,bounds.position.x),mini(w+1,bounds.end.x)):
				var at=(y+1)*pitch+x+1
				if (flags[at]&1)==0:
					flags[at]|=(3 if item.kind in ["table","chair","bench"] else 1)
					if model.active_routes==null:occupied[Vector2i(x,y)]=item.kind!="rug"
		var faces:Array=[]
		if item.kind=="bin":faces.assign(model.bin_service_cells(item))
		if model.service_kind(item.kind) in ["stove","beverage","sink","register"]:
			var face:Vector2i=model.workface_cell(item);faces.append(face)
			if item.kind=="register":faces.append(2*Vector2i(item.x,item.z)-face)
		for c in faces:
			if c.x>=-1 and c.x<=w and c.y>=-1 and c.y<=h:flags[(c.y+1)*pitch+c.x+1]|=4
	var doors=[]
	for att in model.wall_attachments:
		if att.kind=="door":
			var shape=model.OpeningGeometry.aperture(att,model.built_walls)
			if not shape.is_empty():doors.append(shape)
	var result:Array[Vector2i]=[]
	for z in range(h-1):
		for x in range(2,w-1):
			var here=Vector2i(x,z);var at=(z+1)*pitch+x+1
			if here==Model.ENTRY_LANDING or here==Model.ENTRANCE or not reachable.has(here) or (flags[at]&4)!=0 or not _staff_walkable(here,occupied):continue
			if (flags[at+1]|flags[at-1]|flags[at+pitch]|flags[at-pitch])&2:continue
			var in_door=false;var center=Vector2(x+.5,z+.5)
			for shape in doors:
				if Geometry2D.get_closest_point_to_segment(center,shape.a,shape.b).distance_to(center)<.76:in_door=true;break
			if in_door:continue
			var exits=0
			for dir in [Vector2i.RIGHT,Vector2i.DOWN,Vector2i.LEFT,Vector2i.UP]:
				var beside=here+dir
				if _staff_walkable(beside,occupied) and not model.edge_blocked(here,beside):exits+=1
			if exits>=3:result.append(here)
	return result

func _refresh_idle_homes():
	if idle_home_revision==model.revision and idle_home_count==staff_states.size():return
	idle_home_revision=model.revision;idle_home_count=staff_states.size()
	var reserved=[];var stoves=[]
	var reachable=model._sale_reachable_in(model.items)
	for item in model.items:
		if model.service_kind(item.kind)=="stove" and model._sale_station_usable_in(item,model.items,reachable):stoves.append(item)
	# Keep every still-usable home before assigning a replacement. Otherwise an
	# earlier blocked chef can steal a later chef's working stove by array order.
	var retained={}
	for index in range(staff_states.size()):
		var staff=staff_states[index]
		if model.layout_held("staff",index):continue
		if staff.role!="chef" or not bool(staff.get("on_duty",true)):continue
		for stove in stoves:
			if int(stove.id)==int(staff.get("idle_home_id",-1)) and not reserved.has(model.workface_cell(stove)):
				retained[index]=stove;reserved.append(model.workface_cell(stove));break
	for index in range(staff_states.size()):
		var staff=staff_states[index]
		if model.layout_held("staff",index):continue
		if staff.role!="chef" or not bool(staff.get("on_duty",true)):continue
		var home:Dictionary=retained.get(index,{})
		if home.is_empty():
			for stove in stoves:
				if not reserved.has(model.workface_cell(stove)):
					home=stove;reserved.append(model.workface_cell(stove));break
		staff.idle_home_id=int(home.id) if not home.is_empty() else -1
		staff.idle_home_cell=model.workface_cell(home) if not home.is_empty() else Vector2i(-1,-1)
	# The geometry and the landing do not change between staff assignments.
	# Previously reserved cells never become available during this refresh.
	var reserved_cells:Dictionary={}
	for cell in reserved:reserved_cells[cell]=true
	var static_candidates:Array[Vector2i]=[]
	var groups:Dictionary={}
	for index in range(staff_states.size()):
		var staff=staff_states[index]
		if model.layout_held("staff",index):continue
		if staff.role=="chef" and bool(staff.get("on_duty",true)):continue
		if staff.role=="cashier":
			var register=model.checkout_register()
			staff.idle_home_id=int(register.get("id",-1));staff.idle_home_cell=model.checkout_rear(register) if not register.is_empty() else Vector2i(-1,-1)
			if not register.is_empty():reserved_cells[staff.idle_home_cell]=true
			continue
		var anchor_kind="table" if staff.role=="waiter" else "sink"
		# Keep the front available to active jobs via _idle_cell_clear.
		var assigned=false
		if staff.role=="cleaner" and bool(staff.get("on_duty",true)):
			for station in model.items:
				if model.service_kind(station.kind)!=anchor_kind:continue
				var front=model.workface_cell(station)
				if reserved_cells.has(front) or _is_door_landing(front):continue
				if not model._sale_station_usable_in(station,model.items,reachable):continue
				staff.idle_home_id=int(station.id)
				staff.idle_home_cell=front
				reserved_cells[front]=true
				assigned=true
				break
		if assigned:continue
		if not groups.has(anchor_kind):
			if groups.is_empty():
				var reachable_cells=model.path_tree_from(Model.ENTRY_LANDING)
				if model.get_script()==Model and get_script().get_base_script()==null and model.width>=3 and model.depth>=2 and model.width<=Model.MAX_WIDTH and model.depth<=Model.MAX_DEPTH:
					static_candidates=_standby_cells_for_new_layout(reachable_cells)
				else:
					for z in range(model.depth):
						for x in range(2,model.width-1):
							var cell=Vector2i(x,z)
							if reachable_cells.has(cell) and _standby_cell_static(cell):static_candidates.append(cell)
			var anchor={}
			for item in model.items:
				if model.service_kind(item.kind)==anchor_kind:anchor=item;break
			var focus=Vector2i(int(anchor.get("x",6)),int(anchor.get("z",1)))
			if anchor_kind=="table":
				# Wait in an open aisle near the centre of the dining area.
				var total=Vector2.ZERO
				var count=0
				for item in model.items:
					if item.kind=="table":
						total+=Vector2(item.x,item.z)
						count+=1
				if count>0:focus=Vector2i((total/count).round())
				anchor={}
			var candidates=static_candidates.duplicate()
			candidates.sort_custom(func(a,b):
				var da=absi(a.x-focus.x)+absi(a.y-focus.y);var db=absi(b.x-focus.x)+absi(b.y-focus.y)
				return da<db if da!=db else (a.y<b.y if a.y!=b.y else a.x<b.x))
			groups[anchor_kind]={"id":int(anchor.get("id",-1)),"cells":candidates,"cursor":0}
		var group:Dictionary=groups[anchor_kind]
		var cells:Array=group.cells
		var cursor:int=group.cursor
		while cursor<cells.size() and reserved_cells.has(cells[cursor]):cursor+=1
		staff.idle_home_id=group.id
		staff.idle_home_cell=cells[cursor] if cursor<cells.size() else Vector2i(-1,-1)
		if cursor<cells.size():
			reserved_cells[cells[cursor]]=true
			cursor+=1
		group.cursor=cursor
	_idle_home_source = _idle_home_inputs().duplicate(true)

func _idle_cell_clear(cell:Vector2i,_index:int,claimed:Array,occupied:Variant=null,frame:Dictionary={})->bool:
	# Keep distinct standing destinations, without moving aside for traffic.
	if not _staff_walkable(cell,occupied) or _workface_checkout_claimed(frame,cell):return false
	var doors=frame.get("idle_doors")
	return not (_is_door_landing(cell) if doors==null else _idle_fallback_door_landing(cell,doors)) and not _idle_reserved(cell,_index,claimed,frame)

func _idle_obstructs_guest(_point:Vector2,_guest:Dictionary)->bool:
	# Compatibility helper: people can pass through other people.
	return false

func _idle_reserved(cell:Vector2i,index:int,claimed:Array,frame:Dictionary)->bool:
	if _sweep!=null and is_same(claimed,_sweep.claimed) and frame.has("peer_cells"):
		return _sweep.reserved(cell,staff_states[index].role=="chef")
	return claimed.has(cell)

func _staff_idle_cell(index: int, claimed: Array, allow_home:bool=true, frame_claims:Dictionary={}) -> Vector2i:
	_refresh_idle_homes()
	var occupied=frame_claims.get("navigation_occupancy")
	var geometry=frame_claims.get("route_geometry")
	var geometry_key=model.active_routes.topology_revision if model.active_routes!=null else hash(model.navigation_signature() if geometry==null else geometry)
	var staff=staff_states[index]
	var from=Vector2i(floori(staff.pos.x),floori(staff.pos.y))
	var home:Vector2i=staff.get("idle_home_cell",Vector2i(-1,-1))
	var station=model.get_item(int(staff.get("idle_home_id",-1)))
	# Cache only physical reachability. Doors, checkout, occupied work
	# positions, return delays and earlier roster claims remain live.
	var plan:WorkPlan
	var home_signature:Array=[]
	if _sweep!=null and model.active_routes!=null and index<_work_plans.size() and is_same(_work_layout,model.active_routes.layout):
		plan=_work_plans[index]
		home_signature=[from,home,staff.role,staff.get("on_duty",true),staff.get("idle_home_id",-1),allow_home]
	var physical_home_ok:bool
	if plan!=null and plan.home_key==home_signature:
		physical_home_ok=plan.home_open
	else:
		physical_home_ok=allow_home and home!=Vector2i(-1,-1) and _staff_walkable(home,occupied) and (model.active_routes.service.lookup(from,home)!=0 if model.active_routes!=null else not _path_for_geometry(from,home,geometry_key).is_empty())
		if staff.role=="chef" and bool(staff.get("on_duty",true)) and not station.is_empty():physical_home_ok=physical_home_ok and not model.edge_blocked(home,Vector2i(int(station.x),int(station.z)))
		if plan!=null:
			plan.home_key=home_signature
			plan.home_open=physical_home_ok
	if staff.role=="chef" and bool(staff.get("on_duty",true)) and staff.job_kind=="" and not physical_home_ok and staff.blocked_reason=="" and model.count_service_kind("stove")==0:
		staff.blocked_reason="Add a stove"
		staff.blocked_target_id=int(station.get("id",-1))
	if physical_home_ok and _idle_cell_clear(home,index,claimed,occupied,frame_claims):
		if float(staff.get("idle_return_delay",0.0))<=0.0:return home
	else:staff.idle_return_delay=1.5
	# Choose a free standing destination if the home is statically unavailable
	# or reserved for work. The designated home never follows traffic.
	# A valid current cell has distance zero and therefore wins the same
	# nearest-cell ordering without enumerating the rest of the cafe.
	var stations=_idle_stations(frame_claims)
	if from.x>=1 and from.x<model.width and from.y>=0 and from.y<model.depth and not _idle_workface(from,stations) and _idle_cell_clear(from,index,claimed,occupied,frame_claims):
		var another_home=false
		if _sweep!=null:another_home=_sweep.homes.get(from,0)>int(home==from)
		else:
			for peer in staff_states:
				if not is_same(peer,staff) and peer.get("idle_home_cell",Vector2i(-1,-1))==from:another_home=true;break
		if not another_home and (model.active_routes.service.lookup(from,from)!=0 if model.active_routes!=null else not _path_for_geometry(from,from,geometry_key).is_empty()):return from
	# A saturated pool can otherwise repeat cold searches from this origin.
	# This tree never outlives the fallback or enters the persistent pool.
	var scope:Variant={} if model.active_routes==null and static_service_trees.size()>=16 and not static_service_trees.has(from) and get_script().get_base_script()==null else null
	# This memo is private to this synchronous fallback. Use original
	# resolution for first-seen ordinals, with no dictionary until a valid door.
	var exact_idle_model:bool=get_script().get_base_script()==null and model.get_script()==Model
	# Direct callers have no movement snapshot. Retain the local memo only
	# for stock code, and never carry it across a settlement listener.
	var idle_frame=frame_claims
	if exact_idle_model and not frame_claims.has("checkout_cells"):
		idle_frame={"checkout_cells":null,"idle_doors":[null]}
	# Local first-touch bin geometry, invalidated by the stock navigation cache.
	var bin_memo:Variant=null
	var bin_memo_navigation:Variant=null
	var bin_memo_revision:int=model.revision if exact_idle_model else -1
	# No layout edits or yields inside this scan. Reuse the same first-item
	# occupancy and geometry for every destination, including multi-cell items.
	if occupied==null:occupied=model.navigation_cells()
	var station_ordinals:Dictionary=stations.faces
	var bins:Array=stations.bins
	var after_last:int=model.items.size()
	var reserved_homes={}
	if _sweep==null:
		for peer in staff_states:
			if not is_same(peer,staff):reserved_homes[peer.get("idle_home_cell",Vector2i(-1,-1))]=true
	var best=from;var best_distance=-1
	if model.active_routes!=null:
		# Static exclusions are shared. Re-evaluate work, checkout and home
		# reservations at the point this worker actually chooses a cell.
		var routes=model.active_routes
		if routes.idle==null:
			routes.idle=[]
			for row in model.depth:
				for column in range(1,model.width):
					var candidate=Vector2i(column,row)
					if _staff_walkable(candidate,occupied) and not _idle_workface(candidate,stations) and not _is_door_landing(candidate):
						routes.idle.append(candidate)
		# Stable buckets preserve first-in-row ties. Dynamic claims never
		# enter the shared order, even when the same worker stays idle.
		if not routes.standing.has(from):
			var buckets=[]
			for candidate in routes.idle:
				if not routes.service.lookup(from,candidate):continue
				var distance=absi(candidate.x-from.x)+absi(candidate.y-from.y)
				while buckets.size()<=distance:buckets.append([])
				buckets[distance].append(candidate)
			var ordered=[]
			for bucket in buckets:ordered.append_array(bucket)
			routes.standing[from]=ordered
			var rank_by_cell={}
			for i in ordered.size():rank_by_cell[ordered[i]]=i
			routes.standing_rank[from]=rank_by_cell
		if _sweep!=null:
			# Within one sweep claims can only accumulate. Never skip a
			# reserved home for its own worker. Cache the first remaining
			# public choice per origin and chef exclusion set.
			var key=Vector3i(from.x,from.y,int(staff.role=="chef"))
			var choices:Array=routes.standing[from]
			var cursor:int=_sweep.standing_cursor.get(key,0)
			while cursor<choices.size():
				var candidate:Vector2i=choices[cursor]
				if not _sweep.homes.has(candidate) and not _idle_reserved(candidate,index,claimed,idle_frame) and not _workface_checkout_claimed(idle_frame,candidate):break
				cursor+=1
			_sweep.standing_cursor[key]=cursor
			var rank:int=routes.standing_rank[from].get(home,-1)
			if rank>=0 and rank<cursor and _sweep.homes.get(home,0)==1 and not _idle_reserved(home,index,claimed,idle_frame) and not _workface_checkout_claimed(idle_frame,home):return home
			return choices[cursor] if cursor<choices.size() else from
		for candidate in routes.standing[from]:
			if not reserved_homes.has(candidate) and not claimed.has(candidate) and not _workface_checkout_claimed(idle_frame,candidate):return candidate
		return from
	# Row-major enumeration already breaks equal distances by y, then x.
	for z in range(model.depth):
		for x in range(1,model.width):
			var cell=Vector2i(x,z)
			# Bins preceding the first matching station still query the wall index
			# in original item order, including the original early exit on a hit.
			var first:int=station_ordinals.get(cell,after_last)
			var workface:bool=first<after_last
			for entry in bins:
				var bin_ordinal:=int(entry[0])
				if bin_ordinal>=first:break
				var service_cells:Array[Vector2i]
				if not exact_idle_model or model.revision!=bin_memo_revision:
					service_cells=model.bin_service_cells(entry[1])
				else:
					if bin_memo==null or not is_same(bin_memo_navigation,model._navigation_signature):
						bin_memo={}
						bin_memo_navigation=model._navigation_signature
					# A route query can invalidate the wall index without advancing revision.
					if model._wall_index_revision!=model.revision or not bin_memo.has(bin_ordinal):
						bin_memo[bin_ordinal]=model.bin_service_cells(entry[1])
					service_cells=bin_memo[bin_ordinal]
				if service_cells.has(cell):workface=true;break
			if workface:continue
			if not _idle_cell_clear(cell,index,claimed,occupied,idle_frame):continue
			if reserved_homes.has(cell):continue
			var route=_idle_scoped_static_path(from,cell,scope,geometry_key)
			if route.is_empty():continue
			var distance=absi(x-from.x)+absi(z-from.y)
			if best_distance<0 or distance<best_distance:best=cell;best_distance=distance
	return best

func _staff_route(index: int, destination: Vector2i) -> Array:
	var staff=staff_states[index]
	var start=Vector2i(floori(staff.pos.x),floori(staff.pos.y))
	var centered=staff.pos.distance_to(model.cell_center(start))<.015
	var waypoints=[]
	# Keep the worker save format (an untyped Array of Vector2i).
	waypoints.assign(model.walk_table("staff").route(start,destination,centered))
	return waypoints

# Prefer the other side of a right-angle turn when a colleague is working
# in it. Keep the exact path length, destination and pass-through fallback.
func _clear_dish_corners(staff:Dictionary,path:Array,occupied:Variant):
	if path.size()<2:return
	var start=Vector2i(staff.pos.floor())
	var peers={}
	for other in staff_states:
		if not is_same(other,staff) and other.on_duty:
			peers[Vector2i(other.pos.floor())]=true
	for i in range(path.size()-1):
		var corner:Vector2i=path[i]
		if not peers.has(corner):continue
		var prev:Vector2i=start if i==0 else path[i-1]
		var next:Vector2i=path[i+1]
		if (next-prev).abs()!=Vector2i.ONE or (corner-prev).length_squared()!=1 or (next-corner).length_squared()!=1:continue
		var alternate=prev+next-corner
		if peers.has(alternate) or not _staff_walkable(alternate,occupied):continue
		if model.edge_blocked(prev,alternate) or model.edge_blocked(alternate,next):continue
		path[i]=alternate

func _staff_in_transit(staff: Dictionary) -> bool:
	var center=Vector2(roundi(staff.pos.x-.5)+.5,roundi(staff.pos.y-.5)+.5)
	return staff.pos.distance_to(center)>.015

func _staff_cell_claimed(cell: Vector2i, index: int, _guest_yield=false) -> bool:
	# Destination ownership is separate from floor transit. This helper is
	# used only to pick a workface, never to stop someone crossing its tile.
	if model.checkout_claims().has(cell):return true
	for other_index in staff_states.size():
		if other_index==index:continue
		var other=staff_states[other_index]
		if _staff_owns_work_endpoint(other,cell,other_index):return true
	return false

func _try_peer_retreat(_index: int) -> bool:
	# Legacy diagnostic hook. Pass-through actors never need a deadlock yield.
	return false

func _staff_payload(staff: Dictionary, index: int) -> String:
	if staff.job_kind=="floor":return floor_tasks.payload(staff,index)
	if not service_guests.has(int(staff.job_guest_id)): return "none"
	var record=service_guests[int(staff.job_guest_id)]
	if record.plate_owner=="staff" and int(record.plate_staff_index)==index:
		if staff.job_kind=="deliver_meal" and int(record.meal_pass_id)<0:return "covered_plate"
		return "plate" if staff.job_kind in ["cook","deliver_meal"] else "dishes"
	if record.drink_owner=="staff" and int(record.drink_staff_index)==index: return "drink"
	if str(record.get("trash_owner","none"))=="staff" and int(record.get("trash_staff_index",-1))==index:return "trash"
	return "none"

func _settle_swept_trash(record:Dictionary,action:String,phase:float)->bool:
	if action!="sweeping" or phase<1.0 or record.get("trash_owner")!="floor":return false
	record.trash_owner="disposed";record.trash_staff_index=-1;record.trash_target_id=-1
	return true

func _finish_stove_meal(staff:Dictionary,record:Dictionary,stove:Dictionary,step_back:=false):
	if _sweep!=null:_sweep.release_custody(record)
	record.plate_owner="station";record.plate_target_id=int(stove.id);record.plate_staff_index=-1;record.meal_pass_id=-1
	if _sweep!=null:_sweep.add_custody(record)
	record.meal_ready=true
	_clear_service_job(staff)
	if step_back:
		# Release the meal immediately. Only this chef finishes the gesture.
		staff.stove_exit={"id":int(stove.id),"elapsed":0.0}
		_set_staff_art(staff,"leaving_stove",stove,0.0)
	else:_set_staff_art(staff,"idle",stove,0.0)

func _step_from_stove(staff:Dictionary,delta:float):
	var exit_state:Dictionary=staff.stove_exit
	var stove=model.get_item(exit_state.id)
	exit_state.elapsed+=delta
	var phase=(exit_state.elapsed-StoveLid.STEP_START)/StoveLid.STEP_TIME
	if phase>=1.0 or staff.job_kind!="" or not staff.on_duty or stove.get("kind")!="stove" or model.stove_work_tile(stove)!=Vector2i(staff.pos.floor()):
		staff.erase("stove_exit")
		return
	_set_staff_art(staff,"leaving_stove",stove,phase)

func _service_contact(staff: Dictionary, index: int, action: String, target: Dictionary, phase: float):
	if staff.job_kind=="wash":dishwashing.contact(staff);return
	if staff.job_kind=="floor":
		if not _settle_swept_trash(floor_tasks.record(staff),action,phase):floor_tasks.contact(staff,index,action,target,phase)
		return
	var record:Dictionary=service_guests.get(int(staff.job_guest_id),{})
	if record.is_empty() or int(staff.job_token)!=int(record.token):return
	if bool(record.guest.get("meal_abandoned",false)) and staff.job_kind!="cleanup":return
	if _sweep!=null:_sweep.release_custody(record)
	_apply_contact(staff,index,action,target,phase,record)
	if _sweep!=null:_sweep.add_custody(record)

func _serving_contact(staff:Dictionary,phase:float)->bool:
	if _drink_order(staff):return phase*DrinkTiming.SERVE+.000001>=DrinkTiming.LAND
	return phase>=Model.MEAL_SERVE_PHASE

func _apply_contact(staff:Dictionary,index:int,action:String,target:Dictionary,phase:float,record:Dictionary):
	if action=="plating" and phase>=.65:
		record.plate_owner="staff";record.plate_staff_index=index;record.plate_target_id=-1
	elif action=="preparing_drink" and phase>=1.0:
		record.drink_owner="station";record.drink_staff_index=-1;record.drink_target_id=int(target.id)
	elif action=="collecting_plate" and phase>=Model.MEAL_PICKUP_PHASE and record.plate_owner =="station" and int(record.plate_target_id)==int(target.id):
		if _service_target_kind(target)=="stove" and (staff.role!="waiter" or not _work_contact_valid(staff,target,Vector2i(staff.pos.floor()))):return
		record.plate_owner="staff";record.plate_staff_index=index;record.plate_target_id=-1
		record.pass_reserved=false
	elif action=="collecting_drink" and phase>=Model.DRINK_PICKUP_PHASE:
		record.drink_owner="staff";record.drink_staff_index=index;record.drink_target_id=-1
	elif action=="serving" and _serving_contact(staff,phase):
		if staff.job_kind=="deliver_meal":
			record.plate_owner="table";record.plate_staff_index=-1;record.plate_target_id=int(target.id)
		else:
			record.drink_owner="table";record.drink_staff_index=-1;record.drink_target_id=int(target.id)
	elif action=="collecting" and phase>=.65:
		record.dishes_collected=true
		record.plate_owner="staff";record.plate_staff_index=index;record.plate_target_id=-1
		record.drink_owner="cleared";record.drink_staff_index=-1;record.drink_target_id=-1
	elif action=="sweeping" and phase>=1.0 and record.trash_owner=="floor":
		if not _settle_swept_trash(record,action,phase):
			record.trash_owner="staff";record.trash_staff_index=index;record.trash_target_id=-1
	elif action=="disposing_trash" and phase>=1.0 and record.trash_owner in ["staff","bin"]:
		record.trash_owner="disposed"
		record.trash_staff_index=-1;record.trash_target_id=-1
	elif action=="mopping":
		record.spill_remaining=minf(float(record.spill_remaining),1.0-smoothstep(0.0,1.0,phase))
		if phase>=1.0:record.spill_cleaned=true;record.spill_remaining=0.0
	elif action=="dropping_dishes" and phase>=.65:
		dishwashing.deposit(record,staff,index,target)

const ART_CONTACT_PHASE={"serving":Model.MEAL_SERVE_PHASE,"placing_plate":Model.MEAL_PICKUP_PHASE,"collecting":.65,"collecting_plate":Model.MEAL_PICKUP_PHASE,"collecting_drink":Model.DRINK_PICKUP_PHASE,"washing":.0,"dropping_dishes":.65,"plating":.65,"preparing_drink":1.0,"sweeping":1.0,"disposing_trash":.65,"mopping":1.0}
const ART_SERVICE_KIND={"cook":"meal","deliver_meal":"meal","brew":"drink","deliver_drink":"drink"}
func _set_staff_art(staff: Dictionary, action: String, target: Dictionary, phase: float, payload="none"):
	staff.art_action=action; staff.art_phase=clampf(phase,0.0,1.0); staff.art_payload=payload
	staff.art_tool="broom" if action=="sweeping" else ("dustpan" if payload=="trash" or action=="disposing_trash" else ("cloth" if action=="wiping" else ("mop" if action=="mopping" else ("notepad" if action=="taking_order" else "none"))))
	staff.art_service_kind=ART_SERVICE_KIND.get(str(staff.job_kind),str(staff.job_kind))
	staff.art_role=str(staff.role)
	staff.art_block_reason=str(staff.blocked_reason)
	staff.art_contact=_serving_contact(staff,phase) if action=="serving" else phase>=float(ART_CONTACT_PHASE.get(action,1.0))
	staff.art_guest_id=int(staff.job_guest_id)
	staff.art_guest_phase=str(service_guests[int(staff.job_guest_id)].guest.phase) if service_guests.has(int(staff.job_guest_id)) else ""
	staff.art_target=Vector2(target.x+.5,target.z+.5) if not target.is_empty() else staff.pos
	staff.art_target_id=int(target.id) if not target.is_empty() else -1
	if service_guests.has(int(staff.job_guest_id)):
		var record=service_guests[int(staff.job_guest_id)]
		if action in ["sweeping","mopping"]:staff.art_target=floor_tasks.contact_target(record,staff,action)
	if staff.job_kind=="floor":
		var floor_record=floor_tasks.record(staff)
		if not floor_record.is_empty():
			if action in ["sweeping","mopping"]:staff.art_target=floor_tasks.contact_target(floor_record,staff,action)
	staff.art_station=staff.art_target
	if action=="standby" and staff.role=="waiter":
		staff.art_station=model.cell_center(Model.ENTRANCE)

func _staff_route_invalid(staff:Dictionary,geometry:Array,occupied:Variant=null)->bool:
	var cursor=int(staff.index)
	# An exhausted route has no legs to validate. Keep its saved coordinates,
	# but do not rehash them on every idle tick or certify a suffix not checked.
	if cursor>=staff.path.size():return false
	var signature=[geometry,hash(staff.path)]
	if staff.get("validated_route_signature",[])==signature:return false
	var point:Vector2=staff.pos
	for index in range(cursor,staff.path.size()):
		var cell:Vector2i=staff.path[index]
		var next=Vector2(cell.x+.5,cell.y+.5)
		if not _staff_walkable(cell,occupied) or model.segment_blocked(point,next):return true
		var origin=Vector2i(point.floor())
		if (cell-origin).abs()==Vector2i.ONE and not model.walk_table("staff").allows_step(origin,cell):return true
		point=next
	staff.validated_route_signature=signature
	return false

func _chef_work_order()->Array:
	# Reorder only chef slots: ongoing contacts and in-flight owners win, then waits.
	# Waiter/cleaner ordering and complementary sink lanes remain unchanged.
	var order=range(staff_states.size());var chefs=[]
	for index in order:
		if not model.layout_held("staff",index) and staff_states[index].role=="chef" and staff_states[index].job_kind=="cook":chefs.append(index)
	var original_slots:Variant=null
	var exact_model:bool=model!=null and model.get_script()==Model
	if exact_model:
		if chefs.size()<2:return order
		original_slots=chefs.duplicate()
	chefs.sort_custom(func(a,b):
		var left=staff_states[a];var right=staff_states[b]
		var active_left=float(left.job_elapsed)>0.0;var active_right=float(right.job_elapsed)>0.0
		if active_left!=active_right:return active_left
		var owned_left=left.has("work_endpoint");var owned_right=right.has("work_endpoint")
		if owned_left!=owned_right:return owned_left
		var wait_left=float(left.get("work_wait_seconds",0.0));var wait_right=float(right.get("work_wait_seconds",0.0))
		return wait_left>wait_right if wait_left!=wait_right else a<b)
	if exact_model:
		for cursor in original_slots.size():order[original_slots[cursor]]=chefs[cursor]
		return order
	var cursor=0
	for slot in order.size():
		if not model.layout_held("staff",order[slot]) and staff_states[order[slot]].role=="chef" and staff_states[order[slot]].job_kind=="cook":order[slot]=chefs[cursor];cursor+=1
	return order

# One derived plan per roster slot. Never save claims or cache who wins a
# workface. LayoutRoutes replaces layout even for rotations with equal topology.
class WorkPlan:
	var task_key: Array = []
	var contact: Dictionary = {}
	var home_key: Array = []
	var home_open := false
	var block_origin:Vector2i
	var block_hint:Array=[]

var _work_plans: Array[WorkPlan] = []
var _work_layout: Array = []

func _prepare_work_plans():
	if not is_same(_work_layout, model.active_routes.layout):
		_work_layout = model.active_routes.layout
		_work_plans.clear()
		_order_layout={}
	_work_plans.resize(staff_states.size())
	for index in _work_plans.size():
		if _work_plans[index] == null:_work_plans[index] = WorkPlan.new()

# Pinned table and drop positions can survive movement. Check the current
# chair, sink lanes and occupancy before reusing a position.
# Revalidate it every sweep, and arbitrate against live claims on every use.
func _planned_face(index:int, staff:Dictionary, target:Dictionary, from:Vector2i, claimed:Array, frame:Dictionary) -> Vector2i:
	if _sweep == null or target.is_empty() or model.active_routes == null or not is_same(_work_layout,model.active_routes.layout) or index>=_work_plans.size():
		return _service_destination(staff,target,from,claimed,frame)
	var order:bool = staff.job_kind=="order" and target.kind=="table"
	var fixed:bool = target.kind in ["stove","beverage","register"] and not (staff.role=="waiter" and target.kind=="stove")
	var table:bool=target.kind=="table" and not order and not _is_floor_cleanup(staff)
	var wash:bool=target.kind=="sink" and staff.job_kind=="wash"
	var drop:bool=target.kind=="sink" and staff.job_kind=="cleanup" and int(staff.job_step)==1
	if not (order or fixed or table or wash or drop):return _service_destination(staff,target,from,claimed,frame)
	var plan:=_work_plans[index]
	var key:=[staff.role,staff.job_kind,staff.job_step,staff.get("job_guest_id",-1),staff.get("job_token",-1),target.id,target.kind]
	var contact:=plan.contact
	if not contact.is_empty() and key==plan.task_key:
		var cell:Vector2i=contact.cell
		var valid:bool
		if order:
			valid=staff.get("table_face_id",-1)==target.id and staff.get("table_face_cell")==cell and model.ordinary_table_service_face(target,cell,_workface_layout(frame))
		elif table:
			# The original selection already verified this face against the
			# same layout. Stalled workers still need the full route retry.
			valid=(staff.table_face_id==target.id and staff.table_face_cell==cell
				and float(staff.get("stalled_time",0.0))<=.65
				and model.active_routes.service.lookup(from,cell)!=0)
		elif drop:
			valid=dishwashing.pinned_drop(staff,target,from,cell,claimed,frame.get("planning",false),frame)
		else:
			valid=model.active_routes.service.lookup(from,cell)!=0
			if wash and valid and not frame.get("planning",false):
				valid=dishwashing.front_available(staff,target,claimed,frame)
		if valid and (drop or _work_cell_available(cell,staff,contact,claimed,frame)):
			if fixed or wash or drop:
				staff.table_face_id=-1
				staff.table_face_cell=Vector2i(-1,-1)
			frame.contact=contact
			return cell
	var chosen:=_service_destination(staff,target,from,claimed,frame)
	if chosen!=Vector2i(-1,-1):
		plan.task_key=key
		plan.contact=WorkClaims.contact(staff,target,chosen,index)
		frame.contact=plan.contact
	else:plan.contact={}
	return chosen


func _animate_staff(delta: float, guests_synced:bool=false):
	if not guests_synced:_sync_service_guests()
	_refresh_idle_homes()
	if model.active_routes!=null:
		_sweep=StaffSweep.new()
		_prepare_work_plans()
		for index in staff_states.size():_sweep.index_staff(index,staff_states[index])
		for record in service_guests.values():_sweep.add_custody(record)
	for staff in staff_states:
		if _layout_staff_held(staff):continue
		if staff.has("stove_exit"):_step_from_stove(staff,delta)
		staff.idle_return_delay=maxf(0.0,float(staff.get("idle_return_delay",0.0))-delta)
	# Drop only stale runtime jobs (guest removed/reset or its furnishing gone).
	for index in _chef_work_order():
		var staff=staff_states[index]
		if model.layout_held("staff",index):continue
		if staff.job_kind=="": continue
		if staff.job_kind=="wash":
			if dishwashing.entry(staff).is_empty():_clear_service_job(staff)
			continue
		if staff.job_kind=="floor":
			if floor_tasks.record(staff).is_empty():_clear_service_job(staff)
			else:floor_tasks.release_blocked(staff)
			continue
		if not service_guests.has(int(staff.job_guest_id)) or int(service_guests[int(staff.job_guest_id)].token)!=int(staff.job_token): _clear_service_job(staff)
		elif _is_floor_cleanup(staff) and float(staff.job_elapsed)<=0.0:
			# Legacy diner-owned floor work follows the same pre-contact rule.
			var record=service_guests[int(staff.job_guest_id)]
			var from=Vector2i(floori(staff.pos.x),floori(staff.pos.y))
			if str(record.trash_owner) not in ["staff","bin"] and floor_tasks.destination_for_record(record,staff,from,[])==Vector2i(-1,-1):_clear_service_job(staff)
		elif staff.job_kind=="take_payment" and bool(service_guests[int(staff.job_guest_id)].guest.paid):_clear_service_job(staff)
	if _sweep!=null:_sweep.releasing=false
	for index in staff_states.size():
		if staff_states[index].job_kind!="" or staff_states[index].has("stove_exit"):continue
		if _offers==null and model.active_routes!=null:
			for peer in staff_states.size():_index_assignment(peer)
			_offers=_service_offers()
			_collect_demand()
		var worker=staff_states[index]
		if not _dispatch_needed(worker,index):
			if _sweep.demand[worker.role]:continue
			if not model.layout_held("staff",index) and worker.get("on_duty",true) and not worker.get("duty_pending",false):
				worker.blocked_reason=""
				worker.blocked_target_id=-1
				worker.blocked_guest_id=-1
			continue
		_assign_service_job(worker,index)
		if _offers!=null and worker.job_kind!="":
			_sweep.demand.erase(worker.role)
			if worker.role=="chef":_sweep.stoves_checked=false
			_index_assignment(index)
			_publish_assignment(index)
			if not _sweep.stations.is_empty():_index_equipment(index)
	_offers=null
	_assignment_owners.clear()
	for index in range(staff_states.size()):
		if model.layout_held("staff",index):continue
		_prepare_cleanup_step(staff_states[index],index);floor_tasks.prepare(staff_states[index],index)
	# One selected geometry-valid endpoint per live task protects work from idle.
	# Unselected alternatives and actor transit remain unreserved.
	var navigation_occupancy=model.navigation_cells()
	var route_geometry=[model.active_routes.topology_revision] if model.active_routes!=null else model._navigation_signature.duplicate()
	var workfaces=[]
	var geometry_work={} # Frame-local presentation evidence; never a reservation.
	var planning_claims={"planning":true,"workface_layout":null,"checkout_cells":null,"navigation_occupancy":navigation_occupancy,"route_geometry":route_geometry}
	for index in staff_states.size():
		var staff=staff_states[index]
		if model.layout_held("staff",index):continue
		var chef_work=staff.role=="chef" and staff.job_kind=="cook"
		if not chef_work:staff.erase("work_endpoint")
		if staff.job_kind=="":continue
		var target=_service_target(staff,index)
		if _sweep!=null:_sweep.publish(index,WorkClaims.contact(staff,target,staff.destination,index).get("resource",[]))
		var from=Vector2i(floori(staff.pos.x),floori(staff.pos.y))
		planning_claims.erase("contact")
		var face=_planned_face(index,staff,target,from,[],planning_claims) if not target.is_empty() else Vector2i(-1,-1)
		if face!=Vector2i(-1,-1):
			if _sweep!=null:
				if not _sweep.work_rows.has(face):_sweep.work_rows[face]=[]
				_sweep.work_rows[face].append(index)
			var planned_contact:Dictionary=planning_claims.get("contact",{})
			if planned_contact.is_empty():planned_contact=WorkClaims.contact(staff,target,face,index)
			geometry_work[index]=[planned_contact.task,int(staff.job_step),int(target.id),face,planned_contact]
			if not workfaces.has(face):workfaces.append(face)
		if chef_work and staff.has("work_endpoint"):
			var signature=[int(staff.job_guest_id),int(staff.job_token),int(staff.job_step),int(target.get("id",-1)),face]
			if staff.work_endpoint[0]!=signature or face==Vector2i(-1,-1):staff.erase("work_endpoint")
			elif staff.work_endpoint[1]!=route_geometry:
				if from!=face and _staff_route(index,face).is_empty():staff.erase("work_endpoint")
				else:staff.work_endpoint[1]=route_geometry
	active_staff_passages.clear() # Retained runtime field; no physical transit claims.
	var claimed=[]
	var worked_stations={}
	# Jobs are assigned before the movement sweep; checkout listeners can add one.
	var active_station_peers:Variant=null
	if _sweep!=null:
		_sweep.moving=true
		_sweep.claimed=claimed
		for cell in workfaces:_sweep.idle_exclusions[cell]=true
	var previous_worker=-1
	var front_claims={"idle_doors":[null] if model.get_script()==Model else null,"workface_layout":planning_claims.workface_layout,"peer_cells":null,"checkout_cells":planning_claims.checkout_cells,"navigation_occupancy":navigation_occupancy,"route_geometry":route_geometry} # Realized claims still survive completion.
	for index in _chef_work_order():
		if _sweep!=null and previous_worker>=0:
			var prior=staff_states[previous_worker]
			var current=_service_target(prior,previous_worker)
			_sweep.publish(previous_worker,WorkClaims.contact(prior,current,prior.destination,previous_worker).get("resource",[]))
		previous_worker=-1
		var staff=staff_states[index]
		if model.layout_held("staff",index) or staff.has("stove_exit"):continue
		var target_item=_service_target(staff,index)
		var from=Vector2i(floori(staff.pos.x),floori(staff.pos.y))
		var idle_claims=claimed if _sweep!=null else claimed+workfaces
		front_claims.erase("contact")
		var destination=_planned_face(index,staff,target_item,from,claimed,front_claims) if not target_item.is_empty() else _staff_idle_cell(index,idle_claims,true,front_claims)
		var interaction_available=destination!=Vector2i(-1,-1)
		var waiting_for_workspace=false
		if staff.role=="chef" and staff.job_kind=="cook":
			if interaction_available and not target_item.is_empty():
				# Acquire once a real staff route exists. Keep ownership during travel;
				# fairness runs at action release, never by preempting each frame.
				if not staff.has("work_endpoint") and (from==destination or not _staff_route(index,destination).is_empty()):
					staff.work_endpoint=[[int(staff.job_guest_id),int(staff.job_token),int(staff.job_step),int(target_item.id),destination],route_geometry]
			else:staff.work_wait_seconds=float(staff.get("work_wait_seconds",0.0))+delta
		var unclaimed_position:Vector2=staff.pos
		# #563: an accepted order or cleaning pin survives removal of
		# anonymous claims. Recheck failures, shared stations and contact.
		var unclaimed_destination=Vector2i(-1,-1)
		if not target_item.is_empty():
			if model.active_routes!=null and interaction_available and (staff.job_kind=="order" or _is_floor_cleanup(staff) or _service_target_kind(target_item) in ["stove","beverage","register"]):
				unclaimed_destination=destination
			else:unclaimed_destination=_planned_face(index,staff,target_item,from,[],front_claims)
		if not target_item.is_empty() and unclaimed_destination==Vector2i(-1,-1):
			var planned=geometry_work.get(index,[])
			if not planned.is_empty() and planned[0]==WorkClaims.task(staff) and int(planned[1])==int(staff.job_step) and int(planned[2])==int(target_item.id):
				# Explain only a proven exclusive resource hold. Duplicate ownership,
				# missing routes and malformed anonymous claims remain real faults.
				for peer_index in (_sweep.work_rows.get(planned[3],[]) if _sweep!=null else geometry_work):
					if peer_index==index:continue
					var peer=staff_states[peer_index]
					var claim=front_claims.get(peer_index,{})
					if claim.is_empty() and (peer.destination==planned[3] or peer.get("table_face_cell",Vector2i(-1,-1))==planned[3]):claim=geometry_work[peer_index][4]
					if claim.get("cell",Vector2i(-1,-1))==planned[3] and bool(claim.get("productive",false)) and bool(claim.get("exclusive",false)) and not WorkClaims.task_conflicts(planned[0],claim.get("task",[])) and WorkClaims.conflicts(planned[4],claim):waiting_for_workspace=true;break
			staff.blocked_reason="Waiting for the work space" if waiting_for_workspace else ("Waiting for the sink" if str(target_item.kind)=="sink" and not dishwashing.workface_available(staff,int(target_item.id)) else ("Floor cleanup side blocked · make space beside the mess in Decorate" if _is_floor_cleanup(staff) else ("Table service side blocked · make space beside the diner in Decorate" if str(target_item.kind)=="table" else "Work side blocked · make space in Decorate")));staff.blocked_target_id=int(target_item.id);staff.blocked_guest_id=int(staff.job_guest_id)
		elif not target_item.is_empty(): staff.blocked_reason=""
		if not interaction_available: destination=_staff_idle_cell(index,idle_claims,_service_target_kind(target_item)!="stove",front_claims)
		# v13 may restore an old avoidance timer; it has no effect on work now.
		staff.yield_time=0.0
		var claims_cell=(interaction_available and not target_item.is_empty()) or not workfaces.has(destination)
		if claims_cell:
			claimed.append(destination)
			if _sweep!=null:_sweep.claim(destination)
		if interaction_available and not target_item.is_empty():
			var prepared:Dictionary=front_claims.get("contact",{})
			front_claims[index]=prepared.duplicate() if prepared.get("cell")==destination else WorkClaims.contact(staff,target_item,destination,index)
		else:front_claims[index]={"cell":destination,"productive":false}
		front_claims[index]["claimed"]=claims_cell
		if _sweep!=null and geometry_work.has(index) and geometry_work[index][3]!=destination:
			if not _sweep.work_rows.has(destination):_sweep.work_rows[destination]=[]
			_sweep.work_rows[destination].append(index)
		_publish_work_peer(front_claims,index,destination)
		if str(target_item.get("kind",""))=="sink" and destination!=model.workface_cell(target_item):front_claims[index]["lane"]=0
		var at_destination=staff.pos.distance_to(Vector2(destination.x+.5,destination.y+.5))<.03
		var route_invalid=_staff_route_invalid(staff,route_geometry if front_claims.route_geometry!=null else model.navigation_signature(),front_claims.navigation_occupancy)
		if route_invalid or staff.destination!=destination or (not at_destination and (staff.blocked_time>.25 or (not staff.path.is_empty() and staff.index>=staff.path.size()))):
			staff.destination=destination
			staff.path=_staff_route(index,destination)
			if staff.job_kind=="cleanup" and target_item.get("kind")=="sink":
				_clear_dish_corners(staff,staff.path,front_claims.navigation_occupancy)
			staff.index=0; staff.blocked_time=0.0
		var payload="none"
		if not _intermediate_service_step:
			payload=_staff_payload(staff,index)
			var travel_action="idle" if at_destination and payload=="none" else "walking"
			match payload:
				"plate":travel_action="carrying_to_pass" if staff.role=="chef" else "carrying_plate"
				"covered_plate":travel_action="carrying_plate"
				"drink":travel_action="carrying_drink"
				"dishes":travel_action="carrying_dishes"
				"trash":travel_action="carrying_trash"
			_set_staff_art(staff,travel_action,target_item,0.0,payload)
		var moved=false
		if staff.index<staff.path.size():
			var cell=staff.path[staff.index]
			var point=Vector2(cell.x+.5,cell.y+.5)
			var proposed=staff.pos.move_toward(point,delta*Model.STAFF_WALK_SPEED)
			# Static obstacles remain solid; actor bodies and future legs do not.
			var blocked=not _staff_walkable(cell,front_claims.navigation_occupancy) or model.segment_blocked(staff.pos,point)
			if not blocked:
				var direction=point-staff.pos
				if direction.length()>.005:
					staff.art_heading=direction
				if _sweep!=null:_sweep.move_body(from,Vector2i(proposed.floor()))
				moved=staff.pos.distance_to(proposed)>.0001; staff.pos=proposed; staff.blocked_time=0.0
				if staff.pos.distance_to(point)<.015: staff.index+=1
			else:
				staff.blocked_time+=delta
		elif not at_destination: staff.blocked_time+=delta
		staff.stalled_time=float(staff.get("stalled_time",0.0))+delta if not moved and not at_destination else 0.0
		if not _intermediate_service_step and staff.blocked_reason!="" and (not moved or target_item.is_empty()):
			var blocked_item=model.get_item(int(staff.blocked_target_id))
			# An intentionally unavailable stove is quiet during service.
			var action="idle" if waiting_for_workspace or (_service_target_kind(blocked_item)=="stove" and not editing) else "blocked"
			_set_staff_art(staff,action,blocked_item,0.0,payload)
			if staff.job_kind=="":
				staff.art_guest_id=int(staff.blocked_guest_id)
				staff.art_guest_phase=str(service_guests[int(staff.blocked_guest_id)].guest.phase) if service_guests.has(int(staff.blocked_guest_id)) else ""
		if not _intermediate_service_step and staff.job_kind=="" and staff.yield_time<=0 and not moved and staff.blocked_reason=="":
			var home:Vector2i=staff.get("idle_home_cell",Vector2i(-1,-1))
			if staff.pos.distance_to(Vector2(home.x+.5,home.y+.5))<.03:
				var home_item=model.get_item(int(staff.get("idle_home_id",-1)))
				_set_staff_art(staff,"standby" if bool(staff.get("on_duty",true)) else "off_duty",home_item,fposmod(animation_time*.16+index*.17,1.0),"none")
		# Gestures run only adjacent to the intended item, while fully arrived and
		# not yielding. Travel never advances a preparation/serving/wiping clock.
		if staff.job_kind=="" or staff.yield_time>0 or target_item.is_empty() or not interaction_available: continue
		if staff.pos.distance_to(Vector2(destination.x+.5,destination.y+.5))>=.03: continue
		var rear_order=staff.job_kind=="order" and destination==model.order_rear_cell(target_item,service_guests[int(staff.job_guest_id)].guest,_workface_layout(front_claims))
		if not rear_order and str(target_item.kind)!="floor_disposal" and not _is_floor_cleanup(staff):
			if absi(destination.x-int(target_item.x))+absi(destination.y-int(target_item.z))!=1 or model.edge_blocked(destination,Vector2i(int(target_item.x),int(target_item.z))):continue
		# A fixed workface at the same position still has the same unclaimed
		# verdict: only this worker's own ignored peer slot changed this turn.
		var same_workface=front_claims.route_geometry!=null and front_claims.navigation_occupancy!=null and staff.pos==unclaimed_position and _service_target_kind(target_item) in ["stove","beverage","register"] and is_instance_valid(staff.get("node")) and not _is_floor_cleanup(staff)
		if _sweep!=null and staff.pos==unclaimed_position and staff.job_kind=="order" and destination==staff.table_face_cell:same_workface=true
		var arrival_destination=unclaimed_destination if same_workface else _planned_face(index,staff,target_item,from,[],front_claims)
		if destination!=arrival_destination:continue
		var step=SERVICE_STEPS[staff.job_kind][int(staff.job_step)]
		if service_guests.has(int(staff.job_guest_id)) and not service_guests[int(staff.job_guest_id)].guest.get("mobility",{}).is_empty() and str(step.kind) in ["table","register"]:continue
		previous_worker=index
		var action_seconds=_service_step_seconds(staff,step,target_item)
		var station_key=Vector3i(int(target_item.id),destination.x,destination.y) if str(step.kind)=="sink" else int(target_item.id)
		if int(front_claims[index].get("lane",0))>0:station_key=Vector4i(int(target_item.id),destination.x,destination.y,int(front_claims[index].lane))
		var station_busy=worked_stations.has(station_key)
		if str(step.kind) not in ["table","sink"]:
			if _sweep!=null:
				active_station_peers=_sweep.resources.get(front_claims[index].resource,{})
			elif active_station_peers==null:
				var active:Array[int]=[]
				for peer_index in staff_states.size():
					if staff_states[peer_index].job_kind!="":active.append(peer_index)
				active_station_peers=active
			for other_index in active_station_peers:
				if other_index==index or model.layout_held("staff",other_index): continue
				var other:Dictionary=staff_states[other_index]
				var has_priority=float(other.job_elapsed)>0.0 or (other_index<index and float(staff.job_elapsed)<=0.0)
				# A lower-priority peer cannot block this action. Preserve cold
				# contact reads that seed route or layout evidence for later turns.
				if not has_priority and front_claims.workface_layout!=null and front_claims.checkout_cells!=null and _work_route_is_warm(other,front_claims.route_geometry):
					continue
				var other_claim=_staff_work_claim(other,other.destination,front_claims,other_index)
				if has_priority and not other_claim.is_empty() and other_claim.resource==front_claims[index].resource:
					station_busy=true;break
		if station_busy: continue
		if str(step.kind)!="table": worked_stations[station_key]=true
		if staff.job_kind=="cook" and int(staff.job_step)>=2 and _service_target_kind(target_item)=="stove":
			var pending=service_guests[int(staff.job_guest_id)]
			_finish_stove_meal(staff,pending,target_item)
			continue
		if staff.job_kind=="take_payment":
			var paying_guest=service_guests[int(staff.job_guest_id)].guest
			if not model.begin_checkout_payment(int(paying_guest.id),int(paying_guest.checkout_ticket),int(target_item.id),int(staff.job_token)):continue
			# Contact sounds belong to the hands, independently of the later wallet update.
			for tick in DaybookLayers.PAYMENT_SOUNDS:
				var contact=action_seconds*tick/float(Checkout.PAYMENT_TICKS)
				if staff.job_elapsed<contact and staff.job_elapsed+delta>=contact:
					settings_controls.play_sfx(DaybookLayers.PAYMENT_SOUNDS[tick],Vector2(target_item.x+.5,target_item.z+.5),30.0)
		staff.job_elapsed+=delta
		var phase=clampf(float(staff.job_elapsed)/action_seconds,0.0,1.0)
		if staff.job_elapsed+.000001>=action_seconds: phase=1.0
		_service_contact(staff,index,str(step.action),target_item,phase)
		if not _intermediate_service_step:
			_set_staff_art(staff,str(step.action),target_item,phase,_staff_payload(staff,index))
		if staff.job_elapsed+0.000001<action_seconds: continue
		if staff.job_kind=="wash":
			dishwashing.complete(staff)
			# Release the empty sink without inserting an idle beat between dishes.
			if staff.job_kind=="" and dishwashing.count_at(int(target_item.id))==0:
				_set_staff_art(staff,"idle",{},0.0)
			continue
		if staff.job_kind=="floor":floor_tasks.complete_step(staff,index);continue
		var record=service_guests[int(staff.job_guest_id)]
		if step.action=="cooking":
			if staff.job_elapsed+.000001<StoveLid.ready_at(action_seconds):continue
			_finish_stove_meal(staff,record,target_item,true)
			if _stove_art!=null and not illustration._cooking_reduced_motion():
				_stove_art.on_ready(record,target_item,animation_time+delta)
			continue
		if staff.job_kind=="take_payment":
			var guest=record.guest;var token=int(staff.job_token);var register_id=int(staff.station_id)
			# Clear the completed runtime job before the model emits its atomic
			# settlement signal, so signal-triggered saves see one valid snapshot.
			if model.checkout_ready(guest,register_id):
				_clear_service_job(staff)
				# Settlement emits synchronously; listeners can edit the layout.
				front_claims.workface_layout=null
				front_claims.checkout_cells=null
				# Do not refresh model navigation (and the wall index) earlier than before.
				front_claims.erase("idle_stations")
				front_claims.idle_doors=null
				front_claims.navigation_occupancy=null
				front_claims.route_geometry=null
				front_claims.peer_cells=null
				active_station_peers=null
				_sweep=null
				front_claims.erase("peer_positions")
				model.commit_checkout_payment(int(guest.id),int(guest.checkout_ticket),register_id,token)
			continue
		if step.action=="wiping": record.table_wiped=true
		if step.action=="mopping":record.spill_cleaned=true;record.spill_remaining=0.0
		staff.erase("work_endpoint")
		if staff.role=="chef" and staff.job_kind=="cook":staff.work_wait_seconds=0.0
		staff.job_step+=1; staff.job_elapsed=0.0
		if staff.job_kind=="cleanup":
			_prepare_cleanup_step(staff,index)
			if staff.job_kind=="":continue
		if int(staff.job_step)>=SERVICE_STEPS[staff.job_kind].size():
			if staff.job_kind=="brew":record.drink_done=true
			record[{"order":"order_done","cook":"meal_ready","brew":"drink_ready","deliver_meal":"meal_done","deliver_drink":"drink_done","cleanup":"cleanup_done"}[staff.job_kind]]=true
			_clear_service_job(staff)
	# The whole frame's real cooking and table contacts win ties at the deadline.
	_sweep=null
	if delta>0.0 and (not guests_synced or _check_deadlines):_resolve_meal_deadlines()

func _find_path(start: Vector2i,goal: Vector2i) -> Array:
	# Compatibility route helper shares the weighted floor graph.
	var path: Array = model.path_between(start,goal)
	if not path.is_empty(): path.pop_front()
	return path

func _capture():
	if not "--capture-diagnostics" in OS.get_cmdline_user_args() or DisplayServer.get_name()=="headless" or "--visual-qa" in OS.get_cmdline_user_args(): return
	await RenderingServer.frame_post_draw
	# Exported resources are read-only. Diagnostics are an explicit local opt-in.
	if not _save(): return
	var directory="user://diagnostics"
	if DirAccess.make_dir_recursive_absolute(directory)!=OK:
		push_error("Could not create diagnostic folder");return
	var path=directory+"/LittleLeaf_Runtime.png"
	if get_viewport().get_texture().get_image().save_png(path)!=OK:
		push_error("Could not save diagnostic screenshot");return
	var diagnostics={"engine":Engine.get_version_info().string,"rendered_frames":Engine.get_frames_drawn(),"served":model.served,"coins":model.coins,"expanded":model.expanded,"music_state":music_state,"music_enabled":music_enabled,"audio_streams":[]}
	for state in audio_players:
		var player=audio_players[state]
		diagnostics.audio_streams.append({"state":state,"playing":player.playing,"length_seconds":player.stream.get_length(),"loop":player.stream.loop})
	var diagnostics_path=directory+"/runtime_diagnostics.json"
	var file=FileAccess.open(diagnostics_path,FileAccess.WRITE)
	if file==null:
		push_error("Screenshot saved; diagnostic details could not be written");return
	var diagnostics_text=JSON.stringify(diagnostics,"\t")
	file.store_string(diagnostics_text);file.flush()
	var write_error=file.get_error();file.close()
	var details_saved=write_error==OK and FileAccess.get_file_as_string(diagnostics_path)==diagnostics_text
	print("Diagnostic screenshot saved" if details_saved else "Screenshot saved; diagnostic details could not be written")

func _toggle_wall_detail():
	wall_detail=not wall_detail
	settings.hide()

func _blocked_guest_ids() -> Dictionary:
	# Compatibility diagnostic: staff bodies never pause guest movement.
	return {}

func _staff_blocks_guest() -> bool:
	# Diagnostic compatibility: this no longer pauses the whole simulation.
	return not _blocked_guest_ids().is_empty()

func _setup_music():
	# Availability is checked once after imports/delayed-pack arrival, not per frame.
	music_available.clear()
	for entry in MusicCatalog.TRACKS:music_available[entry.id]=ResourceLoader.exists(entry.path,"AudioStream")
	music_catalog_ready=not music_available.values().has(false)
	if settings_controls!=null:music_enabled=settings_controls.bgm_enabled
	_apply_music_selection()

func _retire_music_player(id:String):
	if not audio_players.has(id):return
	var player=audio_players[id]
	if player.has_stream_playback():music_positions[id]=player.get_playback_position()
	player.stop();player.stream=null;audio_players.erase(id);player.queue_free()

const DESKTOP_MUSIC_LOOPS={
	"cloverlight-phrasefix-r3":"res://fallback/native-audio/Cloverlight_R3_NativeLoop.ogg",
	"petal-promenade-clarinet-main-r3":"res://fallback/native-audio/Petal_R3_NativeLoop.ogg",
	"fiesta-en-flor-trumpet-throughout-r4":"res://fallback/native-audio/Fiesta_R4_NativeLoop.ogg",
	"sunshine-skip-176-new-theme":"res://fallback/native-audio/Sunshine_Skip_NativeLoop.ogg",
}

func _ensure_music_player(id:String)->bool:
	if audio_players.has(id):return true
	var entry=MusicCatalog.track(id)
	if entry.is_empty() or not music_available.get(id,false):return false
	# Ignore the resource cache: only incoming/outgoing streams retain audio data.
	var stream: AudioStream
	if OS.has_feature("pc"):
		var loop_path: String = DESKTOP_MUSIC_LOOPS.get(id,"")
		if not loop_path.is_empty() and ResourceLoader.exists(loop_path,"AudioStream"):
			stream=ResourceLoader.load(loop_path,"AudioStream",ResourceLoader.CACHE_MODE_IGNORE) as AudioStreamOggVorbis
	if stream==null:stream=ResourceLoader.load(entry.path,"AudioStream",ResourceLoader.CACHE_MODE_IGNORE) as AudioStream
	if stream is AudioStreamMP3:stream.loop=true
	elif stream is AudioStreamOggVorbis:stream.loop=true;stream.loop_offset=0.0
	else:return false
	var player=AudioStreamPlayer.new();player.stream=stream;player.bus="BGM";player.volume_db=-60
	# Web Sample registrations retain full decoded tracks after player retirement.
	if OS.has_feature("web"):player.playback_type=AudioServer.PLAYBACK_TYPE_STREAM
	add_child(player);audio_players[id]=player
	return true

func _apply_music_selection():
	var selected=settings_controls.music_track if settings_controls!=null else MusicCatalog.AUTOMATIC
	var wanted=("busy" if model.customers.size()>=3 else "service") if selected==MusicCatalog.AUTOMATIC else selected
	if editing:
		if not decorating_music_active:
			music_before_decoration=music_state if not MusicCatalog.track(music_state).is_empty() and music_state!=MusicCatalog.DECORATE else wanted
			var previous_player=audio_players.get(music_before_decoration)
			if is_instance_valid(previous_player) and previous_player.playing:
				music_positions[music_before_decoration]=previous_player.get_playback_position()
			music_selection_before_decoration=selected
			music_age_before_decoration=music_age
			decorating_music_active=true
		# A saved theme change must not interrupt the effective Shop transition.
		if music_state!=MusicCatalog.DECORATE:_switch_music(MusicCatalog.DECORATE)
		return
	var restored_age=-1.0
	if decorating_music_active:
		if selected==music_selection_before_decoration and not MusicCatalog.track(music_before_decoration).is_empty():
			wanted=music_before_decoration
			restored_age=music_age_before_decoration
		decorating_music_active=false
	_switch_music(wanted)
	if restored_age>=0.0:music_age=restored_age

func _music_playback_supported()->bool:
	return DisplayServer.get_name()!="headless"

func music_transport_snapshot()->Dictionary:
	# Read only the effective, already loaded stream. Never load the catalog for
	# durations or invent a clock when playback is stopped, hidden or paused.
	var player=audio_players.get(music_state)
	var available=is_instance_valid(player) and player.stream!=null
	var duration=float(player.stream.get_length()) if available else 0.0
	if not is_finite(duration) or duration<0.0:duration=0.0
	var position=float(music_positions.get(music_state,0.0))
	if available and player.has_stream_playback():position=player.get_playback_position()
	position=clampf(position,0.0,duration) if duration>0.0 else 0.0
	var volume=settings_controls.bgm_volume if settings_controls!=null else 70.0
	var platform_muted=AudioServer.is_bus_mute(AudioServer.get_bus_index("Master"))
	var reason=""
	if not available:reason="Music is not available yet."
	elif browser_suspended:reason="Playback is suspended while the game is hidden."
	elif not music_enabled:reason="Music is muted. Turn it on to listen."
	elif volume<=0.0:reason="Music volume is at zero."
	elif platform_muted:reason="Audio is muted by the platform."
	elif not _music_playback_supported():reason="Playback is unavailable in this headless session."
	var supported=available and (player.stream is AudioStreamMP3 or player.stream is AudioStreamOggVorbis)
	return {
		"effective_id":music_state,"title":MusicCatalog.display_title(music_state),
		"duration":duration,"position":position,"paused":music_transport_paused,
		"playing":available and player.playing and not player.stream_paused and not browser_suspended and not music_transport_paused,
		"available":available,"can_play":available and music_enabled and not browser_suspended and _music_playback_supported(),
		"seekable":supported and duration>0.0 and not browser_suspended and _music_playback_supported(),
		"can_step":available and settings_controls!=null and not editing and not browser_suspended,
		"context_reason":"Decorate plays "+MusicCatalog.display_title(MusicCatalog.DECORATE)+". Your selected song resumes when you leave." if editing else "",
		"unavailable_reason":reason,"muted":not music_enabled or volume<=0.0 or platform_muted,"volume":volume
	}

func _stop_music_at_current_position():
	if is_instance_valid(music_tween):music_tween.kill()
	music_fade_generation+=1
	for id in audio_players:
		var player=audio_players[id]
		if player.has_stream_playback():music_positions[id]=player.get_playback_position()
		player.stop()
	_finish_music_crossfade(music_state,music_fade_generation)

func set_music_enabled(value:bool):
	music_enabled=value
	if value:_switch_music(music_state if music_state!="" else "service")
	else:
		music_resume_pending=false
		_stop_music_at_current_position()

func set_music_transport_paused(value:bool):
	if music_transport_paused==value:return
	music_transport_paused=value
	if value:
		music_resume_pending=false
		_stop_music_at_current_position()
	else:
		var resumed_age=music_age
		_switch_music(music_state)
		music_age=resumed_age

func seek_music_transport(seconds:float)->bool:
	var state=music_transport_snapshot()
	if not is_finite(seconds) or not state.seekable:return false
	# Seeking exactly to the end of a looping recording starts its next repeat.
	var position=clampf(seconds,0.0,state.duration)
	if position>=state.duration:position=0.0
	music_positions[music_state]=position
	var player=audio_players[music_state]
	if player.playing:player.seek(position)
	# When paused or muted this is the explicit resume offset, not a running clock.
	return true

func step_music_transport(direction:int)->bool:
	if direction==0 or not music_transport_snapshot().can_step:return false
	var next=MusicCatalog.sibling_family_track(music_state,direction)
	if next=="" or not music_available.get(next,false):return false
	settings_controls.set_music_track(next)
	return true

func _toggle_music():
	if settings_controls!=null:
		settings_controls.set_audio_enabled("BGM",not music_enabled);return
	set_music_enabled(not music_enabled)
	if is_instance_valid(music_toggle):music_toggle.text="Music: on" if music_enabled else "Music: off"

func _set_music_crossfade_volume(t:float,player:AudioStreamPlayer,start_gain:float,finish_gain:float):
	if not is_instance_valid(player):return
	var blend:=sin(clampf(t,0.0,1.0)*PI*0.5)
	var power:=lerpf(start_gain*start_gain,finish_gain*finish_gain,blend*blend)
	player.volume_db=linear_to_db(sqrt(maxf(power,1.0e-12)))

func _switch_music(state:String):
	if not music_available.get(state,false):return
	if state==music_state and music_enabled and not music_transport_paused and not browser_suspended and is_instance_valid(music_tween) and music_tween.is_running():
		var current_player=audio_players.get(state)
		if is_instance_valid(current_player) and current_player.playing:return
	var outgoing=music_state
	# A third selection early in a fade must keep the stream actually audible.
	# Retain at most one outgoing decoder; the existing stream wins ties.
	if not OS.has_feature("web") and is_instance_valid(music_tween) and music_tween.is_running() and not audio_players.has(state):
		var loudest:=-INF
		for id in audio_players:
			var active:AudioStreamPlayer=audio_players[id]
			if active.playing and (active.volume_db>loudest or (active.volume_db==loudest and id==music_state)):
				outgoing=id;loudest=active.volume_db
	if is_instance_valid(music_tween):music_tween.kill()
	music_fade_generation+=1
	# Retire an interrupted fade before loading another compressed stream.
	for id in audio_players.keys():
		if id!=state and id!=outgoing:_retire_music_player(id)
	if not _ensure_music_player(state):return
	music_state=state;music_age=0.0
	music_resume_pending=browser_suspended and music_enabled and not music_transport_paused
	if not music_enabled or music_transport_paused or browser_suspended or not _music_playback_supported():
		_finish_music_crossfade(state,music_fade_generation);return
	music_tween=create_tween().set_parallel(true)
	for id in audio_players:
		var player=audio_players[id]
		var target_db:=-17.0 if id==state else -60.0
		if id==state and not player.playing:player.play(float(music_positions.get(id,0.0)))
		if OS.has_feature("web"):
			music_tween.tween_property(player,"volume_db",target_db,1.2)
		else:
			music_tween.tween_method(_set_music_crossfade_volume.bind(player,db_to_linear(player.volume_db),db_to_linear(target_db)),0.0,1.0,1.2)
	music_tween.finished.connect(_finish_music_crossfade.bind(state,music_fade_generation),CONNECT_ONE_SHOT)

func _finish_music_crossfade(state:String,generation:int=-1):
	# Include a generation so an old A->B->A completion cannot retire a new fade.
	if state!=music_state or (generation>=0 and generation!=music_fade_generation):return
	for id in audio_players.keys():
		if id!=state:_retire_music_player(id)

func _music_tick(delta: float):
	# Handle an actual mode edge once, including restored or synthetic controllers.
	if decorating_music_active!=editing:_apply_music_selection()
	if editing or music_transport_paused:return
	if settings_controls!=null and settings_controls.music_track!=MusicCatalog.AUTOMATIC:return
	# Decorating time does not advance Automatic's service-intensity switch age.
	music_age+=delta
	var wanted="busy" if model.customers.size()>=3 else "service"
	if wanted!=music_state and music_age>15: _switch_music(wanted)
