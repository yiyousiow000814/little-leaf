extends SceneTree
const Art=preload("res://scripts/rendering/illustrated_cafe.gd")
const Character=preload("res://scripts/rendering/directional_character_art.gd")
var checks=0
var failures=[]
func check(ok:bool,label:String):
 checks+=1
 if not ok:failures.append(label);push_error(label)
class Clock extends Node:
 var animation_time=1.0
 var editing=false
 var wall_detail=false
 var service_guests={}

class LiveProbe extends "res://scripts/rendering/asset_cafe.gd":
 var packets=[]
 var tails=0
 var direction=Vector2.DOWN
 var surfaces=0
 func art_transform(_offset:Vector2,_rotation:float=0.0,_scale:Vector2=Vector2.ONE):pass
 func ellipse(_p:Vector2,_size:Vector2,_color):pass
 func poly(_points:Array,_color):tails+=1
 func art_draw_string(_font:Font,_pos:Vector2,_text:String,_alignment:HorizontalAlignment=HORIZONTAL_ALIGNMENT_LEFT,_width:float=-1,_size:int=16,_tint:Color=Color.WHITE,_flags:int=3,_direction:TextServer.Direction=TextServer.DIRECTION_AUTO,_orientation:TextServer.Orientation=TextServer.ORIENTATION_HORIZONTAL,_oversampling:float=0.0):pass
 func draw_ordered_triangles(packet):packets.append(packet)
 func _table_guest_direction(_id:int)->Vector2:return direction
 func _table_surface_point(_id:int,_drink=false)->Vector2:
  surfaces+=1
  return direction*10.0

class DiningProbe extends LiveProbe:
 var plates=0
 var cups=0
 func stamp():
  var shape=WorldShape.new()
  add_child(shape)
  shape.generation=canvas_stream.frame_id
  _next_shapes.append(shape)
  canvas_stream.cursor+=1
 func _plate(_at:Vector2,_remaining=1.0,_dirty=false):
  plates+=1
  stamp()
 func _cup(_bottom:Vector2,_filled=true,_surface_shadow=true):
  cups+=1
  stamp()
 func serve(amount:float,dirty:bool,order:int):
  _next_shapes.clear()
  canvas_stream.frame_id+=1
  canvas_stream.cursor=order
  _table_item(3,Vector2.ZERO,&"plate",amount,dirty)
  _table_item(3,Vector2.RIGHT,&"juice",0.0,false)

func check_table_commands():
 var art=DiningProbe.new()
 art.frame_library=RefCounted.new()
 art.live_world=true
 art.canvas_stream.active=true
 art.use_native_object_nodes=true
 art.serve(1.0,false,10)
 var first=art._next_shapes.duplicate()
 art.serve(1.0,false,10)
 check(art.plates==1 and art.cups==1 and art._next_shapes==first,"Unchanged meal keeps the same plate and cup")
 check(art.canvas_stream.cursor==12 and first[0].generation==art.canvas_stream.frame_id,"Reused meal preserves order and visibility")
 art.serve(.75,false,10)
 check(art.plates==2 and art.cups==1,"A bite changes only the plate when the glass keeps its slot")
 art.serve(.75,true,10)
 check(art.plates==3 and art.cups==1,"Dirty dish invalidates the food")
 art.serve(.75,true,11)
 check(art.plates==4 and art.cups==2,"Moved painter slots cannot reuse a different owner's shapes")
 art._stroke_to_raster=Transform2D.IDENTITY.scaled(Vector2(1.5,1.5))
 art.serve(.75,true,11)
 check(art.plates==5 and art.cups==3,"Zoom invalidates raster-space edges")
 art.canvas_stream.frame_id+=1
 art.serve(.75,true,11)
 check(art.plates==6 and art.cups==4,"A missing frame breaks retention")
 art.canvas_stream.frame_id+=1
 art._release_absent()
 check(art._table_commands.is_empty(),"Cleared meals release the command records")
 art.free()

func check_retention():
 var art=LiveProbe.new()
 art.game=Clock.new()
 art.frame_library=RefCounted.new()
 art.canvas_stream.active=true
 art._draw_cue_background(Vector2(3,4))
 art._draw_cue_background(Vector2(3,4))
 check(art.packets.size()==2 and art.packets[0]==art.packets[1],"Stable cue shares a tail packet")
 art._stroke_raster_scale=1.3
 art._draw_cue_background(Vector2(3,4))
 check(art.tails==1 and art.packets.size()==2,"Magnified cue uses the original raster outline")
 art._stroke_raster_scale=1.0
 for i in 50:art._draw_cue_background(Vector2(i,5))
 check(art._cue_tails.size()<=32,"Cue tail cache stays bounded")

 var node=Art.NativeDrawNode.new()
 var key=Vector3i(0,1,0)
 node.appearance=[[],art.frame_library]
 node.contacts=[{"progress":0.0}]
 node.artist=art
 art.residents[key]=node
 art.native_object_nodes[0]=node
 var state=LiveProbe.RestingStaff.new()
 state.revision=node.paint_revision
 state.action="standby"
 state.role="chef"
 state.pose={"view_back":false}
 art.resting_staff[key]=state
 check(not art._reuse_staff(key,"standby","chef",state.pose,Vector2.ZERO,.42),"A never-painted node must not be reused")
 node.painted_revision=node.paint_revision
 check(art._reuse_staff(key,"standby","chef",state.pose,Vector2.ZERO,.42),"Stationary actor retains paint")
 check(node.contact_progress==.42 and node.contacts[0].progress==.42,"Retained contact clock remains live")
 check(not art._reuse_staff(key,"standby","chef",state.pose,Vector2.ZERO,.43),"No second submission for the same generation")
 art.canvas_stream.frame_id+=1
 check(not art._reuse_staff(key,"standby","chef",{"view_back":true},Vector2.ZERO,.45),"Turn invalidates pose")
 check(not art._reuse_staff(key,"standby","chef",state.pose,Vector2.ONE,.45),"Changed reach invalidates pose")
 art.game.animation_time=0.0
 check(not art._reuse_staff(key,"standby","chef",state.pose,Vector2.ZERO,.45),"Blink invalidates pose")
 art.game.animation_time=1.0
 node.paint_revision+=1
 check(not art._reuse_staff(key,"standby","chef",state.pose,Vector2.ZERO,.45),"Unpainted revision cannot be reused")
 node.free()

 var diner=Art.NativeDrawNode.new()
 var seat=Vector3i(1,0,0)
 var row={"entry":{"id":1,"table_id":4,"phase":"cooking","seated":true,"x":0.5,"z":1.5},"motion_key":"guest_1","anchor":Vector2(40,20)}
 art._presentation_item_rows={4:{"kind":"table","id":4,"x":0,"z":0}}
 art.motion.update(row.motion_key,Vector2.ZERO,.016)
 art.motion.update(row.motion_key,Vector2.ZERO,.016)
 art.character_facings[row.motion_key]={"mirror":1.0,"back":false}
 art.waiting_poses[seat]={"revision":0,"rest":art.motion.rest_snapshot(row.motion_key),"action":"waiting_meal","blink":false,"look":Vector2.UP,"pose":{"mirror":1.0,"view_back":false}}
 art.residents[seat]=diner
 art.native_object_nodes[0]=diner
 diner.artist=art
 diner.painted_revision=diner.paint_revision
 diner.set_meta(&"rest_contacts",Transform2D.IDENTITY)
 diner.contacts=[{}]
 diner.appearance=[[],art.frame_library]
 for i in 4:
  art.canvas_stream.frame_id+=1
  art.canvas_stream.cursor=0
  if i==2:art.direction=Vector2.RIGHT
  if i==3:art.zoom=1.3
  check(art._reuse_diner(row),"Seated guest remains eligible across projection changes")
  check(art.surfaces==[1,1,2,3][i],"Contact invalidates on table direction and zoom")
 diner.free()
 art.game.free()
 art.free()

func check_grounded_offsets():
 var pose={"grounded_feet":true,"rest_axis":Vector2(.8,.6),"left_rest":Vector2(-4,1),"right_rest":Vector2(4,-1),
  "left_foot":Vector2(-3,.5),"right_foot":Vector2(6,-2),"left_axis":Vector2(.8,.6),"right_axis":Vector2(.8,-.6),
  "speed":1.8,"blend":.8,"left_lift":.5,"right_lift":1.1,"left_stance":true,"right_stance":false}
 for mirror in [-1.0,1.0]:
  for back in [false,true]:
   for seated in [0.0,.35,1.0]:
    for action in ["walking","idle"]:
     for payload in ["none","plate"]:
      pose.merge({"mirror":mirror,"view_back":back,"seat_mix":seated,"action":action,"payload":payload},true)
      var full=Character.leg_pose(pose,true,.27,back)
      check(Character.body_offset(pose,true,.27)==full.body,"Bubble follows the matching torso without solving shoes")

func check_pose_ownership():
 var art=LiveProbe.new()
 var node=Art.NativeDrawNode.new()
 var shared=[["character",{"phase":.2}]]
 node.configure(art,Callable(),shared,Transform2D.IDENTITY)
 shared[0][1].phase=.4
 check(node.appearance[0][1].phase==.2,"Mutable caller inputs still require a snapshot")
 var pose={"phase":.4}
 pose.make_read_only()
 var shape=["character",pose]
 shape.make_read_only()
 node.configure(art,Callable(),[shape],Transform2D.IDENTITY,true)
 var revision=node.paint_revision
 check(is_same(node.appearance[0][1],pose),"Paint and comparison share the private pose")
 node.configure(art,Callable(),[shape],Transform2D(0,Vector2.ONE),true)
 check(node.paint_revision==revision and node.position==Vector2.ONE,"Translation preserves paint")
 node.configure(art,Callable(),[["character",{"phase":.5}]],Transform2D.IDENTITY)
 check(node.paint_revision==revision+1 and pose.phase==.4,"The next pose replaces the old snapshot")
 node.free()
 art.free()

func check_cast_samples():
 var art=LiveProbe.new()
 for i in 140:
  var position=Vector2(mini(60,i),mini(90,i))*.02
  art.motion.update("actor",position,1.0/60.0)
  var sample=art.motion.render_sample("actor")
  var full=art.motion.sample("actor")
  for field in sample:
   check(full[field]==sample[field],"Rendering must use the original motion field "+str(field))
  for back in [true,false]:
   check(Character.leg_pose(sample,true,sample.phase,back)==Character.leg_pose(full,true,full.phase,back),"Render handoff preserves leg and shoe geometry")
  sample["action"]="walking"
  check(not art.motion.render_sample("actor").has("action"),"Deferred actions must not leak into the motion controller")
 var a=Art.NativeDrawNode.new()
 var b=Art.NativeDrawNode.new()
 a.draw_order=4
 b.draw_order=7
 art._insert_native_canvas_child(a,4)
 art._insert_native_canvas_child(b,7)
 art._place_resident(b,2)
 check(art.get_child(0)==b and art._painter_orders==[2,4],"Depth crossing updates both orders")
 art.remove_child(a)
 a.free()
 var c=Art.NativeDrawNode.new()
 art._insert_native_canvas_child(c,1)
 check(art.get_child(0)==c and art._painter_orders==[1,2],"Removal invalidates the sibling index")
 art.free()

class RosterProbe extends LiveProbe:
 var rows=[]
 var painted=[]
 func _append_people(entities:Array,_show_service:bool):
  for entry in rows:
   _add_person(entities,"guest_%s"%entry.id,entry,entry.depth,entry.anchor,-1,false,false)
 func _paint_rows(entities:Array,_show_service:bool,_walls,slots:Variant=null):
  painted.clear()
  for i in slots:
   var row=entities[i]
   painted.append([row.entry.id,row.position,row.order,row.anchor])

func check_live_roster():
 var art=RosterProbe.new()
 art.frame_library=RefCounted.new()
 art.world_rows=[{"depth":4.0,"sort_key":"item4","order":art.WORLD_BASE+65536}]
 var a={"id":1,"depth":2.0,"anchor":Vector2.ZERO}
 var b={"id":2,"depth":3.0,"anchor":Vector2.ONE}
 art.rows=[a,b]
 art._present_people()
 var original=art.live_rows_buffer[0]
 var start=art.WORLD_BASE+4096
 check(art.painted==[[1,0,start,Vector2.ZERO],[2,0,start+256,Vector2.ONE]],"Initial depth band")
 a.anchor=Vector2(22,4)
 art._present_people()
 check(is_same(original,art.live_rows_buffer[0]) and art.painted[0][3]==a.anchor,"An unchanged depth keeps its row while the anchor moves")
 a.depth=3.5
 art._present_people()
 check(art.painted==[[2,0,start,Vector2.ONE],[1,0,start+256,a.anchor]],"Crossing two residents inside one band")
 a.depth=5.0
 art._present_people()
 check(art.painted[1].slice(0,3)==[1,1,start+65536],"Crossing furniture without changing resident order")
 b.depth=5.0
 art._present_people()
 check(art.painted[0][0]==1 and art.painted[1][2]==start+65536+256,"Exact depth tie uses the painter key")
 art.rows=[b.duplicate(),{"id":3,"depth":1.0,"anchor":Vector2.ZERO}]
 art._present_people()
 check(art.painted[0][0]==3 and is_same(art.live_rows_buffer[0].entry,art.rows[0]),"Same-size membership change and replacement dictionary")
 art.world_rows.clear()
 art.dirty_updates+=1
 art._present_people()
 check(art.painted[1][1]==0,"Removing furniture invalidates unchanged depths")
 art.rows.clear()
 art._present_people()
 check(art.live_rows_buffer.is_empty() and art.painted.is_empty(),"Departure retires visible slots")
 art.free()

func _initialize():
 check_live_roster()
 check_cast_samples()
 check_grounded_offsets()
 check_pose_ownership()
 check_retention()
 check_table_commands()
 var art=Art.new()
 for species in range(3):
  for role in ["customer","chef","waiter","cleaner","cashier"]:
   var staff=role!="customer"
   for mirror in [-1.0,1.0]:
    for back in [false,true]:
     for moving in [false,true]:
      for seated in [0.0,.5,1.0]:
       for phase in [0.0,.17,.5,.83]:
        var pose={"mirror":mirror,"view_back":back,"seat_mix":seated,"blend":.8,"phase":phase}
        var saved=pose.duplicate(true)
        var body=Character.body_offset(pose,moving,phase)
        var bounds=Character.head_bounds(species,false,staff and role=="chef")
        var old=body+Vector2(bounds.get_center().x,bounds.position.y-18.0)
        old.x*=mirror
        var anchor=art._character_bubble_anchor(species,staff,moving,pose,role)
        check(anchor.is_equal_approx(old+Vector2(32,11)),"Annotation requires a distinct upper-right position")
        check(is_equal_approx(anchor.x-16,body.x*mirror+16),"Tail tip must return to the owner upper-right edge")
        check(is_equal_approx(anchor.y+12,body.y+bounds.position.y+5),"Tail tip must track the owner's ear/hat height")
        check(pose==saved,"Bubble placement must not mutate simulation or pose")
        for scale in [.5,1.0,1.55,2.0]:
         check(((anchor-old)*scale).is_equal_approx(Vector2(32,11)*scale),"Zoom must scale the same authored placement")
         check(is_equal_approx((anchor.x-16)*scale,(body.x*mirror+16)*scale),"Scaled tail must still target its own head edge")
 # This is a presentation-only anchor. Nearby actors and camera translation
 # must not alter its relation to its own head or mutate other actors.
 var pose={"mirror":-1.0,"view_back":true,"seat_mix":1.0,"phase":0.0}
 var anchor=art._character_bubble_anchor(1,false,false,pose)
 for origin in [Vector2(40,170),Vector2(1560,170),Vector2(40,1160),Vector2(1560,1160),Vector2(760,700),Vector2(800,700)]:
  var head=Character.body_offset(pose,false,0)
  head.x*=-1
  check(is_equal_approx((origin+anchor-Vector2(16,0)).x,(origin+head+Vector2(16,0)).x),"World placement must preserve tail ownership")
 art.free()
 print("CHARACTER_BUBBLE_RESULT checks=",checks," failures=",failures.size())
 quit(0 if failures.is_empty() else 1)
