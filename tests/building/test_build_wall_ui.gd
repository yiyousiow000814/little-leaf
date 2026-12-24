extends "res://tests/building/test_existing_wall_actions.gd"
## Wall browsing has the same shelf/back interaction as Tiles at every size.
func run():
 if not "saveguard" in OS.get_user_data_dir():printerr("Use isolated profile");quit(2);return
 root.size=Vector2i(1164,624);game=TestMain.new();root.add_child(game);game.set_process(false);game.illustration.set_process(false);game.paused=true
 await process_frame;game._toggle_edit();game._set_catalog_category("Build");game.compact_ui._set_tray_reveal(1);await settle()
 var shop=game.compact_ui.shop_ui;var ui=game.compact_ui;var tool=game.build_tools
 var wallet_before=game.model.coins;var saves_before=game.saves
 var old=game.model.get_wall("x:2:0").duplicate(true)
 shop.show_walls("x:2:0");shop.choose_wall_style("full","leaf_print");await settle()
 check(not ui.has_open_popup() and not ui.context.visible and shop.wall_cards["wall:full:leaf_print"].button_pressed and game.model.get_wall("x:2:0").material=="leaf_print","Replace card changes selected wall directly")
 check(game.model.wallet_balance()==wallet_before and game.top_text.text==ui.Money.amount(wallet_before),"wallet remains unchanged while previewing")
 shop.choose_wall_style("half","sage_panels");await settle()
 check(game.model.coins==wallet_before-35 and game.model.wallet_balance()==wallet_before,"only the last style is reserved")
 shop.choose_wall_style(old.height,old.material)
 check(game.model.coins==wallet_before and game.model.get_wall("x:2:0")==old,"reselecting original releases the reservation")
 shop.choose_wall_style("full","leaf_print");ui.hud.cancel_edit_action();await settle()
 check(not game.editing and game.model.coins==wallet_before and game.saves==saves_before and game.model.get_wall("x:2:0")==old,"X discards replacement with no payment or save")
 game._toggle_edit();game._set_catalog_category("Build");shop.show_walls("x:2:0");shop.choose_wall_style("full","leaf_print");await settle()
 var help=ui.hud.action_help
 game.edit_button.pressed.emit()
 check(game.layout_apply_pending and game.editing and game.edit_button.disabled and help.panel.visible and help.label.text=="Applying layout…","show feedback before charging or ending Decorate")
 check(game.saves==saves_before,"no premature save")
 game.edit_button.pressed.emit();ui.hud.cancel_edit_action()
 check(game.layout_apply_pending and game.editing and game.saves==saves_before,"ignore repeat Apply and Cancel while committing")
 await settle()
 check(not game.layout_apply_pending and not game.edit_button.disabled and not help.panel.visible,"return to a responsive café without a lingering hint")
 check(not game.editing and game.model.wallet_balance()==wallet_before-55 and game.saves==saves_before+1 and game.model.get_wall("x:2:0").material=="leaf_print","tick applies a single payment and save")
 var show=game.saving_reveal
 check(show!=null and show.advance(3.0) and show.frame_number==90,"read the layered café without waiting on a playback timer")
 check(not show.chime.playing and is_equal_approx(game.settings_controls.saving_gain_db,-8.0),"quiet assembly ducks music without playing an effect")
 check(show.advance(5.58) and not show.chime.playing,"no chime before the final leaf")
 check(show.advance(.02) and show.chime.playing and show.chime.bus=="SFX","one chime on the final burst")
 show.chime.stop()
 check(show.advance(1.0) and not show.chime.playing,"no second note")
 var audio=game.settings_controls
 var recovery=audio.saving_return
 recovery.custom_step(1.4)
 check(is_equal_approx(audio.saving_gain_db,-4.0),"music is halfway back after 1.4 seconds")
 game._process(1.0)
 check(game.saving_reveal==null and audio.saving_return==recovery and is_equal_approx(audio.saving_gain_db,-4.0),"natural finish releases input without restarting the fade")
 recovery.custom_step(1.41)
 check(audio.saving_gain_db==0.0,"return to the selected volume after 2.8 seconds")
 game._toggle_edit()
 var balance=game.model.wallet_balance()
 check(game.model.place("plant",1,7),"stage a purchase before testing rejection")
 var reserved=game.model.coins
 var draft=game.model.items.duplicate(true)
 game.model.duty_counts.chef+=1
 game.edit_button.pressed.emit();await settle()
 check(game.editing and game.model.decoration_session_active and not game.layout_apply_pending and not game.edit_button.disabled,"rejected plan returns to editing")
 check(help.panel.visible and help.label.text==game.model.last_error and not game.model.last_error.is_empty(),"show the original rejection reason")
 check(game.saving_reveal==null,"rejection cannot trigger a reveal")
 check(game.model.items==draft and game.model.coins==reserved,"rejection keeps the purchase and its preview price")
 check(game.model._decoration_baseline.coins==balance and game.saves==saves_before+1,"rejection leaves committed balance and save untouched")
 game.model.duty_counts.chef-=1
 game.edit_button.pressed.emit();await settle()
 check(not game.editing and game.model.wallet_balance()==reserved and reserved<balance and game.saves==saves_before+2 and not help.panel.visible,"corrected draft can be applied once")
 game.settings_controls.sfx_enabled=false
 check(game.saving_reveal.advance(8.7) and not game.saving_reveal.chime.playing,"muted retry stays silent")
 game.settings_controls.sfx_enabled=true
 var escape=InputEventKey.new();escape.keycode=KEY_ESCAPE;escape.pressed=true;root.push_input(escape,true)
 check(game.saving_reveal==null and audio.saving_gain_db==-8.0,"skip releases input without a volume jump")
 audio.saving_return.custom_step(2.81)
 check(audio.saving_gain_db==0.0,"skip also restores music gradually")
 game._toggle_edit();game._set_catalog_category("Build");ui._set_tray_reveal(1);await settle()
 for view in [Vector2i(1164,624),Vector2i(1360,880),Vector2i(390,844),Vector2i(566,360),Vector2i(844,390)]:
  root.size=view;shop.show_build_products();await settle()
  var wallet=game.model.coins;var saves=game.saves
  await click(tool.tool_buttons["full"].get_global_rect().get_center())
  check(shop.build_page=="walls" and not ui.has_open_popup(),str(view)+" Wall opens bottom shelf without old modal")
  check(shop._visible_build_keys().size()==8,"Wall collection offers every purchasable height and material")
  check(shop.tiles_back.is_visible_in_tree() and shop.tiles_title.text=="Wall","Wall uses matching Build back navigation and header")
  for key in shop._visible_build_keys():
   var card=shop.wall_cards[key]
   ui.build_scroll.ensure_control_visible(card);await settle()
   var bounds=card.get_global_rect();var shelf=ui.build_scroll.get_global_rect()
   check(shelf.grow(1).encloses(bounds),str(view)+" complete wall card can be reached: "+key)
   for label in [card.get_child(0).get_child(1),card.get_child(0).get_child(3)]:
    if label.is_visible_in_tree():
     var font=label.get_theme_font("font");var size=label.get_theme_font_size("font_size")
     check(font.get_string_size(label.text,HORIZONTAL_ALIGNMENT_LEFT,-1,size).x<=label.size.x+.6,str(view)+" wall text fits: "+label.text)
   await click(bounds.get_center())
   var choice=shop.wall_styles[key]
   check(tool.mode==choice.height and tool.material==choice.material,"wall card picks exact height and material")
   check(not ui.has_open_popup() and shop.build_page=="walls","choosing style keeps tray and world available")
  check(game.model.coins==wallet and game.saves==saves,"browsing every style never charges or saves")
  await click(shop.tiles_back.get_global_rect().get_center())
  check(shop.build_page=="products" and shop._visible_build_keys().size()==4,"Back returns to four Build collections")
  ui.build_scroll.ensure_control_visible(shop.tiles_card);await settle()
  await click(shop.tiles_card.get_global_rect().get_center())
  check(shop.build_page=="tiles" and shop._visible_build_keys().size()==4,"Tiles offers three finishes and removal")
  shop.show_walls("x:2:0");await settle()
  check(shop._visible_build_keys().size()==8,"selected wall offers the same complete product catalog")
  game._set_catalog_category("Kitchen");await settle()
  check(shop.build_page=="products","changing category exits Wall shelf cleanly")
  game._set_catalog_category("Build");await settle()
 print("BUILD_WALL_UI_RESULT ",JSON.stringify({"checks":checks,"failures":failures,"player_save_used":false,"native_render_verified":false}))
 for player in game.audio_players.values():player.stop();player.stream=null
 game.settings_controls.sfx_player.stop();game.settings_controls.sfx_player.stream=null
 for tween in get_processed_tweens():tween.kill()
 game.queue_free();await process_frame;quit(0 if failures.is_empty() else 1)
