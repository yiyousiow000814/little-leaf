extends SceneTree
const Checkout=preload("res://scripts/rendering/cafe_checkout_art.gd")
const Daybook=preload("res://scripts/rendering/daybook_layers.gd")
const Furniture=preload("res://scripts/rendering/illustrated_furniture.gd")
class MockModel extends RefCounted:
 var customers=[]
class MockGame extends Node:
 var staff_states=[]
 var editing=false
 var save_recovery_blocked=false
 var animation_time=0.0
 var service_guests={}
 var settings_controls=self
 var cues=[]
 func play_sfx(kind,_at,_height):cues.append(kind)
 var compact_ui={"hud":self}
 func _reduced_motion_requested():return false
 var model=MockModel.new()
class Probe extends Node2D:
 var game=MockGame.new()
 var commands=[]
 var station={"id":15,"x":6,"z":4,"rot":1}
 func _presentation_item(_id):return station
 func iso(x,z):return Vector2(x,z)
 func _person_slot(rows,row):rows.append(row)
 var opacity=1.0
 func art_draw_texture_rect_region(texture,rect,region,tint):commands.append([texture,rect,region,tint])
 func rounded_poly(points,rounding,color):commands.append({"kind":"face","points":points,"rounding":rounding,"color":color})
 func poly(points,color):commands.append({"kind":"poly","points":points,"color":color})
 func line(p,q,color,width):commands.append({"kind":"line","color":color,"p":p,"q":q,"width":width})
var checks=0
var failures=[]
func check(ok:bool,label:String):
 checks+=1
 if not ok:failures.append(label);printerr("FAIL ",label)
func check_bell(bank,cast,turn):
 var point=Vector2.DOWN.rotated(turn*PI/2)
 var pos=point+bank.stance({"x":0,"z":0,"rot":turn},Vector2(.5,.5)+point,false)
 var anchor=Vector2((pos.x-pos.y)*39,(pos.x+pos.y)*19.5)
 var side="L" if turn in [1,3] else "R"
 var purse="R" if side=="L" else "L"
 var yaw=PI-turn*PI/2
 bank.desk={"rot":turn}
 for tick in [Daybook.BELL_TICK-5,Daybook.BELL_TICK,Daybook.BELL_TICK+7]:
  var joints=cast.neutral.idle0[1].duplicate()
  bank._tick=tick-Daybook.PURSE_TICK
  bank.animate({"ui_scale":1.0,"zoom":1.0},{"anchor":anchor},joints,true,yaw)
  check(joints["Upper."+purse]==cast.neutral.idle0[1]["Upper."+purse],"payment arm rests during the tap %d/%d"%[turn,tick])
  var hand=joints.Root*joints.Body*joints["Upper."+side]*joints["Fore."+side]*joints["Paw."+side]
  var p=hand.origin.rotated(Vector3.UP,yaw)*cast.Rig.CHARACTER_SCALE
  var delta=anchor+Vector2(bank.RIGHT.dot(p),bank.DOWN.dot(p))-bank.bell_anchor()
  var touching=tick==Daybook.BELL_TICK
  check(absf(delta.x)<.4 and (absf(delta.y+3.6)<.2 if touching else delta.y < -5.0),"paw clears the bell except at plunger contact %d/%d"%[turn,tick])

 for tick in [Daybook.RELEASE_TICK,Daybook.PURSE_TICK,61]:
  var joints=cast.neutral.idle0[1].duplicate()
  bank._tick=tick-Daybook.PURSE_TICK
  bank.animate({"ui_scale":1.0,"zoom":1.0},{"anchor":anchor},joints,true,yaw)
  check(joints["Upper."+side]==cast.neutral.idle0[1]["Upper."+side],"bell arm has returned before payment %d/%d"%[turn,tick])
  var offering=joints["Upper."+purse]!=cast.neutral.idle0[1]["Upper."+purse]
  check(offering==(tick==61),"only reach with the pouch after withdrawal %d/%d"%[turn,tick])

func _initialize():
 var probe=Probe.new()
 var furniture=Furniture.new()
 var bank=Daybook.new()
 var cast=preload("res://scripts/rendering/live_cast.gd").new(false)
 for turn in 4:
  check(bank.prepare(turn),"signed Daybook effects "+str(turn))
  var cell=Checkout.prepared_daybook_cell(turn)
  check(cell!=null and cell.region.size==cell.bounds.size*4,"four-density cabinet "+str(turn))
  check_bell(bank,cast,turn)
  check(bank.cells(turn,398).has("upper") and not bank.cells(turn,400).has("upper"),"tap matches the last letter disappearing "+str(turn))
  check(bank.cells(turn,24).has("pouch") and bank.cells(turn,120).has("leaf"),"handoff then page turn")
  check(bank.cells(turn,204).pen.anchors.has("reach"),"registered pen grip")
  check(bank.cells(turn,Daybook.END_TICK).is_empty(),"clear the last frame")
  check(furniture.decorate_item_layers(probe,"register",turn,15)[0].cell==cell,"same cabinet for picking")

 check(Daybook.PAYMENT_SOUNDS[Daybook.PURSE_TICK+57]=="coin","handoff follows the pouch by 0.95 seconds")
 check(is_equal_approx(Daybook.Checkout.PAYMENT_SECONDS,136.0/60.0),"bell lead-in does not shorten payment")
 var clerk={"role":"cashier","on_duty":true,"job_kind":"take_payment","job_guest_id":7,"job_token":9,"station_id":15,"art_action":"taking_payment","art_phase":.5}
 probe.game.staff_states=[clerk]
 probe.game.service_guests[7]={"token":9,"guest":{"id":7,"phase":"paying","checkout_token":9,"checkout_register_id":15}}
 for tick in [0,15,20,27,37,39]:
  clerk.art_phase=(tick+.01)/Daybook.Checkout.PAYMENT_TICKS
  bank.submit(probe,[],true)
  check(bank.guest_key=="guest_7" and bank._frame.is_empty(),"no pouch during bell press or withdrawal at "+str(tick))
 for elapsed in [0,12,30,57,80,95]:
  clerk.art_phase=(Daybook.PURSE_TICK+elapsed+.01)/Daybook.Checkout.PAYMENT_TICKS
  bank.submit(probe,[],true)
  check(bank._tick==elapsed,"uncompressed handoff at "+str(elapsed))
 clerk.art_phase=.5
 bank.submit(probe,[],true)
 check(bank.guest_key=="guest_7" and bank._frame.has("pouch"),"only a claimed payment presents the pouch")
 bank.settled(7,0.0)
 clerk.job_kind=""
 probe.game.animation_time=1.0/60
 bank.submit(probe,[],true)
 check(bank.clerk_key=="staff_0" and bank.guest_key=="","receipt survives the one-frame handoff")
 clerk.art_action="standby"
 probe.game.animation_time=.5
 var pages=[]
 bank.submit(probe,pages,true)
 check(pages.size()==1 and pages[0].get("page",false) and is_equal_approx(pages[0].depth,11.01),"turning page above desk and behind near actor")
 probe.game.animation_time=1.8
 bank.submit(probe,[],true)
 check(bank._frame.has("pen") and bank.clerk_key=="staff_0","clerk writes after customer departs")
 bank.submit(probe,[],true)
 check(probe.game.cues==["page","ink"],"page and pen follow their animation once across skipped and repeated frames")
 for tick in [259,323]:
  probe.game.animation_time=(tick-Daybook.EXCHANGE_TICKS)/60.0
  bank.submit(probe,[],true)
 check(probe.game.cues==["page","ink","flourish"],"writing follows the two lines")
 for tick in [367,368,368,379,392,399,400,400,401]:
  probe.game.animation_time=(tick-Daybook.EXCHANGE_TICKS)/60.0
  bank.submit(probe,[],true)
  var expected=3+int(tick>=368)+int(tick>=400)
  check(probe.game.cues.size()==expected,"swish and tap each play once at tick "+str(tick))
 check(probe.game.cues.slice(3)==["ink_swish","ink_tap"],"one shared swish then one landing tap")
 probe.station.rot=2
 bank.submit(probe,[],true)
 check(bank.clerk_key=="","moving the desk cancels the old entry")
 probe.station.rot=1
 bank.submit(probe,[],true)
 check(bank.clerk_key=="","restoring the desk cannot replay a receipt")
 for phase in ["idle","paying","recent"]:
  probe.game.staff_states=[{"job_kind":"take_payment","station_id":15,"art_action":"taking_payment","art_phase":.5}] if phase=="paying" else []
  probe.game.model.customers=[{"paid":true,"checkout_register_id":15,"phase":"leaving","elapsed":.4}] if phase=="recent" else []
  for rotation in range(4):
   var label=phase+" rotation "+str(rotation)
   probe.commands.clear()
   var before=JSON.stringify([probe.game.staff_states,probe.game.model.customers])
   furniture.draw_item(probe,"register",Vector2.ZERO,rotation,15)
   var cell=Checkout.prepared_daybook_cell(rotation)
   check(probe.commands==[[cell.texture,cell.bounds,cell.region,Color.WHITE]],label+" one Daybook base")
   probe.commands.clear()
   Checkout.draw_fallback(furniture,probe,Vector2.ZERO,rotation,15)
   check(not furniture.checkout_height,label+" checkout height mode released after draw")
   var seams=[];var doors=0;var handles=0;var base_index=-1;var cabinet_top=-1;var expected_light="526f62"
   if phase=="paying":expected_light="e2c973"
   if phase=="recent":expected_light="79ac78"
   var has_light=false;var receipts=0;var receipt_index=-1;var screen_index=-1
   for index in probe.commands.size():
    var command=probe.commands[index]
    if command.color=="756d53":seams.append(index)
    if command.color in ["bc9a63","d4b782"]:doors+=1
    if command.color=="8f7950":handles+=1
    if command.color=="8faaa0":base_index=index
    if command.color=="e7d7ad":cabinet_top=index
    if command.color==expected_light:has_light=true
    if command.color=="a4bbb0":screen_index=index
    if command.color=="fff5d8":
     receipts+=1;receipt_index=index
     check(command.points==[furniture.point(-.05,.15,30.25),furniture.point(.07,.15,30.25),furniture.point(.07,.27,30.25),furniture.point(-.05,.27,30.25)],label+" receipt keeps its surface and extent")
   check(seams.is_empty(),label+" no drawer seam on the plain panel or rear view")
   check(doors==0 and handles==0,label+" no customer-facing doors or handles")
   check(cabinet_top>=0 and base_index>cabinet_top,label+" same cabinet top under terminal equipment")
   check(has_light,label+" checkout indicator preserved")
   check(receipts==int(phase=="recent"),label+" receipt preserved")
   if receipts:
    check(receipt_index>base_index,label+" receipt rests above the terminal base")
    check((receipt_index<screen_index) if rotation in [1,2] else (receipt_index>screen_index),label+" screen occludes far-side paper; near-side paper remains in front")
   check(before==JSON.stringify([probe.game.staff_states,probe.game.model.customers]),label+" renderer does not mutate checkout state")
 # The retired pass must not acquire the Daybook cabinet or a hit surface.
 check(furniture.decorate_item_layers(probe,"counter",0,15)==null,"no register on retired pass")
 probe.game.free();probe.free()
 print("REGISTER_EDGE_RESULT ",JSON.stringify({"checks":checks,"failures":failures}))
 quit(0 if failures.is_empty() else 1)
