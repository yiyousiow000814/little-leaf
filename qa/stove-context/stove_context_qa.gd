extends SceneTree
const G=preload("res://stove_shared_grip_qa.gd")
const Frames:=[0,1,6,15]
const VIEW:=Vector2i(1360,900)
const PANEL:=Vector2i(200,194)
class Clinic extends "res://scripts/main.gd":
 func _load_startup():
  save_writes_suppressed=true
  fresh_start=true
  MinimalStart.apply(model)
var game:Clinic
var art:Node2D
var out:String
var qa_actor:int
var fails:=0
func _initialize():run.call_deferred()
func capture(mode:String)->Image:
 var settings:Dictionary=game.get_meta("stove_qa")
 settings.mode=mode
 game.set_meta("stove_qa",settings)
 art.queue_redraw()
 await process_frame
 await RenderingServer.frame_post_draw
 await RenderingServer.frame_post_draw
 return root.get_texture().get_image()
func score(a:Image,b:Image,center:Vector2,radii:Vector2,threshold:=.10)->int:
 var count:=0
 var box:=Rect2i(Vector2i(center-radii),Vector2i(radii*2.)+Vector2i.ONE).intersection(Rect2i(Vector2i.ZERO,a.get_size()))
 for y in range(box.position.y,box.end.y):
  for x in range(box.position.x,box.end.x):
   if ((Vector2(x+.5,y+.5)-center)/radii).length_squared()>1.0:continue
   var p:=a.get_pixel(x,y);var q:=b.get_pixel(x,y)
   if absf(p.r-q.r)+absf(p.g-q.g)+absf(p.b-q.b)>threshold:count+=1
 return count
func run():
 var args:=OS.get_cmdline_user_args()
 if DisplayServer.get_name()=="headless" or args.size()!=1 or not "stove-context-saveguard" in OS.get_user_data_dir():
  quit(2);return
 out=args[0]
 root.size=VIEW
 game=Clinic.new()
 root.add_child(game)
 art=game.illustration
 game.set_process(false)
 game.cafe_intro.finish()
 for i in range(240):
  if not game.cafe_intro.active:break
  await process_frame
  await RenderingServer.frame_post_draw
 if game.cafe_intro.active:
  printerr("intro did not settle");quit(3);return
 game.animation_time=1.25
 art.set_process(false)
 art.use_native_object_nodes=false
 art.use_retained_head_nodes=false
 art.use_retained_geometry=false
 art.use_command_retention=false
 qa_actor=-1
 for i in range(game.staff_states.size()):
  if game.staff_states[i].role=="waiter":
   qa_actor=i
   break
 if qa_actor<0:
  if not game._add_staff("waiter",Vector2(7.5,4.5)):
   printerr("missing waiter");quit(3);return
  qa_actor=game.staff_states.size()-1
 var staff:Dictionary=game.staff_states[qa_actor]
 var model=game.model
 var stove:Dictionary=model.get_item(1)
 var station:=Vector2(8.5,4.5)
 stove.x=8;stove.z=4
 art.pan_offset=Vector2.ZERO
 art.update_projection(false)
 art.pan_offset=art.camera_play_rect().get_center()-art.iso(station.x,station.y)+Vector2(0,35)
 art.update_projection(false)
 var full_sheet:=Image.create(PANEL.x*Frames.size(),PANEL.y*4,false,Image.FORMAT_RGB8)
 var accent_sheet:=Image.create(PANEL.x*Frames.size(),PANEL.y*4,false,Image.FORMAT_RGB8)
 for r in range(4):
  stove.rot=r
  var face:Vector2i=model.workface_cell(stove)
  var pos:Vector2=model.cell_center(face)
  var start_floor:=pos
  var dock:=(station-pos)*G.DOCK
  var first_foot:=G.project(pos+dock-station)
  var hand:=G.grip(G.support(r),first_foot)
  staff.pos=pos
  var table:Dictionary=model.get_item(6)
  var dst:Vector2i=game._service_cell(table,face,[],"waiter")
  var path:Array=game._staff_route(qa_actor,dst)
  if path.is_empty():
   printerr("no stock route at rotation "+str(r));quit(3);return
  var first:Vector2=model.cell_center(path[0])
  staff.path=path
  staff.index=0
  staff.destination=dst
  staff.art_heading=(first-pos).normalized()
  staff.art_action="carrying_plate"
  staff.art_payload="none"
  staff.art_target=Vector2(table.x+.5,table.z+.5)
  staff.art_target_id=int(table.id)
  staff.art_station=staff.art_target
  staff.on_duty=true
  var key:="staff_%s"%qa_actor
  art.motion.remove(key)
  art._update_character_facing(key,(station-pos).normalized())
  for frame in range(Frames[-1]+1):
   if frame>0:
    pos=pos.move_toward(first,1.8/60.)
    dock=dock.move_toward(Vector2.ZERO,1.5/60.)
    staff.pos=pos
   var body:=pos+dock
   var anchored:=G.project(body-station)
   art.stance_offsets[key]=dock
   art.motion.update(key,body,1./60.)
   if frame>0:art._update_character_facing(key,art._staff_visual_heading(staff,{}))
   if frame not in Frames:continue
   var grip:=G.state(hand,first_foot,anchored,start_floor.distance_to(pos))
   var pot:=G.K.surface(Vector2(0,G.PARK_Z),34.,r)-G.K.surface(Vector2.ZERO,34.,r)+Vector2(0,-G.PAN_LIFT)
   game.set_meta("stove_qa",{"stove_id":stove.id,"actor":qa_actor,"wrist":grip.wrist-anchored,"dish":grip.center-anchored,"pot":pot,"park_lift":G.PAN_LIFT,"plate_z":G.PLATE_Z,"mode":"full"})
   var im:Image=await capture("full")
   var body_only:Image=await capture("body")
   var none:Image=await capture("none")
   var contrast:Image=await capture("accent")
   var accent_body:Image=await capture("accent_body")
   var physical_scale:float=art.ui_scale*art.zoom*(1.55 if game.wall_detail else 1.)
   var stove_px:Vector2=art.iso(station.x,station.y)
   var feet_px:Vector2=art.iso(body.x,body.y)
   var wrist_px:Vector2=stove_px+grip.wrist*physical_scale
   var dish_px:Vector2=stove_px+grip.center*physical_scale
   var shirt_px:=feet_px+Vector2(0,-21)*physical_scale
   var torso:=score(body_only,none,shirt_px,Vector2(9.,8.)*physical_scale)
   var contrast_torso:=score(accent_body,none,shirt_px,Vector2(9.,8.)*physical_scale)
   var wrist:=score(body_only,none,wrist_px,Vector2(3.0,3.0)*physical_scale)
   var plate:=score(im,body_only,dish_px,Vector2(15.,7.5)*physical_scale)
   var distant:=score(im,none,stove_px+Vector2(0,125),Vector2(12,10))
   print("STOVE_CONTEXT ",JSON.stringify({"r":r,"frame":frame,"fore":body.dot(Vector2.ONE)+.15>=station.dot(Vector2.ONE),"s":physical_scale,"torso":torso,"accent_torso":contrast_torso,"wrist":wrist,"plate":plate,"distant":distant}))
   if distant!=0:fails+=1
   var take:=Rect2i(Vector2i(stove_px)-Vector2i(PANEL.x/2,136),PANEL)
   if not Rect2i(Vector2i.ZERO,VIEW).encloses(take):
    fails+=1
    continue
   var dst_sheet:=Vector2i(Frames.find(frame)*PANEL.x,r*PANEL.y)
   im.convert(Image.FORMAT_RGB8)
   contrast.convert(Image.FORMAT_RGB8)
   full_sheet.blit_rect(im,take,dst_sheet)
   accent_sheet.blit_rect(contrast,take,dst_sheet)
 if full_sheet.save_png(out.path_join("stove-context-stock.png"))!=OK:fails+=1
 if accent_sheet.save_png(out.path_join("stove-context-accent.png"))!=OK:fails+=1
 print("STOVE_CONTEXT_CAPTURE failures=",fails)
 art=null
 game.queue_free()
 game=null
 await process_frame
 await process_frame
 quit(0 if fails==0 else 1)
