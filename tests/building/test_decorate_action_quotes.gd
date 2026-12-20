extends SceneTree
const Model=preload("res://scripts/core/cafe_model.gd")
const Start=preload("res://scripts/minimal_start.gd")
const Plan=preload("res://scripts/gameplay/cafe_edit_plan.gd")
var checks=0
var failures=[]
func _initialize():run.call_deferred()
func check(ok:bool,label:String):
 checks+=1
 if not ok:failures.append(label);printerr("FAIL ",label)
func prepare(plan,model,kind:String,id:int,rot:int,cell:Vector2i,actors:Array):
 var args=[model,kind,id,rot,cell,actors]
 if plan.has_method("prepare_sell"):args.append(1)
 return plan.callv("prepare",args)
func frozen(model)->String:
 return JSON.stringify([model.customers,model.service_snapshot,model.wall_actor_positions,model.checkout_staff_claims])
func wall_quotes():
 var model=Model.new();Start.apply(model);model.coins=1000
 var plan=Plan.new();var args={"key":"x:2:0","height":"full","material":"cream_stripe"}
 var before=JSON.stringify([model.built_walls,model.coins,model.revision])
 var quote=plan.prepare_build(model,Plan.Action.WALL_REPLACE,args)
 check(quote.new_cost==55 and quote.refund==0 and quote.net==55,"closed-session quote retains the actual inherited wall price")
 check(not quote.ok and not quote.valid and quote.reason=="Open Decorate first","domain price cannot override the closed-session gate")
 check(not plan.commit(model,quote) and JSON.stringify([model.built_walls,model.coins,model.revision])==before,"closed-session wall quote cannot publish or charge")
 model.begin_decoration_session()
 for spec in [[1000,"x:2:0","full","cream_stripe",true],[0,"x:2:0","full","cream_stripe",false],[1000,"x:2:0","full","original",false],[1000,"x:2:0","full","unknown",false],[1000,"missing","full","cream_stripe",false]]:
  model.coins=spec[0];args={"key":spec[1],"height":spec[2],"material":spec[3]}
  var domain=model.wall_replacement_quote(args.key,args.height,args.material)
  before=JSON.stringify([model.built_walls,model.coins,model.revision,model.decoration_build_purchases])
  quote=plan.prepare_build(model,Plan.Action.WALL_REPLACE,args)
  check(quote.ok==spec[4] and quote.valid==spec[4],"wall action preserves domain refusal "+str(spec))
  check(quote.new_cost==domain.new_cost and quote.refund==domain.refund and quote.net==domain.net,"every replacement result carries the complete domain price "+str(spec))
  check(JSON.stringify([model.built_walls,model.coins,model.revision,model.decoration_build_purchases])==before,"replacement quote remains nonmutating "+str(spec))
 model.coins=1000;args={"key":"x:2:0","height":"full","material":"cream_stripe"}
 quote=plan.prepare_build(model,Plan.Action.WALL_REPLACE,args)
 check(plan.commit(model,quote) and model.coins==945,"wall commit charges the displayed55 once")
 check(not plan.commit(model,quote) and model.coins==945,"reusing a replacement receipt cannot charge again")
 quote=plan.prepare_build(model,Plan.Action.WALL_REPLACE,{"key":"x:2:0","height":"half","material":"sage_panels"})
 check(quote.new_cost==35 and quote.refund==55 and quote.net==-20,"changing a draft releases the prior reservation")
func wall_stroke_contract():
 var m=Model.new();Start.apply(m)
 var stroke=preload("res://scripts/gameplay/cafe_paint_plan.gd").new()
 var actors=[Vector2(11.96,3.5),Vector2(12.0,4.5)]
 m.wall_actor_positions.append(actors[0])
 m.customers.append({"phase":"arriving","x":12.0,"z":4.5})
 var targets=[{"axis":"z","x":12,"z":3},{"axis":"z","x":12,"z":4}]
 check(not stroke.prepare(m,"full","sage_panels",targets,actors).ok,"outside Decorate the real crossing still blocks a wall stroke")
 m.begin_decoration_session()
 var before=frozen(m);var wallet=m.coins
 var quote=stroke.prepare(m,"full","sage_panels",targets,actors)
 check(quote.ok and quote.net==110 and stroke.commit(m,quote,actors),"draft wall stroke can cross both worker and guest at the single-click price")
 check(m.coins==wallet-110 and not m.get_wall("z:12:3").is_empty() and not m.get_wall("z:12:4").is_empty() and frozen(m)==before,"draft stroke charges once without moving actors")
 check(m.cancel_decoration_session() and m.coins==wallet and m.get_wall("z:12:3").is_empty() and m.get_wall("z:12:4").is_empty(),"Cancel restores both wall edges and the wallet")
func furniture_warning_contract():
 var m=Model.new();Start.apply(m);m.coins=1000000
 check(m.place("bin",8,7) and m.place("bin",9,7),"preview fixture has two normally placed bins")
 var landing=Model.ENTRY_LANDING
 check(m.placement_warning("plant",landing.x,landing.y)=="Bin sides blocked: clear any adjacent side in Decorate","furniture preview reports newly cut bin reachability")
 check(m.place("plant",landing.x,landing.y),"an idle user can still physically place despite warning")
 check(m.placement_warning("plant",8,6)=="","ordinary placement does not report already unreachable bins")
 check(m.placement_warning("stove",4,0,-1,2)=="Stove front blocked: staff will wait until you make space in Decorate","a new blocked front still takes priority")
 check(m.placement_warning("counter",4,0)=="Pass counter back blocked: chef needs a clear drop-off tile","rear warning follows a usable front")
 var pair=Model.new();Start.apply(pair);pair.coins=1000000
 pair.items.clear();pair.dining_sets.clear()
 check(pair.place("table_set",6,1) and pair.place("plant",5,1) and pair.place("plant",7,1),"pair and adjacent furniture use normal placement")
 var snapshot=JSON.stringify([pair.items,pair.dining_sets,pair.customers,pair.revision,pair.coins])
 check(pair.placement_warning("plant",6,0)=="Table service sides blocked: clear a side beside the diner in Decorate","only free table work side remains warnable")
 check(pair.placement_warning("rug",6,0)=="","rug is not a solid occupant")
 check(snapshot==JSON.stringify([pair.items,pair.dining_sets,pair.customers,pair.revision,pair.coins]),"advisory preview touches no layout, actors, revision or wallet")
 check(pair.place("plant",6,0),"warning does not change legal transaction")
 check(pair.placement_warning("plant",8,6)=="","ordinary edit skips pre-existing lost table face")
 check(pair.placement_warning("table_set",8,6)=="Table service sides blocked: clear a side beside the diner in Decorate","dining proposed layout still reports first pre-existing blocked table")
func run():
 var m=Model.new();Start.apply(m);m.coins=10000
 # This bounded actor-only fixture does not claim to be a resumable visit.
 # It isolates the model's independent customer and staff footprint readers.
 m.customers.append({"id":99,"phase":"eating","x":4.5,"z":6.5,"table_id":6,"chair_id":7,"elapsed":8.25,"paid":false})
 m.service_snapshot={"records":[{"guest_id":99,"token":23,"plate_owner":"table","plate_target_id":6}],"staff":[{"job_kind":"cook","station_id":1,"job_elapsed":2.75}]}
 m.wall_actor_positions.append(Vector2(5.5,6.5));m.checkout_staff_claims.append(Vector2(6.5,6.5))
 var before=frozen(m);var original=m.items.duplicate(true);var wallet=m.coins
 m.begin_decoration_session()
 var plan=Plan.new()
 var staff=[Vector2(5.5,6.5)]
 check(not m.can_place("plant",4,6),"runtime rejects a present guest")
 check(not m.can_place("plant",5,6,-1,0,staff),"runtime rejects a present worker")
 for cell in [Vector2i(4,6),Vector2i(5,6)]:
  var quote=prepare(plan,m,"plant",-1,0,cell,staff)
  check(quote.ok and quote.physical_ok,"Decorate quote fits across actor "+str(cell))
  check(frozen(m)==before,"preview preserves all authoritative service fields")
  if quote.ok:
   check(plan.commit(m,quote,staff),"commit actor-independent placement")
   check(not plan.commit(m,quote,staff),"spent quote cannot charge twice")
 check(frozen(m)==before,"draft placement retains service and clocks")
 var placed=m.item_at(4,6)
 if not placed.is_empty():
  var quote=prepare(plan,m,"plant",int(placed.id),2,Vector2i(6,6),staff)
  check(quote.ok and plan.commit(m,quote,staff),"move and rotate across a reserved endpoint")
  check(frozen(m)==before,"moving changes no actor, job or custody")
 var quote=prepare(plan,m,"plant",-1,0,Vector2i(8,6),staff)
 check(quote.ok,"valid quote before wallet change")
 m.coins-=1
 check(not plan.commit(m,quote,staff),"stale wallet rejects cached quote")
 quote=prepare(plan,m,"plant",-1,0,Vector2i(50,50),staff)
 check(not quote.ok,"static ownership remains a placement gate")
 m.coins=0;quote=prepare(plan,m,"plant",-1,0,Vector2i(8,6),staff)
 check(not quote.ok and quote.physical_ok,"funds remain a separate transaction gate")
 check(m.cancel_decoration_session(),"Cancel restores baseline once")
 check(m.items==original and m.coins==wallet and frozen(m)==before,"Cancel restores exact layout wallet and paused service")
 check(not m.cancel_decoration_session() and m.coins==wallet,"repeated Cancel gives no credit")
 m.begin_decoration_session();plan=Plan.new()
 var stove=m.items.filter(func(item):return item.kind=="stove")[0]
 var exists=plan.has_method("prepare_sell")
 check(exists,"Sell has the same explicit typed quote boundary")
 if exists:
  quote=plan.prepare_sell(m,int(stove.id),1)
  check(quote.ok and quote.action==2 and quote.context==1,"busy last stove can be sold in the draft")
  var refund=m.logical_refund(int(stove.id));wallet=m.coins
  check(plan.commit(m,quote) and m.coins==wallet+refund and m.get_item(int(stove.id)).is_empty(),"Sell credits its quoted refund once")
  check(frozen(m)==before,"Sell does not refresh or retire service")
  check(not plan.commit(m,quote) and m.coins==wallet+refund,"duplicate Sell does not duplicate credit")
  check(m.cancel_decoration_session() and m.coins==wallet and m.items==original,"Cancel restores sold active host and wallet")
 m.begin_decoration_session();plan=Plan.new();wallet=m.coins
 var build=plan.prepare_build(m,Plan.Action.WALL_PLACE,{"axis":"x","x":4,"z":6,"height":"full","material":"sage_panels"})
 check(not build.ok and not plan.commit(m,build) and m.coins==wallet,"interior purchase fails without charging")
 build=plan.prepare_build(m,Plan.Action.WALL_PLACE,{"axis":"x","x":4,"z":9,"height":"full","material":"sage_panels"})
 check(build.ok and plan.commit(m,build),"wall adapter places on the perimeter")
 var wall=m.get_wall("x:4:9")
 if not wall.is_empty():
  build=plan.prepare_build(m,Plan.Action.WALL_MOVE,{"key":"x:4:9","axis":"z","x":5,"z":6})
  check(not build.ok and not plan.commit(m,build) and m.get_wall("x:4:9")==wall,"no moving a wall inside")
  build=plan.prepare_build(m,Plan.Action.WALL_MOVE,{"key":"x:4:9","axis":"z","x":12,"z":6})
  check(build.ok and plan.commit(m,build),"wall adapter rotates and moves along the perimeter")
  build=plan.prepare_build(m,Plan.Action.OPENING_PLACE,{"kind":"window","host_id":str(wall.id),"offset":.5})
  check(build.ok and plan.commit(m,build),"opening adapter preserves mounted geometry contract")
  build=plan.prepare_build(m,Plan.Action.WALL_SELL,{"key":"z:12:6"})
  check(not build.ok,"hosted opening still prevents selling its support")
  var opening=m.wall_attachments[-1]
  build=plan.prepare_build(m,Plan.Action.OPENING_MOVE,{"id":int(opening.id),"host_id":str(wall.id),"offset":.5})
  check(build.ok and plan.commit(m,build),"opening move uses the typed action quote")
  build=plan.prepare_build(m,Plan.Action.OPENING_SELL,{"id":int(opening.id)})
  check(build.ok and plan.commit(m,build),"opening Sell shares quote and execution")
  build=plan.prepare_build(m,Plan.Action.WALL_SELL,{"key":"z:12:6"})
  check(build.ok and plan.commit(m,build),"unattached wall Sell shares quote and execution")
 check(frozen(m)==before,"building draft changes no actor or service field")
 check(m.cancel_decoration_session() and m.coins==wallet and m.items==original,"building Cancel restores exact wallet and furnishing baseline")
 wall_quotes()
 wall_stroke_contract()
 furniture_warning_contract()
 print("DECORATE_ACTION_QUOTES_RESULT ",JSON.stringify({"checks":checks,"failures":failures,"original_player_save_used":false,"scope":"isolated planner only; no Apply/reconciliation/UI acceptance"}))
 quit(0 if failures.is_empty() else 1)
