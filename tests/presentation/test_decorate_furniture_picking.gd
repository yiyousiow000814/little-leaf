extends SceneTree
const AudioDrain=preload("res://tests/fixtures/audio_mixer_drain.gd")
const OpeningArt=preload("res://scripts/rendering/illustrated_openings.gd")
class Fixture extends "res://scripts/main.gd":
 var saves=0
 var variants=[]
 func _load_startup():
  save_writes_suppressed=true;fresh_start=true;MinimalStart.apply(model)
  variants=preload("res://tests/building/storage_variants.gd").install(model)
 func _save():saves+=1;return true
 func _interaction_over_ui(_screen:Vector2)->bool:return false
class CursorEvidence extends Control:
 var pointer=Vector2.ZERO
 var corners=PackedVector2Array()
 func _draw():
  if corners.size()>0:draw_polyline(corners,Color("376ca0"),2.0,true)
  draw_circle(pointer,7,Color("fff8df"),false,2.0,true)
  draw_line(pointer-Vector2(10,0),pointer+Vector2(10,0),Color("b35b38"),1.7,true)
  draw_line(pointer-Vector2(0,10),pointer+Vector2(0,10),Color("b35b38"),1.7,true)
var game
var checks=0
var failures=[]
var observations=[]
var capture_dir=OS.get_environment("LL_CAPTURE_OUTPUT")
var marker
var caption
var evidence_layer
func _initialize():run.call_deferred()
func check(ok:bool,label:String):
 checks+=1
 if not ok:failures.append(label);printerr("FAIL ",label)
func state():return JSON.stringify([game.model.items,game.model.dining_sets,game.model.coins,game.model.revision,game.saves])
func fixture(specs:Array):
 game._cancel_selection();game._set_catalog_category("Decor")
 var m=game.model;m.items.clear();m.dining_sets.clear();m.customers.clear();m.coins=100000;m.checkout_staff_claims.clear();m.wall_actor_positions.clear();m._notify()
 for spec in specs:check(m.place(spec[0],spec[1],spec[2]),"synthetic fixture "+str(spec))
 game._rebuild_furniture();game._update_ui()
func click(point:Vector2):
 var motion=InputEventMouseMotion.new();motion.position=point;motion.global_position=point;root.push_input(motion,true)
 for pressed in [true,false]:
  var event=InputEventMouseButton.new();event.position=point;event.global_position=point;event.button_index=MOUSE_BUTTON_LEFT;event.pressed=pressed;root.push_input(event,true)
func selected_description()->String:
 var item=game.model.get_item(game.selected_id)
 if not item.is_empty():return str(item.kind)+" cell (%d,%d) id %d"%[item.x,item.z,item.id]
 if game.build_tools.opening_source_id>=0:return "opening id "+str(game.build_tools.opening_source_id)
 if game.compact_ui._selected_wall_key()!="":return "wall "+game.compact_ui._selected_wall_key()
 return "none"
func capture(label:String,point:Vector2,expected:int):
 var cell=game._floor_cell(point)
 observations.append({"scene":label,"pointer":[point.x,point.y],"floor_cell":[cell.x,cell.y],"selected_id":game.selected_id,"selected":selected_description(),"expected_id":expected,"opening_id":game.build_tools.opening_source_id,"wall":game.compact_ui._selected_wall_key(),"saves":game.saves})
 if capture_dir=="":return
 marker.pointer=point;marker.corners=PackedVector2Array([game.illustration.iso(cell.x,cell.y),game.illustration.iso(cell.x+1,cell.y),game.illustration.iso(cell.x+1,cell.y+1),game.illustration.iso(cell.x,cell.y+1),game.illustration.iso(cell.x,cell.y)]);marker.queue_redraw()
 caption.text="Synthetic cursor: cell (%d,%d)\nSelected: %s"%[cell.x,cell.y,selected_description()]
 game.illustration.queue_redraw()
 for frame in 5:await process_frame
 await RenderingServer.frame_post_draw
 check(root.get_texture().get_image().save_png(capture_dir.path_join(label+".png"))==OK,"capture "+label)
func floor_case(label:String,point:Vector2,expected:int,capture_frame=true):
 var before=state()
 game.interaction._begin_left(point);game.interaction._release_left(point)
 check(game.selected_id==expected,label+" interaction selects the visible logical item")
 game._cancel_selection()
 if label=="01-neighbor-table":game._set_catalog_category("Build")
 click(point)
 check(game.selected_id==expected,label+" compact/full-input path agrees with interaction")
 check(state()==before,label+" clicking preserves layout, wallet, revision and saves")
 if capture_frame:await capture(label,point,expected)
func layered_selection():
 var m=game.model;var view=game.illustration
 # Resolve paint order, not numeric ID, even across a digit boundary.
 var row=[]
 game.interaction.dining_hit.append_furniture_layers(view,row,{"kind":"table","x":4,"z":5,"id":9},Vector2.ZERO)
 game.interaction.dining_hit.append_furniture_layers(view,row,{"kind":"table","x":5,"z":4,"id":11},Vector2.ZERO)
 check(row[game.interaction.dining_hit.painter_order(row)[-1]].entry.id==9,"lexical tie at equal depth")
 # No yield between changing a rotation/camera and the first pointer.
 var pan=view.pan_offset;var zoom=view.zoom
 for product in m.DiningSets.PRODUCTS:
  # Use the old owned set. There must be no Shop path to purchase a bench.
  var legacy=product=="table_set_legacy_bench"
  fixture([["table_set" if legacy else product,4,4]])
  var id=int(m.item_at(4,4).id)
  if legacy:
   var old=m.dining_set_for(id)
   m.get_item(int(old.seat_id)).kind="bench";old.variant="legacy_bench";old.paid_cost=175
  for turn in 4:
   check(m.move(id,4,4,turn),product+" turn "+str(turn))
   game._rebuild_furniture();game._update_ui()
   view.zoom=zoom+.1*turn;view.pan_offset=pan+Vector2(10,-4)*turn;view.update_projection()
   var seat=m.get_item(m.dining_set_for(id).seat_id)
   await floor_case(product+" top "+str(turn),view.iso(4.5,4.5,27),id,false)
   game._cancel_selection()
   await floor_case(product+" paired seat "+str(turn),view.iso(seat.x+.5,seat.z+.5,18),id,false)
   game._cancel_selection()
 view.zoom=zoom;view.pan_offset=pan;view.update_projection()
 # Same projected wood, with a solid panel, empty aperture and opaque jamb.
 fixture([["table_set",4,4]])
 var target=int(m.item_at(4,4).id)
 var lift=(view.iso(0,0)-view.iso(0,0,27)).y/27.0
 var point=view.iso(4.5,4.5,27)+Vector2(16,0)*lift
 check(m.place_wall("x",5,5),"install front wall")
 click(point)
 check(game.selected_id<0 and game.compact_ui._selected_wall_key()=="x:5:5","opaque panel hides the table")
 game._cancel_selection()
 var host=OpeningArt.Geometry.Walls.identity(m.get_wall("x:5:5"))
 for kind in ["window","door"]:
  check(m.place_wall_attachment(kind,host,.5),"install "+kind)
  var opening=m.wall_attachments[-1].id
  await floor_case("visible through "+kind,point,target,false)
  game._cancel_selection()
  click(view.iso(4.5,4.5,27)+Vector2(3,0)*lift)
  check(game.selected_id<0 and game.build_tools.opening_source_id==opening,"front "+kind+" trim hides the table")
  game._cancel_selection()
  check(m.remove_wall_attachment(opening),"remove "+kind)
 check(m.remove_wall("x:5:5"),"remove front panel")

func exposed_layers():
 var m=game.model;var view=game.illustration
 # The same shelf stands above the floor diamond of a rear table, or in
 # front of a wall. Ownership must not depend on a nearby table existing.
 for where in [Vector2i(7,0),Vector2i(4,4)]:
  fixture([["bookshelf",where.x,where.y]] if where.y==0 else [["table_set",3,3],["bookshelf",where.x,where.y]])
  var owner=int(m.item_at(where.x,where.y).id)
  for turn in 4:
   check(m.move(owner,where.x,where.y,turn),"shelf rotation")
   for h in [39,60]:
    await floor_case("shelf %s/%d/%d"%[where,turn,h],view.iso(where.x+.5,where.y+.5,h),owner,false)
    game._cancel_selection()
 # Switch which wall has the hole without waiting for another draw.
 fixture([])
 for cell in [4,5]:check(m.place_wall("x",cell,cell),"paired wall")
 for cell in [4,5]:
  var wall=m.get_wall("x:%d:%d"%[cell,cell])
  check(m.place_wall_attachment("window",OpeningArt.Geometry.Walls.identity(wall),.5),"paired window")
  var aperture=m.wall_openings()[-1]
  var before=state()
  for trim in [false,true]:
   var q=(aperture.a if trim else (aperture.a+aperture.b)*.5)+OpeningArt.front(aperture.host)
   click(view.iso(q.x,q.y,(aperture.bottom+aperture.top)*.5))
   var expected="wall x:5:5" if cell==4 else ("opening id "+str(aperture.id) if trim else "wall x:4:4")
   check(selected_description()==expected and state()==before,"window vs foreground: "+expected)
   game._cancel_selection()
  check(m.remove_wall_attachment(aperture.id),"remove paired window")
 for cell in [4,5]:check(m.remove_wall("x:%d:%d"%[cell,cell]),"remove paired wall")

func adjacent_squares_and_wall():
 var m=game.model;var view=game.illustration
 # The second set is always anchored beside the real back wall. The first
 # sits to its left or above, perpendicular to the chair direction so the
 # four rotations never need an illegal overlapping seat.
 var anchor=Vector2i(4,1)
 for product in ["table_set","table_set_cottage","table_set_retro","table_set_refined"]:
  for turn in 4:
   fixture([])
   var side=Vector2i.RIGHT if turn%2==0 else Vector2i.DOWN
   var neighbor=anchor-side
   var label="%s/%d"%[product,turn]
   check(m.place(product,neighbor.x,neighbor.y,turn),"First adjacent set "+label)
   check(m.place(product,anchor.x,anchor.y,turn),"Second adjacent set "+label)
   if m.item_at(neighbor.x,neighbor.y).is_empty() or m.item_at(anchor.x,anchor.y).is_empty():continue
   game._rebuild_furniture();game._update_ui()
   var first=int(m.item_at(neighbor.x,neighbor.y).id)
   var second=int(m.item_at(anchor.x,anchor.y).id)
   check(first!=second and m.dining_set_for(second).rot==turn,"Stable second table/turn "+label)
   var center=Vector2(anchor)+Vector2(.5,.5)
   # Actual iso projection, rather than replaying fixed coordinates from
   # a different viewport. .47 is beyond the old half-width, but visibly
   # inside each approved edge including Refined's inset corners.
   var seam=center-Vector2(side)*.47
   await floor_case("Second visible wood at shared edge "+label,view.iso(seam.x,seam.y,27),second,false)
   game._cancel_selection()
   var first_side=center-Vector2(side)*.53
   await floor_case("First visible wood at shared edge "+label,view.iso(first_side.x,first_side.y,27),first,false)
   game._cancel_selection()
   # Use a mid-edge crown point outside the old 25×12 ellipse, not a
   # chamfered tip, plus a separately exposed opaque wall above it.
   var crown=center-Vector2(.20,.46)
   await floor_case("Second new corner-facing wood "+label,view.iso(crown.x,crown.y,27),second,false)
   game._cancel_selection()
   var before=state()
   click(view.iso(anchor.x+.5,0.0,62))
   check(game.selected_id<0 and game.compact_ui._selected_wall_key()=="x:4:0","Exposed back wall beats neither table "+label)
   check(state()==before,"Wall selection does not mutate dining or economy "+label)
   game._cancel_selection()

func run():
 root.size=Vector2i(1360,880);game=Fixture.new();root.add_child(game);game.set_process(false);game.paused=true
 await process_frame
 game._toggle_edit();game.compact_ui.set_tray_open(true)
 for staff in game.staff_states:staff.pos=Vector2(1.5,7.5)
 game.illustration.zoom=1.0;game.illustration.pan_offset=Vector2.ZERO;game.illustration.update_projection()
 if capture_dir!="":
  evidence_layer=CanvasLayer.new();evidence_layer.layer=100;root.add_child(evidence_layer)
  marker=CursorEvidence.new();marker.mouse_filter=Control.MOUSE_FILTER_IGNORE;evidence_layer.add_child(marker)
  caption=Label.new();caption.position=Vector2(12,112);caption.add_theme_color_override("font_color",Color("203c34"));caption.add_theme_color_override("font_outline_color",Color("fff8df"));caption.add_theme_constant_override("outline_size",5);caption.mouse_filter=Control.MOUSE_FILTER_IGNORE;evidence_layer.add_child(caption)
 # Adjacent sets share an entire edge. The outer 0.48-tile sample lies
 # inside the approved square and outside the former 0.392-tile half-side.
 for turn in 4:
  fixture([])
  var side=Vector2i.RIGHT if turn%2==0 else Vector2i.DOWN
  var other=Vector2i(4,4)+side
  check(game.model.place("table_set_cottage",4,4,turn),"first square "+str(turn))
  check(game.model.place("table_set_cottage",other.x,other.y,turn),"adjacent square "+str(turn))
  game._rebuild_furniture();game._update_ui()
  var first=int(game.model.item_at(4,4).id)
  var second=int(game.model.item_at(other.x,other.y).id)
  var outside=game.illustration.iso(4.02,4.02,27)
  await floor_case("square outer corner "+str(turn),outside,first,false)
  game._cancel_selection()
  for direction in [-1,1]:
   var local=Vector2(4.5,4.5)+Vector2(side)*(.5+direction*.02)
   var surface=game.illustration.iso(local.x,local.y,27)
   # The two sides of a shared edge are visibly different even where the
   # floor diamond behind the nearer table belongs to the previous chair.
   var expected=first if direction<0 else second
   check(game.interaction.pick_furniture(surface)==expected,"visible side of shared edge "+str(turn)+"/"+str(direction))
  var member=game.model.get_item(int(game.model.dining_set_for(first).seat_id))
  var foot=game.illustration.iso(member.x+.5,member.z+.5)
  # When a second top covers the rear chair's ground anchor it wins.
  check(game.interaction.pick_furniture(foot)==(second if turn in [1,2] else first),"chair foot occlusion "+str(turn))
  check(game.interaction.pick_furniture(game.illustration.iso(member.x+.5,member.z+.5,18))==first,"visible paired seat resolves its table")
 await adjacent_squares_and_wall()
 await layered_selection()
 await exposed_layers()
 # Exercise the real input path without adding a synthetic art asset.
 var shelf=game.model.catalog.filter(func(row):return row.kind=="bookshelf")[0]
 shelf.footprint=Vector2i(2,1)
 fixture([["bookshelf",5,4]])
 var shelf_id=int(game.model.item_at(5,4).id)
 for turn in 4:
  check(game.model.move(shelf_id,5,4,turn),"rotate test shelf")
  var tile=[Vector2(6.5,4.5),Vector2(5.5,5.5),Vector2(4.5,4.5),Vector2(5.5,3.5)][turn]
  # The fixture reserves two cells but still paints only one shelf.
  check(game.model.item_at(int(tile.x),int(tile.y)).id==shelf_id,"secondary cell reserves space "+str(turn))
  await floor_case("secondary empty tile "+str(turn),game.illustration.iso(tile.x,tile.y),-1,false)
  game._cancel_selection()
  await floor_case("shelf in reserved pair "+str(turn),game.illustration.iso(5.5,4.5,39),shelf_id,false)
  game._cancel_selection()
 shelf.erase("footprint")
 fixture([["table_set",4,4],["table_set",5,5]])
 var rear=game.model.item_at(4,4);var point=game.illustration.iso(4.5,4.5)
 check(game.illustration.hit_item(point)!=int(rear.id),"legacy rectangle reproduces neighboring-table mispick")
 var top_lift=(game.illustration.iso(0,0)-game.illustration.iso(0,0,27)).y
 var exposed=point-Vector2(0,top_lift*.40)
 # At the original two ground centers the front table's rim is visible.
 # Keep those samples and a second point in each exposed rear cell.
 await floor_case("01-neighbor-table",point,int(game.model.item_at(5,5).id))
 game._cancel_selection()
 # Preserve inset supports. The same projection now hits the enlarged top
 # above the floor: this is actual new wood, not a grid-cell fallback.
 var center_post:bool=preload("res://scripts/rendering/table_work_contact.gd").geometry("basic",0).supports.any(func(s):
  return s.has("polygon") and Geometry2D.is_point_in_polygon(Vector2(0,14),s.polygon))
 await floor_case("01-neighbor-exposed",exposed,int(rear.id))
 game._cancel_selection()
 await floor_case("01-neighbor-rear-top",game.illustration.iso(4.5,4.5,27),int(rear.id))
 fixture([["plant",4,4],["table_set",5,5]])
 await floor_case("02-occupied-cell",point,int(game.model.item_at(5,5).id))
 game._cancel_selection()
 await floor_case("02-occupied-exposed",exposed,int(game.model.item_at(4,4).id))
 fixture([["lamp",5,5]])
 point=game.illustration.iso(4.65,4.35)
 check(game.model.item_at(4,4).is_empty() and game.illustration.hit_item(point)>=0,"empty cell lies inside the lamp's coarse rectangle")
 await floor_case("03-empty-under-lamp",point,-1)
 fixture([["table_set",4,4]])
 var table=game.model.item_at(4,4);var group=game.model.dining_set_for(int(table.id));var seat=game.model.get_item(int(group.seat_id))
 await floor_case("04-dining-seat",game.illustration.iso(seat.x+.5,seat.z+.5),int(table.id))
 # #521. Art center and exposed back wall, independent of hit geometry.
 game._cancel_selection()
 root.size=Vector2i(844,390)
 await process_frame
 game.illustration.update_projection()
 await floor_case("08-open-top",game.illustration.iso(4.5,4.5,27),int(table.id))
 game._cancel_selection()
 check(game.model.move(int(table.id),3,0,1),"rotate Basic oak against back wall")
 game._rebuild_furniture();game._update_ui()
 await process_frame
 game.illustration.update_projection()
 await floor_case("09-wall-top",game.illustration.iso(3.5,.5,27),int(table.id))
 game._cancel_selection()
 # Align the fixture camera with the reported tabletop and foot landmarks.
 var view=game.illustration
 var original_pan=view.pan_offset
 view.pan_offset+=Vector2(445,131)-view.iso(3.5,.5,27)
 view.update_projection()
 check(view.iso(3.5,.5).distance_to(Vector2(445,142))<1.0,"recorded base remains at (445,142)")
 await floor_case("10-reported-pointer",Vector2(445,131),int(table.id))
 game._cancel_selection()
 await floor_case("11-reported-base",Vector2(445,142),int(table.id) if center_post else -1)
 game._cancel_selection()
 point=Vector2(445,124)
 click(point)
 # Historical round-vs-square landmark; the new square must own it.
 var local=(point-view.iso(3.5,.5))/((view.iso(0,0)-view.iso(0,0,27)).y/27.0)
 var surface_outline=preload("res://scripts/rendering/table_work_contact.gd").geometry("basic",1).top
 check(Geometry2D.is_point_in_polygon(local,surface_outline),"historical visible square corner is inside the current world tabletop")
 check(game.selected_id==int(table.id) and game.compact_ui._selected_wall_key()=="","covered wall belongs to the tabletop")
 game._cancel_selection()
 click(Vector2(445,122))
 check(game.selected_id<0 and game.compact_ui._selected_wall_key()!="","historical wall seam beyond the square is still a wall")
 game._cancel_selection()
 click(Vector2(464,131))
 check(game.selected_id<0 and game.compact_ui._selected_wall_key()!="","exposed wall beside either top")
 view.pan_offset=original_pan;view.update_projection()
 game._cancel_selection()
 point=game.illustration.iso(3.5,0,56)
 click(point)
 check(game.selected_id<0 and game.compact_ui._selected_wall_key()!="","exposed wall above tabletop remains selectable")
 game._cancel_selection()
 root.size=Vector2i(1360,880)
 await process_frame
 game.illustration.update_projection()
 fixture([["rug",4,4]])
 await floor_case("05-rug-only",game.illustration.iso(4.5,4.5),int(game.model.item_at(4,4).id))
 fixture([]);point=game.illustration.iso(2.5,0,70);click(point)
 check(game.compact_ui.selected_wall=="x:2:0" and game.selected_id<0,"existing wall remains in its wall selection domain")
 await capture("06-wall",point,-1)
 game._cancel_selection()
 var opening=game.model.wall_openings()[0];var center=(opening.a+opening.b)*.5+OpeningArt.front(opening.host)
 point=game.illustration.iso(center.x,center.y,(opening.bottom+opening.top)*.5);click(point)
 check(game.build_tools.opening_source_id==int(opening.id) and game.selected_id<0,"opening remains in its hosted selection domain")
 await capture("07-opening",point,-1)
 fixture([["plant",4,4]]);point=game.illustration.iso(4.5,4.5,12)
 var plant_id=int(game.model.item_at(4,4).id);var shop=game.compact_ui.shop_ui
 for full_input in [false,true]:
  game._cancel_selection();game._set_catalog_category("Build");shop.show_tiles()
  if not shop.objects_hidden():shop.toggle_objects()
  var path="full input" if full_input else "interaction"
  check(game.build_tools.mode=="" and game.illustration.objects_hidden(),path+" uses Tiles browse with hidden objects and no floor tool")
  var hidden_before=state()
  if full_input:click(point)
  else:game.interaction._begin_left(point);game.interaction._release_left(point)
  check(game.selected_id<0,path+" cannot select hidden furniture")
  check(not game.compact_ui.has_item_action(),path+" does not open hidden furniture actions")
  check(state()==hidden_before,path+" hidden click preserves layout, wallet, revision and saves")
 game._cancel_selection();game._set_catalog_category("Build");shop.show_tiles()
 if shop.objects_hidden():shop.toggle_objects()
 check(not game.illustration.objects_hidden() and game.build_tools.mode=="","Show objects restores visible Tiles browse without choosing a tool")
 await floor_case("shown-tiles-shadow",game.illustration.iso(4.5,4.5),-1,false)
 game._cancel_selection()
 await floor_case("shown-tiles-control",point,plant_id,false)
 await preload("res://tests/building/storage_variants.gd").verify(self)
 game._cancel_selection();game.editing=false;var before=state();click(game.illustration.iso(4.5,4.5))
 check(game.selected_id<0 and state()==before,"non-Decorate click does not select or mutate furniture")
 check(game.saves==0,"all examples avoid original and synthetic saves")
 var report={"checks":checks,"failures":failures,"observations":observations,"original_player_save_used":false,"save_calls":game.saves,"viewport":[1360,880],"zoom":1.0,"overlay":"test-only blue clicked-cell outline and crosshair at the dispatched pointer; caption names actual selected target"}
 for player in game.audio_players.values():player.stop();player.stream=null
 game.settings_controls.sfx_player.stop();game.settings_controls.sfx_player.stream=null
 for tween in get_processed_tweens():tween.kill()
 game.queue_free()
 if evidence_layer!=null:evidence_layer.queue_free()
 await process_frame;await process_frame
 report.audio_teardown=await AudioDrain.wait_for_mixer_cycles(self)
 if capture_dir!="":FileAccess.open(capture_dir.path_join("picking-observations.json"),FileAccess.WRITE).store_string(JSON.stringify(report,"  "))
 print("DECORATE_FURNITURE_PICKING_RESULT ",JSON.stringify(report));quit(0 if failures.is_empty() else 1)
