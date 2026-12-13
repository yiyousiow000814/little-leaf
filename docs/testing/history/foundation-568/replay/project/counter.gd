extends "res://tests/service/test_fresh_service.gd"
const Claims=preload("res://scripts/gameplay/cafe_work_claims.gd")
var stream
var tick=0
var payments=[]
var payment_ticks=[]
var prior=[]
var collisions={}
var claims={}
var hands={}
var dish={}
var max_pair=0
var schedule=[]
var receipts=[]
var drift=[]

func issue(where,key):
 if not where.has(key):where[key]=tick

func observe(game):
 tick+=1
 var m=game.model
 m._arrival_elapsed=0.0
 if payments.size()>payment_ticks.size():payment_ticks.append(tick)
 var actors=[]
 var positions=[]
 var inventory=[]
 var occupied={}
 for i in game.staff_states.size():
  var s=game.staff_states[i]
  var pos=s.pos
  if not m._walkable(Vector2i(floori(pos.x),floori(pos.y))):issue(collisions,"solid")
  if prior.size()>i and m.segment_blocked(prior[i],pos):issue(collisions,"wall")
  for j in i:
   var peer=game.staff_states[j]
   if pos.distance_to(peer.pos)<.001:issue(collisions,"coincident")
   if Claims.task_conflicts(Claims.task(peer),Claims.task(s)):issue(claims,"task")
   if int(s.station_id)>0 and int(peer.station_id)==int(s.station_id) and s.job_kind!="" and peer.job_kind!="":
    max_pair+=1
    if s.destination==peer.destination:issue(claims,"destination")
  positions.append(pos)
  actors.append([s.role,s.job_kind,int(s.job_guest_id),int(s.job_token),int(s.job_step),int(s.station_id),roundi(s.job_elapsed*1e6),game._staff_payload(s,i),s.art_action])
  inventory.append([roundi(pos.x*100000),roundi(pos.y*100000),roundi(s.destination.x*100000),roundi(s.destination.y*100000)])
 prior=positions
 var guests=[]
 for g in m.customers:
  var id=int(g.id)
  if not game.service_guests.has(id):issue(hands,"missing");continue
  var r=game.service_guests[id]
  var item=[id,g.phase,roundi(g.elapsed*1e6),int(r.token),g.paid]
  for kind in ["plate","drink"]:
   var owner=r[kind+"_owner"]
   var i=int(r[kind+"_staff_index"])
   item.append([owner,i,int(r[kind+"_target_id"])])
   if owner=="table":dish[str(id)+kind]=true
   if owner=="staff":
    if i<0 or i>=actors.size() or occupied.has(i):issue(hands,"duplicate")
    elif actors[i][2]!=id or actors[i][3]!=int(r.token) or actors[i][7]=="none":issue(hands,"mismatch")
    occupied[i]=kind
  guests.append(item)
 var money=[m.coins,m.served,m.total_earned,m.wages_due,m.total_wages_paid,roundi(m.payroll_elapsed*1e6),roundi(m.payroll_accrued*1e6)]
 stream.store_line(JSON.stringify([tick,money,guests,actors,inventory,m.operating_open,payments],"",true,true))

func encode_asset(value):
 if value is Vector2:return [value.x,value.y]
 if value is Transform2D:return [encode_asset(value.x),encode_asset(value.y),encode_asset(value.origin)]
 if value is Dictionary:
  var copy={}
  for k in value:copy[k]=encode_asset(value[k])
  return copy
 if value is Array:
  var copy=[]
  for v in value:copy.append(encode_asset(v))
  return copy
 return value
var pose_file
var actor_file
var solver=preload("res://scripts/rendering/directional_character_art.gd").new()
var viewport_artist=Node2D.new()
var sample_index=0
var body_stream
func xy_body(v):
 return [v.x,v.y]
func sample_anchors(ctrl):
 var art=ctrl.illustration
 var anchors=[]
 for i in ctrl.staff_states.size():
  var actor=ctrl.staff_states[i]
  var key="staff_"+str(i)
  var center=art._render_position(key,actor.pos)
  var contact=actor.get("art_target",actor.pos)
  var motion=art.motion._actors.get(key,{})
  var st=ctrl.model.get_item(int(actor.get("art_target_id",-1)))
  var turn=int(st.get("rot",-1))
  var surface=art._drink_surface_point(turn) if st.get("kind","")=="beverage" else Vector2.ZERO
  anchors.append([key,actor.role,xy_body(actor.pos),xy_body(center),xy_body(motion.get("position",Vector2.ZERO)),xy_body(contact),turn,xy_body(surface),actor.get("art_action",""),actor.get("art_phase",0.0),actor.get("art_payload",""),actor.get("art_target_id",-1),actor.get("art_contact",false),actor.job_kind,actor.job_step,actor.station_id])
 body_stream.store_line(JSON.stringify([sample_index,anchors,xy_body(art.origin),xy_body(art.tile),art.ui_scale*art.zoom,ctrl.wall_detail],"",true,true))

var actions={}
var requests={}
var motion_count=0
func start_trace(filename):
 var home=OS.get_environment("XDG_DATA_HOME")
 if not home.contains("saveguard") or not OS.get_user_data_dir().begins_with(home+"/"):quit(2);return
 body_stream=FileAccess.open(home+"/anchors.jsonl",FileAccess.WRITE)
 pose_file=FileAccess.open(home+"/poses.bin",FileAccess.WRITE)
 actor_file=FileAccess.open(home+"/"+filename,FileAccess.WRITE)
func sample_roles(ctrl):
 sample_index+=1
 var a=ctrl.illustration
 sample_anchors(ctrl)
 a.record_stage=true
 a.update_projection(false)
 var rows=a.live_rows()
 var raw={}
 for i in ctrl.staff_states.size():
  var w=ctrl.staff_states[i]
  raw["staff_"+str(i)]=[w.get("art_action","idle"),w.get("art_phase",0),w.job_kind,w.job_step,w.get("art_contact",false)]
 for row in rows:
  if not row[6]:continue
  pose_file.store_var([sample_index,row])
  var o=row[7]
  var s=row[2]
  var fur=o.get("appearance",{}).get("fur",solver.FUR[s])
  var specs=[["head",s,row[3],o.blink,o.chef_hat,fur],["body",s,row[3],o.shirt],["wear",s,row[3],row[6]],["prop",o.action,false,o.payload,o.tool]]
  for spec in specs:requests[str(spec)]=spec
  var p=solver.solve(viewport_artist,Vector2.ZERO,s,row[3],row[4],row[5],true,false,o)
  var joints=[p[0],p[2],p[3],p[4],p[5],p[9],p[1].near_hip,p[1].near_foot,p[1].far_hip,p[1].far_foot]
  var positions=[]
  for point in joints:positions.append([point.x,point.y])
  var axis={}
  for detail in [p[10],p[11]]:
   for key in detail:
    var point=detail[key]
    if point is Vector2:axis[key]=[point.x,point.y]
  var info=[sample_index,row[0],o.action,o.role,o.progress,o.payload,o.tool,row[3],o.mirror,o.get("hide_reach",false),o.get("reach_overlay",false),row[8],raw.get(row[0],[]),positions,axis,s,encode_asset(p[13]),encode_asset(row[1]),encode_asset(o.reach),o.shirt,o.chef_hat,o.blink]
  if o.role=="waiter":
   var tab=solver.waiter_tablet
   info.append(encode_asset({"frame":tab.tablet_transform,"exposed":tab.exposed,"near":tab.near_hand,"far":tab.far_hand,"tap":tab.tap,"surface":tab.tap_surface,"tip":tab.tap_fingertip,"visible":tab.tap_visible,"contact":tab.contact,"head":tab.head_attention,"ordering":tab.ordering}))
  actor_file.store_line(JSON.stringify(info,"",true,true))
  motion_count+=1
  actions[o.action]=actions.get(o.action,0)+1
 a.record_stage=false
func finish_trace():
 body_stream.close()
 pose_file.close()
 actor_file.close()
 var f=FileAccess.open(OS.get_environment("XDG_DATA_HOME")+"/requests.json",FileAccess.WRITE)
 f.store_string(JSON.stringify(requests.values()))
 f.close()
 viewport_artist.free()
 print("ASSET_OBSERVATION ",motion_count," ",JSON.stringify(actions))

func run():
 var home=OS.get_environment("XDG_DATA_HOME")
 if not home.contains("saveguard") or not OS.get_user_data_dir().begins_with(home+"/") or not OS.get_cmdline_user_args().has("--fresh-review"):
  quit(2);return
 stream=FileAccess.open(home+"/timeline.jsonl",FileAccess.WRITE)
 root.size=Vector2i(1360,880)
 seed(540)
 var game=Main.new()
 menu_fixture(game,payments)
 var m=game.model
 check(m.place("table_set_cottage",6,5,0,[]),m.last_error)
 m.rebuild_dining_sets()
 game._rebuild_room();game._rebuild_furniture()
 var pass_id=-1
 var have_snapshot=false
 var shelf_seen=false
 var delivered=false
 for zz in range(1,m.depth):
  for xx in range(1,m.width):
   if m.place("counter",xx,zz,0,[]):
    pass_id=int(m.items.back().id)
    break
  if pass_id>=0:break
 if pass_id<0:printerr("no counter");quit(2);return
 print("PASS ",m.get_item(pass_id))
 game._rebuild_room();game._rebuild_furniture()
 m.set_operating_open(true)
 game._update_people();game._sync_staff_duty()
 m.first_guest_pending=false;m._spawn_walkers(2);game._sync_service_guests()
 check(m.customers.size()==2 and game.staff_states.size()==4,"population")
 start_trace("roles.jsonl")
 for n in 13110:
  if not have_snapshot:
   for actor in game.staff_states:
    if actor.job_kind=="cook" and actor.job_step==1 and actor.job_elapsed>0.1:
     var record=game.service_guests[int(actor.job_guest_id)]
     record.pass_reserved=true
     record.meal_pass_id=pass_id
     m.service_snapshot=game._service_save_snapshot()
     if not m.save("user://prior-counter.json") or not m.load_save("user://prior-counter.json"):
      printerr("pass snapshot rejected ",m.last_error);quit(3);return
     game._restore_service_runtime()
     print("RESTORED ",n," ",game.service_guests.values()[0].pass_reserved)
     have_snapshot=true
     break
  else:
   for r in game.service_guests.values():
    if r.plate_owner=="counter" and r.plate_target_id==pass_id:shelf_seen=true
    if shelf_seen and not r.pass_reserved and r.plate_owner=="staff" and r.plate_staff_index>=0 and game.staff_states[r.plate_staff_index].role=="waiter":delivered=true
  if delivered and n>30:break
  if n==6000:check(m.set_operating_open(false),"close")
  if n==6600:check(m.set_operating_open(true),"open")
  game._process(1.0/60)
  game.illustration._process(1.0/60)
  observe(game)
  sample_roles(game)
 check(have_snapshot and shelf_seen and delivered,"legacy counter transaction")
 stream.close()
 finish_trace()
 print("OBSERVED ",JSON.stringify({"payments":payments,"paid_at":payment_ticks,"shared":max_pair,"claims":claims,"collisions":collisions,"hands":hands,"steps":tick,"failures":failures}))
 await release_game(game)
 quit(0 if failures.is_empty() else 1)
