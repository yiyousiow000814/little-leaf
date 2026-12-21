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
 var free="R" if side=="L" else "L"
 var yaw=PI-turn*PI/2
 bank.desk={"rot":turn}
 for tick in [Daybook.BELL_TICK-5,Daybook.BELL_TICK,Daybook.BELL_TICK+7]:
  var joints=cast.neutral.idle0[1].duplicate()
  bank._tick=tick-Daybook.PURSE_TICK
  bank.animate({"ui_scale":1.0,"zoom":1.0},{"anchor":anchor},joints,true,yaw)
  check(joints["Upper."+free]==cast.neutral.idle0[1]["Upper."+free],"free arm rests during the tap %d/%d"%[turn,tick])
  var hand=joints.Root*joints.Body*joints["Upper."+side]*joints["Fore."+side]*joints["Paw."+side]
  var p=hand.origin.rotated(Vector3.UP,yaw)*cast.Rig.CHARACTER_SCALE
  var delta=anchor+Vector2(bank.RIGHT.dot(p),bank.DOWN.dot(p))-bank.bell_anchor()
  var touching=tick==Daybook.BELL_TICK
  check(absf(delta.x)<.4 and (absf(delta.y+3.6)<.2 if touching else delta.y < -5.0),"paw clears the bell except at plunger contact %d/%d"%[turn,tick])

 for tick in [Daybook.RELEASE_TICK,Daybook.PURSE_TICK,61]:
  var joints=cast.neutral.idle0[1].duplicate()
  bank._tick=tick-Daybook.PURSE_TICK
  bank.animate({"ui_scale":1.0,"zoom":1.0},{"anchor":anchor},joints,true,yaw)
  for hand in ["L","R"]:
   var offering=joints["Upper."+hand]!=cast.neutral.idle0[1]["Upper."+hand]
   check(offering==(tick==61 and hand==bank._purse_hand(true)),"only reach with the pouch after withdrawal %d/%d/%s"%[turn,tick,hand])

func check_toss(bank,cast,turn):
 var direction=Vector2.DOWN.rotated(turn*PI/2)
 bank.desk={"x":0,"z":0,"rot":turn}
 var start=bank._pouch_center(Daybook.THROW)
 var finish=bank._pouch_center(Daybook.CATCH)
 var step=(finish.x-start.x)/(Daybook.CATCH-Daybook.THROW)
 var prev=start
 var dy=-INF
 var clean=true
 for tick in range(Daybook.THROW+1,Daybook.CATCH+1):
  var p=bank._pouch_center(tick)
  var delta=p-prev
  clean=clean and absf(delta.x-step)<.001 and delta.y>dy and p.distance_to(bank.bell_anchor())>9
  prev=p
  dy=delta.y
 check(clean and dy>0,"single arc clears bell, no horizontal speed change "+str(turn))
 for guest in [true,false]:
  var pos=direction if guest else -direction
  pos+=bank.stance(bank.desk,Vector2(.5,.5)+pos,not guest)
  var anchor=Vector2((pos.x-pos.y)*39,(pos.x+pos.y)*19.5)
  var yaw=(PI if guest else 0.)-turn*PI/2
  var side=bank._purse_hand(guest)
  var joints=cast.neutral.idle0[1].duplicate()
  bank._tick=Daybook.THROW if guest else Daybook.CATCH
  bank.animate({"zoom":1,"ui_scale":1},{"anchor":anchor},joints,guest,yaw)
  var hand=joints.Root*joints.Body*joints["Upper."+side]*joints["Fore."+side]*joints["Paw."+side]
  var v=hand.origin.rotated(Vector3.UP,yaw)*cast.Rig.CHARACTER_SCALE
  var center=anchor+Vector2(bank.RIGHT.dot(v),bank.DOWN.dot(v))+Daybook.PALM_OFFSET
  check(center.distance_to(start if guest else finish)<.5,"palm meets toss %s/%s"%[turn,guest])
 var contact=bank._purse_palm(Daybook.CATCH,false)
 var cushion=bank._purse_palm(Daybook.CATCH+5,false)
 check(cushion.y>contact.y and bank._purse_palm(Daybook.CATCH+17,false)==contact,"cashier cushions the catch "+str(turn))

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
  check_toss(bank,cast,turn)
  check(bank.cells(turn,385).has("lower") and not bank.cells(turn,386).has("lower"),"first tap matches the lower line landing "+str(turn))
  check(bank.cells(turn,399).has("upper") and not bank.cells(turn,400).has("upper"),"second tap matches the upper line landing "+str(turn))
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
 for turn in 4:
  probe.station.rot=turn
  for moment in [Daybook.THROW,Daybook.THROW+1,Daybook.CATCH]:
   clerk.art_phase=(Daybook.PURSE_TICK+moment+.01)/Daybook.Checkout.PAYMENT_TICKS
   var rows=[]
   bank.submit(probe,rows,true)
   var in_front=turn in [1,2] or moment==Daybook.THROW
   check(rows.size()==1 and (rows[0].depth>12.0)==in_front,"pouch depth at handoff %d/%d"%[turn,moment])
 probe.station.rot=1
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
 for tick in [193,193,204,259,323,367,368,368,379,385,386,386,392,399,400,400,401]:
  probe.game.animation_time=(tick-Daybook.EXCHANGE_TICKS)/60.0
  bank.submit(probe,[],true)
  if tick==204:
   check(bank._frame.has("pen") and bank.clerk_key=="staff_0","clerk writes after customer departs")
  var expected=["page"]
  if tick>=386:expected.append("ink_tap")
  if tick>=400:expected.append("ink_tap")
  check(probe.game.cues==expected,"silent writing and flight, one tap per landing at tick "+str(tick))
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
