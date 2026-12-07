extends SceneTree
const Model=preload("res://scripts/core/cafe_model.gd")
const Art=preload("res://scripts/rendering/illustrated_cafe.gd")
const Start=preload("res://scripts/minimal_start.gd")
class VisualGame extends Node:
 var model=Model.new()
 var wall_detail=false
var checks:=0
var fails:=0
func expect(value:bool,label:String):
 checks+=1
 if not value:fails+=1;printerr("FAIL ",label)
func _initialize():run.call_deferred()
func run():
 var game=VisualGame.new()
 root.add_child(game)
 var a=Art.new()
 a.game=game
 a.use_screen_culling=false
 a._warmup_view=Rect2(0,0,1200,800)
 var m=game.model
 expect(a._indoor_trial_depth_entry(true).is_empty(),"unchanged stock without opt-in row")
 for q in [Vector2(-.02,5.5),Vector2(.0,5.5),Vector2(1.5,5.5),Vector2(1.5,-.02)]:
  m.indoor_trial={"id":902,"x":q.x,"z":q.y,"heading":Vector2.RIGHT,"phase":"walk_in","seated":false,"table_id":-1,"chair_id":-1}
  var e=a._indoor_trial_depth_entry(true)
  var street=q.x<0 or q.y<0
  expect(e.is_empty()==street,"matching doorway split at "+str(q))
  if not e.is_empty():
   expect(int(e.entry.id)==902 and e.type=="guest" and is_equal_approx(float(e.depth),q.x+q.y+.15),"single identity and normal ground depth")
 expect(a._indoor_trial_depth_entry(false).is_empty(),"no affected guest while service view hidden")
 var guest:Dictionary=m.indoor_trial
 guest.x=1.5;guest.z=5.5;guest.phase="indoor_wait"
 expect(m.customers.is_empty() and int(a._indoor_trial_depth_entry(true).entry.id)==902,"waiting participant is drawn but excluded from diners")
 m.indoor_trial.clear()
 expect(a._indoor_trial_depth_entry(true).is_empty(),"no retained duplicate after seating or exit")
 print("INDOOR_DEPTH_RESULT checks=",checks," failures=",fails)
 a.free()
 game.free()
 quit(0 if fails==0 else 1)

